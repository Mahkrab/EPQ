# Compact GPU uniform-grid replacement

**Retain.** The normal CUDA path now builds a GPU histogram, exclusive cell prefix
and particle-index scatter, then traverses adjacent cell ranges directly. The
existing sorted implementation remains a bounded-memory sparse-domain fallback
and an explicit regression control. Final primary-PC comparisons improve complete
accepted-step performance on every tested normal and dense workload, preserve
exact tested neighbour ordering and accepted states, and reduce measured memory.
Sparse fallback results remain near parity. This is an implementation optimisation;
no PBF equation, parameter, iteration count or scientific acceptance criterion changed.

## Inspected baseline and implementation

The initially clean Maelstrom HEAD was `eb8e97a70d870b34b897c9fb27252d66e3a2be10`.
Operation 13 already used a tiled merge sort, not the older global bitonic network.
The explicit neighbour-row prefix was already on the GPU. Both were established
from the live Rust/FFI/Driver/device call path before implementation; the new grid
replaces cell indexing and lookup while retaining the existing neighbour prefix.

`Maelstrom/native/compact_grid.cuh` contains the Driver-only scan and grid entry
point. `neighbours.cuh` uses direct offset ranges on the grid path and retains
lower-bound searches only in the sorted fallback. `bridge.cpp` dispatches six
stream-ordered grid launches before the existing count/prefix/fill/row-sort stages.
`solver.rs` derives the grid from the existing prediction summaries and reserves
one reusable allocation. Slot 10 contains u32 counts, exclusive offsets, scatter
cursors, particle cell IDs, grouped indices and scan scratch, followed by aligned
u64 row-tile offsets. The fourteen buffer slots and `SolverBuffers` layout remain
unchanged; private `SolverSettings` grows from 104 to 152 bytes with matching
Rust/C++ size and offset assertions. `native.rs` imports that type, so the FFI
function signatures need no separate change.

The installed CUB DeviceScan dispatch includes `cub/detail/launcher/cuda_runtime.cuh`
and calls `cudaGetDevice`. The current build emits PTX with nvcc and compiles the
host bridge with G++, linking the Driver API dynamically. A custom scan following
the existing integer-prefix design avoids introducing a Runtime launcher/build
boundary. Block scans, chunked block-total scanning and carry addition use exact
u32 sums bounded by particle count. The 16,777,216-cell ceiling has 65,537 block
totals, at most 257 per lane in the upper scan; that ceiling was exercised on hardware.

Width retains the existing conservative power-of-two policy, including the support,
underflow and large-coordinate bounds. It is at least the interaction radius, so
adjacent-cell traversal covers the required search. Assignment uses double-precision
floor of the original coordinates; signed clipping precedes flattening. Self handling,
the strict rounded distance predicate, unsafe-diagonal pair checks and `Checked`
remain. Atomic scatter order is intentionally unspecified; the unchanged complete
identity row sort restores the reduction sequence before PBF work.

Admission requires `M <= 16,777,216` and `M <= max(4096, 8*N)`, with checked signed
conversions, products and byte sizes. Other domains retain the sorted GPU path.
Index reservations grow geometrically within the larger of the validated maximum
grid and sorted-layout byte budgets for the particle count. Successful replacement
updates capacity only after allocation; failure preserves existing retry semantics.
No new particle-sized device-to-host observation or stream completion boundary is added.
The existing final state downloads remain.

The [maintenance guide](/Maelstrom/docs/compact-grid.md) owns layout, build and test
commands. `MAELSTROM_CUDA_SPATIAL_INDEX=sort` forces the retained path; automatic
admission is the default. The [settings contract](/docs/project/development/milestones/05/scene-settings-contract.md)
records this execution-only diagnostic exception to environment-variable input
resolution. It does not select physics or change recorded numerical inputs.

## Correctness and resource evidence

The complete ordered-row harness compares grid, sorted GPU and independent CPU
results, including empty/single inputs, support-threshold neighbours, exact cell
boundaries, negative coordinates, dense/coincident and sparse inputs, lattices,
fixed-seed random positions, non-power-of-two counts, large coordinates and fallback.
Every row is checked for interval length, ordering, duplicates, self exclusion and
index range. Repeated builds exercise scatter nondeterminism. Complete row comparison
extends through 33,001 particles; the independent grid-scan ceiling test checks
all cell offsets and the complete 2,097,152-index permutation and cell membership.

