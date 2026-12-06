# Maelstrom performance review, 15 November 2026

Maelstrom's remaining performance gap is primarily a combination of an identity-ordered particle/neighbour architecture and substantial repeated pressure work. Current profiling does not support a single catastrophic CUDA launch, validation, FP64 or allocation mistake. Important former bottlenecks have already been removed. The largest remaining opportunities require more than another isolated expression-level optimisation.

This is an investigation and ranked proposal. The review itself changed no production implementation, numerical contract, Git history or existing evidence. Its subsequently requested [first optimisation](/docs/project/development/milestones/05/performance-spatial-layout.md) has a separate implementation and assessment record.
The [second optimisation](/docs/project/development/milestones/05/performance-multiplier-accumulation.md)
is implemented as a versioned, opt-in multiplier reduction policy, with separate numerical and performance evidence.

## Scope and identities

- EPQ HEAD: `97ac1849ff4934ca30265371f3a686fb666c854d`; existing dirty parent files were preserved.
- Maelstrom HEAD: `04f52fb8c7c57a3f28d87b6a5785a751da29a3c5`, clean before and after this review. Its latest commit adds neighbour-pipeline verification; production includes compact binning and accepted-state host-storage reuse.
- Production fingerprint, recomputed with build.rs's Rust Path component ordering: `d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662`.
- Existing isolated primary-PC executable: `~/.local/share/maelstrom-experiments/neighbour-pipeline-20261115/target/release/maelstrom`, SHA-256 `cb688893d53ce22072116d1c61abca8d4129ff84b1079655cb2abd010a8da32b`. Both its production fingerprint and complete standalone production PTX were verified in its bytes.
- Step benchmark SHA-256: `34f14055ac6a79dd79122d7bfe435176f9d423521792c047ac5bd57f747da656`. Its output reports the same production fingerprint.
- Hardware: primary `ssh pc`, Ryzen 9 7900X / RTX 4070, 12,282 MiB reported VRAM, WSL2, NVIDIA driver 610.88; retained export uses CUDA 13.3.73 and precise compute_89 release arithmetic.

## Fresh measurements

All invocations start new simulations. They do not load saved observations or continue an earlier solver. GPU workloads ran sequentially. These are fresh diagnostic runs, not a replicated candidate/control speedup campaign.

The current built-in `large-impact` scene, 110,592 particles, experimental preset, 240 Hz, eight iterations, correction 0.25, relaxation scale 20, spacing 0.02 m and support 0.04 m completed 720 steps. Three nominal simulated seconds took **6.068764222 solver seconds**, or **0.494335 simulated seconds per solver second**. A separate stage-profile run took 6.074954477 solver seconds. Final snapshot and every per-step diagnostic matched between the runs. Both reported **654 CFL-warning steps**. This is completion and regression evidence, not satisfactory fluid-quality qualification.

Mean per-step wall milliseconds from the separate stage-profile run:

| Stage | Whole three seconds | Final second, steps 481-720 |
|---|---:|---:|
| Validation and acceleration | 0.203910 | 0.194342 |
| Prediction | 0.036757 | 0.036314 |
| Neighbour discovery | 3.168788 | 4.318825 |
| Jacobi | 4.027402 | 4.619918 |
| Projection | 0.378143 | 0.379046 |
| Acceptance | 0.622325 | 0.619241 |
| Complete step | 8.437437 | 10.167798 |

These are mean partitions of the same instrumented steps. They include relevant waits and validation; they are not kernel-only times. Discovery plus Jacobi accounts for **87.91%** of late step wall time. The ordinary run's early/late median step changes from 5.515109 ms over steps 1-120 to 10.204548 ms over steps 481-720. Startup affects the first interval's mean; the mature slowdown is also visible in its median. The cause of that growth has not been isolated into neighbour population, locality and instruction costs.

An ordinary 1,048,576-particle unbounded normal-lattice probe had median **38.836018 ms** over twelve steps after five warm-ups. A separately instrumented 4,194,304-particle probe had median **165.587681 ms**. These probes use refinement four, **480 Hz**, eight iterations, support 0.1 m, no planes and disabled effects; they do not establish mature application performance or the cost of the 240 Hz product preset. The separate 4M stage medians were 60.645095 ms discovery, 66.016545 ms Jacobi and 27.121779 ms acceptance. Do not add medians as a reconstructed total.

Nsight Systems 2026.1.3 traced the ordinary-source 1M probe. All seventeen timesteps, including warm-up, have the source-prescribed 64-launch sequence. Over twelve warmed steps, mean aggregate device execution was approximately:

| Work | Device ms/step |
|---|---:|
| Compact grid, six kernels | 0.2724 |
| Neighbour count | 3.3135 |
| Neighbour prefixes including tiled offsets | 0.5617 |
| Neighbour fill | 6.2144 |
| Identity row sort | 2.1998 |
| Density/lambda computation, eight kernels | 6.9628 |
| Lambda publication, eight kernels | 0.3651 |
| Correction, eight kernels | 8.8011 |

Median total kernel time was 29.324301 ms and gaps within the first-to-last kernel span were 1.258119 ms. Steady inter-step windows had 64 launch calls taking about **0.258 ms aggregate CPU API time**, 21 waits taking about **30.160 ms**, and five synchronous D2H calls taking about 2.334 ms. These intervals overlap GPU execution. Wait time is predominantly waiting for numerical work, not a separate 30 ms overhead to remove. Setup/context creation is excluded from the steady attribution.

Nsight Compute 2026.2.1 was attempted and returned **ERR_NVGPUCTRPERM**. No performance counters were collected or system permissions changed. Cache behaviour, achieved occupancy, bandwidth saturation and dominant stall reasons remain unmeasured.

An offline precise sm_89 cubin built from current source reports **59 solver registers, zero spill stores/loads, and a 16-byte stack frame**. The actual Nsight kernel resource record reports zero local memory per thread. Offline SASS is retained; it is not a dump of the production PTX JIT or dynamic instruction counts. These observations do not establish a register-spill bottleneck.

## What the external source actually does

Fluids v5 source was inspected at upstream HEAD `4b053d62f0f7004a34a48f801e60dc80fa3eff3a`. `countingSortFull` reorders positions, velocities, evaluated velocities, forces and other attributes into cell order. Pressure and force kernels traverse contiguous cell ranges directly. `Particles::Run` executes insertion, prefix, counting sort, pressure, force and advancement; it does not execute eight PBF constraint iterations. Pressure is derived through a stiffness relation and advancement contains acceleration/velocity limits. Its high particle throughput cannot establish equal incompressibility or equivalent quality to Maelstrom. Its spatial layout remains a valuable design reference.

