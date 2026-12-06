# Maelstrom Phase 7 CUDA neighbour-fill optimisation

**Retain.** On the RTX 4070 at 110,592 particles, compact fill took 13–14% less GPU time across the two evolved windows and the complete-step median improved by 0.9%. Both the 8,000- and 110,592-particle scenes saved solver time in every primary pair. The 27,000-particle scene was close to parity on repeat measurement.

## Cost of compact fill

The Rust CUDA coordinator reserves row storage after reading the checked prefix total. The bridge submits fill before the row sort, followed by a member remap when the working layout is spatial. The compact fill pass assigns one owner to each lane in cell order. Each lane uses the column ranges introduced in Phase 4, reads candidate identities and predicted positions, tests strict support with checked separation, and writes matching identities to its CSR or interleaved row. Row bounds and the diagnostic use the owner identity. [CUDA coordinator](../../Maelstrom/src/cuda/solver.rs), [bridge](../../Maelstrom/native/bridge.cpp), [fill](../../Maelstrom/native/neighbours.cuh)

A scratch build ran one extra probe immediately before the regular fill on the same evolved positions, cell ranges and row offsets. Four separate process modes traversed identities only, added three position-component loads, performed the original checked distance and capacity tests with no row stores, or also wrote the row. Each mode wrote one per-owner checksum or diagnostic value to scratch subsequently overwritten by the real fill. The full probe wrote the same rows subsequently produced by the real fill. Nsight Systems measured the 32 probe launches in each window. All 24 probe processes reproduced the Phase 6 accepted-state and CFL digests for their window.

| Particles | Window | Index only | With positions | With checked distance | With row writes | Load delta | Distance delta | Write delta |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8,000 | 129–160 | 0.013 | 0.031 | 0.078 | 0.084 | 0.018 | 0.047 | 0.006 |
| 8,000 | 385–416 | 0.013 | 0.028 | 0.078 | 0.081 | 0.016 | 0.049 | 0.003 |
| 27,000 | 129–160 | 0.026 | 0.041 | 0.096 | 0.108 | 0.015 | 0.055 | 0.012 |
| 27,000 | 385–416 | 0.024 | 0.042 | 0.099 | 0.109 | 0.017 | 0.057 | 0.010 |
| 110,592 | 129–160 | 0.114 | 0.200 | 0.421 | 0.438 | 0.086 | 0.221 | 0.018 |
| 110,592 | 385–416 | 0.098 | 0.169 | 0.361 | 0.379 | 0.071 | 0.193 | 0.017 |

Values are mean GPU milliseconds per step. The deltas are differences between separate kernel specialisations, with 37–42 registers per thread in the probe kernels. The load probe consumes the three components in an integer checksum. The checked probe also performs the support test and maintains a checked row count. Different register use, dependencies and cache state affect the comparisons. Checked geometry gave the largest increment at all sizes and provided the target for the production trial.

## Fill-only change

The compact fill helper evaluates the same binary32 displacement and ordered dot product and the same round-to-nearest square root. A finite final distance establishes that the displacement and squared norm were finite. NaN propagates through the squared norm and square root, and infinity cannot disappear when nonnegative squares are added. On an exceptional result the helper checks displacement, squared norm and distance in the original order, preserving any diagnostic already recorded for the row. The same strict-radius and row-capacity logic consumes the distance. The change is confined to the compact fill call site and helper. [Implementation](../../Maelstrom/native/neighbours.cuh)

## Matched production timings

The control used the archived Phase 6 CLI, scene benchmark and PTX on the RTX 4070 primary PC. Driver 610.88, CUDA 13.3.73 and Rust 1.96.0 were used. Both builds used the same precise compute_89 configuration, CUDA device 0, 128 threads per block and the three built-in scene configurations at 480 Hz and eight Jacobi iterations. [Phase 6 evidence](neighbour-count-optimisation.md)

The ordinary CLI comparison uses a warm-up pair and five alternating 480-step pairs per scene. Complete-step p50 is the median of each process's p50 across steps 129–480, and the solver total covers all 480 steps. Discovery wall is the median of the full-run means over three separate alternating pairs with stage timing. Fill GPU time is the mean across the specified window in the paired Nsight Systems captures.

