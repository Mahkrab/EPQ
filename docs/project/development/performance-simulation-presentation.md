# Simulation-to-presentation critical path and fill scheduling

Decision: **Reject**. The scheduling trial preserves exact results and improves the prescribed short lattice workloads, but consistently regresses on evolved scenes taken from the real viewer investigation. Production Maelstrom remains the delivered starting source, including compact-grid indexing and reusable accepted-state storage. No second optimisation was implemented.

The [versioned evidence package](/docs/project/development/assets/simulation-presentation-v1/README.md) contains the independent source archive, rejected patch, ordinary executables, PTX, raw samples, profiler traces, tests and reproduction/audit scripts. The [detailed tables](/docs/project/development/assets/simulation-presentation-v1/results.md) report every process median, all five matched ratios, ranges, absolute deltas and viewer distributions. This assessment follows the [retention policy](/docs/project/development/milestones/05/performance-assessment.md).

## Source and measurement environment

The starting EPQ HEAD was `97ac1849ff4934ca30265371f3a686fb666c854d`; its indexed gitlink was `0fb28ca0548198f826965ada39b9ce4019390d05`. The actual clean Maelstrom checkout was `a8bba43415de4016be35df526fa8ba96427f9085`. The independent control was archived from those delivered working files, rather than reconstructed from the indexed gitlink. Parent tracked and staged edits were captured before work and remain unchanged; the parent gitlink was not updated. The candidate existed only in a separate experimental source directory with an independent Cargo target.

| Identity | Untouched control | Rejected bounded trial |
| --- | --- | --- |
| Production source fingerprint | `d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662` | `ff9bc4c76facdf9625f9c7061e5214ba23c9edeabc76d0355ebeaac387a272a1` |
| Ordinary step executable SHA-256 | `a2bb3248edb5c25ae3ae05bacba6973275e15499815287debf3ee08416c8325e` | `81683905be4e4fbff808b522439e190547efac7a2e9ad476da0e41ed9e780128` |
| PTX SHA-256 | `1451970eb82876fba1f93500d391f44ee97e698f826e3c127b8c3bcbf19d7c4f` | `905de9947dc5dddda4ffd1c6875ea922e62d2b60c068ba4072e4b1113a9cade2` |

Measurements ran on the primary `pc`: RTX 4070, 12,282 MiB reported device memory, NVIDIA driver 610.88, WDDM under Ubuntu WSL2; Rust/Cargo 1.96.0, CUDA 13.3.73 and GCC C++ 13.3.0. Ordinary builds used `cargo build --locked --offline --release --features cuda --example compact_grid_step_bench`, CUDA_HOME=/usr/local/cuda and one Cargo job; no custom RUSTFLAGS were introduced. The scene follow-up example uses `--features cuda,viewer`. Native/PTX flags remain those in the archived build.rs: nvcc --ptx --std=c++17 --fmad=false --ftz=false --prec-div=true --prec-sqrt=true -O3 --gpu-architecture=compute_89; retained PTX declares sm_89. Individual source, shader, executable and embedded-PTX identities for ordinary and profiling modes are recorded in `artifacts/identities.json` and `artifacts/scene-identities.json`.

Final viewer measurements used actual winit/X11 windows through WSLg/XWayland, wgpu **GL**, adapter **D3D12 (NVIDIA GeForce RTX 4070)**, Mesa 25.2.8, Rgba8UnormSrgb, FIFO with desired maximum frame latency 2. The drawable was 960×540 at scale factor 1; the desktop was 1920×1080 at reported 59.96 Hz. Only FIFO was advertised. The production 16 ms scheduler remained enabled in primary comparisons. An isolated unpaced probe requested AutoNoVsync, while the surface still advertised only FIFO. Its effective scanout scheduling was not measured, so an unconstrained visible-presentation result was not established. Earlier exploratory desktop/window configurations are recorded separately and are not pooled with final v3 runs. Environment logs and each executed viewer command retain the exact configuration.

## Current source ownership and critical path

The [source trace](/docs/project/development/assets/simulation-presentation-v1/dataflow.md) follows Simulation::step_inner, CudaSolver::step, native completion/diagnostic boundaries, device promotion, reusable host staging/spare snapshots, worker publication, viewer acquisition, Graphics::draw, offscreen export and headless workflow. It was prepared before the trial. Both retained optimisation reports and implementation documents were read first.

The solver uses a private CUDA stream. Discovery completes count/prefix, obtains the checked storage requirement, reserves/replaces scratch safely, fills complete rows and sorts them before any PBF reduction. Eight Jacobi groups and eight ordered projection groups expose checked diagnostics and coordinator cancellation polls. Acceptance includes velocity reconstruction/effects, synchronous D2H, packing into reusable spare host particles, validation, a final cancellation poll and transactional promotion. No host ownership or wait boundary was changed.

