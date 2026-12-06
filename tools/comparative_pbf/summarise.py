"""Summarise successful, non-warm-up solver timings with process costs separately."""

import csv
import json
import pathlib
import re
import statistics
import sys

R = pathlib.Path(sys.argv[1])
O = R / "final"
rows = []
for run in json.loads((O / "runs.json").read_text()):
    if run.get("warmup", True) or run["returncode"] != 0:
        continue
    p = O / f"{run['solver']}-{run['n']}-{run['mode']}-{run['repeat']}"
    if run["solver"] == "maelstrom":
        d = json.loads(pathlib.Path(str(p) + ".stdout").read_text())
        wall = sum(s["total_s"] for s in d["measurements"]["steps"])
        steps = int(d["completed_steps"])
        sim = steps * d["input"]["configuration"]["numerical"]["fixed_timestep_s"]
    elif run["solver"] == "water":
        d = json.loads(pathlib.Path(str(p) + ".stdout").read_text())
        wall = d["solver_wall_s"]
        steps = d["steps"]
        sim = d["simulated_s"]
    else:
        with open(str(p) + ".csv") as trace:
            a = list(csv.reader(trace))
        wall = sum(float(x[2]) for x in a)
        steps = len(a)
        sim = float(a[-1][0])
    err = pathlib.Path(str(p) + ".stderr").read_text()
    rss = re.search(r"Maximum resident set size \(kbytes\): (\d+)", err)
    cpu = re.search(r"Percent of CPU this job got: (\d+)%", err)
    with open(str(p) + ".gpu.csv") as telemetry:
        gpu = list(csv.DictReader(telemetry))
    util = [
        float(x[" utilization.gpu [%]"].strip().removesuffix(" %"))
        for x in gpu
        if x[" utilization.gpu [%]"].strip() != "[N/A]"
    ]
    rows.append(
        dict(
            **run,
            solver_wall_s=wall,
            steps=steps,
            simulated_s=sim,
            steps_per_s=steps / wall,
            simulated_s_per_s=sim / wall,
            realtime_factor_wall_per_sim=wall / sim,
            rss_mib=int(rss[1]) / 1024 if rss else None,
            cpu_percent=int(cpu[1]) if cpu else None,
            gpu_util_mean=statistics.mean(util) if util else None,
            gpu_device_peak_mib=max(
                float(x[" memory.used [MiB]"].strip().removesuffix(" MiB")) for x in gpu
            )
            if gpu
            else None,
        )
    )
(O / "processed.json").write_text(json.dumps(rows, indent=2))
lines = [
    "| Mode | Particles | Solver | Solver wall s [min, max] | Steps/s | Sim s/s | Wall/sim | Process wall s | RSS MiB | CPU % | GPU % | GPU MiB |",
    "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
]
groups = {}
for r in rows:
    groups.setdefault((r["mode"], r["n"], r["solver"]), []).append(r)
for (mode, n, solver), rs in sorted(groups.items()):
    vals = [
        statistics.median(x[k] for x in rs)
        for k in (
            "solver_wall_s",
            "steps_per_s",
            "simulated_s_per_s",
            "realtime_factor_wall_per_sim",
            "process_wall_s",
            "rss_mib",
            "cpu_percent",
            "gpu_util_mean",
            "gpu_device_peak_mib",
        )
    ]
    lines.append(
        "| "
        + f"{mode} | {n:,} | {solver} | "
        + f"{vals[0]:.3f} [{min(x['solver_wall_s'] for x in rs):.3f}, {max(x['solver_wall_s'] for x in rs):.3f}] | "
        + " | ".join(f"{v:.3f}" for v in vals[1:])
        + " |"
    )
(R / "tables.md").write_text("\n".join(lines) + "\n")
# Keep standalone figures alongside the raw and processed measurements.
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

for mode in ("native", "matched"):
    bars = [
        (n, solver, rs) for (m, n, solver), rs in sorted(groups.items()) if m == mode
    ]
    fig, ax = plt.subplots(figsize=(11, 6.5), layout="constrained")
    colours = {"maelstrom": "#267db3", "water": "#20a18d", "splish": "#dc9531"}
    labels = []
    for i, (n, solver, rs) in enumerate(bars):
        values = [x["simulated_s_per_s"] for x in rs]
        median = statistics.median(values)
        ax.barh(i, median, color=colours[solver], height=0.65)
        ax.errorbar(
            median,
            i,
            xerr=[[median - min(values)], [max(values) - median]],
            fmt="none",
            color="black",
            capsize=3,
        )
        ax.text(max(values) * 1.12, i, f"{median:.3f}", va="center", fontsize=9)
        labels.append(
            f"{n:,}  {solver}"
            + (" (unstable)" if mode == "native" and solver == "water" else "")
        )
    ax.set_yticks(range(len(labels)), labels)
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlim(0.003, 4)
    ax.set_xlabel(
        "Simulated seconds per solver wall second (higher is faster; log scale)"
    )
    ax.set_title(
        f"{mode.capitalize()} PBF settings: median and full range of three trials"
    )
    ax.grid(axis="x", which="both", alpha=0.2)
    for suffix in ("svg", "png"):
        fig.savefig(R / f"{mode}.{suffix}", dpi=160)
    plt.close(fig)
print("\n".join(lines))
