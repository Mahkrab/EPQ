"""Compare the file-layout alternatives with the unchanged serial workload."""

import json
import os
from statistics import median
import sys

from measure import ROOT, collect


def main(trial):
    path = ROOT / "evidence" / f"serial-{trial}"
    path.mkdir()
    variants = ("control", trial)
    os.environ["XDG_CONFIG_HOME"] = str(ROOT / "empty-preferences")
    os.environ["MAELSTROM_SCENES_DIR"] = str(ROOT / "unused-scene-library")
    os.environ["MAELSTROM_RUNS_DIR"] = str(ROOT / "unused-run-library")
    for variant in variants:
        collect(path, "serial-1728", "warmup", variant)
    results = {variant: [] for variant in variants}
    for pair in range(3):
        for variant in variants if pair % 2 == 0 else variants[::-1]:
            results[variant].append(collect(path, "serial-1728", pair, variant))
    assert len({row["identity"] for group in results.values() for row in group}) == 1
    (path / "summary.json").write_text(json.dumps(results, indent=2) + "\n")
    for variant in variants:
        print(variant, median(row["step_ms_median"] for row in results[variant]), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
