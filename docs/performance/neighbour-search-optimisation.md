# Maelstrom Phase 4 CUDA neighbour-search optimisation

**Retain.** Compact-grid fill now consumes consecutive cell ranges by column. At 110,592 particles, the measured fill pass fell by 8.0% and 12.0% in the two evolved windows, and complete-step p50 improved 0.6% in the matched benchmark. The change is confined to fill traversal and destination addressing.

## Phase 3 control and cost attribution

The RTX 4070 control reused the exact Phase 3 executable and PTX. Its major benchmark scenes use the same built-in settings, CUDA device 0, 128 threads, 480 Hz, eight Jacobi iterations and ordered accumulation. Default grid admission used the compact layout in the traced windows. At 110,592 particles the automatic spatial working layout also gathers working positions before discovery and remaps the sorted member identities before Jacobi. [Phase 3 baseline](artificial-pressure-optimisation.md), [spatial layout](../../Maelstrom/docs/spatial-layout.md)

Rust reserves the compact index after prediction and submits the grid build. The six device launches clear the histogram, classify particles and increment cell counts, scan counts and block totals, add scan carries, then scatter identities using the cell cursors. Count checks candidate distances in neighbouring cells. Device prefix formation computes row offsets and allocation requirements. Rust downloads the eight-byte total and grows neighbour storage geometrically when needed. The bridge then submits fill, identity-row sorting and any spatial-member remap on the same stream. Sorting normalises cell scatter order for deterministic Jacobi reductions. [Grid operations](../../Maelstrom/native/compact_grid.cuh), [discovery and reservation](../../Maelstrom/src/cuda/solver.rs#L421), [launch ordering](../../Maelstrom/native/bridge.cpp#L375), [row sorting](../../Maelstrom/native/row_sort.cuh)

Fresh production Nsight Systems captures split the 110,592-particle neighbour work as follows. Values are mean GPU milliseconds per step over 32 accepted steps per window.

| Operation | Steps 129–160 | Steps 385–416 |
| --- | ---: | ---: |
| Compact index, total | 0.036 | 0.044 |
| Particle classification and histogram, within index | 0.023 | 0.026 |
| Atomic scatter, within index | 0.007 | 0.012 |
| Neighbour count | 0.479 | 0.415 |
| Neighbour prefix | 0.019 | 0.020 |
| Neighbour fill | 0.517 | 0.459 |
| Row sort | 0.199 | 0.201 |

The roughly 0.990 ms Phase 3 figure represents count plus fill. The fresh control measures 0.996 and 0.875 ms for those two passes combined. The coordinator's discovery stage also includes the bounds observation, reservations, submissions, waits, prefix, sort and spatial-layout work. Histogram and scatter each perform one integer atomic addition per indexed particle. These launch intervals include their other work, so isolated atomic contention remains unmeasured. Count and fill account for considerably more device time than compact index construction.

## Compact-grid fill

Compact fill clips the original three-cell span once on each axis and consumes a single offset interval for the consecutive z cells in each visited x/y column. It computes the destination row base and stride once. The earlier identity-scheduling trial regressed on evolved scenes, so this change retains the existing assignment of owners to lanes. [Fill implementation](../../Maelstrom/native/neighbours.cuh#L51), [earlier fill-scheduling assessment](../project/development/performance-simulation-presentation.md)

Inside a column, successive cell ranges meet at the same prefix offset. Concatenating them visits exactly the same indices, including when a cell is empty. The clipped half-open loop bounds enumerate the same x/y/z cells in the same order. Clipped compact-grid coordinates fit the admitted 32-bit key range, and the final endpoint may read the existing terminal offset. Fill still evaluates the original self exclusion, checked distance and strict support predicate for every visited candidate. This preserves geometry diagnostic order and overflow detection. The start/stop capacity check still happens before any fill access. A zero-length row has no derived row address and still checks its candidates. The fill detects both too many and too few neighbours.

Count uses the same per-cell traversal and checked predicate. The sorted fallback, compact and tiled storage representations, row sort, remap, Jacobi work, host interfaces and transaction boundaries retain their prior logic. The source change is confined to `native/neighbours.cuh`.

## Matched results

The primary PC used driver 610.88, CUDA 13.3.73, Rust 1.96.0 and the same precise compute_89 release build as Phase 3. The independently built candidate's source fingerprint is `266d3ef23a9c75161d3f637fe64a7b9d57259105a36875e79f56fba4974a7ea8`. Its CLI SHA-256 is `ff8147cabba533991ead0f9f53a4a68a9c1fc5acd6f207fc291483d23a798b8b`, and its PTX SHA-256 is `59fed37b74323eb0a849725d14b4c48fd5d2721aef4f06db4ab7c3ead763b084`.

Each scene received a warm-up pair followed by five alternating pairs of ordinary 480-step unpaced CLI runs. Three separate pairs enabled the existing stage profile. Step p50 uses steps 129–480 within each process before taking the median across processes. Discovery wall is the median of the three full-run process means. Complete CLI wall time includes setup, teardown and JSON output.

| Particles | Discovery wall, ms/step | Complete step p50, ms | Solver total, s | Whole CLI wall, s |
| ---: | ---: | ---: | ---: | ---: |
| 8,000 | 0.356 → 0.340 | 1.761 → 1.723 | 0.829 → 0.814 | 1.156 → 1.155 |
| 27,000 | 0.441 → 0.426 | 2.301 → 2.278 | 1.086 → 1.075 | 1.469 → 1.469 |
| 110,592 | 1.537 → 1.491 | 5.665 → 5.631 | 2.778 → 2.763 | 3.391 → 3.387 |

All 15 ordinary pairs improved solver totals. Paired savings ranged from 1.49–2.28% at 8,000 particles, 0.24–1.58% at 27,000 and 0.29–0.63% at 110,592. Whole-command wall time was effectively flat at these sizes. The preliminary two-pair screen was slower at 27,000, and one later stage-profile pair also had a slower solver total. Those results remain in the evidence. The large-scene saving is real in the repeated complete-step boundary and modest in absolute size.

Separate matched Nsight Systems captures report the mean GPU interval across each 32-step window. The full component breakdown, including all six grid launches, is in `raw/timelines/summary.json`.

| Particles | Fill, steps 129–160, ms/step | Fill, steps 385–416, ms/step |
| ---: | ---: | ---: |
| 8,000 | 0.091 → 0.092 | 0.099 → 0.083 |
| 27,000 | 0.122 → 0.112 | 0.128 → 0.112 |
| 110,592 | 0.517 → 0.476 | 0.460 → 0.404 |

At 110,592 particles, count plus fill fell from 0.996 to 0.958 ms in the early window and 0.873 to 0.820 ms in the late window. Count, row sort and compact index times remained close in the two matched captures. The small early trace also showed swings in count, grid and correction times, so it supplies weak isolated fill attribution. Launches, stream waits, copies, 55-register solver usage and zero reported local memory per thread matched. No device allocations appeared within either measured window. In the two secondary runs with sorted indexing forced at 110,592 particles, the step p50 was effectively flat at 6.415 → 6.416 ms. The sorted fallback source was unchanged.

## Artificial-pressure priority

Phase 3's 0.57–0.59 ms estimate covered power evaluation as a whole. To check the reference fallback on the retained Phase 3 build, a scratch variant ran ratio-only, guarded-quartic-only and full correction on the same working positions and neighbour lists. The guard-only launch used a temporary zero shaped value on a miss. The original full correction overwrote both temporary outputs before projection. Both windows matched the ordinary Phase 3 particle and CFL digests.

| 110,592-particle window | Ratio only, GPU ms/step | Guarded quartic only, GPU ms/step | Full pressure, GPU ms/step | Full minus guard only, ms/step |
| --- | ---: | ---: | ---: | ---: |
| 129–160 | 0.680 | 0.877 | 1.251 | 0.375 |
| 385–416 | 0.741 | 0.972 | 1.278 | 0.306 |

The added launches and fixed order affect cache state. The full-minus-guard interval estimates incremental fallback cost in this probe. It is below both the fresh fill interval and the count-plus-fill interval in these windows. Fallback frequency remains unmeasured. Production pressure arithmetic was outside this phase.

## Verification and evidence

All 1,920 accepted-step comparisons matched Phase 3 particle bits and CFL records, including a fourth impact trajectory with XSPH and vorticity enabled. Each of the six paired Nsight windows also matched its final particle and diagnostic hashes. A host check enumerated 42,875 small-grid extent and owner combinations with varied cell occupancy. The ordered candidate streams matched, including clipped spans and empty cells.

The existing release suite with CUDA and the viewer enabled passed 401 tests with 89 ignored. The explicitly enabled selection passed 58 CUDA library tests and 10 CUDA boundary and execution tests. Those checks include complete-row comparison with brute force, dense and empty rows, invalid fill offsets, deterministic error selection, cancellation and retry. Native lifecycle and injected-failure checks passed. [Compact-grid tests](../../Maelstrom/tests/unit/cuda/compact_grid_tests.rs), [CUDA execution tests](../../Maelstrom/tests/cuda_execution.rs), [native tests](../../Maelstrom/tests/native/tests.cpp)

The source patch, scripts, executable identities, per-process measurements, traces and test logs are retained on the PC at `pc:~/.local/share/maelstrom-experiments/phase4-neighbours-20261122.gihT4o3j/`. All 384 entries in `evidence.sha256` verified. `controls.sh` and `timeline.py` reconstruct the profile attribution. `pressure.sh` builds and measures the isolated fallback probe. `build-columns.sh`, `final-measure.sh` and `qualify.sh` cover the fill trial from an independent reconstruction of the Phase 3 source and its retained build settings.
