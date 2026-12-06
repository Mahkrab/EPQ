# Spatial CUDA working layout

**Retain the automatic spatial layout for compact grids at 32,000 particles and above.**
It implements the first recommendation in the [architecture review](/docs/project/development/milestones/05/performance-cuda-architecture-review.md): working positions, numerical owner lanes and tiled neighbour storage share a spatial permutation. Stable identities, complete membership, floating-point summation order, numerical work and accepted snapshots are preserved.

On the primary RTX 4070, five alternating pairs improve complete evolved steps by **1.564x at 110,592 particles, 1.168x at 1,048,576 and 1.191x at 4,194,304**. The complete three-second large-impact solver comparison improves by **1.301x**. Small and initial-lattice regressions remain below; this is not a universal acceleration or a real-time/quality qualification.

The [evidence package](/docs/project/development/milestones/05/assets/spatial-layout-v1/README.md) owns raw observations, identities, earlier prototypes, test logs and reproduction inputs. Its [prospective protocol](/docs/project/development/milestones/05/assets/spatial-layout-v1/protocol.md) records the refinements before their respective collections. Assessment follows the [retention policy](/docs/project/development/milestones/05/performance-assessment.md).

## Implementation and numerical boundary

The existing GPU index supplies a permutation. Operation 33 gathers predicted working positions and constructs its inverse; accepted vectors are untouched. Spatial count/fill reads candidate positions directly at their cell-range slots. Logical CSR offsets and errors remain identity-indexed, while physical tiles group nearby owners. Parallel warp maxima form tile lengths before their checked integer prefix.

The original row sort first orders members by stable identity. Operation 37 translates those members to physical slots **without changing their sequence**, recording how many precede the owner. Pressure passes then read physical slots directly, inserting self at that recorded position. The lower-identity squared-gradient prefix, owner norm and upper-identity suffix retain their original additions and checks. Diagnostics map numerical owners back to stable identities; discovery already names identities and must not map them again.

Operation 34 restores identity-ordered working positions before velocity reconstruction, optional effects, host readback and acceptance. Native acceptance rejects a still-permuted working state. Cancellation/retry predicts from unchanged accepted buffers before rebuilding maps. Completion failures retain context poisoning and ownership; allocation exhaustion remains recoverable without partial acceptance. No neighbour cap, changed timestep, reduced iteration count, approximate arithmetic or host-observation relaxation is introduced.

`MAELSTROM_CUDA_PARTICLE_LAYOUT=identity` selects the original layout; `spatial` forces the new layout for qualification. Unset/`auto` uses spatial layout only for admitted compact grids at N >= 32,000, reusing the existing tiled-row boundary. Small inputs and sparse fallback retain identity layout. Scratch is allocated lazily after admission. The [standalone maintenance guide](/Maelstrom/docs/spatial-layout.md) explains private ABI/storage and test commands.

## Source, environment and method

The independent control is clean Maelstrom `04f52fb8c7c57a3f28d87b6a5785a751da29a3c5`, production fingerprint `d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662`. Delivered production is the uncommitted working tree with fingerprint `e18cd2a8559df4fc97fa0f23503da8114edbe6922f3e2c0525e012d251163345`. The source fingerprint excludes tests/docs; the subsequent oracle-padding repair changes only its test fixture. Source archives and per-file hashes retain that distinction.

Control executables were reused from independently verified exports. Candidate variants have separate source exports and Cargo targets. Before final sampling, each ordinary executable was checked for its complete corresponding production PTX. Candidate PTX SHA-256 is `9b7a943ec6492b5e80b3eb3941082a742ede3ced286f61a0c956c5f4de483f71`. Executable hashes are in [identities.json](/docs/project/development/milestones/05/assets/spatial-layout-v1/identities.json). Neither the installed application nor Git checkpoints/gitlink were changed.

All GPU work used primary `ssh pc`: Ryzen 9 7900X, RTX 4070 with 12,282 MiB reported VRAM, driver 610.88, WSL2, CUDA 13.3.73, Rust 1.96.0 and release compute_89. Precise flags remain `--fmad=false --ftz=false --prec-div=true --prec-sqrt=true -O3`. Block size is 128. No clock, driver, counter-permission or system setting changed.

