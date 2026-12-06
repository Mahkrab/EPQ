# Maelstrom Phase 6 CUDA neighbour-count optimisation

**Retain.** Compact-grid counting now reads one contiguous neighbour range per x/y column. It reduced count-kernel time in all six evolved windows and the complete-step median in all 15 primary pairs. At 110,592 particles the matched complete-step median improved by 0.6%.

## Count traversal

The compact grid builds a histogram, scans the cell counts into offsets, then scatters particle identities into contiguous cell ranges. The CUDA bridge submits the count pass after index construction and optional spatial reordering, followed by the existing checked prefix pass. Rust downloads the eight-byte total, reserves row storage, and then launches fill and row sorting. The discovery wall timer includes these stages plus the host scheduling and waits. [Compact grid](../../Maelstrom/native/compact_grid.cuh), [CUDA bridge](../../Maelstrom/native/bridge.cpp), [Rust coordinator](../../Maelstrom/src/cuda/solver.rs)

The Phase 5 count pass iterates through the 27 neighbouring cells. Within one x/y column, the z-cell ranges meet at identical prefix offsets, including for empty cells. The trial clips each axis once and reads the first and terminal offsets for each contiguous column. This reduces the number of range lookups from up to 27 to nine. Clipped keys fit in 32 bits under the existing compact-grid admission limit, including the terminal offset at the end of the final column. [Count implementation](../../Maelstrom/native/neighbours.cuh)

The equivalent ranges preserve the exact x/y/z candidate sequence for each owner. The existing self exclusion, checked separation, strict `distance < radius` predicate, per-row counter width, all-pairs overflow precheck and diagnostic priority stay in place. The patch changes only the compact count traversal. The sorted fallback and fill source are identical to Phase 5.

## Measurement method

The control is the exact retained Phase 5 binary and PTX on the RTX 4070 primary PC. Both builds use CUDA 13.3.73, driver 610.88, Rust 1.96.0 and the existing precise compute_89 configuration. The scenes are `falling-block-20`, `falling-block-30` and `large-impact`, with their built-in 480 Hz, eight-iteration settings, CUDA device 0 and 128 threads per block. Compact indexing was active in all traced windows. [Phase 5 baseline](transfers-and-rendering.md)

Ordinary runs use one warm-up pair and five alternating pairs of 480-step unpaced CLI processes per scene. The complete-step p50 is the median of each process's step p50 across steps 129–480. The discovery measurement is the median of the full-run means from three separate stage-profile pairs. Whole CLI wall includes setup, teardown and JSON output. Two additional pairs force the sorted fallback at 110,592 particles.

The Nsight Systems captures are separate from CLI timing. They identify the count launch after the compact-grid launches and any spatial gather, before the prefix launches. The table reports mean GPU time per step over two 32-step evolved windows. The retained Phase 5 GPU timings were collected before building the candidate.

## Results

| Particles | Count GPU, steps 129–160, ms/step | Count GPU, steps 385–416, ms/step | Discovery wall, ms/step | Complete step p50, ms | Whole CLI wall, s |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8,000 | 0.083 → 0.074 | 0.086 → 0.075 | 0.341 → 0.329 | 1.716 → 1.710 | 1.113 → 1.157 |
| 27,000 | 0.104 → 0.096 | 0.109 → 0.098 | 0.427 → 0.420 | 2.237 → 2.227 | 1.425 → 1.426 |
| 110,592 | 0.486 → 0.457 | 0.418 → 0.384 | 1.503 → 1.472 | 5.511 → 5.479 | 3.308 → 3.263 |

The three fresh control medians come from the archived Phase 5 executable. The earlier 5.546 ms large-scene median describes the previous campaign. In the new campaign, the 480-step solver total improved in 14 of 15 pairs. Paired changes ranged from 0.02–1.01% faster at 8,000 particles, 0.48% slower to 0.96% faster at 27,000, and 0.12–0.84% faster at 110,592. The large count pass improved by 5.9% and 8.1% in the two GPU windows. The traced solver stayed at 55 registers per thread and zero reported local memory per thread. Launch, wait and copy counts matched by scene and window.

