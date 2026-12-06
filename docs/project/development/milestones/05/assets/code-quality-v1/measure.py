"""Compare ordinary completed work on two builds of the same numerical policy."""

from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
from statistics import median
import sys

from multiplier_bench import digest, invoke

ROOT = Path(__file__).resolve().parent
CONTROL = ROOT / "control"
STEPS = {
    "evolved-8000": ("scene_step_bench", 30, CONTROL / "scenes/falling-block-20/scene.toml", 30, 5, 240),
    "evolved-110592": ("scene_step_bench", 30, CONTROL / "scenes/large-impact/scene.toml", 30, 5, 240),
    "dense-262144": ("compact_grid_step_bench", 20, 262144, "dense", 20, 5),
    "sparse-262144": ("compact_grid_step_bench", 20, 262144, "sparse", 20, 5),
    "dense-1048576": ("compact_grid_step_bench", 20, 1048576, "dense", 20, 5),
    "alternate-262144": ("compact_grid_step_bench", 20, 262144, "dense", 20, 5, "neighbours_then_owner_v1"),
}
CLI = {
    "serial-1728": (120, "falling-block-12", "serial-grid", ()),
    "threaded-1728": (120, "falling-block-12", "threaded-grid", ("--threads", "12")),
    "cuda-impact-110592": (720, "large-impact", "cuda", ("--device", "0", "--block-size", "128")),
}


def signature(value):
    return hashlib.sha256(json.dumps(value, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def collect(out, case, label, variant):
    target = ROOT / f"{variant}-target/release"
    prefix = out / f"{case}-{label}-{variant}"
    if case in STEPS:
        example, count, *args = STEPS[case]
        binary = target / "examples" / example
    else:
        count, scene, backend, execution = CLI[case]
        binary = target / "maelstrom"
        args = ["run", f"builtin:{scene}", "--steps", count, "--backend", backend,
                "--numerical-mode", "scene", "--unpaced", "--measure", "--format", "json", *execution]
    receipt = invoke([str(binary), *map(str, args)], prefix)
    data = json.loads(prefix.with_suffix(".stdout").read_text())
    if case in STEPS:
        assert not any(data["stage_times"]), data["stage_times"]
        times = data["steps_s"]
        state = {k: v for k, v in data.items() if k not in {"steps_s", "stage_times", "source_sha256"}}
        particles = data["particles"]
        source = data["source_sha256"]
    else:
        assert int(data["completed_steps"]) == count and not data["failures"]
        times = [row["total_s"] for row in data["measurements"]["steps"]]
        state = {k: data[k] for k in ("execution", "backend", "steps", "final_snapshot", "input", "status") if k in data}
        particles = len(data["final_snapshot"]["particles"])
        source = None
    assert len(times) == count and all(math.isfinite(t) and t > 0 for t in times)
    result = {
        "identity": signature(state),
        "state": data.get("accepted_state_sha256"),
        "diagnostics": data.get("diagnostics_sha256"),
        "source": source,
        "particles": particles,
        "step_ms_median": 1000 * median(times),
        "step_ms_p95": 1000 * sorted(times)[math.ceil(0.95 * count) - 1],
        "solver_s": sum(times),
        "particle_steps_s": particles * count / sum(times),
        "process_s": receipt["process_wall_s"],
    }
    print(case, label, variant, f"{result['step_ms_median']:.4f} ms", flush=True)
    return result


def main(mode):
    variants = ("control", "candidate") if mode == "compare" else ("control",)
    out = ROOT / "evidence" / mode
    out.mkdir()
    os.environ["XDG_CONFIG_HOME"] = str(ROOT / "empty-preferences")
    os.environ["MAELSTROM_SCENES_DIR"] = str(ROOT / "unused-scene-library")
    os.environ["MAELSTROM_RUNS_DIR"] = str(ROOT / "unused-run-library")
    identities = {
        variant: {
            name: digest(ROOT / f"{variant}-target/release" / name)
            for name in ("maelstrom", "examples/scene_step_bench", "examples/compact_grid_step_bench")
        } for variant in variants
    }
    (out / "plan.json").write_text(json.dumps({
        "step_cases": STEPS, "cli_cases": CLI, "executables": identities,
        "baseline_repeats": 3, "matched_step_pairs": 5, "matched_cli_pairs": 3,
        "ordinary_layout": "auto", "index_override": None,
        "acceptance": "Exact same-backend state and diagnostics. Investigate sustained timing regressions against observed control variation using the EPQ performance assessment, keeping all samples.",
    }, default=str, indent=2))
    summary = {}
    for case in (*STEPS, *CLI):
        # Scene and lattice probes warm within each process. Give CLI cases
        # a separate complete invocation before the ordinary process samples.
        if case in CLI:
            for variant in variants:
                collect(out, case, "warmup", variant)
        repetitions = 3 if case in CLI or mode == "baseline" else 5
        observations = {v: [] for v in variants}
        for pair in range(repetitions):
            for variant in variants if pair % 2 == 0 else variants[::-1]:
                observations[variant].append(collect(out, case, pair, variant))
        state = {row["identity"] for rows in observations.values() for row in rows}
        if mode == "compare":
            baseline = json.loads((ROOT / "evidence/baseline/summary.json").read_text())
            state.add(baseline[case]["observations"]["control"][0]["identity"])
        if len(state) != 1:
            raise ValueError(f"{case} changed state, diagnostics or work")
        summary[case] = {"observations": observations}
        if mode == "compare":
            for metric in ("step_ms_median", "step_ms_p95", "solver_s", "process_s"):
                summary[case][metric + "_paired_ratio"] = [
                    a[metric] / b[metric]
                    for a, b in zip(observations["control"], observations["candidate"], strict=True)
                ]
        (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