Final ordinary sampling ran sequentially without concurrent builds, tests or GPU probes. Each case has five alternating independent-source pairs, reversing order each pair, five untimed accepted warm-up steps and twelve measured complete steps. Every requested sample is retained. Timers include normal validation, transfers, submissions, waits, cancellation boundaries and acceptance; setup, evolution prefix, final hashing, rendering and output are separate. Results are descriptive, not significance tests. Source timing and profiler timing are not pooled.

## Complete evolved-step results

New falling-block simulations use the experimental policy: 240 Hz, eight iterations, correction 0.25, relaxation scale 20, spacing 0.02 m, support 0.04 m and disabled optional effects. Inputs are retained. The 8K/32K/110,592 cases evolve 600 steps; 1M/4M evolve 123, then all run five warm-ups and twelve timed steps. These windows do not establish long-term capacity.

Times are medians of five process medians. Speedup is the median of five within-pair control/candidate ratios, which can differ from the ratio of displayed medians.

| Particles | Control ms | Automatic layout ms | Paired speedup | Paired range | Slower pairs |
|---:|---:|---:|---:|---:|---:|
| 8,000 | 1.593802 | 1.647033 | 0.968717x | 0.950162-0.990906x | 5/5 |
| 32,000 | 2.655912 | 2.530157 | 1.037069x | 1.000719-1.051752x | 0/5 |
| 110,592 | 9.783665 | 6.267732 | 1.563812x | 1.550230-1.573284x | 0/5 |
| 1,048,576 | 68.564715 | 58.789378 | 1.168186x | 1.163796-1.170261x | 0/5 |
| 4,194,304 | 292.251679 | 246.314661 | 1.191067x | 1.181733-1.192745x | 0/5 |

All 170 final lattice/scene probe observations match their paired final-state and diagnostic hashes exactly. Repeated hashes within each case also match. This is regression evidence; the physical limitations of the unchanged trajectories remain.

### Initial-lattice and sparse trade-offs

The twelve separate lattice cases use refinement four, 480 Hz, eight iterations, no planes and support 0.1 m, with spacings 0.05/0.035/0.4 m for normal/dense/sparse. They are not the evolved scene workloads above. Complete paired speedups are:

| Particles | Normal | Dense | Sparse automatic fallback |
|---:|---:|---:|---:|
| 65,536 | 0.945185x | 0.986688x | 1.008742x |
| 262,144 | 1.079260x | 1.115961x | 0.999002x |
| 1,048,576 | 0.985104x | 1.137289x | 1.006235x |
| 4,194,304 | 1.029903x | 1.148146x | 0.993772x |

The regular 65K/1M and dense 65K cases regress in every pair. Sparse fallback has mixed small changes; no sparse acceleration is claimed. The 4M sparse paired median is about 0.6% slower. The small evolved scene also regresses about 3.1% despite retaining identity layout. Its exclusive cause was not isolated; using the original layout does not make the compiled candidate identical to the old executable. All process medians, ratios and ranges remain in the [lattice summary](/docs/project/development/milestones/05/assets/spatial-layout-v1/final-lattice-summary.json).

### Whole three-second application run

Three additional alternating CLI pairs run built-in `large-impact` for 720 experimental steps, unpaced, without checkpoint audits. Process clocks include construction, retained run data, JSON output/publication and teardown. They do not include rendering.

| Boundary | Control median s | Candidate median s | Median paired speedup |
|---|---:|---:|---:|
| Solver | 5.572696 | 4.282195 | 1.301364x |
| Complete CLI | 6.927109 | 5.777132 | 1.216457x |

All three candidate runs improve both boundaries. Final snapshots and all 720 diagnostics match, including **654 CFL-warning steps**. The solver advances about 0.701 simulated seconds per wall second, so this workload still falls below real time before output/rendering. Earlier review totals came from a separate measurement block and are not used as these controls. See the [CLI observations](/docs/project/development/milestones/05/assets/spatial-layout-v1/cli-summary.json).

## Device attribution and resources

Separate ordinary-source Nsight Systems captures cover all 617 steps of the 110,592-particle scene probe. Every launch name/order was reconciled with source; the final twelve steps supply these mean aggregate kernel milliseconds:

