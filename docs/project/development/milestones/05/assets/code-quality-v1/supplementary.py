"""Measure the selected kernel change at two additional CPU sizes and audit a saved endpoint."""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
from statistics import median
import sys

import measure


def main():
    root = measure.ROOT
    os.environ["XDG_CONFIG_HOME"] = str(root / "empty-preferences")
    os.environ["MAELSTROM_SCENES_DIR"] = str(root / "unused-scene-library")
    os.environ["MAELSTROM_RUNS_DIR"] = str(root / "unused-run-library")
    output = root / "evidence" / "supplementary"
    output.mkdir()
    cases = {
        "serial-64": (120, "falling-block-04", "serial-grid", ()),
        "serial-8000": (30, "falling-block-20", "serial-grid", ()),
        "threaded-8000": (30, "falling-block-20", "threaded-grid", ("--threads", "12")),
    }
    measure.CLI.update(cases)
    summary = {}
    for case in cases:
        observations = {v: [] for v in ("control", "candidate")}
        for variant in observations:
            measure.collect(output, case, "warmup", variant)
        for pair in range(3):
            order = tuple(observations) if pair % 2 == 0 else tuple(reversed(observations))
            for variant in order:
                observations[variant].append(measure.collect(output, case, pair, variant))
        if len({row["identity"] for group in observations.values() for row in group}) != 1:
            raise ValueError(f"{case} changed numerical output")
        summary[case] = observations
    # These are accepted final observations already produced by the complete
    # impact runs. The audit is outside solver and command clocks.
    for variant in ("control", "candidate"):
        data = json.loads((root / f"evidence/compare/cuda-impact-110592-0-{variant}.stdout").read_text())
        particles = data["final_snapshot"]["particles"]
        planes = data["input"]["planes"]
        xyz = ("x", "y", "z")
        positions = [[p["position_m"][d] for d in xyz] for p in particles]
        speeds = [[p["velocity_m_s"][d] for d in xyz] for p in particles]
        minima = [
            min(sum(x * plane["normal"][axis] for axis, x in zip(xyz, pos)) - plane["offset_m"] for pos in positions)
            for plane in planes
        ]
        summary[f"impact-endpoint-{variant}"] = {
            "particles": len(particles), "planes": len(planes),
            "non_finite_position_or_velocity_components": sum(not math.isfinite(x) for v in positions + speeds for x in v),
            "minimum_plane_constraints_m": minima,
            "cfl_warning_steps": sum(step["warning"] for step in data["steps"]),
        }
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
