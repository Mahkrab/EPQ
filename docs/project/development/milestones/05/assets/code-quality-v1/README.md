# Code quality refactor evidence

The [engineering record](../../code-quality-refactor.md) gives the review,
acceptance criteria and measured conclusions. Maelstrom `ff30d33220ec` is the
control and `8894358a1828` is the delivery.

- [Measurements](measurements.json) retains the baseline, final comparisons,
  supplementary cases and rejected alternatives.
- [Observations](observations.json.gz) retains command receipts, every
  measured step clock, diagnostic and state hashes and process stderr. CLI
  stdout is represented here by its digest and derived clocks, with full
  stdout retained on the primary PC under
  `~/.local/share/maelstrom-experiments/code-quality-20261206/evidence/`.
- [Source identities](source-identities.json) contains the independently
  verified production fingerprints and retained executable digests.
  [Native hashes](delivered-native.sha256) identifies the matching control and
  delivered PTX and bridge objects. [Environment](control-environment.txt)
  records the primary machine and toolchain.
- [Primary verification](verification.tar.xz) retains the commands, test and
  sanitizer logs, density audits, attribution samples and rejected results.
  [Local verification](local-checks.tar.xz) retains the separate feature,
  graphics, encoder, and kernel regression checks on Rust 1.100.

## Reproduction

Export the two Maelstrom commits into independent directories under a fresh
scratch directory on the measurement PC. Name them `control` and
`final-fixed` for the retained scripts. Build `maelstrom`,
`scene_step_bench` and `compact_grid_step_bench` from each checkout with
`cargo build --locked --release --features cuda,viewer --examples --bin maelstrom`.
Set `CUDA_HOME=/usr/local/cuda` and `MAELSTROM_CUDA_ARCH=89`. Use
`control-target` and `candidate-target` in that scratch directory as the two
Cargo target directories. Leave custom Rust flags unset.

Copy [measure.py](measure.py) and the EPQ
[benchmark helper](../../../../../../../tools/performance/multiplier_bench.py)
to the scratch directory. The commands below start new simulations from the
same inputs and collect ordinary uninstrumented observations. Use an idle
measurement machine during those runs.

```sh
python3 measure.py baseline
python3 measure.py compare
python3 supplementary.py
```

[supplementary.py](supplementary.py) adds CPU sizes and audits the saved
impact endpoint. [verify-delivered.sh](verify-delivered.sh) and
[supplement-delivered.sh](supplement-delivered.sh) cover build, test and
resource checks after timing. The supplemental script expects
`evidence/final-out-dir.txt` to contain the CUDA build's Cargo output
directory, which contains `roundtrip.ptx`. It explicitly rebuilds the CUDA
CLI after the CPU-only tests. The recorded verification archive preserves the
initial feature mix-up and its corrected rerun.

[serial_screen.py](serial_screen.py) drove the smaller ablation comparisons.
[source-identity.py](source-identity.py) verifies the full campaign directory
including the ablation checkouts. [explicit-powers-oracle.rs](explicit-powers-oracle.rs)
is the standalone binary32 power comparison. [SHA256SUMS](SHA256SUMS) records
the checksums of the shared evidence files.