The worker clones a complete accepted snapshot before publishing an immutable Arc into a single latest-observation slot. A slow viewer coalesces publications; it does not back-pressure the solver through a particle queue. The viewer prepares independent CPU geometry from accepted host particles and owns separate wgpu resources. Every frame currently allocates centres, encodes floats into bytes and creates three vertex buffers (centres, boundary lines, overlay); uniforms use Queue::write_buffer. CUDA and wgpu do not share buffers.

### Fresh complete-step and stage wall measurements

These are **current delivered-source measurements**, not the earlier pre-accepted-state estimates. Complete ordinary timings below are medians of five process medians from the final alternating campaign. Stage clocks come from separate current-control processes, each with five warm-ups and twelve accepted measured steps. Stage medians must not be added to reconstruct an ordinary median.

| 4,194,304 case | Complete ordinary step, ms | Acceptance wall | Discovery wall | Jacobi wall | Projection wall | Validation/acceleration wall | Prediction wall |
| --- | --- | --- | --- | --- | --- | --- | --- |
| normal | 163.068 | 29.158 | 58.497 | 63.870 | 5.353 | 5.459 | 0.411 |
| dense | 326.482 | 27.460 | 122.551 | 158.318 | 5.362 | 5.434 | 0.405 |
| sparse | 68.495 | 26.868 | 22.613 | 7.431 | 5.310 | 5.483 | 0.430 |

The acceptance interval remains about 27–29 ms in this campaign and retains reusable storage. This investigation does not re-claim the earlier allocation improvement or claim faster DMA. Healthy steady-state explicit D2H requests at 4M total 102,760,472 bytes/step, including summaries and the prefix scalar; this is requested payload, not measured physical PCIe traffic.

### Device timeline and CPU/API cross-check

CUDA-event probes time actual stream intervals around launches, with event results read only at existing completion boundaries. They do not label host wall time as GPU execution. Event recording perturbs submission and can include short submission gaps. Ordinary-source Nsight Systems 2026.1.3 traces independently establish kernel durations, API durations and queue delay. Launch sequence correspondence is audited against the event export. All 64 launches per normal/dense accepted step use the same private stream; the sparse 4M event trace has 75 launches because it uses the sorted fallback.

| 4M control operation | Launches/step | Normal device aggregate ms/step | Dense device aggregate ms/step |
| --- | --- | --- | --- |
| Compact-grid build 27–32 | 6 | 1.017 | 0.990 |
| Neighbour count 4 | 1 | 13.150 | 26.623 |
| Count prefix 21–23 | 3 | 0.209 | 0.209 |
| Tiled offsets 25 | 1 | 1.992 | 2.009 |
| Neighbour fill 12 | 1 | 32.012 | 74.520 |
| Complete row sorting 18 | 1 | 9.816 | 18.387 |
| Staged density/lambda 5 | 8 | 27.067 | 69.817 |
| Lambda publication 6 | 8 | 2.049 | 2.024 |
| Position correction 7 | 8 | 33.756 | 86.126 |
| Density diagnostics 8 | 8 | 0.596 | 0.598 |
| Candidate addition 9 | 8 | 2.840 | 2.841 |
| Projection 10 | 8 | 2.085 | 2.088 |
| Velocity/final-plane observation 24 | 1 | 0.370 | 0.370 |

These aggregates are the sum of measured non-overlapping kernel durations divided by twelve accepted steps (a mean aggregate, not a median). Per-launch medians, kernel names, launch counts, API costs, queue delay and resources are in the detailed tables; launch grids/blocks are in baseline-summary.json. Count/fill use 32,768×128 at 4M; grid scatter/histogram use 16,384×256; row sort uses 1,048,576×128. Sparse fallback event evidence shows cell generation ~0.609 ms, initial tiled sort ~1.787 ms and fifteen merge launches totalling ~11.898 ms/step. XSPH and vorticity are disabled in the prescribed workloads; their source paths were traced but no timing claim for enabled effects is made.

In the normal/dense control traces, median total kernel busy time is **127.556 / 286.437 ms**. Median gaps between the first and last kernels are about **1.621 / 2.088 ms**, with final readback/host packing outside that span. A gap is uncovered time in that stream, not a demonstrated removable synchronisation penalty. CPU work may occupy it. Across eleven measured inter-first-launch windows (last step excluded to avoid teardown), 64 launch calls occupy aggregate median **0.296 / 0.301 ms** of CPU API time, while 21 stream waits occupy **128.511 / 289.814 ms**. Five synchronous D2H API calls occupy **10.364 / 8.761 ms**. The waits mostly cover the device work just listed: adding wait, queue and kernel durations would double-count the path. Setup context/module/allocation costs in whole-trace Nsight summaries are not steady-state latency.

