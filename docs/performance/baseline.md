# Maelstrom Phase 1 performance baseline

At 110,592 particles, Jacobi was the largest timed stage at **3.031 ms per step**, followed by neighbour discovery at **1.525 ms**. Two full particle-vector downloads are on the acceptance path of every CUDA step. In the evolved 110,592-particle trace they moved **2.65 MB** per step and took **0.109 ms** of GPU copy activity and **0.269 ms** on the host copy calls. The best next target is the ordered Jacobi density/multiplier and position-correction work. This phase changed no solver or rendering implementation.

## Workload and source identity

Measurements were collected on 22 November 2026 on the primary measurement PC (`ssh pc`), an AMD Ryzen 9 7900X and NVIDIA GeForce RTX 4070 (12,282 MiB reported by the driver), running Linux 6.6.87.2 under WSL2. The build used Rust and Cargo 1.96.0, GCC 13.3.0, CUDA 13.3.73, driver 610.88, release profile, `--locked --features viewer,cuda`, and compute_89 PTX with the repository's precise floating-point flags. Viewer graphics used WSLg/XWayland and wgpu's GL backend over Mesa 25.2.8 D3D12 on the same RTX 4070. [Build flags](../../Maelstrom/build.rs#L80)

The measured source is the **local Maelstrom working tree**, including existing tracked edits and untracked source and tests. Maelstrom HEAD was `04f52fb8c7c57a3f28d87b6a5785a751da29a3c5`, the EPQ gitlink was `0fb28ca0548198f826965ada39b9ce4019390d05`, and the PC's separate checkout was `a8bba43415de4016be35df526fa8ba96427f9085`. The PC build used an isolated copy. The archived source tar SHA-256 is `477bad3d40ee1230184def2c9b2bcfef9b0def10c7f4f9859a173184a43fe1eb`. The embedded production source fingerprint, independently recomputed from the 184 inputs used by `build.rs`, is `c58abce0562b1250a5276d3cc60ce1c7e73c1f8df0617bcc8b7beb77fa124a46`. The CLI executable SHA-256 is `267daf6e9fc43c2064d9fe2586a7305203bd5b0a8f268f03b8bca22ab5972450` and its embedded PTX file SHA-256 is `64786c47269c8a703e0210d825b2332573e367750aa16545344698e581e0b3ec`. [Source fingerprint inputs](../../Maelstrom/build.rs#L149)

| Built-in scene | Particles | Spacing / support radius | CFL warnings over 480 steps |
| --- | ---: | ---: | ---: |
| `falling-block-20` | 8,000 | 0.05 / 0.10 m | 0 |
| `falling-block-30` | 27,000 | 0.05 / 0.10 m | 64 |
| `large-impact` | 110,592 | 0.02 / 0.04 m | 310 |

Each run used CUDA device 0, block size 128, the saved scene settings selected by `--numerical-mode scene`, a 480 Hz timestep, eight Jacobi iterations, correction scale 0.0625, relaxation scale 20, ordered multiplier accumulation, gravity, and both velocity effects disabled. The different scene geometry and spacing limit what the table says about scaling with particle count alone. CFL warnings are retained diagnostics and completion is a throughput result. [Small scene model](../../Maelstrom/scenes/falling-block-20/config.toml), [medium scene model](../../Maelstrom/scenes/falling-block-30/config.toml), [impact scene model](../../Maelstrom/scenes/large-impact/config.toml), [numerical contract](../project/development/milestones/05/performance-pbf-contract.md)

## Pipeline and verified findings

1. **Rust constructs and validates the run.** `run` invokes the same `Simulation` CUDA step as the live worker. Rust checks the accepted host particles, then the CUDA path prepares the first attempt by packing and uploading positions, velocities and planes. The C++ Driver API bridge owns a single context and stream, persistent device allocations and a mapped pinned diagnostic area. Subsequent accepted inputs stay device-resident by swapping accepted and working allocations. Native grid and neighbour storage can grow when needed. Final host staging and the spare particle vector are reused, while the summary downloads allocate temporary host vectors. [Rust step](../../Maelstrom/src/simulation/mod.rs#L266), [CUDA preparation](../../Maelstrom/src/cuda/solver.rs#L310), [bridge resources and storage](../../Maelstrom/native/bridge.cpp#L117), [host downloads](../../Maelstrom/src/cuda/native.rs#L195)
2. **CUDA observes state and builds neighbours.** Acceleration supplies block speed summaries for CFL. Prediction supplies block bounds for the Rust grid decision. The default compact grid clears and bins cells, scans the histogram and scatters particle indices. A sparse-domain fallback generates cell keys and merge-sorts them. Both paths count neighbours, prefix-sum storage, return an eight-byte total for reservation, then fill and sort full rows by stable identity. Automatic compact-grid spatial working layout is eligible from 32,000 particles, with gather, tile layout and member remapping before Jacobi and scatter back afterwards. Cell-key sorting and neighbour-row sorting are distinct operations. [Discovery and layout selection](../../Maelstrom/src/cuda/solver.rs#L402), [compact grid and fallback](../../Maelstrom/docs/compact-grid.md), [spatial working layout](../../Maelstrom/docs/spatial-layout.md)
3. **C++ and CUDA coordinate the numerical stages.** On each of eight iterations, four ordered launches compute and publish density and multipliers, compute position corrections and check physical density. Two further launches form and project the candidate and install the resulting working positions. The two groups expose diagnostics and cancellation boundaries independently. Velocity is reconstructed after the last projection. XSPH and vorticity would add checked launches on enabled scenes. A checked call drains pending stream work before reading mapped diagnostic words. Synchronous copies and allocation replacement also drain pending work where necessary. One wait can cover multiple kernels, and the waits preserve stage error priority and cancellation behaviour. [Rust launch sequence](../../Maelstrom/src/cuda/solver.rs#L544), [C++ wait and observation boundary](../../Maelstrom/native/bridge.cpp#L206), [CUDA numerical stages](../../Maelstrom/native/solver.cu#L198)
4. **Acceptance downloads the complete positions and velocities.** This confirms the readback claim. Slots 2 and 3 each transfer three binary32 components per particle, with a 16-byte velocity trailer carrying plane-check information. The complete vector payload is `24N + 16` bytes per non-empty step. The two earlier block summaries are each `32 × ceil(N/128)` bytes for this block size, plus the eight-byte neighbour reservation total. Rust rebuilds the identity-ordered host particles, checks finite values and ordering, rechecks planes on the flagged failure path and polls cancellation before promoting the device and host states. Rejected attempts leave the last accepted state intact. [Vector readbacks and reconstruction](../../Maelstrom/src/cuda/solver.rs#L569), [host validation and promotion](../../Maelstrom/src/simulation/mod.rs#L280), [native acceptance](../../Maelstrom/native/bridge.cpp#L499)
5. **The worker clones each accepted snapshot.** `Arc::new(solver.snapshot().clone())` copies the complete `Vec<Particle>` after the solver timer ends. The measured element size was 32 bytes, so a 110,592-particle publication copies 3.54 MB of particle records before bookkeeping. The worker replaces one latest-observation slot even when the display skips intermediate snapshots. `RunHandle::observe` locks that slot and clones the metadata and Arc references. Viewer observers can retain old snapshots and repeated metadata reads leave the vector shared. [Snapshot storage](../../Maelstrom/src/simulation/state.rs#L15), [deep copy and publication](../../Maelstrom/src/application/worker.rs#L102), [observation handle](../../Maelstrom/src/application/mod.rs#L186)
6. **wgpu renders from the host snapshot in a separate graphics device and queue.** The live renderer packs each centre and colour scalar into a CPU vector, generates outlines, encodes floats into byte vectors, and creates three per-draw vertex buffers for centres, outlines and overlay with `create_buffer_init`. Centre payload alone is `16N` bytes per draw, including repeated redraws of the same observation. Uniforms use `Queue::write_buffer`. Mesh and pipeline resources are retained. The frame acquires a surface image, submits graphics work and presents. CUDA and wgpu do not share particle buffers. Offline export adds colour/depth targets, a padded texture-to-buffer copy, synchronous map completion and PNG/hash work. [Render preparation and buffers](../../Maelstrom/src/render/gpu.rs#L441), [live redraw and present](../../Maelstrom/src/viewer/mod.rs#L520), [offscreen readback](../../Maelstrom/src/export/offscreen.rs#L10)

## Headless measurement

Three independent process runs per scene rotated workload order. Times are medians across processes with minimum–maximum in parentheses. Step percentiles use steps 129–480 within each process. Solver and command totals include all 480 steps, about one simulated second.

| Particles | Step p50, ms | Step p95, ms | Solver total, s | Complete CLI wall, s | Simulated s / solver s |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8,000 | 1.801 (1.801–1.815) | 1.936 | 0.855 (0.851–0.872) | 1.149 (1.141–1.203) | 1.170 |
| 27,000 | 2.347 (2.332–2.348) | 2.546 | 1.106 (1.099–1.109) | 1.443 (1.440–1.449) | 0.904 |
| 110,592 | 5.814 (5.766–5.829) | 7.796 | 2.827 (2.819–2.853) | 3.398 (3.386–3.430) | 0.354 |

Construction medians were 0.218–0.222 s across cases, with 0.041–0.043 s for teardown. The remaining whole-command wall time after subtracting those and the solver boundary was 0.033, 0.077 and 0.316 s respectively. That residual includes input/record handling, JSON output and scheduling. An abandoned second checkpoint run overlapped the preliminary collection. Some preliminary GNU time wall samples were also shorter than their enclosed solver intervals. The primary table uses the later clean repeats with a parent monotonic clock.

The solver timer encloses the complete accepted-step call, including host validation, launch, synchronisation, transfer and host acceptance. It excludes solver construction, teardown, optional workflow audits and result serialisation. The whole-command clock includes these boundaries and writing the JSON to a local file. Primary runs omitted `--checkpoints`. An initial diagnostic run with three checkpoints (0, 128 and 480) took about **76 seconds** of command wall time at 110,592 particles, including **74.83 seconds** of user CPU and **3.373 seconds** in the instrumented solver boundary. Each checkpoint runs a fresh brute-force density audit. The audited totals are reported separately from normal throughput. [Headless timer and observation](../../Maelstrom/src/workflow/mod.rs#L499), [checkpoint audit](../../Maelstrom/src/workflow/mod.rs#L375), [brute-force density audit](../../Maelstrom/src/diagnostics.rs#L18)

### Coordinator stage attribution

A separate CLI run per scene enabled the existing stage clocks. Values are mean milliseconds across all 480 steps, including the first step. The clocks include waits and host work in each interval.

| Particles | Validation / acceleration | Prediction | Discovery | Jacobi | Projection | Acceptance |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8,000 | 0.072 | 0.033 | 0.356 | 0.898 | 0.309 | 0.123 |
| 27,000 | 0.097 | 0.033 | 0.436 | 1.199 | 0.327 | 0.213 |
| 110,592 | 0.199 | 0.036 | 1.525 | 3.031 | 0.427 | 0.622 |

Discovery includes the bounds download, grid selection, index work, neighbour construction, reservation and ordering. Acceptance includes velocity reconstruction, vector transfers, Rust reconstruction and checks. The attribution has no isolated CPU-only acceptance timer. [Stage clock definitions](../../Maelstrom/src/simulation/timing.rs#L8)

### CUDA timeline attribution

Nsight Systems 2026.1.3 traced a separate invocation of the existing `scene_step_bench` for each scene. The trace contained 160 steps. Only steps 129–160 enter these averages, after 123 evolution and five warm-up steps. Kernel names, grid dimensions and copy sizes were checked against the source launch sequence. The trace and untraced bench had identical final particle-bit and measured diagnostic hashes. Launch counts and timings apply to these windows and settings. [Stage benchmark](../../Maelstrom/examples/scene_step_bench.rs)

| Particles | Kernels / waits per step | Kernel activity, ms | Final-vector D2H, bytes | GPU copy activity final / other D2H, ms | Host D2H calls final / other, ms | Host launch / wait calls, ms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8,000 | 63 / 21 | 0.860 | 192,016 | 0.009 / 0.003 | 0.077 / 0.092 | 0.165 / 1.489 |
| 27,000 | 63 / 21 | 1.195 | 648,016 | 0.027 / 0.003 | 0.115 / 0.097 | 0.187 / 1.830 |
| 110,592 | 68 / 23 | 3.777 | 2,654,224 | 0.109 / 0.005 | 0.269 / 0.104 | 0.217 / 4.514 |

Each traced step issued five explicit D2H copies and zero H2D copies. The three small D2H copies carried 4,040, 13,512 and 55,304 bytes per step for the three scenes respectively. Mapped diagnostic reads are separate from these API copies. The traces show allocation during initialisation and zero native device allocations in the measured windows. Host allocator cost remains unmeasured. A host wait overlaps the kernels it waits for, and the host copy interval overlaps the copy activity. Read those timings independently. Trace step medians were 1.909, 2.408 and 5.615 ms versus 1.761, 2.277 and 5.398 ms in the respective untraced benchmark windows.

| Device work at 110,592 particles | Mean ms/step |
| --- | ---: |
| Jacobi density/multiplier computation and distance checks | 1.011 |
| Jacobi position correction | 1.302 |
| Jacobi publish and physical-density check | 0.068 |
| Neighbour count / fill | 0.476 / 0.514 |
| Per-neighbour-row identity sort | 0.197 |
| Compact grid build | 0.035 |
| Neighbour prefix / member remap / spatial gather and scatter | 0.019 / 0.028 / 0.016 |

In a separate forced-index diagnostic on the same 110,592-particle scene and evolution window, fixing the particle layout to identity on both paths gave **0.035 ms** for compact index construction and **0.234 ms** for fallback key generation and cell sorting. Count/fill rose from **1.002 to 1.336 ms** with the fallback, while row sorting stayed near **0.188 ms**. The two profiles preserved the particle and diagnostic hashes. This is one traced comparison on compact-grid-friendly geometry. The normal automatic paths in the table above all used the compact grid.

The Nsight Compute 2026.2.1 counter request returned `ERR_NVGPUCTRPERM`. GPU execution and transfer intervals are available from Nsight Systems. Dynamic memory bandwidth, cache hit rates, achieved occupancy and warp stalls are unmeasured. The high host wait totals establish time spent waiting for submitted work. Estimating removable synchronisation cost would require a separate causal comparison.

## Worker and rendering measurements

An isolated harness read the production worker's existing timing counters with no graphics consumer. Two fresh 480-step runs per scene matched the CLI's final particle bits and warning counts. Values are the medians of the two process averages. The clock around cloning excludes publication and release of the previous observation.

| Particles | Worker solver, ms/step | Host snapshot clone, ms/step | Centre payload, bytes/draw |
| ---: | ---: | ---: | ---: |
| 8,000 | 1.805 | 0.006 | 128,000 |
| 27,000 | 2.326 | 0.019 | 432,000 |
| 110,592 | 5.930 | 0.120 | 1,769,472 |

The 960 × 540 X11 viewer used FIFO and requested the impostor renderer. The table uses the one usable active window per case, with frame timings shown as CPU wall medians per successful redraw. The worker and render thread can overlap. Display scan-out, isolated DMA and graphics shader time remain unmeasured.

| Particles | Active steps observed | Redraws | Prepare, ms | Encode and buffer init, ms | Submit, ms | Present call, ms | Whole redraw, ms | Host present returns/s | Simulated s / acceptance-wall s |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8,000 | 130–474 | 40 | 0.131 | 0.517 | 0.657 | 2.558 | 4.722 | 63.4 | 1.056 |
| 27,000 | 128–478 | 58 | 0.717 | 2.046 | 0.758 | 1.588 | 6.837 | 62.3 | 0.795 |
| 110,592 | 128–478 | 154 | 1.534 | 0.947 | 0.753 | 1.747 | 5.871 | 62.1 | 0.296 |

The corresponding worker clone intervals averaged 0.011, 0.039 and 0.183 ms per accepted step. Four other viewer attempts produced only headers or post-completion redraws. One early large-scene attempt failed in wgpu Vulkan Xlib surface creation with `ERROR_OUT_OF_HOST_MEMORY` before the GL retry succeeded. The single active window per case supports component attribution but leaves run-to-run variability and the cause of the renderer timing differences unresolved.

Saved export loaded the existing observations for steps 0 and 128 at 960 × 540 using hardware graphics adapter 0. It executed zero solver steps. `graphics_readback` is the combined draw, texture readback and graphics wait interval. PNG encoding runs on a separate CPU worker and can overlap export-thread work. With two frames per case, these observations show component costs including the first frame. Steady offscreen throughput remains unmeasured.

| Particles | Draw and readback, ms/frame | PNG worker, ms/frame |
| ---: | ---: | ---: |
| 8,000 | 14.36 | 10.34 |
| 27,000 | 15.27 | 13.44 |
| 110,592 | 19.50 | 9.29 |

## Correctness and next target

- All primary headless runs completed 480 steps. For each scene, the final ordered snapshot and every CFL record matched across repeats, the separate stage run and the completed audited run. The evolved traced and untraced benchmark pairs also matched their particle-bit and diagnostic hashes. These results establish repeatability on this build and hardware.
- Local CPU/viewer build tests passed **149** checks, including uniform-grid rows, independent reference equations and complete golden trajectories, headless workflows, presentation contracts and worker lifecycle. Ten tests in that selection remained ignored. On the RTX 4070 PC, the CUDA/viewer library run passed **91** default tests. The separate `cuda::` library selection passed **58** tests with ignored CUDA tests included. The overlapping library selections are reported separately. CUDA boundary, execution and application lifecycle passed **20** integration tests with ignored cases enabled. Render-device and the two analytic rendering checks passed **6** tests. Native C++ lifecycle and injected allocation/completion failure checks passed. The separate fixture-dependent pixel and motion campaigns were outside this run. [Reference verification](../../Maelstrom/tests/reference_verification.rs), [CUDA execution checks](../../Maelstrom/tests/cuda_execution.rs), [native checks](../../Maelstrom/tests/native/tests.cpp), [render-device checks](../../Maelstrom/tests/render_device.rs)
- For subsequent implementation-only changes, compare checkpoint **and final** identity, position and velocity bits and all CFL diagnostics against this source at matched settings. Exercise strict support boundaries, dense and sparse rows, identity-ordered sums, documented CPU/CUDA tolerances for independent equations, projection/containment, both velocity effects, every cancellation boundary, retry and first-error selection. Use the application lifecycle and rendering checks if changing observation ownership. If a future change alters arithmetic, qualify its trajectories separately under the numerical contract. Compare density/compression, separation/coincidences and surface motion through evolved and impact states. The 310 CFL warnings in the large case remain part of the baseline. [Numerical contract](../project/development/milestones/05/performance-pbf-contract.md), [CUDA layout checks](../../Maelstrom/tests/unit/cuda/layout_tests.rs), [assessment policy](../project/development/milestones/05/performance-assessment.md)

| Priority | Opportunity and evidence |
| ---: | --- |
| 1 | **Jacobi density/multiplier and correction.** Together these two kernel intervals took 2.314 ms per large step in the trace. Investigate equivalent numerical work and data access with the ordered sums and error semantics intact. Confirm any gain in ordinary complete steps through impact. |
| 2 | **Neighbour count/fill and row ordering.** Count and fill take about 0.990 ms per large step, ahead of row sorting and compact index construction. Test through evolved, dense and sparse geometry. An earlier fill-scheduling candidate regressed on evolved scenes. [Earlier scheduling assessment](../project/development/performance-simulation-presentation.md) |
| 3 | **Host acceptance and checked submission boundaries.** Measure readbacks, host validation and scheduling independently before changing ownership. The repeated waits are confirmed, but much of their wall time covers device work. Preserve ordered diagnostics, cancellation and rollback. The ordinary headless path and live publication have different observation needs. |
| 4 | **Live publication and render preparation.** Full snapshot copies and per-draw packing and buffer creation are confirmed. Establish a repeatable active large-viewer window before deciding on changes. Use coalesced observations, immutable ownership and matched graphics submissions to distinguish worker, upload and drawing costs. |

## Reproduction

Use the archived `source.tar` from the primary PC evidence at `pc:~/.local/share/maelstrom-experiments/phase1-baseline-20261122.VoVZENl9/` to reproduce this exact dirty-tree baseline. Its `raw/` contains individual results, profiler reports and SQLite exports, frame and acceptance CSVs, offscreen manifests, test logs and `summary.json`. The evidence directory also contains the collection and analysis commands and `evidence.sha256` for verification. Run from a fresh extraction on the primary PC. Use distinct output names for repetitions and run measurements serially.

### Solver, stages and CUDA trace

Both `run` and `scene_step_bench` start a new simulation from the selected scene.

```sh
CUDA_HOME=/usr/local/cuda MAELSTROM_CUDA_ARCH=89 \
  cargo build --release --locked --features viewer,cuda --bin maelstrom --example scene_step_bench
unset MAELSTROM_CUDA_SPATIAL_INDEX MAELSTROM_CUDA_PARTICLE_LAYOUT MAELSTROM_GRID_BENCH_PROFILE

scene=large-impact  # Also falling-block-20 and falling-block-30
target/release/maelstrom run "builtin:$scene" --numerical-mode scene --backend cuda \
  --device 0 --block-size 128 --steps 480 --unpaced --measure --format json > ordinary.json

target/release/maelstrom run "builtin:$scene" --numerical-mode scene --backend cuda \
  --device 0 --block-size 128 --steps 480 --unpaced --measure --stage-profile --format json > stages.json

target/release/examples/scene_step_bench "scenes/$scene/scene.toml" 32 5 123 > bench.json
nsys profile --trace=cuda --sample=none --cpuctxsw=none --cuda-trace-all-apis=true \
  -o baseline-cuda target/release/examples/scene_step_bench "scenes/$scene/scene.toml" 32 5 123
nsys export --type=sqlite --output=baseline-cuda.sqlite baseline-cuda.nsys-rep
```

Wrap the ordinary command in Python `time.monotonic_ns()` around `subprocess.run` for whole-process timing. The retained `time-cli.py` uses three fresh processes per scene and rotates case order. For the forced-index trace, prefix the Nsight command with `MAELSTROM_CUDA_PARTICLE_LAYOUT=identity MAELSTROM_CUDA_SPATIAL_INDEX=grid`, then repeat with `sort`. For the optional density audit use `--checkpoints 0,128,480` on a separate run. The retained `collect-clean.sh` and `summarise.py raw clean` supply the trace collection and source-order attribution.

### Worker, live window and saved export

`view` starts a fresh simulation. Close the window normally after completion to flush the profiles. Use the same drawable size, graphics adapter and window backend.

```sh
DISPLAY=:0 MAELSTROM_WINDOW_BACKEND=x11 MAELSTROM_PARTICLE_RENDERER=impostor \
  MAELSTROM_VIEW_PROFILE="$PWD/view.csv" MAELSTROM_ACCEPTANCE_PROFILE="$PWD/accepted.csv" \
  target/release/maelstrom view "builtin:$scene" --numerical-mode scene --backend cuda \
  --device 0 --block-size 128 --steps 480 --width 960 --height 540 --fit-camera
```

For the worker-only measurement, copy the retained `phase1_worker.rs` into `examples/` **in the scratch extraction**. Build it with `cargo build --release --locked --features viewer,cuda --example phase1_worker` and run `target/release/examples/phase1_worker "scenes/$scene/scene.toml"`. It creates a fresh 480-step CUDA run and reads the existing cumulative timing counters from the terminal observation.

`export saved` loads saved observations without advancing the solver. Pass the result of a separate audited run as `audited.json`.

```sh
target/release/maelstrom export saved audited.json --last-step 128 --frame-stride 128 \
  --render-config "scenes/$scene/render.toml" --width 960 --height 540 --fit-camera \
  --output baseline-offscreen
```

### Tests

```sh
cargo test --locked --features viewer --lib --test reference_lattice \
  --test reference_verification --test uniform_grid --test application_lifecycle \
  --test particle_rendering --test render_contract --test presentation_mapping --test headless_workflow
cargo test --release --locked --features viewer,cuda --lib -- --test-threads=1
cargo test --release --locked --features viewer,cuda --lib cuda:: -- --include-ignored --test-threads=1
cargo test --release --locked --features viewer,cuda --test cuda_boundary --test cuda_execution \
  --test application_lifecycle -- --include-ignored --test-threads=1
cargo test --release --locked --features viewer,cuda --test render_device -- --include-ignored --test-threads=1
for test in analytic_overlap_depth_matches_independent_rays_and_near_fallback \
            software_analytic_overlap_depth_matches_independent_rays; do
  cargo test --release --locked --features viewer,cuda --test particle_rendering "$test" \
    -- --exact --ignored --test-threads=1
done
c++ -std=c++17 -O2 -Wall -Wextra -Werror -I/usr/local/cuda/include tests/native/tests.cpp \
  -ldl -o baseline-native-tests
./baseline-native-tests
```