A separate twelve-step test compares every position/velocity bit, identities, CFL
diagnostics, containment flags and acceptance, with XSPH and vorticity enabled.
Existing CPU-reference, error-priority, cancellation, rollback and retry checks
also run with both index policies. The final main benchmark adds exact final-state
hashes against the untouched source control for every size, distribution and pair;
these large-state hashes supplement the complete-row tests rather than replace them.

Final-backend CUDA unit checks passed **47 per policy**. Public CUDA boundary and
execution checks passed **10 per policy**. The earlier isolated PC ordinary suite
passed **396 tests, 79 skipped** before the final allocation-only adjustment. The
final local CPU/viewer suite passed **392 tests, 25 skipped**. Those skipped graphics,
encoder and specialised tests are not reported as executed. Strict CUDA Clippy and
native injected-driver tests passed; the native bridge also passed AddressSanitizer
and UndefinedBehaviorSanitizer. Final Compute Sanitizer memory/synchronisation
runs each passed six selected grid hardware tests with zero errors; race checking
passed the complete-row harness with zero hazards. Their actual logs are retained.

Final review moved grid-build errors to diagnostic slot two. Count/fill never skip
a lower identity because another row reported a current-pass error. Multi-block
injected fill errors and invalid grid coordinates/bounds exercise this separation.

The first moving-grid implementation also exposed allocation churn. A 17-step,
262,144-particle dense trace had 24 allocations and 10 frees, versus 14 initial
allocations for the sorted control. Bounded geometric reservation reduced that to
15 allocations and one free, with the same 1,088 grid-path kernel launches and 357
stream waits. A hardware test turns 500 small dimension increases into two reservations.
The solver JIT register count stayed 59 with 16 local bytes in both original and
candidate modules; a register-count increase did not explain the acceptance timing.
No numerical-kernel split or unrelated host-acceptance redesign was introduced.

## Measurement method and identity

Measurements ran on `ssh pc`: Ryzen 9 7900X, RTX 4070 (12,282 MiB reported), WSL2,
driver 610.88, CUDA 13.3.73, G++ 13.3.0 and Rust 1.96.0. Release CUDA builds use
compute_89 and the existing precise arithmetic flags. No installed command, driver,
clock/power setting or Git ref was changed. The original control was reconstructed
with `git archive` into an independent source/target directory, with only the
public-API benchmark example added. The delivered source is uncommitted.

Production source SHA-256: `e4a273989f15929040df6ad47b8241ee31dc7f6845537e61a7e8de2cf3b1ec62`.

The [evidence package](/docs/project/development/assets/compact-grid-v1/README.md)
retains source manifests, executable/PTX hashes, every observation, raw stdout/stderr,
test and sanitizer logs, profiles, rejected setup attempts and earlier implementations.
The native attribution executable and PTX are byte-identical before and after the
Rust allocation-growth fix, so their component measurements remain applicable;
complete Simulation measurements were re-collected for the delivered source.

Each main case has five alternating original/candidate process pairs. The final
complete-step campaign uses **five accepted warm-up steps and twelve measured
steps**, with eight PBF iterations, refinement four, support 0.1 m, device zero,
block 128, default effects and no planes. Initial lattice spacings are 0.05 m
(normal), 0.035 m (dense) and 0.4 m (sparse). Physics evolves during these short runs;
matched policies perform identical accepted work. The reported variant statistic
is the median of each process's twelve-step median. Ratios are the median of the
five matched process ratios and can differ from the ratio of variant medians.

Native attribution uses static unit-radius/unit-width lattices at spacings 0.6,
0.4 and 4.0. It warms one complete discovery, then records ordinary wall time and
separate CUDA-event index/count/fill/row-sort timings. Discovery wall time includes
prefix, total readback, reservation, fill and checked completion. These static
component workloads differ from the evolving physical simulations; do not add
component medians to reconstruct a full timestep. Process construction, hashing,
output and profiling remain outside primary step clocks. No rendering is measured.

### Native component medians