For example, normal fill's median post-API queue delay is only ~43 µs, whereas the already-submitted row sort waits ~32 ms behind fill. This is serial queue dependency, not extra execution to add. The solver kernel remains 59 registers/thread with zero reported shared/local bytes for both sources. No occupancy, bandwidth-bound, latency-bound or launch-bound conclusion is supported by counters here. No boundary was proved redundant: the existing waits protect host diagnostic visibility, cancellation, storage lifetime and uncertain-completion ownership.

### Comparative benefit ceilings and risk

The following final readout complements the pre-edit ranking. Solver fractions and removal ceilings are medians of ratios **within the same observations**, recomputed by ceiling_audit.py. They are hypothetical perfect-removal bounds with dependencies otherwise unchanged. Presentation bounds refer to a single render thread or worker interval and do not establish combined FPS: overlap and pacing prevent that inference.

| Candidate | Measured normal / dense 4M cost | Same-observation fraction and perfect-removal ceiling | Complexity / risk / memory / order | Evidence and scope |
| --- | --- | --- | --- | --- |
| Jacobi | 63.870 / 158.318 ms wall | 39.15% / 49.50%; 1.643× / 1.980× solver ceiling | High numerical/reduction-order risk; no safe local deletion established; memory change unknown | Coordinator and device timelines; serial iterations; solver |
| Count traversal | 13.077 / 26.644 ms median kernel | 8.16% / 8.33%; 1.089× / 1.091× | Traversal/locality changes medium-high risk; full ordered rows required; memory design dependent | Ordinary timeline; serial discovery; solver |
| Fill scheduling, selected | 31.988 / 74.217 ms median kernel | 19.90% / 23.29%; 1.248× / 1.304× | One owner expression; exact order after sort; no extra memory; lower local correctness risk, workload performance risk | Ordinary timeline and exact rows; solver, indirect worker benefit only |
| Row sorting | 9.823 / 18.376 ms median kernel | 6.09% / 5.76%; 1.065× / 1.061× | Complete ascending rows mandatory; algorithm replacement medium-high complexity; scratch dependent | Ordinary timeline; serial before Jacobi; solver |
| Compact grid / prefix+tiled offsets | ~1.0 / ~1.0 and ~2.2 / ~2.2 ms aggregate device | Grid 0.63% / 0.31%, ≤1.007×; prefix/tile 1.36% / 0.69%, ≤1.014× | Existing bounded grid retained; small benefit versus indexing/overflow risk; no proposed extra memory | Device timeline; sparse sorted build measured separately; solver |
| Launch overhead / diagnostic waits | ~0.30 ms CPU launch API; waits ~129 / 290 ms | API overlaps execution; no removable critical fraction or meaningful wait-removal ceiling established | High ownership/cancellation/error-priority risk; no redundant boundary proved; exact order must remain | Nsight API/queue/kernel evidence; solver |
| Observation clone | 66.91 ms/produced step normal 4M | 28.21% of same worker step-start→publication; 1.393× worker-only removal ceiling | Public snapshot independence makes ownership change higher risk; bounded immutable publication required; exact numerical order unaffected | Actual worker log; serial before publication, overlaps render; viewer only |
| Centre transform/packing | 75.04 ms/frame normal 4M | 48.53% of corresponding host-present interval; 1.943× render-thread-only bound | CPU storage reuse lower complexity but cannot remove all arithmetic; extra retained capacity must be bounded; colours/camera/output must match | Actual frame wall; serial render thread, overlaps solver; viewer only |
| Float byte encoding | 39.09 ms/frame normal 4M | 25.95%; 1.350× render-thread-only bound | Local redundant-copy investigation plausible; exact bytes/ordering and recoverable allocation errors required | Actual CPU interval; viewer only |
| Per-frame buffer creation/upload API | 6.47 ms/frame normal 4M | 4.37%; 1.046× render-thread-only bound if entire API interval vanished | Persistent buffer needs queue/lifetime/growth/device-error tests; bounded GPU capacity; image/numerics unchanged | Actual API interval, not DMA; viewer only |
| Graphics draw | 4.54 / 4.75 ms scene, ~0.014 ms overlay | Different timestamp probe; combined critical fraction/ceiling unestablished under overlap | Shader/architecture work disproportionate without stronger evidence; no numerical order effect | Optional GPU timestamp deltas; viewer only |
| Present/scheduling | ~2.34 ms present normal 4M; small cases ~16 ms cadence | Present CPU 1.49%, 1.015× thread-only bound; VSync/compositor ceiling unestablished | Backend-dependent scheduling change; visual smoothness risk; no extra memory justified | Host calls and fixed scheduler/FIFO; scanout unmeasured |