| Device work | Control | Automatic layout |
|---|---:|---:|
| Neighbour count | 1.688975 | 0.503161 |
| Neighbour fill | 1.970691 | 0.550673 |
| Identity row sort | 0.242886 | 0.245117 |
| Density/lambda computation, eight passes | 1.994748 | 1.415697 |
| Correction, eight passes | 2.151528 | 1.548678 |
| Gather + scatter positions | — | 0.030766 |
| Physical member conversion | — | 0.052919 |
| All kernels | 8.287206 | 4.702417 |
| Launches per step | 64 | 68 |

Small publication/projection passes become slower and remain in the total. Separate host stage means put discovery at 4.160 -> 1.604 ms and Jacobi at 4.444 -> 3.344 ms. These are diagnostic processes, not extra primary samples. Host waits overlap device execution and must not be added as another cost.

This supports improved discovery and repeated numerical access as the mechanism. Cache traffic, bandwidth and achieved occupancy remain unmeasured; no exclusive bandwidth/cache explanation is claimed. Solver resource records change from 59 to 56 registers/thread, with zero reported local/shared bytes in both; that change was not isolated as a cause. [Timeline analysis](/docs/project/development/milestones/05/assets/spatial-layout-v1/timeline-analysis.json) and analytical trace rows retain the evidence.

Fixed layout scratch is 24N bytes: **96 MiB at 4,194,304 particles**. Tiled padding and geometric reservation can change too. Separate 20 ms whole-device sampling of the evolved 4M case has a 1,002 MiB initial baseline for both variants and peaks **3,336 -> 3,448 MiB**, an observed 112 MiB increase. These are sampled absolute device values, not process maxima; brief growth transients may be missed. No VRAM exhaustion or actual device loss was induced.

## Qualification, rejected versions and decision

- Primary PC: 56 CUDA library checks, ten public CUDA boundary/execution tests with spatial layout forced, native injected-driver ASan/UBSan, and strict release CUDA Clippy passed.
- Hardware fixtures cover both indices, supported block sizes, empty/partial tiles, >256-member rows, independently decoded membership/self insertion, exact multi-step states with effects, original-particle error priority and cancellation/retry.
- Compute Sanitizer memcheck passed the layout tests; racecheck and synccheck passed the membership oracle. Initcheck passed the corrected oracle and the full multi-step effects comparison, with zero errors/hazards in the relevant logs.
- Local release viewer-enabled suite: 392 passed, 25 existing ignored graphics/resource checks. The three parent evidence-reader tests passed, including altered state/diagnostics/work/source and incomplete/failed samples. Formatting and whitespace checks passed.

The first initcheck run reported 6,462 host-copy initialization errors because the oracle bulk-downloaded intentionally unwritten neighbour padding. The fixture now initializes its reserved padding with UINT_MAX before discovery, preserving every logical-member assertion and detecting unwritten members. Production does not initialize or read that padding. The original failure and successful reruns remain in the evidence. No sanitizer option was disabled. A separate resource collector filename collision occurred before its memory workload started; completed traces were retained and only unfinished probes were collected separately.

The initial indirect-layout implementation was exact on the finite screens but slower in every lattice and evolved case. Translating members once removed its repeated inverse-map load; reading discovery candidates directly from gathered cell ranges supplied the next improvement. Their separate source snapshots and all observations remain. Code review also found the need to distinguish identity-named discovery errors from physical numerical owners; a dedicated overflow counterexample now verifies original-particle priority. Earlier prototype tests do not qualify the final failure path retrospectively.

**Retain** the automatic policy and reversible selector. Consistent complete-path improvements in representative evolved medium/large scenes, supporting device attribution and exact behaviour justify the added maps and scratch. Small/initial-lattice regressions and extra VRAM are explicit costs. The 32K/grid policy is a measured implementation choice on one PC, not a universal crossover or an accuracy improvement. Other GPUs, live viewer throughput, displayed FPS, long-duration capacity and final fluid-quality qualification remain unmeasured. No scientific requirement, historical result, Git checkpoint, installed binary or parent gitlink was changed.
