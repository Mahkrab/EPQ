# Maelstrom Phase 5 CUDA transfers and rendering

**Retain.** Persistent pinned CUDA staging, shared accepted snapshots and reusable graphics buffers improved the measured complete simulation step and isolated frame times at all three particle counts. The worker stopped copying the complete particle array for each publication. All 1,920 accepted-step trajectory and CFL records matched the Phase 4 control bit for bit.

## Data that crosses the host boundary

The ordinary CUDA step downloads two block summaries of `32 × ceil(N / 128)` bytes each for CFL and spatial bounds, an eight-byte neighbour prefix total, `12N` bytes of positions and `12N + 16` bytes for velocities and the plane-containment trailer. Checked operations also observe a small mapped diagnostic packet. The CUDA traces found the same five explicit D2H payloads per step before and after, with no steady-state H2D payload. The three smaller downloads serve decisions within the step. [CUDA coordinator](../../Maelstrom/src/cuda/solver.rs), [native bridge](../../Maelstrom/native/bridge.cpp)

The CPU validates the final vectors before accepting the step. Energy colouring needs velocity, and immediate snapshots provide full particle state to the worker, cache, export and other clients. Both vectors therefore remain available. The bridge now queues the two final copies into adjacent regions of one reusable pinned allocation. A single stream completion wait precedes host validation and publication. The copies are back-to-back on the solver stream and the current step still requires their result. The pageable path handles unavailable pinning or a request beyond the first reservation. The pinned allocation uses `24N + 16` bytes, about 2.53 MiB at 110,592 particles. [Acceptance storage](../../Maelstrom/docs/accepted-state.md), [energy colour calculation](../../Maelstrom/src/presentation/colours.rs)

The worker publishes an `Arc<Snapshot>` to the already materialised state. It recycles the previous CUDA particle vector outside the observation lock when the last owner releases it in time. A reader that retains an observation keeps its original particles. Public snapshot clones still create owned copies. [Simulation](../../Maelstrom/src/simulation/mod.rs), [worker](../../Maelstrom/src/application/worker.rs)

The renderer reuses the particle, boundary-line and overlay vertex buffers and compares their packed bytes before writing each buffer. Static outlines stay cached while the camera is fixed, and repeated observations also skip particle writes when the packed positions and colours match. Camera or overlay changes invalidate the affected data. Sphere mesh and impostor quad buffers already persisted. The cache retains one CPU copy of the last packed data per buffer, and the GPU vertex allocations grow with capacity. Packing the view-relative vertices still runs each draw. [Graphics upload and submission](../../Maelstrom/src/render/gpu.rs)

## Matched step and transfer timings

The primary PC used an RTX 4070 with driver 610.88, CUDA 13.3.73, Rust 1.96.0 and Nsight Systems 2026.1.3. The precise compute_89 release builds used the same built-in scene settings, CUDA device 0, 128 threads per block, 480 Hz and eight Jacobi iterations. The ordinary and trace comparisons used the exact retained [Phase 4 executable and PTX](neighbour-search-optimisation.md). The worker and graphics probes built the same control source independently.

The ordinary comparison used one warm-up pair and five alternating pairs of 480-step unpaced CLI runs per scene. Complete-step p50 is the median of process medians over steps 129–480. The solver total covers all 480 steps, and whole CLI wall includes setup, teardown and JSON output.

| Particles | Complete step p50, ms | Solver total, s | Whole CLI wall, s |
| ---: | ---: | ---: | ---: |
| 8,000 | 1.741 → 1.714 | 0.823 → 0.807 | 1.158 → 1.160 |
| 27,000 | 2.307 → 2.242 | 1.090 → 1.058 | 1.473 → 1.419 |
| 110,592 | 5.643 → 5.546 | 2.771 → 2.720 | 3.383 → 3.350 |

Solver totals improved in all 15 measured pairs, by 0.74–2.54%, 2.92–7.67% and 1.22–2.40% in particle-count order. The smallest whole CLI wall time stayed close to parity.

Separate Nsight Systems captures report mean GPU copy activity and host readback time over steps 129–160, one trace per variant and size. Host readback starts at the first final copy call and ends when the second blocking copy returns or the candidate's shared completion wait returns. GPU activity is the sum of the copy intervals on the GPU timeline. The two clocks have different calibration, so the host span is reported directly without deriving a host-memory cost from it.

| Particles | GPU final two D2H copies, ms/step | GPU all five D2H copies, ms/step | Host final readback interval, ms/step |
| ---: | ---: | ---: | ---: |
| 8,000 | 0.0091 → 0.0092 | 0.0119 → 0.0120 | 0.0765 → 0.0417 |
| 27,000 | 0.0270 → 0.0274 | 0.0298 → 0.0303 | 0.1146 → 0.0603 |
| 110,592 | 0.1095 → 0.1068 | 0.1142 → 0.1119 | 0.2725 → 0.1438 |

The final readback occupied the host for 45–47% less time in the traced windows. GPU copy activity stayed close. Driver-internal pageable staging memcpy was not directly observable.

Worker figures come from three alternating pairs of unpaced, 480-step application runs without a display consumer. Snapshot time covers the ordinary acquisition of the published snapshot. A separate instrumented control timed the actual full particle-array memcpy into a new vector, excluding the explicit capacity reservation. It includes writing to freshly allocated pages. The instrumented memcpy and ordinary snapshot timings are independent estimates. The candidate's zero denotes removal of that worker memcpy. CUDA host validation and particle packing are still inside the solver step.