## One selected experiment

The [pre-edit decision record](/docs/project/development/assets/simulation-presentation-v1/decision.md) ranks Jacobi, count/fill, row sorting, grid/fallback, launch/synchronisation, snapshot clone, CPU packing, buffer construction/upload, GPU draw and presentation scheduling. Fill was selected because a one-expression owner-lane permutation could attack a large serial solver cost without changing a row's work or numerical order. Jacobi is expensive but no comparably low-risk local reduction was established. A persistent renderer buffer would address a different measured path and require separate ownership/failure qualification.

Source-to-kernel map: `Simulation::step_inner → CudaSolver::step → discover_with_width → checked operation 12 → solver kernel`, then unchanged operation 18 row sort. Count operation 4 stays spatially scheduled. The initial trial used identity-order owners for every fill; it improved large normal/dense but materially regressed sparse fallback (4M matched ratio ~0.627) and 65K dense (~0.978). Those raw results and the unrestricted patch remain in the package. The same target was refined to identity scheduling only for admitted compact grids with N≥262,144, retaining spatial scheduling for smaller inputs and sorted fallback. That guarded policy was fully retested; it is the final rejected trial.

Every active lane still owns one whole row; the compact-grid permutation is replaced by identity order only at the owner assignment. Strict predicate/self exclusion, traversal within each row, complete row sorting and all numerical reductions are unchanged. Bounds, zero-input bypass, integer arithmetic, diagnostics indexed by owner, lowest-identity atomic selection, cancellation, replacement rollback, context poisoning and ABI are unchanged. No allocations, launches, streams, synchronisations or host transfers were added. The [equivalence argument](/docs/project/development/assets/simulation-presentation-v1/equivalence.md) and exact large-tail/error tests support that reasoning.

In ordinary Nsight traces, selected fill kernel medians fall **31.988→20.737 ms normal** and **74.217→44.857 ms dense**. Candidate total kernel busy medians fall to **116.688 / 258.328 ms**. Row sort in dense rises modestly, so the change is assessed by complete steps rather than its kernel alone. In the same control observations, fill occupies a median 19.90% / 23.29% of complete step wall time. Removing it entirely would give a median per-observation theoretical ceiling of 1.248× / 1.304×. This is a removal bound, not a prediction for the scheduling change or an addition of separate component medians.

## Ordinary solver qualification and rejection

The prescribed campaign uses 65,536; 262,144; 1,048,576; 2,097,152; 4,194,304 particles, normal/dense/sparse, the retained harness's physical configuration and disabled effects, five warm-up steps and twelve measured accepted steps per process, five alternating matched control/candidate process pairs. Hashing/output occur outside the interval. Both ordinary executables have independent source and target directories. No profiling executable supplies the primary result. No workload failed capacity qualification.

| Case | Control ms | Trial ms | Absolute C−T ms | Median matched ratio | Five-ratio range |
| --- | --- | --- | --- | --- | --- |
| normal 65,536 | 3.649 | 3.665 | -0.016 | 0.9997× | 0.9897–1.0163 |
| normal 262,144 | 10.078 | 9.572 | 0.506 | 1.0528× | 1.0462–1.1050 |
| normal 1,048,576 | 37.493 | 36.342 | 1.151 | 1.0286× | 1.0263–1.0679 |
| normal 2,097,152 | 84.500 | 78.777 | 5.723 | 1.0726× | 1.0705–1.0729 |
| normal 4,194,304 | 163.068 | 152.425 | 10.643 | 1.0697× | 1.0674–1.0744 |
| dense 65,536 | 4.388 | 4.781 | -0.392 | 0.9914× | 0.8968–0.9994 |
| dense 262,144 | 17.047 | 16.616 | 0.432 | 1.0261× | 1.0042–1.0279 |
| dense 1,048,576 | 75.009 | 69.207 | 5.802 | 1.0805× | 1.0659–1.0877 |
| dense 2,097,152 | 165.290 | 151.225 | 14.065 | 1.0925× | 1.0759–1.1020 |
| dense 4,194,304 | 326.482 | 297.193 | 29.288 | 1.0964× | 1.0851–1.1056 |
| sparse 65,536 | 1.640 | 1.698 | -0.058 | 0.9917× | 0.9283–1.0160 |
| sparse 262,144 | 3.937 | 3.960 | -0.022 | 0.9962× | 0.9694–1.0168 |
| sparse 1,048,576 | 15.997 | 15.738 | 0.258 | 1.0141× | 1.0089–1.0347 |
| sparse 2,097,152 | 33.720 | 33.703 | 0.017 | 1.0005× | 0.9936–1.0083 |
| sparse 4,194,304 | 68.495 | 68.839 | -0.344 | 0.9928× | 0.9771–1.0017 |

