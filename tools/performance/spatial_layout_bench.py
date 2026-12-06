"""Collect and audit alternating complete-step CUDA layout comparisons."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import signal
from statistics import median
import subprocess
import time


def digest(path: Path) -> str:
    """Identify an executable independently of the source reported by its probe."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def report(root: Path) -> list[dict]:
    """Reject incomplete, changed-work or non-exact pairs before summarising clocks."""
    plan = json.loads((root / "plan.json").read_text())
    summaries = []
    for case in plan["cases"]:
        variants = {name: [] for name in ("control", "candidate")}
        ratios = []
        for pair in range(plan["pairs"]):
            observations = {}
            for variant in variants:
                prefix = root / f"{case['name']}-{pair}-{variant}"
                receipt = json.loads(prefix.with_suffix(".receipt.json").read_text())
                if receipt["returncode"] != 0 or receipt["timed_out"]:
                    raise ValueError(f"unsuccessful observation: {prefix.name}")
                row = json.loads(prefix.with_suffix(".stdout").read_text())
                if row["source_sha256"] != plan["sources"][variant]:
                    raise ValueError(f"wrong source: {prefix.name}")
                clocks = row["steps_s"]
                if not clocks or any(not math.isfinite(x) or x <= 0 for x in clocks):
                    raise ValueError(f"invalid clocks: {prefix.name}")
                observations[variant] = row
                variants[variant].append(median(clocks) * 1000)
            a, b = observations["control"], observations["candidate"]
            for field in (
                "particles", "solver_iterations", "timestep_s", "support_radius_m",
                "warmup_steps", "evolution_prefix_steps", "accepted_state_sha256",
                "diagnostics_sha256",
            ):
                if a.get(field) != b.get(field):
                    raise ValueError(f"{case['name']}/{pair}: mismatched {field}")
            if len(a["steps_s"]) != len(b["steps_s"]):
                raise ValueError("different measured work")
            ratios.append(variants["control"][-1] / variants["candidate"][-1])
        summaries.append({
            "case": case["name"], "process_medians_ms": variants,
            "control_ms": median(variants["control"]),
            "candidate_ms": median(variants["candidate"]),
            "paired_ratios": ratios, "median_paired_speedup": median(ratios),
            "slower_pairs": sum(x < 1 for x in ratios),
        })
    return summaries


def collect(args: argparse.Namespace) -> None:
    """Run one serial campaign; preserve failed observations and stop on failure."""
    if args.pairs < 1:
        raise ValueError("pairs must be positive")
    cases = json.loads(args.cases.read_text())
    names = [case["name"] for case in cases]
    if not names or len(set(names)) != len(names) or any(
        not name or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-_" for c in name)
        for name in names
    ):
        raise ValueError("case names must be unique safe lowercase names")
    binaries = {name: path.resolve(strict=True) for name, path in (
        ("control", args.control), ("candidate", args.candidate)
    )}
    hashes = {name: digest(path) for name, path in binaries.items()}
    args.output.mkdir(parents=True, exist_ok=False)
    plan = {
        "pairs": args.pairs, "cases": cases,
        "binaries": {k: str(v) for k, v in binaries.items()}, "binary_sha256": hashes,
        "sources": {"control": args.control_source, "candidate": args.candidate_source},
        "profile": args.profile, "candidate_layout": args.candidate_layout,
    }
    (args.output / "plan.json").write_text(json.dumps(plan, indent=2) + "\n")
    for case in cases:
        for pair in range(args.pairs):
            order = ("control", "candidate") if pair % 2 == 0 else ("candidate", "control")
            for variant in order:
                command = [str(binaries[variant]), *map(str, case["args"])]
                env = os.environ.copy()
                env.pop("MAELSTROM_GRID_BENCH_PROFILE", None)
                env.pop("MAELSTROM_CUDA_SPATIAL_INDEX", None)
                env["MAELSTROM_CUDA_PARTICLE_LAYOUT"] = "identity" if variant == "control" else args.candidate_layout
                if args.profile:
                    env["MAELSTROM_GRID_BENCH_PROFILE"] = "1"
                prefix = args.output / f"{case['name']}-{pair}-{variant}"
                start = time.monotonic()
                timed_out = False
                with prefix.with_suffix(".stdout").open("x") as stdout, prefix.with_suffix(".stderr").open("x") as stderr:
                    process = subprocess.Popen(command, stdout=stdout, stderr=stderr, env=env)
                    try:
                        returncode = process.wait(timeout=120)
                    except subprocess.TimeoutExpired:
                        timed_out = True
                        process.send_signal(signal.SIGINT)
                        try:
                            returncode = process.wait(timeout=30)
                        except subprocess.TimeoutExpired:
                            process.kill()
                            returncode = process.wait()
                    except BaseException:
                        process.send_signal(signal.SIGINT)
                        try:
                            process.wait(timeout=30)
                        except subprocess.TimeoutExpired:
                            process.kill()
                            process.wait()
                        raise
                receipt = {"command": command, "returncode": returncode,
                           "timed_out": timed_out, "process_wall_s": time.monotonic() - start}
                prefix.with_suffix(".receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
                if returncode or timed_out:
                    raise RuntimeError(f"failed {prefix.name}; raw output retained")
    if hashes != {name: digest(path) for name, path in binaries.items()}:
        raise ValueError("an executable changed during collection")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    collect_parser = commands.add_parser("collect")
    for name in ("control", "candidate", "cases", "output"):
        collect_parser.add_argument(f"--{name}", type=Path, required=True)
    for name in ("control-source", "candidate-source"):
        collect_parser.add_argument(f"--{name}", required=True)
    collect_parser.add_argument("--pairs", type=int, default=5)
    collect_parser.add_argument("--profile", action="store_true")
    collect_parser.add_argument("--candidate-layout", choices=("identity", "spatial", "auto"), default="spatial")
    report_parser = commands.add_parser("report")
    report_parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "collect":
            collect(args)
        summary = report(args.output)
        (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        parser.exit(1, f"spatial-layout-bench: {error}\n")
    except KeyboardInterrupt:
        parser.exit(130, "spatial-layout-bench: interrupted; partial observations retained\n")
    for row in summary:
        print(f"{row['case']}: {row['control_ms']:.4f} -> {row['candidate_ms']:.4f} ms; "
              f"{row['median_paired_speedup']:.4f}x; {row['slower_pairs']} slower pairs")


if __name__ == "__main__":
    main()
