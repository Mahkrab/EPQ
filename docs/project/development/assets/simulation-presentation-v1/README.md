# Simulation-to-presentation investigation v1

Decision: **Reject**. The trial changes neighbour-fill owner scheduling, preserves exact numerical results, and improves the prescribed large short-lattice cases, but regresses on independently timed evolved viewer scenes. The production checkout was never edited. The retained compact grid and accepted-state storage remain intact.

Read the [assessment](/docs/project/development/performance-simulation-presentation.md), [detailed result tables](/docs/project/development/assets/simulation-presentation-v1/results.md), [pre-edit decision and subsequent prespecified follow-ups](/docs/project/development/assets/simulation-presentation-v1/decision.md), [source/ownership map](/docs/project/development/assets/simulation-presentation-v1/dataflow.md) and [equivalence argument](/docs/project/development/assets/simulation-presentation-v1/equivalence.md).

## Source and identity

- `starting-git-state.json`: independent EPQ/Maelstrom HEAD, status, tracked binary diff and staged diff captured before work. This is a working-tree record, not a new Git checkpoint.
- `control-source.tar.gz`, `control-archive.sha256`: exact delivered source including both retained optimisations. Maelstrom HEAD a8bba43415de4016be35df526fa8ba96427f9085. This archive contains the original `examples/compact_grid_step_bench.rs` harness.
- `control-identity.json`, `pc-control-identity.json`, `control-final-identity.json`: original/source-export/final control fingerprints. Production source remains d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662.
- `candidate-identity.json`, `unrestricted-implementation.patch`: first, unrestricted scheduling trial. It is superseded and rejected on sparse/small performance.
- `candidate-final-identity.json`, `reconstructed-final-identity.json`, `implementation.patch`: tested bounded trial, including two focused private tests. Production fingerprint ff9bc4c76facdf9625f9c7061e5214ba23c9edeabc76d0355ebeaac387a272a1. Rejected on evolved scene performance. The patch is evidence, not applied to Maelstrom.
- `final_compact_grid_tests.rs`: canonical complete focused test file. `fill_scheduling_test.rs` is an earlier append template; the patch/canonical file own the final tested source.
- `artifacts/`: six ordinary/profiling executable gzip payloads plus the two ordinary scene-follow-up executables; hashes/source maps/shader hashes in identities.json and scene-identities.json. PTX payloads are separately gzip archived and verified to be embedded in each corresponding executable. Viewer/resource binaries are profiling-only; ordinary solver/scene binaries provide complete-step performance.
- `environment.log`, `environment-final.log`: initial and final toolchain/device/display metadata. Per-viewer stderr records actual adapter, backend, supported features, FIFO and drawable configuration. Command JSON files record exact executable hashes and environment overrides.

## Measurement campaigns

Each folder retains stdout/stderr and structured samples. No campaigns are pooled.

| Folder | Scope / authority |
| --- | --- |
| `control-solver/` | Initial ordinary delivered-source process, each of 15 cases |
| `profile-solver/` | Diagnostic CUDA events and coordinator stage clocks, all 15 cases |
| `stage-wall/` | Coordinator stage clocks only, all 15 cases; independent of event build |
| `candidate-attribution/` | Diagnostic event trial, 4M normal/dense |
| `timelines/` | Ordinary control/trial 4M normal/dense Nsight .nsys-rep, SQLite and raw reports; launch/API/device evidence |
| `final-steps/` | **Initial unrestricted** five-pair matrix, despite its early folder name; not the final bounded result |
| `qualified-steps/` | First bounded-policy five-pair matrix, separately retained |
| `delivered-steps/` | **Primary final ordinary bounded-policy five-pair matrix**, 150 process observations |
| `small-confirmation/` | Prespecified separate five-pair 65K confirmation, 30 observations; does not replace the primary matrix |
| `scene-followup/` | Prespecified equal-state scene-input follow-up: 123 evolution + five warm-up + twelve measured accepted steps; five pairs at normal 1M/4M and dense-initial 4M, plus separate stage processes |
| `resource-observations/` | Rust allocator and explicit native requested-allocation logs, 4M normal/dense/sparse both sources; excluded from performance comparisons |
| `memory/` | Ordinary solver time-v RSS and requested 20ms whole-device GPU memory samples; sampled peaks are not exact maxima |
| `viewer-v3-comparison/` | Primary real interactive viewer fixed-window comparisons, 24 runs, one alternating source pair per scene |
| `viewer-v3-gpu/` | Eight isolated timestamp-query probes, including an unpaced AutoNoVsync request on a surface advertising only FIFO; pacing is perturbed by synchronous query readback |
| `viewer-v3-resource/` | Six separate real viewer resource runs with RSS/CPU and whole-GPU memory/utilisation sampling |
| `viewer-wayland/`, `viewer-dense-exact-spacing/`, `viewer-sparse-v3/`, `viewer-render-v3.toml` | Exact scene/configuration inputs; final primary windows use X11/WSLg regardless of the older scene-folder name |
| `offscreen-control/`, `offscreen-*` | Ordinary control-only two-frame export, manifest and executed command; no comparative export claim |