Exact final identities, all position/velocity bits and measured CFL/step-counter diagnostic hashes match across all **150 final process observations**. These are hash comparisons using the same harness in each build, not a floating-point tolerance. Containment/error ownership is separately tested; no additional unrecorded diagnostic bitstream is implied. The earlier bounded campaign and unrestricted campaign are separate evidence, not pooled into this statistic.

Small dense/sparse runs show level shifts in ordinary process medians despite unchanged scheduling below the guard. The prespecified separate 65K confirmation gives matched ratios normal 1.0047×, dense 0.9956× and sparse 1.0156×; dense variant medians 4.735→4.757 ms. It neither replaces the primary matrix nor establishes that all small-case differences are harmless noise. Causes of run-level drift remain unestablished. There is no significance claim.

The real viewer raised a more material generality concern. To isolate it from graphics and clones, a prespecified follow-up loads the **exact viewer scene inputs through the public resolver**, evolves 123 accepted steps, performs five warm-ups and measures twelve further steps, using five alternating independent process pairs. State/diagnostics are hashed outside timing at the same step window. These scenes have a different physical setup and evolved geometry from the short benchmark; their timings must not be pooled.

| Evolved scene | Control ms | Trial ms | C−T ms | Five matched ratios | Median matched ratio |
| --- | --- | --- | --- | --- | --- |
| normal 1,048,576 | 38.255 | 38.475 | -0.220 | 0.9892, 0.9940, 0.9973, 0.9943, 0.9885 | 0.9940× |
| normal 4,194,304 | 153.088 | 157.649 | -4.561 | 0.9802, 0.9783, 0.9682, 0.9783, 0.9651 | 0.9783× |
| dense 4,194,304 | 141.434 | 154.008 | -12.574 | 0.9180, 0.9209, 0.9046, 0.9171, 0.9206 | 0.9180× |

All five pairs are slower in every evolved case, with exact final state and measured diagnostic hashes across all 30 ordinary observations and six separate stage processes. Normal 4M discovery wall increases **38.087→41.440 ms**; dense-initial 4M increases **26.209→38.484 ms**. Their Jacobi medians remain approximately 74–76 ms. This independent ordinary headless result makes a general retention claim untenable even though the original short cases improve. Changing another guard after these results would be another unqualified tuning exercise; it was not attempted.

**Inference:** adjacent owner stores help some tiled lattice workloads but trade away spatial read locality in a geometry/order-dependent way. This explains both signs plausibly; no hardware cache or throughput counters prove that mechanism. **Measured fact:** the complete-step regressions are reproducible in the five observed pairs. The rejection does not depend on proving the cache mechanism.

## Actual interactive viewer

The real worker/event-loop/render path was instrumented in isolated source exports, identically for control/trial, without adding production feature requirements. V3 uses one shared monotonic clock for step start, acceptance, publication under the SharedRun mutex, viewer acquisition and successful host present return. The audit enforces their ordering for every measured frame. Earlier v2 epoch-derived age records failed this check; they are retained as superseded instrumentation evidence and excluded from conclusions.

Final inputs include normal and dense-initial at all five sizes and meaningful sparse separated clusters at 262K/4M. Normal lattice spacing is 0.05 m; dense-initial is two coincident half-size groups at binary-exact 0.0625 m spacing, explicitly admitted by the scene, so “dense” describes the initial condition rather than a guaranteed late density. Sparse uses eight widely separated clusters and a large domain. Fixed dt=1/480 s, eight iterations, zero acceleration, no planes, disabled viscosity/vorticity, fixed blue #2b9fd9, deterministic initial fit camera, display radius spacing/2 (~0.025 m normal/sparse; 0.03125 m dense-initial), impostor renderer. Camera fit is applied before worker start in both profiling exports to prevent scheduling-dependent fit states. The requested renderer is Impostor, with its existing automatic indexed fallback preserved. In primary windows dense 65K and 262K use indexed fallback for every frame in both sources; dense 1M control has 11/1,220 fallback frames and the trial has zero. All other primary windows, including 4M graphics probes, remain impostors. The detailed tables report actual fallback counts, rather than inferring execution from the selected renderer name.

