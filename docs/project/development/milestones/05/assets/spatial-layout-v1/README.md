# Spatial CUDA layout evidence

The [implementation report](/docs/project/development/milestones/05/performance-spatial-layout.md)
owns the retention decision and limitations. The [protocol](protocol.md) preserves
the comparison specification and refinements before their collections. All GPU
observations were collected on primary `ssh pc`, RTX 4070, on 15 November 2026.

`observations.tar.xz` retains:

- `final-lattice/` and `final-scenes/`: every stdout, stderr and process receipt,
  prospective cases/source/binary identities, and regenerated summaries. There
  are 120 lattice and 50 scene observations, five alternating pairs per case.
- `screen*` and `scene-screen*`: the original indirect version and subsequent
  refinements, including every slower observation. These do not augment final
  sample counts or qualify earlier failure handling retrospectively.
- `source/`: separate experimental source snapshots and delivered source with the
  corrected oracle fixture. Ignored agent configuration is omitted; production
  fingerprints in `metadata/source-fingerprints.json` match the measured probes.
  `control-source.tar.xz` separately retains the original Git-archive control.
- `post/`: separate stage samples, profiler process receipts and timeline
  analysis. `timelines/` exports every traced kernel and API row needed for
  analytical timing with original SQLite/report hashes; private process metadata
  is excluded. The original reports remain in the PC experiment directory.
- `post-finish/`: whole-device memory samples, receipts, full-CLI hashes and
  derived observations. Large CLI particle JSON stays on the PC; every original
  file hash is retained in `cli-summary.json`. Six final snapshots and all 720
  per-run diagnostics match across the three CLI pairs.
- `verification/`: hardware, native host sanitizers, Clippy and Compute Sanitizer
  logs, including the initial oracle-padding initcheck failure. `*-fixed.log`
  records the corrected fixture's memcheck/racecheck/synccheck/initcheck and an
  additional full-step effects initcheck. No production padding initialization
  or sanitizer suppression was added.
- `metadata/`, `scripts/` and `manifest.json`: source/executable/PTX/toolchain
  identities, the actual measurement collector, post-processing scripts and
  original/retained file hashes. A resource-collector filename collision occurred
  before its workload started; its error log remains and unfinished probes have
  a separate directory. Completed ordinary samples were not repeated or replaced.

Execution paths in retained text are redacted to `$WORK`, `$CONTROL_EXPORT` and
`$EARLIER_CONTROL_EXPORT`. Original and retained hashes are recorded separately;
numerical observations and timing values are unchanged. Original PC artifacts
are under `~/.local/share/maelstrom-experiments/spatial-layout-20261115/`.
These source exports and observations are not Git checkpoints or hosted checks.

The directly available JSON files expose the source identity, five-pair results,
device-stage analysis, CLI observations and sampled memory without unpacking.
`verification-summary.json` records final checks and identities; `SHA256SUMS.json`
binds the retained files, including the evidence archives.

## Reproduction and independent reading

Build control and delivered archives into separate Cargo targets using the
documented CUDA toolkit and precise flags. Copy `examples/scene_step_bench.rs`
from the delivered archive into the control export when reconstructing its scene
probe; the historical control probe's source is also retained in the earlier
simulation/presentation evidence. Examples do not enter the production source
fingerprint. Verify each embedded PTX before comparison. The stored control
executable hashes identify explicitly reused ordinary binaries.

These probes start new simulations. A scene probe takes `SCENE STEPS WARMUP
EVOLUTION_PREFIX`; final sampling uses twelve measured and five warm-up steps
after the stored evolution prefix. The lattice probe takes `PARTICLES
normal|dense|sparse STEPS WARMUP`. The maintained collector is
`tools/performance/spatial_layout_bench.py`; `collect --help` describes explicit
binary/source/case arguments. Final candidate selection is `--candidate-layout
auto`, with five pairs. Use the retained input files and replace path placeholders
in a copy of the cases JSON before running anything.

To independently re-read all final raw observations, extract the archive to an
empty directory and run from the EPQ root:

```sh
python3 tools/performance/spatial_layout_bench.py report EXTRACTED/final-lattice
python3 tools/performance/spatial_layout_bench.py report EXTRACTED/final-scenes
```

The reader rejects missing/failed samples, changed sources, physical work,
accepted-state hashes and diagnostic hashes before calculating ratios. Parent
tests exercise altered and incomplete evidence. Profiling, memory sampling and
ordinary complete-step/CLI measurements remain distinct boundaries.