`viewer-baseline/`, `viewer-wayland/` exploratory CSVs, `viewer-dense/`, `viewer-initial-invalid-schema/`, `viewer-dense-exact-spacing/` exploratory CSVs and `viewer-v2/` retain earlier instrumentation/input attempts. Invalid schema and scene-separation attempts are not qualified observations. V2 epoch-based observation ages violate ordering and are superseded by v3's shared monotonic clock. The older viewer-summary.json field `displayed_fps` means host present calls/s, **not visible scanout FPS**; use viewer-v3-summary.json for final conclusions. No invalid age data enters the assessment.

V3 primary: 960×540 drawable, fixed initial fit camera before worker start, fixed blue #2b9fd9, requested impostors with the existing automatic indexed fallback recorded per frame, FIFO and 16ms scheduler, desktop 1920×1080 at reported 59.96Hz. Normal/sparse display radius is half the 0.05m spacing (~0.025m); dense-initial half of 0.0625m (0.03125m). Normal and dense-initial use all five counts 65K through 4M; sparse clusters use 262K and 4M. Runs last 45s (window 10≤t<40) or 90s for ≥2M (15≤t<80). GPU/resource probes last 25s (5≤t<20). Raw frames and accepted-worker records are retained. Rates distinguish accepted, produced, consumed and host-present counts. Dense 65K/262K primary windows use indexed fallback throughout; dense 1M control has 11 fallback frames, the trial zero; the remaining primary windows and 4M graphics probes use impostors. True visible displayed FPS is unmeasured on this compositor/backend. GPU timestamp deltas are isolated diagnostics, never queue-submit CPU timing.

## Tests and failed/superseded attempts

Final authoritative logs are `logs/qualified-format.log`, `qualified-clippy.log`, `qualified-cuda-{grid,sort}.log`, `qualified-integration-{grid,sort}.log`, `qualified-native.log`, `qualified-native-sanitizers.log`, `full-tests.log`, and each of `memcheck`, `synccheck`, `racecheck` with suffixes `-large-fill`, `-large-retry`, `-grid-fill` and the unsuffixed existing spatial schedule/error-priority case. Strict formatting/Clippy pass; CUDA library 52 per policy; integration 2+8 per policy; full suite 397 passed/84 ignored; native injection and host ASan/UBSan pass; all twelve focused Compute Sanitizer runs pass, racecheck with zero hazards/warnings. See the assessment for unrun scopes.

Earlier `format.log`, `clippy.log`, `cuda-*`, `final-*`, `integration-*`, native and sanitizer logs are superseded attempts/checkpoints, not substitutes for the qualified source's results. Failed formatting/instrumentation/performance attempts are retained where they informed the final design. The unrestricted sparse performance regression and final evolved-scene regression are substantive negative results, not deleted outliers.

## Reproduction

Use a **fresh external experiment directory** on the same primary PC; do not extract into the production checkout or overwrite retained evidence. Scripts use Python's standard library and the archived Cargo lockfile. CUDA, Nsight and Compute Sanitizer paths/toolchain are recorded above. Existing PC operation scripts retain the original experiment-root path; adapt that path in a copied script for a new root. Set CUDA_HOME=/usr/local/cuda and CARGO_BUILD_JOBS=1; no custom RUSTFLAGS. Keep measurements sequential, without builds or sanitizer jobs competing with them.