One alternating source pair per scene was practical; source order alternates by case. Small runs last 45 s with fixed 10≤t<40 s windows; ≥2M runs last 90 s with 15≤t<80 s windows. Pipelines and startup are excluded. Frame quantiles retain all samples in those windows, not best bursts. The independent accepted-observation log measures production rate separately from consumed publications. Across comparison, GPU and resource modes, **38 complete fixed windows** pass audit.

**Visible displayed FPS is unmeasured.** The following rate is successful host present calls/s. FIFO/compositor behaviour means it can exceed refresh and cannot prove a visible scanout count. Frame intervals, age and step-start latency likewise end at present return, not photon emission. Present/VSync wait cannot be fully separated from compositor scheduling on this backend; host acquire/present and between-redraw intervals are reported, without converting 16 ms pacing into GPU cost.

| Scene | Accepted steps/s C→T | Present calls/s C→T | Frame p50/p95/p99/worst C | Frame p50/p95/p99/worst T |
| --- | --- | --- | --- | --- |
| normal 65,536 | 232.82→230.60 | 62.07→62.07 | 16.14 / 16.95 / 17.43 / 18.62 | 16.12 / 17.03 / 17.50 / 18.71 |
| normal 262,144 | 73.81→70.52 | 62.04→62.04 | 16.12 / 16.81 / 17.38 / 21.01 | 16.11 / 16.87 / 17.34 / 23.04 |
| normal 1,048,576 | 15.56→14.15 | 23.38→41.81 | 43.28 / 46.97 / 48.64 / 56.30 | 23.36 / 26.09 / 27.17 / 32.04 |
| normal 2,097,152 | 7.97→7.53 | 12.54→12.65 | 81.30 / 84.59 / 94.41 / 106.27 | 80.25 / 84.29 / 93.27 / 112.91 |
| normal 4,194,304 | 4.24→4.07 | 6.49→6.40 | 156.87 / 164.74 / 175.66 / 216.66 | 158.50 / 166.49 / 192.27 / 219.86 |
| dense 65,536 | 228.79→245.29 | 62.09→62.07 | 16.13 / 16.91 / 17.71 / 19.38 | 16.11 / 16.82 / 17.29 / 18.39 |
| dense 262,144 | 61.82→61.80 | 61.82→61.80 | 16.11 / 16.87 / 17.96 / 20.24 | 16.11 / 16.93 / 17.74 / 20.62 |
| dense 1,048,576 | 16.56→16.39 | 40.70→41.42 | 23.66 / 26.62 / 35.29 / 69.81 | 23.59 / 26.47 / 27.37 / 33.90 |
| dense 2,097,152 | 9.08→8.88 | 12.44→12.44 | 81.62 / 85.16 / 95.17 / 107.43 | 81.96 / 84.82 / 98.53 / 106.48 |
| dense 4,194,304 | 4.58→4.37 | 6.40→6.37 | 157.16 / 172.89 / 192.05 / 209.03 | 157.90 / 180.33 / 202.47 / 222.94 |
| sparse 262,144 | 62.69→62.59 | 62.09→62.09 | 16.11 / 17.02 / 17.88 / 21.72 | 16.09 / 17.00 / 17.55 / 22.93 |
| sparse 4,194,304 | 3.84→3.84 | 6.52→6.58 | 156.28 / 161.36 / 186.10 / 200.60 | 155.19 / 160.77 / 166.38 / 185.89 |

Full produced/consumed rates, coalesced/reused counts, observation-age quantiles and per-frame CPU distributions are in the detailed tables. At normal 4M the control produces/consumes **4.224/4.224 observations/s**, reuses **147 of 422 frames**, coalesces zero in the window, and has no surface skips. The trial produces/consumes **4.074/4.074**, reuses **151** frames and coalesces zero. At 65K normal the control accepts 232.82 steps/s but consumes 62.07 observations/s, coalescing **5,120** publications. There is no queue loss hidden as solver throughput; the single latest slot intentionally exposes only the newest publication.

Normal 4M accepted-state age at host present return has median **330.24→342.18 ms**, while step-start→present-return median is **500.04→520.51 ms**. Control publication→acquisition median is 116.85 ms; clone/acceptance→publication median ~66 ms. These are per-frame observations which may reuse a state; they must not be combined with unrelated per-produced-step medians as a synthetic latency.