Milliseconds, sorted path → compact grid or automatic fallback; values are rounded.

| Distribution | Particles | Index | Count | Fill | Row sort | Complete discovery |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| normal | 65,536 | 0.183 → 0.045 | 0.232 → 0.129 | 0.302 → 0.221 | 0.057 → 0.057 | 0.978 → 0.650 |
| normal | 262,144 | 0.547 → 0.109 | 1.106 → 0.759 | 1.203 → 0.902 | 0.219 → 0.214 | 3.520 → 2.390 |
| normal | 1,048,576 | 3.321 → 0.332 | 2.910 → 1.939 | 4.366 → 3.553 | 1.068 → 1.066 | 12.955 → 7.974 |
| normal | 2,097,152 | 6.524 → 0.558 | 7.761 → 5.426 | 10.698 → 10.281 | 1.992 → 1.989 | 29.544 → 20.414 |
| normal | 4,194,304 | 14.226 → 1.086 | 11.834 → 9.383 | 23.840 → 23.229 | 4.011 → 4.001 | 58.974 → 41.982 |
| dense | 65,536 | 0.171 → 0.042 | 0.365 → 0.239 | 0.550 → 0.478 | 0.274 → 0.274 | 1.582 → 1.242 |
| dense | 262,144 | 0.551 → 0.109 | 1.887 → 1.489 | 4.052 → 4.010 | 1.250 → 1.250 | 8.379 → 7.450 |
| dense | 1,048,576 | 3.137 → 0.284 | 4.492 → 3.037 | 22.908 → 22.565 | 4.537 → 4.536 | 37.391 → 32.529 |
| dense | 2,097,152 | 6.589 → 0.540 | 13.293 → 10.373 | 51.264 → 49.670 | 9.123 → 9.068 | 85.180 → 74.143 |
| dense | 4,194,304 | 14.248 → 1.034 | 18.729 → 12.622 | 110.777 → 105.739 | 18.401 → 18.401 | 172.063 → 146.307 |
| sparse | 65,536 | 0.175 → 0.179 | 0.043 → 0.044 | 0.044 → 0.044 | 0.019 → 0.019 | 0.437 → 0.423 |
| sparse | 262,144 | 0.554 → 0.553 | 0.149 → 0.149 | 0.150 → 0.150 | 0.074 → 0.074 | 1.227 → 1.225 |
| sparse | 1,048,576 | 3.327 → 3.327 | 0.565 → 0.565 | 0.555 → 0.555 | 0.327 → 0.327 | 5.716 → 5.734 |
| sparse | 2,097,152 | 6.807 → 6.803 | 1.146 → 1.147 | 1.128 → 1.128 | 0.711 → 0.711 | 11.588 → 11.592 |
| sparse | 4,194,304 | 14.308 → 14.322 | 2.048 → 2.049 | 2.015 → 2.016 | 1.378 → 1.381 | 23.003 → 23.036 |

At 4,194,304 normal particles, index construction falls from 14.226 to 1.086 ms;
complete discovery falls from 58.974 to 41.982 ms. Row sorting remains effectively
unchanged. Every sparse native case actually selects the sorted fallback.

### Complete accepted timestep

Milliseconds, untouched original source → delivered automatic grid policy.

| Distribution | Particles | Original median | Delivered median | Median paired speedup | Paired range |
| --- | ---: | ---: | ---: | ---: | ---: |
| normal | 65,536 | 4.068 | 3.633 | 1.116× | 1.114–1.120× |
| normal | 262,144 | 11.466 | 10.273 | 1.123× | 1.098–1.217× |
| normal | 1,048,576 | 75.302 | 70.120 | 1.071× | 1.054–1.074× |
| normal | 2,097,152 | 158.904 | 148.872 | 1.067× | 1.056–1.079× |
| normal | 4,194,304 | 315.143 | 292.336 | 1.080× | 1.075–1.086× |
| dense | 65,536 | 5.406 | 4.756 | 1.131× | 1.122–1.137× |
| dense | 262,144 | 18.576 | 17.248 | 1.078× | 1.065–1.084× |
| dense | 1,048,576 | 114.148 | 106.361 | 1.068× | 1.041–1.087× |
| dense | 2,097,152 | 243.287 | 230.303 | 1.053× | 1.049–1.078× |
| dense | 4,194,304 | 490.316 | 460.922 | 1.069× | 1.052–1.080× |
| sparse | 65,536 | 1.626 | 1.672 | 0.990× | 0.972–1.003× |
| sparse | 262,144 | 3.964 | 3.972 | 1.003× | 0.993–1.033× |
| sparse | 1,048,576 | 47.743 | 48.057 | 0.993× | 0.975–1.011× |
| sparse | 2,097,152 | 97.733 | 97.868 | 0.998× | 0.994–1.017× |
| sparse | 4,194,304 | 200.089 | 199.219 | 1.004× | 0.991–1.015× |