| Particles | Worker host memcpy, ms/step | Snapshot acquisition, ms/step | Worker wall to completion / 480, ms |
| ---: | ---: | ---: | ---: |
| 8,000 | 0.00512 → 0 | 0.00540 → 0.000021 | 2.223 → 2.192 |
| 27,000 | 0.01863 → 0 | 0.02053 → 0.000021 | 2.783 → 2.712 |
| 110,592 | 0.16347 → 0 | 0.15519 → 0.000021 | 6.462 → 6.146 |

## Matched frame timings

Three alternating pairs per scene drew the same evolved snapshots with the scene's energy colours, the fitted camera and analytic impostors at 960×540. Each process drew 32 timed changing frames and 32 timed repeats after a warm-up for each group. The RTX 4070 used WSLg's Mesa 25.2.8 OpenGL-to-D3D12 adapter. Frame wall covers draw and GPU completion in the offscreen probe. Upload is the CPU draw interval for vertex-buffer creation, comparison and upload calls. Results are medians of the process medians.

| Particles | Changing frame, ms | Changing upload, ms | Repeated frame, ms | Repeated upload, ms |
| ---: | ---: | ---: | ---: | ---: |
| 8,000 | 0.642 → 0.589 | 0.042 → 0.026 | 0.628 → 0.539 | 0.042 → 0.007 |
| 27,000 | 0.997 → 0.932 | 0.097 → 0.068 | 0.968 → 0.838 | 0.096 → 0.024 |
| 110,592 | 2.502 → 2.410 | 0.356 → 0.251 | 2.427 → 2.032 | 0.347 → 0.097 |

The independently read RGBA bytes matched for all five sampled draws per scene, including a changed snapshot, an exact redraw, a changed camera and overlay, and a return to the original draw.

One matched X11 window run per size used the same resolution and adapter, with the CUDA worker and viewer running together. Active-frame medians use observations at accepted steps 128–479. Completed redraws show repeated rendering of the final observation. Mean acceptance intervals use the worker trace over the same 352-step advance. Redraw is a host measurement that includes surface acquisition and present return. Physical display cadence was unmeasured.

| Particles | Active redraw p50, ms | Active upload p50, ms | Completed redraw p50, ms | Acceptance interval mean, ms |
| ---: | ---: | ---: | ---: | ---: |
| 8,000 | 4.50 → 4.50 | 0.562 → 0.409 | 3.90 → 4.02 | 1.962 → 1.896 |
| 27,000 | 6.21 → 4.57 | 1.522 → 0.490 | 3.98 → 3.96 | 2.559 → 2.461 |
| 110,592 | 5.92 → 5.47 | 0.906 → 0.703 | 5.02 → 4.09 | 6.942 → 6.497 |

All six windows accepted 480 steps. In the 8,000-particle run, the upload interval fell while surface present returns took longer. The median active redraw was flat and the completed redraw was 0.13 ms slower. These single pairs include compositor variability.

## Correctness and reproduction

The candidate matched the retained bit hashes and complete CFL records at every step of `falling-block-20`, `falling-block-30`, `large-impact` and `large-impact` with XSPH and vorticity enabled. Ordinary run output digests for inputs, the final accepted state and diagnostics matched in all 15 measured pairs. The six trace processes also produced matching final-state and diagnostic digests within each scene.

The existing release suite with CUDA and the viewer enabled passed 401 tests with 89 ignored. Explicit selections then passed 58 CUDA library tests and 26 integration tests, including CUDA boundary and execution, worker lifecycle, independent graphics devices and hardware and software analytic-depth checks. These cover staging reuse, cancellation and retry, failure precedence and retained snapshots. The native Driver-injection suite passed, including the new checks for pinned allocation reuse, pageable fallback, copy errors and completion errors. The local CPU-only selection passed 43 application, serial solver, presentation and rendering contract tests.

The comparison and its raw files are on the primary PC under `~/.local/share/maelstrom-experiments/phase5-transfers-20261122.vcvZloUo/`. The candidate production-source fingerprint is `33ac6c733e80fa17e7f2ed11b71088999b34189282b23268ab3f169b453c9563`. Its CLI SHA-256 is `0b463ccda9899886e5fbd92ba06cb39186371caebd1d2c3a2baf3413ec9baaa8`. Its PTX SHA-256 matches Phase 4 at `59fed37b74323eb0a849725d14b4c48fd5d2721aef4f06db4ab7c3ead763b084`.

The production command below starts a fresh unpaced simulation. Substitute `falling-block-30` or `large-impact` for the other counts. Run the same command with the Phase 4 binary for the matched control.

```sh
CUDA_HOME=/usr/local/cuda MAELSTROM_CUDA_ARCH=89 \
  cargo build --release --locked --offline --features viewer,cuda --bin maelstrom --example scene_step_bench
target/release/maelstrom run builtin:falling-block-20 --numerical-mode scene --backend cuda \
  --device 0 --block-size 128 --steps 480 --unpaced --measure --format json
```

The archive includes the immutable control source and the candidate patch, `solver.sh` and `measure.py` for the ordinary and Nsight runs, `frame-worker.sh` and the isolated probes for worker and offscreen rendering, `live.sh` for the X11 runs, and `qualify.sh` for exact trajectory and correctness checks. To reconstruct the source for these scripts, extract `source.tar` into a fresh `source/` directory and apply `phase5.patch` there with `patch -p1`. Start with a fresh output directory when rerunning the benchmarks. `summarise.py` reads the preserved SQLite and JSON files, and `live_summary.py` reads the viewer CSVs.