| Normal 4M interval / payload | Control | Trial | Meaning |
| --- | --- | --- | --- |
| Worker solver | 172.726 ms | 180.620 ms | Per produced observation, CPU wall |
| Owned snapshot clone | 66.908 ms | 67.494 ms | Per produced observation, CPU wall |
| Whole redraw | 144.151 ms | 146.149 ms | CPU wall, per presented frame |
| Camera-relative centres/colour packing | 75.037 ms | 75.798 ms | CPU wall, per presented frame |
| Float→byte encoding | 39.085 ms | 40.405 ms | CPU wall, per presented frame |
| Buffer construction API | 6.470 ms | 6.475 ms | CPU wall, per presented frame |
| Queue submit API | 0.738 ms | 0.784 ms | CPU wall, per presented frame |
| Surface acquire | 0.005 ms | 0.005 ms | CPU wall, per presented frame |
| Host present call | 2.335 ms | 2.325 ms | CPU wall, per presented frame |
| Overlay preparation | 0.536 ms | 0.573 ms | CPU wall, per presented frame |
| Device/error polling | 0.004 ms | 0.005 ms | CPU wall, per presented frame |
| Graphics API payload/frame | 69,315,308 bytes | 69,315,368 bytes | Median, includes overlay and uniform |

Centres contribute exactly 16N = **67,108,864 bytes/frame** at 4M; overlay text varies with live counters. Every measured frame creates three vertex buffers; capacities are logged. The “upload” wrapper includes CPU byte encoding, buffer API and surrounding work; it is not a DMA measurement. The actual buffer API median (~6.47 ms) is substantially smaller than the wrapper (~52.34 ms control). Storage reuse alone is not established as the explanation for all ~75 ms of centre conversion or ~39 ms of byte encoding.

TIMESTAMP_QUERY is explicitly supported on this adapter. Separate profiling runs request it, bracket scene/overlay passes, read timestamp **deltas**, and synchronously poll/read results. This perturbs pacing and does not alter production requirements or primary viewer rates. Normal 4M scene medians are **4.540→4.471 ms**, dense-initial 4M **4.753→4.789 ms**, with overlay about **0.014 ms**. Normal 65K scene ~0.100 ms. These are graphics timestamp elapsed intervals under compute contention and may include preemption, not queue.submit CPU durations. No per-particle/boundary split is asserted; boundaries are empty in these scenes.

**Inference:** small scenes are predominantly scheduler/compositor constrained, while large scenes have a mixed worker/CPU-presentation path. On this backend the large per-frame CPU preparation is much larger than measured scene-pass execution or surface-call cost; snapshot cloning materially lengthens worker cadence. The solver, clone and renderer overlap on different threads/devices/queues, so their costs cannot be summed. The normal 1M pair has large CPU timing variability (packing ~18.96→10.44 ms; encoding ~10.20→3.09 ms) and more present calls despite lower accepted-step rate. This is not a credible standalone CUDA-caused viewer speedup. The equal-state headless follow-up provides stronger evidence of the solver generality regression. No complete-frame benefit is claimed for the rejected trial.

All sizes through 4M render successfully within resources, but ~6–7 host present calls/s and ~4 accepted steps/s at that size do not establish real-time fluid simulation. Actual scanout rate, an unconstrained production viewer run and causal contention attribution remain unestablished.

## Headless, offscreen and resources

The ordinary step harness avoids observation clones, graphics and workflow output. Complete headless CLI also records diagnostics, portable input and final/checkpoint snapshots outside solver clocks; it was traced but no comparative CLI throughput claim is made. Viewer rate must not be inferred from solver medians.

A separate ordinary-control offscreen compile of the normal 65K scene at 960×540 produced two frames successfully. Its manifest's export-entry→before-manifest boundary is **1.034 s**, including setup 0.573 s, solver steps 0.00593 s, snapshot capture 0.00109 s, frame particle copies 0.00302 s, graphics/readback 0.05987 s, output wait 0.05226 s, publication 0.13030 s and progress 0.20712 s. The PNG worker records 0.03154 s encoding and 0.02060 s hashing; these overlap export work and must not be added to the wall total. The offscreen default indexed renderer differs from the live impostor configuration. This short startup-inclusive probe establishes mode separation, not steady-state export dominance, a comparative speedup or performance at 4M. Its exact executed command and manifest are retained.

Allocation instrumentation is separate from timing. The selected scheduling change adds no capacity or transfer. At measured 4M steps both sources show the identical six Rust allocation/free events (three each), largest single allocation 1 MiB; the retained accepted-state buffers are reused. Rust live requested heap is about 369.10 MB, peak 371.20 MB; the two-byte command-path length difference is recorded rather than treated as a regression. This accounting excludes C++/Driver allocations and does not equal RSS.

| 4M benchmark case | Explicit final CUDA slot bytes | Requested old/new overlap peak bytes | Solver sampled whole-device peak MiB C/T | Solver RSS KiB C/T |
| --- | --- | --- | --- | --- |
| normal | 984,063,456 | 1,021,965,528 | 3814 / 3814 | 465992 / 465996 |
| dense | 1,997,654,108 | 2,033,426,172 | 4778 / 4778 | 465988 / 465800 |
| sparse | 687,865,896 | 687,865,936 | 3528 / 3528 | 465792 / 465612 |

