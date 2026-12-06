"""Measure a recorded multiplier policy without requiring cross-policy state identity.

Plans supply explicit commands and expected source/policy/work identities. Every
requested alternating pair is retained; repeatability is checked within each policy.
Run from the parent repository with ``python3 -m tools.performance.multiplier_bench``.
"""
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
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def invoke(command: list[str], prefix: Path, profile: bool = False) -> dict:
    """Retain streams and completion, draining a timed-out/interrupted child."""
    env = os.environ.copy()
    for key in ("MAELSTROM_CUDA_SPATIAL_INDEX", "MAELSTROM_GRID_BENCH_PROFILE"):
        env.pop(key, None)
    env["MAELSTROM_CUDA_PARTICLE_LAYOUT"] = "auto"
    if profile:
        env["MAELSTROM_GRID_BENCH_PROFILE"] = "1"
    started = time.monotonic()
    timed_out = False
    with prefix.with_suffix(".stdout").open("x") as out, prefix.with_suffix(".stderr").open("x") as err:
        process = subprocess.Popen(command, stdout=out, stderr=err, env=env)
        try:
            code = process.wait(timeout=180)
        except BaseException as error:
            process.send_signal(signal.SIGINT)
            try:
                code = process.wait(timeout=30)
            except subprocess.TimeoutExpired:
                process.kill()
                code = process.wait()
            timed_out = isinstance(error, subprocess.TimeoutExpired)
            receipt = {"command": command, "returncode": code, "timed_out": timed_out,
                       "process_wall_s": time.monotonic() - started}
            prefix.with_suffix(".receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
            raise
    receipt = {"command": command, "returncode": code, "timed_out": timed_out,
               "process_wall_s": time.monotonic() - started}
    prefix.with_suffix(".receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    if code:
        raise RuntimeError(f"failed observation {prefix}")
    return receipt


def report(root: Path) -> list[dict]:
    """Validate complete, unchanged-work samples and deterministic per-policy outputs."""
    plan = json.loads((root / "plan.json").read_text())
    result = []
    for case in plan["cases"]:
        medians = {v: [] for v in ("control", "candidate")}
        hashes = {}
        ratios = []
        for pair in range(plan["pairs"]):
            for variant in medians:
                prefix = root / f"{case['name']}-{pair}-{variant}"
                receipt = json.loads(prefix.with_suffix(".receipt.json").read_text())
                if receipt["returncode"] or receipt["timed_out"]:
                    raise ValueError(f"unsuccessful {prefix.name}")
                if receipt["command"] != case["variants"][variant]["command"]:
                    raise ValueError(f"{prefix.name}: changed command")
                data = json.loads(prefix.with_suffix(".stdout").read_text())
                for key, value in {**case["expected"], **case["variants"][variant]["expected"]}.items():
                    if data.get(key) != value:
                        raise ValueError(f"{prefix.name}: wrong {key}")
                times = data["steps_s"]
                if len(times) != case["timed_steps"] or any(not math.isfinite(t) or t <= 0 for t in times):
                    raise ValueError(f"{prefix.name}: invalid clocks")
                if not plan.get("profile", False) and any(data.get("stage_times", [])):
                    raise ValueError(f"{prefix.name}: instrumented sample")
                state = (data["accepted_state_sha256"], data["diagnostics_sha256"])
                if any(len(h) != 64 or any(c not in "0123456789abcdef" for c in h) for h in state):
                    raise ValueError(f"{prefix.name}: malformed state identity")
                if hashes.setdefault(variant, state) != state:
                    raise ValueError(f"{prefix.name}: non-repeatable state/diagnostics")
                medians[variant].append(median(times) * 1000)
            ratios.append(medians["control"][-1] / medians["candidate"][-1])
        result.append({"case": case["name"], "process_medians_ms": medians,
                       "control_median_ms": median(medians["control"]),
                       "candidate_median_ms": median(medians["candidate"]),
                       "paired_ratios": ratios, "paired_speedup": median(ratios),
                       "slower_pairs": sum(r < 1 for r in ratios), "state_diagnostic_hashes": hashes})
    return result


def collect(plan_path: Path, root: Path) -> list[dict]:
    plan = json.loads(plan_path.read_text())
    if not 1 <= plan["pairs"] <= 20:
        raise ValueError("pairs outside 1..20")
    binaries = {v["command"][0] for c in plan["cases"] for v in c["variants"].values()}
    identities = {p: digest(Path(p)) for p in binaries}
    root.mkdir(parents=True, exist_ok=False)
    (root / "plan.json").write_text(json.dumps(plan, indent=2) + "\n")
    (root / "binaries.json").write_text(json.dumps(identities, indent=2) + "\n")
    for case in plan["cases"]:
        for pair in range(plan["pairs"]):
            for variant in (("control", "candidate") if pair % 2 == 0 else ("candidate", "control")):
                invoke(case["variants"][variant]["command"], root / f"{case['name']}-{pair}-{variant}", plan.get("profile", False))
                print(case["name"], pair, variant, flush=True)
    if identities != {p: digest(Path(p)) for p in binaries}:
        raise ValueError("an executable changed during collection")
    return report(root)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--plan", type=Path)
    args = parser.parse_args()
    try:
        rows = collect(args.plan, args.output) if args.plan else report(args.output)
        (args.output / "summary.json").write_text(json.dumps(rows, indent=2) + "\n")
    except (OSError, ValueError, RuntimeError, KeyError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"multiplier benchmark: {error}\n")
    except KeyboardInterrupt:
        parser.exit(130, "multiplier benchmark: interrupted; observations retained\n")


if __name__ == "__main__":
    main()