The three slower whole CLI pairs at 8,000 particles in the primary campaign spent the extra time outside the recorded solver step, construction and teardown intervals. The remaining interval includes CLI work and process overhead. A separate five-pair confirmation using the same command measured 1.113 → 1.112 s whole CLI and 1.717 → 1.705 ms complete-step medians. Four confirmation pairs improved both metrics. The initial wall-time increase did not reproduce. The separate stage-profile campaign also had mixed whole-command timings. The reproducible saving is in the count and complete solver step.

Forcing the sorted index at 110,592 particles yielded 6.355 → 6.312 ms complete-step p50 over two pairs with matching diagnostics and final states. The sorted traversal source is identical. This small secondary sample serves as a fallback check.

## Verification

All 1,920 accepted-step particle hashes and CFL records match Phase 5, including the fourth trajectory with XSPH and vorticity enabled. The final bit and diagnostic hashes match for every evolved-window pair. The ordinary, discovery-profile and sorted-fallback runs also match their paired input, final-state and diagnostic digests. An exhaustive small-grid host check compared the full ordered index streams for 42,875 extent and owner combinations, including empty cells and clipped edges.

The release suite passed 401 tests with 89 ignored. The explicitly enabled selection passed 58 CUDA library tests and 10 CUDA boundary and execution tests. The native lifecycle and injected-failure suite also passed. Coverage included complete neighbour rows against CPU and sorted controls at all four CUDA block sizes, strict support, coincident and dense rows, sparse admission, diagnostic precedence, cancellation and retry. An initial harness edit interrupted the qualification runner. Its logs are archived alongside the completed rerun used for these results. [Compact-grid tests](../../Maelstrom/tests/unit/cuda/compact_grid_tests.rs), [CUDA execution tests](../../Maelstrom/tests/cuda_execution.rs)

## Remaining costs

At 110,592 particles, compact fill takes 0.479 and 0.408 ms per step in the two evolved windows. Row sort takes about 0.200 ms and compact index construction 0.036–0.044 ms. Position correction is still the largest measured kernel group at 1.25–1.28 ms per step. The next discovery target is to separate candidate-position load cost from neighbour-row write cost in fill on the same evolved states. That comparison would guide any further fill changes after the earlier scheduling regression.

## Reproduction

The evidence is on the primary PC at `~/.local/share/maelstrom-experiments/phase6-count-20261122.X2zaW1Zq/`. Reconstruct the Phase 5 source with its archived `source.tar` and `phase5.patch`. Use the Phase 5 executable and PTX named in `raw/environment.txt` as control. In the Phase 6 directory, `trace.sh control` captures the two baseline GPU windows. Then `benchmark.sh` applies `columns.patch` to the separate source tree, builds the candidate and runs the ordinary, stage-profile, fallback and candidate GPU captures. `timeline.py` reads the Nsight SQLite files. `confirm-small.sh` runs the separate small-scene confirmation and `qualify-final.sh` runs the trajectory and regression suite. Use fresh output directories for each reproduction.

The production-source fingerprint for the candidate is `2b908b8e4b76da1d2b6cc83fc59580da687a1b5394beeb6bc7fce651888ed0f1`. The candidate CLI SHA-256 is `bd165b80c857841a51a1969c6e1f1fa622a1d87d65a8a6e7b9e9ed1ecaf3d9d4` and the candidate PTX SHA-256 is `2387382395d926355322406cd56146d8799227c4017c06b379bb06fefb810bb8`. The Phase 5 control CLI SHA-256 is `0b463ccda9899886e5fbd92ba06cb39186371caebd1d2c3a2baf3413ec9baaa8`.