Sources: [particles.cu](https://github.com/ramakarl/fluids3/blob/4b053d62f0f7004a34a48f801e60dc80fa3eff3a/fluids5.0/src/particles.cu), [particles.cpp](https://github.com/ramakarl/fluids3/blob/4b053d62f0f7004a34a48f801e60dc80fa3eff3a/fluids5.0/src/particles.cpp).

SPlisHSPlasH source was inspected at HEAD `dba6b26b9387ab6bdd187d6df0a7c9d490d03500`. Its PBF solver is CPU/OpenMP, uses a density-residual stopping condition with minimum/maximum iterations, clamps negative density constraint to zero and skips gradient work for zero constraint. Simulation periodically Z-sorts particle fields and can adapt timestep from velocity/acceleration and optionally pressure iteration count. DFSPH has separate pressure and divergence solves and enabled warmstarts. These are separate numerical choices, not free substitutions preserving Maelstrom's signed constraint and fixed schedule. Selecting cuNSearch accelerates neighbourhood search; it does not make these pressure loops CUDA.

Sources: [PBF](https://github.com/InteractiveComputerGraphics/SPlisHSPlasH/blob/dba6b26b9387ab6bdd187d6df0a7c9d490d03500/SPlisHSPlasH/PBF/TimeStepPBF.cpp), [Simulation](https://github.com/InteractiveComputerGraphics/SPlisHSPlasH/blob/dba6b26b9387ab6bdd187d6df0a7c9d490d03500/SPlisHSPlasH/Simulation.cpp), [DFSPH](https://github.com/InteractiveComputerGraphics/SPlisHSPlasH/blob/dba6b26b9387ab6bdd187d6df0a7c9d490d03500/SPlisHSPlasH/DFSPH/TimeStepDFSPH.cpp), [DFSPH header](https://github.com/InteractiveComputerGraphics/SPlisHSPlasH/blob/dba6b26b9387ab6bdd187d6df0a7c9d490d03500/SPlisHSPlasH/DFSPH/TimeStepDFSPH.h), [search selection](https://github.com/InteractiveComputerGraphics/SPlisHSPlasH/blob/dba6b26b9387ab6bdd187d6df0a7c9d490d03500/CMake/NeighborhoodSearch.cmake).

A material comparison caveat: the cuNSearch revision pinned by this SPlisHSPlasH checkout, `aba3da18cb4f45cd05d729465d1725891ffc33da`, defines **CUDA_MAX_NEIGHBORS 70** and returns when the count/fill reaches that limit. The currently inspected cuNSearch HEAD has the same default. Maelstrom preserves complete rows. Benchmarks must identify whether this cap binds before treating neighbour-search work as equivalent; silently applying the cap to Maelstrom would change physics.

Sources: [pinned limit](https://github.com/InteractiveComputerGraphics/cuNSearch/blob/aba3da18cb4f45cd05d729465d1725891ffc33da/src/cuNSearchKernels.cuh#L6), [pinned kernels](https://github.com/InteractiveComputerGraphics/cuNSearch/blob/aba3da18cb4f45cd05d729465d1725891ffc33da/src/cuNSearchKernels.cu).

The existing EPQ cross-solver campaign actually measured Maelstrom faster than SPlisHSPlasH CPU PBF and water-sim2 CUDA on its workloads. That does not prove comparable quality or best-in-class performance. No new Fluids throughput comparison or SPlisHSPlasH GPU-search benchmark was run in this review.

## Ordered improvements

1. **Give CUDA particle attributes, numerical scheduling and neighbour tiles a coherent spatial layout.** Current binning reorders indices; numerical stages still own identity-order lanes and gather identity-indexed attributes. Physically reorder hot state and schedule nearby owners together, carrying stable IDs and inverse mappings for observations. First test preserving stable-ID row sums. A broader stable spatial reduction order could remove row identity sorting and improve gathers, but requires a versioned numerical policy. Stable identity and repeatability do not intrinsically require ascending-ID floating-point sums. Atomic scatter alone does not provide deterministic within-cell order; use an explicit deterministic key/tie policy if that is required. This is the strongest structural hypothesis, not a measured speedup. A component SoA conversion without spatial reordering is a different experiment and previously regressed.

2. **Simplify the multiplier accumulation and its exact-error bookkeeping in a separate numerical policy.** `native/solver.cu:151-210` accumulates lower-identity gradient norms, inserts the owner's norm, then revisits the upper-identity suffix. This preserves ordered additions and exact error precedence. Accumulating all neighbour norms during the first density/gradient traversal, then adding the owner term, eliminates the half-row suffix on average across symmetric rows: approximately 2.5 to 2 logical row visits per iteration including correction. That is a **20% logical traversal reduction**, not a 20% solver speedup. It changes rounding; use the existing exact path as a control and qualify scientific outputs separately. The speculative result/publication pass exists largely to preserve global diagnostic priority and should be reconsidered with that policy.

3. **Reduce necessary pressure work through a measured quality/performance policy.** The application experimental preset is already 240 Hz x 8 = 1,920 Jacobi iterations per simulated second; reference is 480 x 8 = 3,840. The three-pass paper preset is already implemented and failed important large-impact quality checks. Introduce bounded convergence-aware work only with both density-tail and correction/displacement safeguards, then assess timestep adaptivity separately. A previous fixed-trajectory oracle offered only 7.8% large-case iteration saving when its correction safeguard was included, versus a misleadingly large saving using density alone. Mean density alone is not adequate. Address missing boundary-density support, coincident-pair behaviour and stale support membership when diagnosing why lower-work settings fail. These changes alter the numerical model/schedule and cannot be silently accepted as exact implementation optimisation.

4. **Replace mandatory per-step host snapshots with explicit GPU acceptance and demand-driven observations.** Device accepted/working buffers and host allocation reuse already exist. The remaining opportunity is to stop downloading and repacking all positions/velocities when no consumer needs them, and stop rechecking immutable host identity/order on every CUDA step. Preserve transactionality, finite-state checks, bounded cancellation and error propagation on the device. A new observation API is needed because `snapshot(&self)` currently promises an immediately available host state. The 4M payload is about 24N bytes per step plus summaries; the fresh real-impact case spends only ~0.62 ms of ~8.44 ms in acceptance. This is significant for scale and viewer publication, but cannot alone supply the observed ~2x headless shortfall. Old pre-reuse acceptance timings must not be reused as current costs.

5. **Rework neighbour construction around actual candidate counts and reuse.** The compact index is already cheap; repeated count/fill traversal, row layout and identity sorting dominate discovery. Compare a coherent spatially tiled explicit list against direct cell traversal or cell-pair tiles; repeated PBF iterations can make explicit lists worthwhile, so direct traversal is not automatically better. Record candidate tests, accepted/padded entries and row-length tails. Evaluate tighter bounded-scene cell widths and conservative squared-distance rejection while retaining the exact final support predicate at rounding boundaries. A skin/displacement-bound candidate list could amortise rebuilding, but must account for corrections and wall projections; never reuse a stale strict-support list without a completeness proof. Dense/coincident configurations remain quadratic in actual interactions and cannot be cured by a faster scan. Do not truncate rows to copy cuNSearch's cap.

6. **Move redundant validation to meaningful trust/acceptance boundaries, retaining a diagnostic mode.** Input/FFI capacity and lifetime checks remain necessary. Repeated finiteness/identity checks on immutable accepted data, per-expression `Checked` state and historical first-expression ordering are separate costs. Some invariants can be established once per configuration or attempt. Current `Simulation::step_inner` validates accepted host particles at entry and output at acceptance. Device diagnostics update their atomic record only on failure; there is no successful-pair atomic contention to remove. Earlier whole-solver experiments disabling finite checks did not improve the large workload consistently. Optional checkpoint density audits explicitly rebuild brute-force neighbours, O(N^2), outside the solver timer; they are not enabled by default and do not explain live solver step latency. Keep small brute-force reference checks and use independently implemented scalable checks where large diagnostic workloads need them.

7. **After layout/ownership changes, specialise and fuse the numerical passes that actually remain expensive.** The general operation-switch kernel currently uses 59 registers for all its branches. Test focused entries and correction-plus-position/projection fusion with separate source and destination position buffers; in-place writes would violate Jacobi read snapshots. The two global dependencies, complete multipliers before correction and complete next positions before the next iteration, remain necessary. Cache validated scalar constants and consider transient same-iteration geometry reuse only if its traffic cost wins. Do not cache geometry across changed positions. Previous dedicated-correction/constant-hoisting/validation-reuse trials had mixed whole-solver results. CUDA Graphs and fewer host observations may help smaller workloads, but the measured large launch API time is small; graphs do not eliminate neighbour work.

8. **Treat graphics publication as a separate throughput problem.** At millions of particles, the retained viewer profiles show substantial host snapshot cloning, centre packing and byte encoding. Build bounded GPU/renderer observation buffers or interop only after solver observation ownership is clear, and render at a presentation cadence independent of accepted steps. Measure accepted simulated time and presentations separately. A previous native-byte-view trial improved redraw/presentation but reduced solver advancement under contention; adopt neither that trial nor higher presentation FPS as a fluid-solver speedup.

9. **Use selective arithmetic changes after structural work, with their actual measured ceiling.** Preserve the serial numerical reference and version any faster math policy. FMA/FP32 power and reciprocal alternatives are candidates, not an explanation for the whole gap. In previous 110,592-particle architecture experiments, FMA and FP32 quartic variants gave only ~1% and ~3% gains respectively; the guarded quartic already removed much of the old general-power cost. Replacing source distance calls with one local variable is not a demonstrated optimisation: retained assembly investigations found the compiler already shared repeated geometry within correction. The source still contains repeated work across loops. Do not claim that normal numerical kernels are wholly FP64; state is binary32, with targeted double helpers and integer compatibility arithmetic.

10. **Revisit DFSPH or another formulation only after a stable author-reference case demonstrates less total work.** The existing isolated DFSPH study already has warmstarts and CPU/reference comparisons. It was slower at 110,592 particles and failed particle geometry/quality criteria; its larger pressure iteration count outweighed reduced search work. Replacing the method name is not a performance plan. Keep it separate from the high-priority layout and work-reduction experiments above.

Items 1, 4 and portions of 5-7 can be investigated while preserving the present physical model. Changed summation/error order, adaptive work, signed constraints and boundary-density changes require explicit contract decisions and new result identities. The serial reference, independent physical checks, safety and honest provenance remain useful; incidental CPU ordering and eager observation should not be assumed physically essential.

## Validation and limitations

No implementation was changed, so no new regression-suite pass is claimed. Validation performed here comprised live source/contract review, independent Git inspection, production fingerprint recomputation, primary-PC source/executable/PTX identity checks, fresh ordinary and separately instrumented simulations, matching full-run snapshots and diagnostics, source-sequence-checked Nsight Systems analysis, an attempted Nsight Compute collection, and an offline compiler/resource/disassembly check. Existing source-backed evidence was reviewed for retained and rejected optimisations and prior physical failures. No new fluid-quality qualification, rendered comparison, occupancy counter, bandwidth counter, Fluids benchmark or implementation speedup was obtained.

The [retained evidence package](/docs/project/development/milestones/05/assets/cuda-architecture-review-v1/README.md) archives the original review and compact observations: `large-impact-summary.json`, `ordinary-normal-1m.json`, `stages-normal-4m.json`, `normal-1m.sqlite`, `profile-analysis.json`, `compiler.stderr`, `solver.sass`, `ncu.stdout` and fetched upstream source snapshots. Larger CLI JSON, Nsight report and compiler artifacts remain on `pc:/tmp/maelstrom-review-20261115/`. The compact evidence is now retained in EPQ; the larger PC artifacts remain temporary and are not a Git checkpoint.

Relevant retained repository reports: `Maelstrom/docs/neighbour-pipeline-validation.md`, `docs/project/development/performance-simulation-presentation.md`, `performance-accepted-state.md`, `performance-render-preparation.md`, `comparative-pbf.md`, and milestone 05's `performance-architecture.md`, `performance-numerical-kernels.md`, `performance-numerical-work.md`, `performance-paper-baseline.md`, `performance-physical-accuracy.md` and `dfsph-prototype.md`.
