# Maelstrom Phase 3 artificial-pressure optimisation

**Retain.** Packing the guarded quartic result with one exponent/significand addition reduced complete solver time in all 15 measured pairs. The matched 110,592-particle step median fell from **5.681 to 5.631 ms**, a **0.9%** improvement. The single evolved trace pair measured **1.264 to 1.244 ms per step** for position correction.

## Pressure cost on evolved impact states

Operation 7 calls Poly6 with the checked current distance. When its weight and the pressure strength are non-zero, correction divides the weight by the reference weight (quantity 34), evaluates `ordered_power` (35), and multiplies by negative pressure strength (36). Exponent four uses a guarded integer reconstruction of the retained binary64 quartic. Ratios near the binary32 midpoint band, excluded output endpoints and other exponents go through the retained reference implementation. Every correction contribution is accumulated in row order. [Correction loop](../../Maelstrom/native/solver.cu#L277), [power implementation](../../Maelstrom/native/power.cuh#L63)

An isolated diagnostic build on the RTX 4070 inserted two extra operation 7 launches before each original correction launch. All three consumed the same positions, multipliers and neighbour rows. The first set pressure strength to zero. The second evaluated the checked ratio and used it in place of power for the temporary correction. The third ran the production calculation and overwrote the temporary correction before projection. The two diagnostic runs reproduced the Phase 2 final particle-bit and CFL digests for the same windows.

| Accepted steps, 110,592 particles | Pressure skipped, GPU ms/step | Ratio without power, GPU ms/step | Full pressure, GPU ms/step |
| ---: | ---: | ---: | ---: |
| 129–160 | 0.621 | 0.676 | 1.266 |
| 385–416 | 0.670 | 0.738 | 1.308 |

Each value sums eight correction kernel intervals per step, averaged over the 32-step window. The largest gap, about **0.57–0.59 ms/step**, was between the ratio-only and full launches. This establishes pressure shaping as a substantial cost for the measured geometry. The probe order, temporary writes and added launches can change cache and execution behaviour. Differences between these intervals are attribution estimates, with ordinary paired timings used for the retention decision.

## Candidate and equivalence

The change keeps the exact integer product and the ties-to-even rounding to 53 bits. It rejects the existing midpoint band before packing the binary32 output. On the accepted side of that guard, the low 29 bits determine whether the binary32 significand rounds up. The exact midpoint and its ties-to-even branch are within the rejected band and still use the same reference fallback. The caller consumes the packed output only when the guard succeeds. [Packed rounding](../../Maelstrom/native/power.cuh#L87)

The packed output is formed by adding the rounded significand, including its leading bit, to the exponent field biased by 126. This produces the same word as separately normalising the significand and biasing the exponent by 127. A carry into the exponent field handles either rounding rollover. If the 53-bit rounded value rolls over, both its low bits and those of the normalised value are zero. The existing unsigned endpoint comparison also rejects the out-of-range packed words. For exponents below −126, the result is either at or below minimum normal or wraps above the accepted positive word range. At the top end, a carry to infinity fails the same bound. [Original reconstruction proof](../project/development/milestones/05/assets/correction-integer-v1/integer-quartic-proof.md)

This changes only the private power helper used by position correction. The input word gate, midpoint exclusion, output endpoints, fallback implementation, precise ratio division, checked quantities 34–36, strict support predicate and contribution order are preserved. Rust and the C++ bridge keep their existing stage and failure boundaries.

## Matched measurements

The control reused the exact Phase 2 executable and PTX. The candidate was built independently from the archived source and Phase 2 patch using the same release features (`viewer,cuda`), Rust 1.96.0, CUDA 13.3.73 and precise compute_89 flags. The primary PC used the same RTX 4070 and driver 610.88. The candidate source fingerprint is `185c6f7ec7cf51a65237c94f6be8cd5e69473f3f20d4785a396ed28773816d41`, the CLI SHA-256 is `f9e5bfa8256a72e942597a2e3744e15304ce521aee65f0b71a37cae954e4cb21`, and the PTX SHA-256 is `8d58d7c32aea5f667322253cc7cdc70656d77137c2d9cd2fb00d4a02eadef46b`. [Phase 2 baseline](jacobi-optimisation.md)

Three built-in scenes ran on CUDA device 0 with block size 128, 480 Hz, eight Jacobi iterations and the saved ordered settings. Each unpaced run covered 480 steps with velocity effects disabled and without checkpoint audits. The primary collection used one warm-up pair and five measured pairs per scene, with order rotated. Stage attribution used three additional matched pairs with `--stage-profile`. A separate Nsight pair per scene measured GPU correction time over steps 129–160, matching Phase 2.

| Particles | Complete step p50, ms | Complete step p95, ms | Solver total for 480 steps, s | Whole CLI wall for 480 steps, s |
| ---: | ---: | ---: | ---: | ---: |
| 8,000 | 1.764 → 1.748 | 1.908 → 1.873 | 0.831 → 0.827 | 1.151 → 1.153 |
| 27,000 | 2.308 → 2.289 | 2.499 → 2.476 | 1.090 → 1.081 | 1.464 → 1.461 |
| 110,592 | 5.681 → 5.631 | 7.628 → 7.537 | 2.781 → 2.766 | 3.383 → 3.374 |

Step percentiles use steps 129–480 within a process, then take the median across processes. The two totals cover all 480 steps. Solver time covers the complete step including transfers, waits, checks and acceptance. Whole-command time includes setup and output. All 15 matched pairs improved solver total. Per-pair savings were 0.18–1.17%, 0.56–1.31% and 0.18–0.96% from smallest to largest. One small-scene step p50 was 0.21% slower. The small-scene whole-command median was effectively flat. The earlier two-pair screening campaign remains separate.

| Particles | Jacobi stage wall, ms/step | Position-correction GPU activity, ms/step |
| ---: | ---: | ---: |
| 8,000 | 0.857 → 0.849 | 0.300 → 0.288 |
| 27,000 | 1.156 → 1.146 | 0.446 → 0.434 |
| 110,592 | 2.935 → 2.912 | 1.264 → 1.244 |

Jacobi values are medians of the three paired-run process means over 480 steps. Device activity is the mean sum of the eight correction intervals in one trace per build. The traced generic solver used 55 registers per thread and reported zero local memory per thread for both builds. Launches, stream waits and copy sizes matched. Hardware performance counters were outside this collection. The component observations support a small saving, with the ordinary paired solver totals supplying retention evidence.

Two secondary 110,592-particle solver pairs with both velocity effects enabled had mixed totals (1.31% faster and 0.20% slower), while both step medians improved. The 27,000-particle stage-profile collection also had one slower candidate solver total. These samples are retained alongside the ordinary pairs. The principal gain is small and consistent across the three requested ordinary workloads.

## Numerical verification

The standalone exhaustive CUDA fixture passed at blocks 32, 64, 128 and 256. Each run tested all 2,147,483,648 non-negative binary32 words, including the positive-sign special encodings. It reported zero guard or output mismatches and the same 529,216,975 accepted words as the independent binary64 guard. The unguarded negative control still differed on 354,191 words. The input-word rejection and exponent test also send negative-sign inputs and other exponents through the same fallback. [Exhaustive fixture](../../Maelstrom/native/power_exhaustive.cu)

All 1,920 accepted-step comparisons matched Phase 2 particle and CFL bits in the three requested scenes and a fourth impact run with both velocity effects enabled. The candidate also matched the Phase 2 final state and ordered diagnostics in paired runs and evolved traces. The 58 CUDA library and 10 CUDA boundary and execution tests passed. They covered divergent power inputs, several exponents, exact support boundaries, coincident pairs, checked failure order, cancellation and retry. The 27 CPU reference, fluid, regularisation and uniform-grid tests passed. [Divergent-power fixture](../../Maelstrom/tests/unit/cuda/correction_tests.rs), [CUDA execution tests](../../Maelstrom/tests/cuda_execution.rs)

## Evidence and remaining work

The source patch, probe sources, commands, per-process samples, traces and test outputs are retained on the primary PC at `pc:~/.local/share/maelstrom-experiments/phase3-pressure-20261122.wwnaeS38/`. All 312 entries in `evidence.sha256` verified. Reconstruct the Phase 2 source from the Phase 1 source archive plus the Phase 2 `distance.patch`, and apply `packed.patch` in a separate extraction for the trial. The retained `final-measure.sh` runs the Phase 2 CLI contract against both binaries. `probes.sh` and `analyse-probe.py` reproduce the scratch profiling comparison. `qualify.sh` uses the exhaustive CUDA fixture, exact trajectories and hardware tests. Use fresh output directories for reproduction.

The retained change eliminates two explicit rollover normalisations and the midpoint tie case from the accepted branch. The exact integer quartic product, rounded division and guarded reference fallback still run in position correction. At 110,592 particles, correction remains the largest measured individual Jacobi kernel, at 1.244 ms per step versus 0.976 ms for the density/multiplier computation. The probe measured the combined cost of the guarded and reference paths. The dynamic fallback frequency and its share of execution time remain open.