Explicit final slot totals exclude the separate 40-byte diagnostic allocation. Replacement peaks describe requested overlapping allocations, not allocator/Driver residency. Sampled whole-device peaks include a 2708 MiB baseline and other desktop activity; the requested 20 ms sampler can miss transients. Candidate/control requested-allocation event sequences and final hashes match exactly.

Separate 4M viewer resource runs show normal RSS 1,345,212/1,345,444 KiB and sampled GPU peaks 3749/3747 MiB; dense RSS 1,374,048/1,373,912 KiB and GPU 4799/4799 MiB. Sparse sampled GPU peaks differ 4535/4185 MiB without a capacity-policy change: these short process-lifetime samples of evolving scenes are not evidence of a memory saving caused by scheduling. Full-viewer Rust allocator/free counts were not traced; the actual per-frame vertex-buffer calls and requested capacities were instrumented, and the scheduling change leaves allocation code identical. Whole-process CPU utilisation is ~167–177% in resource viewer runs (100% = one core). Whole-device sampled GPU utilisation medians are ~53–55%; compute/graphics are not separated, and no saturation diagnosis follows. All raw memory/utilisation samples remain distinct from timing and explicit allocator records. The trial introduces no unbounded retention policy.

## Behaviour and verification

The rejected prototype includes two focused private CUDA tests: interleaved isolated/dense rows with 1,025 and 262,145 owners, 32/64/128/256 blocks, compact/sorted and CSR/tiled against independent CPU rows; and large corrupted-offset rejection verifying lowest identity and exact rebuild/retry. A single-owner final tile exercises tail lanes. Existing zero/one/coincident/boundary/large-coordinate, cancellation, snapshot independence, projection and effects tests remain unchanged. No API, shader, host accepted-state or native ownership code changed.

Final logs establish:

- Strict `cargo fmt --check` and Clippy with cuda,viewer, all targets and `-D warnings` pass.
- CUDA library tests, including retained compact-grid and accepted-state suites: **52 passed** under automatic grid and **52 passed** under forced sorted fallback.
- Public CUDA boundary/execution tests: **2+8 passed under each policy**, including all cancellation polls, rollback, diagnostic precedence and exact retry.
- Full existing cuda,viewer suite: **397 passed, 84 ignored across 40 result groups**, including two compile-fail doctests. CUDA hardware tests ignored in that default sweep were run explicitly above; other optional graphics/encoder tests were not all opted in.
- Native Driver lifecycle/failure-injection tests pass; host ASan/UBSan with leak checking pass.
- Compute Sanitizer memcheck, synccheck and racecheck each pass four focused hardware cases: mixed large rows/tail, large rejected fill/retry, spatial-schedule/error-priority and compact-grid fill-error selection. Twelve runs report zero errors; racecheck reports zero hazards/warnings.

Tests do not establish real physical device loss or memory exhaustion recovery. No graphics production change occurred, so a new image-equivalence campaign was not used to excuse a visual change; shader source hashes are identical. No cross-GPU pixel identity is claimed. Rejected experimental code/tests are retained only as evidence, not installed in production. Failed unrestricted performance and superseded instrumentation results are retained with their scope labelled; final passing evidence is not inferred from an earlier source version.

## Evidence interpretation and remaining scope

**Measured fact:** current large normal/dense wall costs include substantial Jacobi and discovery work; fill is serial before row sorting/Jacobi. The local schedule changes reduce short-workload fill duration and complete accepted-step latency. Exact state/diagnostic hashes and relevant correctness/failure tests pass. The same trial consistently worsens ordinary complete steps on the equally evolved viewer scene inputs, and no reproducible complete-frame gain is established. Production and unrelated tracked edits remain unchanged.

**Inference:** the optimisation exchanges locality properties whose value depends on particle ordering/geometry. Large viewer performance on this configuration is mixed solver/clone/CPU preparation, with graphics pass execution a smaller measured component. The evidence supports prioritising CPU render preparation/encoding for a future investigation; it does not yet prove which local storage/upload change would improve complete frames.

**Unestablished:** other GPUs, graphics backends, displays/resolutions/refresh rates; visible scanout FPS and photon latency; unconstrained production viewer throughput; long-duration physical behaviour; real device loss, VRAM or physical-memory exhaustion; complete comparative CLI/export throughput; cross-device image equivalence; hardware cache/bandwidth/occupancy mechanisms; and statistical significance. The final decision is **Reject** because exact correctness and a useful short benchmark speedup are insufficient when representative evolved complete-step behaviour regresses.
