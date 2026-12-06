"""Audit paired compact-grid observations and regenerate their numerical summary."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import median

SIZES = [65_536, 262_144, 1_048_576, 2_097_152, 4_194_304]
DISTRIBUTIONS = ["normal", "dense", "sparse"]


def summarise(root: Path) -> dict:
    """Require complete pairs, matching memberships and exact accepted states."""
    summary = {}
    source = json.loads((root / "source-identity.json").read_text())["source_sha256"]
    kinds = ["timings"]
    if (root / "steps").is_dir():
        kinds.append("steps")
    if (root / "original-control-steps").is_dir():
        kinds.append("original-control-steps")
    for kind in kinds:
        rows = [json.loads(line) for line in (root / kind / "samples.jsonl").read_text().splitlines()]
        if len(rows) != 150:
            raise ValueError(f"{kind}: expected 150 observations, found {len(rows)}")
        results = []
        for distribution in DISTRIBUTIONS:
            for count in SIZES:
                case = [r for r in rows if r["distribution"] == distribution and r["particles"] == count]
                result = {"distribution": distribution, "particles": count, "variants": {}}
                pairs = {}
                for policy in ["sort", "grid"]:
                    samples = [r for r in case if r["policy"] == policy]
                    if sorted(r["pair"] for r in samples) != list(range(5)):
                        raise ValueError(f"{kind}/{distribution}/{count}/{policy}: incomplete pairs")
                    fields = (["index_ms", "count_ms", "fill_ms", "row_sort_ms", "discovery_wall_ms",
                               "reserved_device_bytes", "observed_device_growth_bytes", "index_bytes"]
                              if kind == "timings" else ["steps_s"])
                    stats = {}
                    for field in fields:
                        values = [median(r[field]) * 1000 if field == "steps_s" else r[field] for r in samples]
                        stats["step_ms" if field == "steps_s" else field] = {
                            "median": median(values), "min": min(values), "max": max(values)}
                    result["variants"][policy] = stats
                    for sample in samples:
                        pairs.setdefault(sample["pair"], {})[policy] = sample
                ratios = []
                for pair in pairs.values():
                    old, new = pair["sort"], pair["grid"]
                    if kind != "timings":
                        if old["accepted_state_sha256"] != new["accepted_state_sha256"]:
                            raise ValueError(f"state mismatch: {distribution}/{count}")
                        for policy, sample in pair.items():
                            expected_source = source
                            if kind == "original-control-steps" and policy == "sort":
                                expected_source = json.loads((root / "original-identity.json").read_text())["source_sha256"]
                            if sample["source_sha256"] != f"sha256:{expected_source}":
                                raise ValueError("complete-step source identity differs from its declared source")
                        for field in ["solver_iterations", "timestep_s", "support_radius_m"]:
                            if old[field] != new[field]:
                                raise ValueError(f"different physical workload: {field}")
                        ratios.append(median(old["steps_s"]) / median(new["steps_s"]))
                    else:
                        if old["entries"] != new["entries"]:
                            raise ValueError(f"neighbour allocation mismatch: {distribution}/{count}")
                        if distribution == "sparse" and new["selected"] != "sort":
                            raise ValueError("sparse benchmark failed to exercise fallback")
                        ratios.append(old["discovery_wall_ms"] / new["discovery_wall_ms"])
                if kind != "timings" and len({r["accepted_state_sha256"] for r in case}) != 1:
                    raise ValueError(f"nondeterministic accepted state: {distribution}/{count}")
                result["paired_speedup"] = {"median": median(ratios), "min": min(ratios), "max": max(ratios)}
                results.append(result)
        summary[kind] = results
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    summary = summarise(args.directory)
    (args.directory / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    for kind, cases in summary.items():
        metric = "step_ms" if kind != "timings" else "discovery_wall_ms"
        print(f"\n{kind}: median milliseconds; median paired speedup")
        for case in cases:
            old = case["variants"]["sort"][metric]["median"]
            new = case["variants"]["grid"][metric]["median"]
            speedup = case["paired_speedup"]["median"]
            print(f"{case['distribution']:6} {case['particles']:>9,}: {old:.4f} -> {new:.4f}; {speedup:.4f}x")


if __name__ == "__main__":
    main()
