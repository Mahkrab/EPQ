# Maelstrom Phase 2 CUDA Jacobi optimisation

**Retain.** Reusing checked pair geometry reduced complete CUDA solver time in all 15 measured pairs. At 110,592 particles, the matched complete-step median fell from **5.787 to 5.661 ms**, and the separately profiled Jacobi mean fell from **3.037 to 2.927 ms per step**.

## Change and numerical equivalence

The ordered density/multiplier suffix and position correction now compute each pair's displacement and rounded distance once per visit. The same distance drives the strict support test and Spiky direction. Correction also uses it for the Poly6 weight. Both loops already consumed the same immutable working positions and visited the same fixed membership in identity order. The first density traversal already shared its distance, so it needed no change. [CUDA implementation](../../Maelstrom/native/solver.cu#L218), [member traversal](../../Maelstrom/native/neighbours.cuh#L9)

The initial checked displacement (quantity 18), squared length (2), and rounded length (3) are still evaluated in that order, including for inactive pairs. Repeating these operations on the same immutable operands could only produce the same values and error status. The first error stays latched. The strict `distance < radius` predicate, coincident-pair branch in Spiky, pressure arithmetic, density and gradient accumulation, and owner insertion are preserved. The position-correction loop uses the same positive predicate to decide whether to continue calculation, including if the observed distance is non-finite. [Checked arithmetic and kernels](../../Maelstrom/native/solver.cu#L10)

Rust still calls the checked Jacobi group (operations 5–8), polls cancellation, then calls the checked projection group (9–10) for each iteration. The four Jacobi launches still separate geometry validation, publication, position correction and physical-density validation. The C++ bridge uses the same stream, diagnostic slots and completion boundary. The change needs no storage, policy selector or ABI addition. [Rust launch sequence](../../Maelstrom/src/cuda/solver.rs#L562), [C++ ordered launches](../../Maelstrom/native/bridge.cpp#L345), [numerical contract](../project/development/milestones/05/performance-pbf-contract.md)

Radius-coefficient hoisting, cross-pass validation reuse and a dedicated correction entry had previously given mixed complete-step results. Explicit geometry reuse removes work within the current pair visit and leaves each pass's own checks in place. The compiled PTX has 15 static `sqrt.rn.f32` sites, down from 17. The traced generic solver kernel used 55 registers per thread, down from 56, and both builds reported zero local memory per thread. These are code and resource observations. [Earlier numerical-kernel assessment](../project/development/milestones/05/performance-numerical-kernels.md)

## Primary-PC results

The same RTX 4070, driver 610.88, CUDA 13.3.73 and Rust 1.96.0 were used as in [Phase 1](baseline.md). The unchanged control was the exact Phase 1 executable and PTX. The candidate was built independently from the archived Phase 1 source with `native/solver.cu` as its sole production difference. The candidate's source fingerprint is `c36bdc415b9df8cd7947c93dde1f0908e8b196dd772992540649558eba2cb30a`. Its CLI SHA-256 is `2366b59603e3f645ea96379290b9adcecf04de93e8f4da92bc7c0465a484c205` and its PTX SHA-256 is `bca9086acc25a88e948409aed966818925245d10b5dbc67c343243eed45c63d9`.

Both used the same release features (`viewer,cuda`), precise compute_89 flags, CUDA device 0 and 128 threads. Each simulation started from the same built-in scene, used the saved 480 Hz, eight-iteration ordered configuration with velocity effects disabled, and ran unpaced for 480 accepted steps. Primary runs omitted checkpoint audits.

### Complete steps

One warm-up pair per scene preceded five matched pairs. Workload order rotated and control/candidate order alternated. Step percentiles first use steps 129–480 of each process, then take the median across processes. Solver and command totals cover all 480 steps. Complete-step clocks include dispatch, waits, transfers and acceptance. Whole-command wall time uses a monotonic parent clock and includes setup, teardown and JSON output. Two initial screening pairs per scene remain separate from the primary data.

| Particles | Phase 1 step p50, ms | Matched step p50, ms | Matched step p95, ms | Matched solver total, s | Matched whole command, s |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8,000 | 1.801 | 1.808 → 1.756 | 1.933 → 1.869 | 0.853 → 0.830 | 1.200 → 1.148 |
| 27,000 | 2.347 | 2.345 → 2.298 | 2.553 → 2.486 | 1.107 → 1.084 | 1.458 → 1.459 |
| 110,592 | 5.814 | 5.787 → 5.661 | 7.767 → 7.605 | 2.837 → 2.772 | 3.435 → 3.365 |

Step p50 reductions from the matched medians were 2.9%, 2.0% and 2.2%. Across the five pairs at each size, control-to-candidate solver-total ratios ranged from 1.018–1.044×, 1.016–1.024× and 1.013–1.024×, respectively. Whole-command performance at 27,000 particles was effectively flat. Two separate 110,592-particle pairs with XSPH and vorticity enabled both improved solver time, with median totals of 3.243 → 3.181 s. These observations cover the declared workloads and machine.

### Jacobi stage and device attribution

Three separate matched process pairs per scene enabled `--stage-profile`. Each row reports the median of the per-process Jacobi means across all 480 steps. These intervals include host orchestration and waiting.

| Particles | Phase 1 Jacobi, ms/step | Matched Jacobi, ms/step |
| ---: | ---: | ---: |
| 8,000 | 0.898 | 0.893 → 0.857 |
| 27,000 | 1.199 | 1.197 → 1.155 |
| 110,592 | 3.031 | 3.037 → 2.927 |

Separate Nsight Systems captures used the Phase 1 benchmark window, steps 129–160 after 123 evolution steps and five warm-up steps. Device intervals below are means per step summed across the eight iterations. The reported density/multiplier kernel includes distance validation. It excludes the separate publication launch.

| Particles | Density/multiplier device time, ms/step | Position correction device time, ms/step |
| ---: | ---: | ---: |
| 8,000 | 0.281 → 0.271 | 0.326 → 0.299 |
| 27,000 | 0.391 → 0.376 | 0.470 → 0.444 |
| 110,592 | 1.011 → 0.970 | 1.306 → 1.255 |

At 110,592 particles, the single trace pair measured 0.092 ms less device work across the two intervals. The verified launch order, per-step kernel and wait counts, copy counts and transfer sizes matched. Nsight timings support the source change and provide no hardware-counter attribution. Ordinary paired timing supplies the retention evidence.

## Correctness and regression checks

Every ordinary pair matched the archived Phase 1 final particle and per-step CFL digests. A separate trajectory check compared every accepted index from 0 to 480 in each of the three scenes and in a fourth run with both velocity effects enabled at 110,592 particles. The check hashed identity and all six binary32 position/velocity words for every particle and compared the CFL binary32 words and warnings at each step. All 1,920 accepted-state comparisons matched bitwise. The unchanged large-scene run retains its 310 baseline CFL warnings.

The separately traced and untraced evolved benchmark windows matched their final particle-bit and diagnostic hashes. Local reference-lattice, fluid foundations, regularisation and uniform-grid suites passed 27 tests. The primary PC passed 58 CUDA library tests and 10 CUDA boundary and execution tests, including hardware cases. Coverage included independent Jacobi equations, strict support and evolved fixed rows, both multiplier policies, spatial and identity layouts, checked stage error precedence, cancellation and retry. The native C++ lifecycle and injected-failure checks passed. [CUDA solver tests](../../Maelstrom/tests/unit/cuda/solver_tests.rs), [CUDA execution tests](../../Maelstrom/tests/cuda_execution.rs), [native tests](../../Maelstrom/tests/native/tests.cpp)

## Reproduction and evidence

The PC evidence directory is `pc:~/.local/share/maelstrom-experiments/phase2-jacobi-20261122.h4PAjzLG/`. It contains the measured source patch, binaries/PTX identities, per-process outputs, acceptance hashes, Nsight reports and SQLite exports, logs and analysis scripts. All 292 entries in `evidence.sha256` verified. Reproduce the control from the Phase 1 archive. Apply `distance.patch` to a second extraction and build independently.

```sh
CUDA_HOME=/usr/local/cuda MAELSTROM_CUDA_ARCH=89 \
  cargo build --release --offline --locked --features viewer,cuda \
  --bin maelstrom --example scene_step_bench
```

From the evidence directory, `python3 measure.py builds/distance/maelstrom NEW-RUN --warmup --pairs 5` starts the ordinary matched runs. The CLI invocation is `maelstrom run builtin:SCENE --numerical-mode scene --backend cuda --device 0 --block-size 128 --steps 480 --unpaced --measure --format json`. The stage run adds `--stages` to the collector, which passes `--stage-profile` to Maelstrom. The retained `final-measure.sh` shows the CUDA capture and `timeline.py` checks the launch sequence against the Phase 1 mapping. `qualify.sh` runs the trajectory comparison and hardware checks in the two scratch source copies. Use fresh output directory names for repetitions.

## Remaining bottleneck

Position correction is still the largest measured Jacobi kernel at 110,592 particles. The next target is its artificial-pressure calculation on evolved impact states, especially the rounded weight ratio and guarded power path. Measure their cost on the current kernel before choosing an exact simplification. Remaining density/multiplier work includes the second traversal of the higher-identity suffix and dependent ordered accumulations. A layout change or cached pair data would need fresh evidence on storage cost and complete-step benefit.
