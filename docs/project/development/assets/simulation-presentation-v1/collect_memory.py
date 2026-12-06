"""Sample whole-device GPU memory separately from admitted timing observations."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("control", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    records = []
    for distribution in ["normal", "dense", "sparse"]:
        for policy, executable in [("control", args.control), ("candidate", args.candidate)]:
            stem = f"{distribution}-{policy}"
            baseline = subprocess.run(["nvidia-smi", "-i", "0", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True, check=True)
            with (args.output / f"{stem}.gpu.csv").open("w") as log:
                monitor = subprocess.Popen(["nvidia-smi", "-i", "0", "--query-gpu=timestamp,memory.used", "--format=csv,noheader,nounits", "-lms", "20"], stdout=log, stderr=subprocess.PIPE, text=True)
                try:
                    time.sleep(0.1)
                    env = os.environ.copy()
                    env.pop("MAELSTROM_CUDA_SPATIAL_INDEX", None)
                    result = subprocess.run(["/usr/bin/time", "-v", str(executable.resolve()), "4194304", distribution, "12", "5"], env=env, capture_output=True, text=True, timeout=180, check=True)
                    time.sleep(0.1)
                finally:
                    monitor.terminate()
                    _, errors = monitor.communicate(timeout=10)
            if errors:
                raise RuntimeError(errors)
            (args.output / f"{stem}.stdout").write_text(result.stdout)
            (args.output / f"{stem}.stderr").write_text(result.stderr)
            samples = list(csv.reader((args.output / f"{stem}.gpu.csv").read_text().splitlines()))
            peak = max(float(row[1]) for row in samples)
            state = json.loads(result.stdout)
            records.append({"policy": policy, "distribution": distribution, "particles": 4194304,
                            "whole_device_sampled_peak_mib": peak, "baseline_mib": float(baseline.stdout),
                            "sample_interval_ms": 20, "samples": len(samples), "warmup_steps": 5, "measured_steps": 12,
                            "accepted_state_sha256": state["accepted_state_sha256"],
                            "executable_sha256": hashlib.sha256(executable.read_bytes()).hexdigest()})
    for distribution in ["normal", "dense", "sparse"]:
        states = {r["accepted_state_sha256"] for r in records if r["distribution"] == distribution}
        if len(states) != 1:
            raise RuntimeError(f"memory-probe state mismatch: {distribution}")
    (args.output / "summary.json").write_text(json.dumps(records, indent=2) + "\n")
    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