All normal and dense case medians improve. Sparse results have mixed small changes
and overlapping variability; there is no sparse acceleration claim. The additional
8,000/110,592-particle normal controls give 1.839 → 1.701 ms and 5.773 → 5.108 ms.
These short lattice observations do not establish long-duration impact or viewer
performance, other-device gains, or statistical significance.

Early one-warm-up/three-step observations showed substantial acceptance-stage
variation, especially the sparse 262,144 case, whose measured steps could fall from
about 11 to 4 ms. A fixed longer-warm-up follow-up was specified and retained
separately; it did not reproduce the sparse slowdown at its tested sizes. A dense
262,144 regression persisted and motivated the allocation trace and growth fix.
The final matrix above uses the delivered source and longer protocol throughout;
no earlier sample was silently removed or pooled into it.

### Memory

The native normal 4,194,304-particle index layout requires 268,435,456 → 45,456,304
bytes. Native explicit device reservations total 987,875,408 → 764,896,256 bytes for
that static workload. Driver-observed growth and all other sizes/distributions
remain in `summary.json`. Explicit requested reservations exclude driver overhead
and differ from dynamic Simulation reservations with geometric growth.

Separate 20 ms whole-device `nvidia-smi` sampling of complete 4,194,304-particle
runs using five warm-up and twelve timed steps produced these observed peaks,
with a reported 1 MiB baseline in each case:

| Distribution | Original sampled peak (MiB) | Delivered sampled peak (MiB) |
| --- | ---: | ---: |
| normal | 1,307 | 1,107 |
| dense | 2,275 | 2,071 |
| sparse | 821 | 821 |

These are sampled whole-device peaks as reported by the driver, not exact
per-process maxima. The sampler can miss shorter allocation-replacement transients;
its timing values are excluded from ordinary performance observations.

## Decision, limits and next work

Retain under the [assessment policy](/docs/project/development/milestones/05/performance-assessment.md):
exact tested behaviour, faster representative complete steps, much cheaper cell
construction and smaller normal-domain memory outweigh the extra bounded scan and
fallback machinery. Checked numerical work, all retained solver optimisations,
row sorting, CPU backends, recorded inputs and rendering remain in place.

The admission thresholds are memory bounds rather than an optimal crossover for
every domain. Very small counts below the extra 8,000-particle timing control,
other GPUs/toolchains, all possible sparse shapes and long evolving impacts were
not performance-qualified. Dense explicit neighbour lists still require quadratic
space in the coincident limit; there is no truncation or neighbour cap. Real device
loss and physical VRAM exhaustion were not induced; injected native failures cover
allocation/retry and uncertain-completion ownership. Private native consumers must
rebuild against the matching 152-byte settings ABI. Graphics and encoder opt-ins
remain outside this spatial-index qualification.

The highest-value next investigation is accepted-state readback, materialisation
and host validation. Stage attribution, not a transfer-bandwidth assumption, places
that combined phase at about 154 ms, ahead of roughly 60 ms of neighbour discovery
for the large normal lattice. The dense case instead has about 164 ms of Jacobi
work, 155 ms of acceptance and 127 ms of neighbour discovery. Split copies,
allocation/packing, validation and old-snapshot destruction before
choosing a change; preserve infallible current snapshots, numerical checks and
transactional acceptance. This is a next target, not an implemented optimisation.

Re-audit the retained observations with:

```sh
python3 -m tools.performance.compact_grid_report docs/project/development/assets/compact-grid-v1
```

No commit, push, branch/tag change or parent gitlink advancement was performed.