1. Extract control-source.tar.gz independently into `control`, `candidate-final` and any profiling source directories. Apply implementation.patch to `candidate-final` using `patch -p1`; the only production change must be native/solver.cu. `apply_candidate.py` independently reproduces that expression; `--unrestricted` reconstructs the rejected initial variant.
2. Build both ordinary benchmarks with `cargo build --locked --offline --release --features cuda --example compact_grid_step_bench` from their own source/target directories. Record source_identity.py output and executable/PTX hashes. `collect_pairs.py CONTROL_EXE CANDIDATE_EXE NEW_OUTPUT` reproduces the five-warmup/twelve-step/five-alternating-pair matrix; it refuses an existing output folder. `collect_small_confirmation.py` is the separate 65K follow-up. Ordinary flags must not include MAELSTROM_GRID_BENCH_PROFILE or forced sorting.
3. For equal-state scene measurements, copy the same `scene_step_bench.rs` into examples in both sources, build with `--release --features cuda,viewer --example scene_step_bench`, then use scene_followup.py in a fresh root with the archived input folders. The executed harness hash is recorded in artifacts/scene-identities.json. Formatting of the evidence-only harness is separate from the candidate production/test formatting qualification. `scene_followup.py` owns the exact 123+5+12 protocol and alternating order.
4. `instrument.py SOURCE` creates the CUDA-event diagnostic export; `collect_baseline.py` measures the 15 ordinary/event cases. Coordinator-only clocks use the unmodified binary with MAELSTROM_GRID_BENCH_PROFILE=1. `run_remaining.sh` records the exact nsys command/report flags for the ordinary trial; use the same command for control. Do not interpret profiling wall times as the primary performance result.
5. `build_probes_serial.sh` records the final profiling-export recipe: viewer_instrument_v3.py, viewer_upload_instrument.py, graphics_timestamps.py, viewer_cpu_instrument.py, viewer_publication_instrument.py, viewer_config_instrument.py, viewer_chain_clock.py, in that order. It also builds separate allocator probes using make_alloc_probe.py and instrument_device_alloc.py. All edits occur in copied sources. `collect_viewer_v3.py comparison|gpu|resource` contains the fixed windows, scenarios, exact configuration, environment and process order. These modes create separate output folders. Only GPU mode enables timestamp readback. `collect_resources.py` and `collect_memory.py` retain the separate solver resource recipes.
6. `complete_checks.sh` contains final strict Rust/CUDA checks and all twelve sanitizer invocations. `finish_probes_serial.sh` records host native injection/ASan/UBSan commands. Its viewer clock patch assumes the prior intermediate export; for a new export use the complete build_probes_serial recipe once, rather than applying the same instrumentation twice.
7. `collect_offscreen.py` is a reproducible mode-separation probe; offscreen-command.json is the authority for the exact executed command in this package. A later private `--runs-dir` addition in the reproduction helper was not part of that executed command. Do not pool PNG-worker times with overlapping export-thread wall intervals.

The scripts named `run_trial.sh`, `run_remaining.sh`, `run_scene_followup.sh`, `finish_probes_serial.sh` and `final_measurements.py` retain execution/orchestration context, not an instruction to rerun blindly in an existing evidence directory. Several collectors intentionally reject existing output paths. The audit below is read-only with respect to raw observations and regenerates derived summaries/tables.

## Audit

From the EPQ root:

```sh
python3 docs/project/development/assets/simulation-presentation-v1/audit_all.py
```

The audit verifies archived source/control identity, reconstructs the rejected patch in a temporary directory, validates ordinary/profiling executable and embedded PTX hashes, shader identity, final process statistics and exact hashes, viewer timestamp ordering/windows/dimensions, same-observation benefit ceilings, separate resource records, final test summaries and unchanged production/Git state. It regenerates derived JSON/tables. `assessment.sha256` seals the assessment and `final-preservation.json` records the closing Git state. `SHA256SUMS` inventories the completed package (excluding itself and its final audit log to avoid self-reference); audit_all.py also verifies that manifest when present. `final-audit.log` records the final check. No network, build or measurement is needed to audit the retained evidence.