| Particles | Fill GPU 129–160, ms/step | Fill GPU 385–416, ms/step | Discovery wall, ms/step | Complete step p50, ms | Solver total, s | Whole CLI, s |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8,000 | 0.083 → 0.088 | 0.084 → 0.080 | 0.333 → 0.328 | 1.710 → 1.703 | 0.8075 → 0.8029 | 1.164 → 1.115 |
| 27,000 | 0.113 → 0.107 | 0.114 → 0.108 | 0.417 → 0.416 | 2.236 → 2.241 | 1.0584 → 1.0576 | 1.431 → 1.431 |
| 110,592 | 0.480 → 0.412 | 0.412 → 0.358 | 1.474 → 1.410 | 5.496 → 5.448 | 2.7116 → 2.6774 | 3.311 → 3.269 |

All five 110,592-particle pairs saved solver time, with reductions from 0.69% to 1.47%. The fill GPU interval fell 14.1% early and 13.0% late. All five 8,000-particle ordinary pairs also saved solver time. The 27,000-particle ordinary pairs were mixed, and its stage-profile discovery median improved by about 1.5 µs. The fresh control medians are from this campaign on the archived Phase 6 executable.

In the initial early 8,000-particle trace, fill slowed while count and correction were both about 12% slower. A single reversed-order trace pair measured fill at 0.0826 → 0.0782 ms, with count and correction close to parity. The original pair remains in the table. A separate five-pair 27,000-particle confirmation measured 2.2412 → 2.2416 ms complete-step p50 and 1.0581 → 1.0563 s solver total. Both production builds reported 55 registers and zero local memory per solver thread, with matching launch, wait and copy counts in the traced windows.

## Correctness

All 1,920 accepted-step particle hashes and CFL records match Phase 6 across the three scenes and the impact trajectory with XSPH and vorticity enabled. The ordinary, stage-profile and separate probe captures matched paired final-state and diagnostics for their complete runs or measured windows.

A separate GPU comparison used the existing separation and the candidate helper in independently compiled device functions. All 532,128 inputs returned the same distance bits and first diagnostic. Inputs included support-adjacent values, signed zeros, subnormals, extreme finite numbers, infinities, NaNs and seeded raw float words. It exercised 10,836 displacement errors, 351,918 squared-norm errors and 93,654 cases with a prior diagnostic. The square-root diagnostic had zero first-failure cases, as expected for a checked sum of squares.

A new hardware regression builds a compact grid with empty neighbour rows and injects finite positions that stay in the same cells while overflowing the displacement or squared norm. Fill reports the appropriate checked quantity for the lowest identity. [CUDA fill regression](../../Maelstrom/tests/unit/cuda/compact_grid_tests.rs)

The complete release suite passed 401 tests with 90 ignored by default. The explicit selection passed 59 CUDA library tests, including the new regression, and 10 CUDA boundary and execution tests. The native lifecycle and injected-failure checks also passed.

## Remaining costs and reproduction

At 110,592 particles the candidate fill pass still takes 0.358–0.412 ms, with count at 0.379–0.460 ms and row sorting at about 0.200 ms. Position correction remains the largest individual measured kernel group, at 1.27–1.29 ms per step. The fill helper still evaluates every eligible candidate's ordered separation and writes every member.

The PC evidence is retained under `~/.local/share/maelstrom-experiments/phase7-fill-20261122.Q3IXfzdM/`. Reconstruct Phase 6 by applying the archived Phase 5 and Phase 6 patches to the Phase 5 control source archive. Copy that reconstruction to separate `source/` and `probe-source/` directories. `probes.sh` constructs the separate diagnostic build, and `analyse-probes.py` reads its Nsight traces. `benchmark.sh` applies `candidate.patch` to `source/`, compiles the production trial and runs its matched campaigns. `trace.sh` and `timeline.py` capture and parse the GPU windows. `qualify-final.sh` runs exact trajectories, the exceptional-value fixture and the CPU, CUDA and native suites. `finish.sh` records the extra confirmations and reruns the remaining checks after the SSH client disconnected. Use fresh output directories.

The control and candidate executable and PTX SHA-256 digests are in `raw/environment.txt`. The candidate production-source fingerprint is `1834feba35c144fdbf4a6591e686edcd059181162fe1e38162ce567c519f828f`. Its CLI SHA-256 is `c832c14003283c7b9f08ed5a5376d724de52a11646f684c626f88a3fcaf2bf60`. Its PTX SHA-256 is `39fe013d958e2c51fb5ff2a8dd017b0e9df454b8a96ac3269a57c79e4fa5e1f0`.
