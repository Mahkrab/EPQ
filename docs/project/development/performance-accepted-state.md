# CUDA accepted-state host storage reuse

**Retain.** Reusing final host staging and alternating accepted/spare particle storage
removes repeated large allocations, first-touch initialisation and frees. On the primary
RTX 4070, complete 4,194,304-particle accepted steps improve from **289.279 to 164.068 ms
normal (1.768x matched speedup)** and **449.978 to 324.048 ms dense (1.390x)**.
All fifteen final cases preserve exact final state and measured diagnostic hashes.
No numerical kernel, formula, precision, validation policy, public API or ABI changes.

## Actual dataflow and decision

The clean starting Maelstrom HEAD was `b495255e834946aeed18edb70c27e131e82a69be`.
The [pre-edit dataflow map](/docs/project/development/assets/accepted-state-v1/dataflow.md)
traces current source and call sites, rather than inferring ownership from names.
`Simulation::step_inner` calls `CudaSolver::step`; checked native operations write private
working vectors and complete their diagnostics before final readback. `Context::download`
formerly reserved and initialised fresh vectors for slot 2 positions and slot 3 velocities.
The latter contains the existing containment trailer. Identity comes from the accepted
host state. Native `solver_call(HostAccess)` pushes context, drains pending stream work,
executes synchronous Driver `cuMemcpyDtoH_v2`, then restores context.

Rust formerly packed a fresh third vector, destroying position staging while packing and
velocity staging on return. Simulation validates ascending identities and finite position/
velocity in the same order, performs the existing containment fallback if flagged, and
polls cancellation. Native accept exchanges accepted/working device pointers without
Driver calls. Host Snapshot replacement then formerly destroyed the preceding allocation.
GPU accepted slots 0/1, scratch, index, neighbours and diagnostic storage remain resident.
Final readback is 12*N position bytes plus 12*N+16 velocity/trailer bytes for nonempty input.
Earlier summaries and neighbour totals belong to earlier stages.

Snapshots are immediate infallible immutable host borrows; clones are independent.
The application worker clones every accepted state into an Arc observation. Viewer and
export clients consume those particles; render/gpu converts positions to camera-relative
centres and velocities to colour fractions and uploads a separate wgpu buffer. Offscreen,
video, cached playback and headless consumers also require host observations. Lazy GPU-only
snapshots would change failure/API behaviour and are out of scope. Observation clones,
rendering, export, hashing and process setup/teardown stay outside the solver clocks.

## Attribution before selecting the change

All fifteen baseline size/distribution cases were instrumented before production edits.
The initial large normal observation put 52.9 ms in staging initialisation, about 10.3 ms
in D2H calls, 76.9 ms in packing/position release, 5.0 ms in host validation and 13.5 ms
in old-snapshot release. This supported reuse before implementation. The refined diagnostic
campaign below repeats both source variants separately from ordinary timing.

Milliseconds; representative 4,194,304-particle cases. Each entry is the median of twelve
instrumented steps after five warm-up steps. Inner transfer/initialisation rows refine the
readback paths; do not add them again to position/velocity totals. Column medians need not
sum to the outer median. Per-step serial reconciliation is retained in the audit inputs.

| Stage | Normal control | Normal candidate | Dense control | Dense candidate |
| --- | ---: | ---: | ---: | ---: |
| Preceding step wall work, outside acceptance | 132.466 | 134.089 | 291.630 | 293.737 |
| Checked velocity reconstruction/effects, including their waits | 0.412 | 0.428 | 0.430 | 0.438 |
| Position readback path, outer | 31.741 | 4.708 | 32.321 | 4.750 |
| Velocity readback path, outer | 31.341 | 4.544 | 31.664 | 5.262 |
| Staging reservation, both buffers (nested) | 0.023 | 0 | 0.025 | 0 |
| Staging initialisation, both buffers (nested) | 52.385 | 0 | 53.116 | 0 |
| Synchronous D2H calls, both buffers (nested) | 10.529 | 9.193 | 10.783 | 9.952 |
| Explicit pre-transfer completion boundary, each (nested) | <0.001 | <0.001 | <0.001 | <0.001 |
| Particle packing, including baseline position-staging destruction | 75.602 | 14.243 | 75.913 | 14.612 |
| Host identity/finite validation | 4.932 | 5.099 | 4.968 | 5.116 |
| Velocity-staging destruction | 5.793 | 0 | 5.973 | 0 |
| Remaining checks and device promotion | 0.001 | 0.001 | 0.001 | 0.001 |
| Snapshot construction/swap or swap/recycle | <0.001 | <0.001 | <0.001 | <0.001 |
| Old-snapshot destruction | 13.194 | 0 | 13.105 | 0 |
| Unassigned serial residual, per-step reconciliation | 0.091 | 0.082 | 0.093 | 0.100 |
| **Outer acceptance wall time** | **163.087** | **29.079** | **164.602** | **30.274** |

Both distributions transfer **100,663,312 bytes** per final readback, unchanged. Candidate
staging preparation measures about 0.00005 ms for both vectors after warm-up; zero above
means no growing reservation or element initialisation, not a claim of zero instructions.
Output-vector reservation remains inside packing; the baseline reserve itself is tiny,
whereas filling fresh pages is expensive. Trailer decoding/raw handling is inside packing.
There is no separate expensive diagnostics-object allocation. Snapshot construction is
inside the swap timer. The residual bounds remaining wrapper work, diagnostic output,
field moves and timing gaps; it is not secretly assigned to DMA.

These are directly measured host wall intervals. Preceding step wall time includes host
work as well as GPU work and is not labelled pure GPU execution. The explicit final-copy
wait is effectively empty because checked velocity operations already drained the stream.
Separate Nsight device activity gives median individual 48 MiB DMA durations of 4.371 ms
control and 4.609 ms candidate in a two-measured-step normal trace, after five warm-ups.
Those device durations exclude pageable Driver/API overhead and do not measure Rust work.
All final copies are synchronous, and host packing follows their completion. There is no
claimed overlap, removed GPU work, additional validation kernel or added completion boundary.

The inference supported by these observations and allocator traces is that repeated fresh
host pages/materialisation/destruction dominate avoidable acceptance cost. Page-fault
observations reinforce that explanation. D2H bandwidth did not become faster in the device
trace. Pinned memory, extra asynchronous machinery, lazy snapshots and GPU-side validation
were considered but not implemented: they address a much smaller cost or complicate the
existing boundary. Host validation remains intact. These are considered alternatives,
not fabricated failed experiments.

## Implementation and failure behaviour

`src/cuda/native.rs` adds synchronous downloads into reusable initialised vectors and a
private recoverable reservation helper. `src/cuda/solver.rs` owns position/velocity staging
and a spare particle vector. Packing reads staging by reference. `src/simulation/mod.rs`
returns the old vector to the solver only after successful device and host promotion.
The [implementation guide](/Maelstrom/docs/accepted-state.md) owns maintenance details.
The example additionally hashes every measured CFL/counter outcome using float bits;
that identical diagnostic harness is also installed in the independent control.

There is no writable alias of the public snapshot. Reserve happens before length changes;
failed growth preserves storage. Simulation particle count is fixed, so exact high-water
reservations are bounded and geometric growth adds no value here. Byte arithmetic retains
the existing checked native limits and Vec overflow checks. No ABI field, FFI entry point,
CUDA Runtime dependency, pinned allocation or renderer change is introduced.

Existing host validation, containment fallback, error priority and final cancellation
remain before commit. Failed downloads only affect private staging; uncertain native
execution still poisons its resource. Recoverable allocation failure remains retryable.
Rejected materialised output may be dropped, and a later retry may need another spare
allocation. Steady-state reuse is promised for successful fixed-count steps, not arbitrary
failure histories. Native promotion and host replacement have no new fallible work between
them. Persistent storage is released normally when the solver drops; no background thread
or deferred per-step destruction queue is used.

## Ordinary complete-step qualification

Primary PC: Ryzen 9 7900X / RTX 4070, WSL2, driver 610.88, CUDA 13.3.73, Rust 1.96.0,
G++ 13.3.0. Ordinary release build, compute_89 and existing precise arithmetic flags; no
clock/power/driver changes. Separate source and Cargo target directories hold the archived
untouched production control and final candidate. Their PTX SHA-256 is identical:
`1451970eb82876fba1f93500d391f44ee97e698f826e3c127b8c3bcbf19d7c4f`.

Control production fingerprint: `e4a273989f15929040df6ad47b8241ee31dc7f6845537e61a7e8de2cf3b1ec62`.
Delivered candidate: `d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662`.
The audit compares all production file hashes with the delivered tree and admits only the
three modules above as changed. Executable hashes and full manifests are retained.

The compact-grid workload is unchanged: refinement four, eight iterations, support 0.1 m,
block 128/device zero, effects enabled, no planes, spacings 0.05/0.035/0.4 m. Each case has
five alternating process pairs, five accepted warm-ups and twelve measured steps per
process. Variant medians are the median of five process medians. Matched speedups use the
five control/candidate process-median ratios; no significance test was performed.
| Distribution | N | Control ms | Candidate ms | Median pair speedup | Pair range |
| --- | ---: | ---: | ---: | ---: | ---: |
| normal | 65,536 | 3.576 | 3.530 | 1.018x | 1.003-1.056x |
| normal | 262,144 | 10.068 | 10.057 | 1.003x | 0.999-1.009x |
| normal | 1,048,576 | 68.737 | 37.348 | 1.846x | 1.825-1.854x |
| normal | 2,097,152 | 148.485 | 84.879 | 1.743x | 1.741-1.767x |
| normal | 4,194,304 | 289.279 | 164.068 | 1.768x | 1.757-1.780x |
| dense | 65,536 | 4.841 | 4.679 | 1.040x | 1.026-1.048x |
| dense | 262,144 | 16.902 | 16.852 | 1.002x | 1.001-1.009x |
| dense | 1,048,576 | 105.968 | 74.682 | 1.419x | 1.414-1.429x |
| dense | 2,097,152 | 226.540 | 164.322 | 1.376x | 1.353-1.383x |
| dense | 4,194,304 | 449.978 | 324.048 | 1.390x | 1.385-1.394x |
| sparse | 65,536 | 1.619 | 1.642 | 0.988x | 0.971-1.037x |
| sparse | 262,144 | 3.934 | 3.882 | 1.010x | 1.003-1.020x |
| sparse | 1,048,576 | 47.642 | 16.239 | 2.947x | 2.916-2.994x |
| sparse | 2,097,152 | 98.701 | 34.393 | 2.876x | 2.850-2.884x |
| sparse | 4,194,304 | 197.109 | 70.513 | 2.796x | 2.792-2.807x |

The 65,536 sparse case is 23 microseconds slower in variant medians, with paired ratios
0.971–1.037x. The earlier separate campaign also showed a small sparse slowdown. This is
reported as a bounded small-case trade-off, not a sparse-small acceleration or proof of no
regression. Diagnostic acceptance there is 0.518→0.508 ms, with practically identical
packing and validation; it does not establish a new CPU hot path explaining the ordinary
23 microseconds. Additional diagnostic output is material at that small scale, so it cannot
overrule ordinary timings. The simple reuse policy avoids an unqualified size threshold.
Its absolute cost and variable pair direction are acceptable beside consistent large-case
savings. No other workload has a median paired slowdown. All cases fit available memory.

The first complete campaign is retained separately, not pooled into these observations.
The collector's initial pooled-step descriptive medians were corrected to the established
median-of-process-medians convention from unchanged raw observations; all pair ratios are
unchanged. The original arithmetic remains retained and the maintained collector is fixed.

All five final matched ratios, in pair order:

| Distribution | N | Pair speedups |
| --- | ---: | --- |
| normal | 65,536 | 1.017586x, 1.020019x, 1.002600x, 1.013162x, 1.056399x |
| normal | 262,144 | 1.005868x, 0.999071x, 1.002945x, 1.009246x, 1.001107x |
| normal | 1,048,576 | 1.849212x, 1.854398x, 1.845852x, 1.839821x, 1.824662x |
| normal | 2,097,152 | 1.741450x, 1.747901x, 1.742765x, 1.767007x, 1.740797x |
| normal | 4,194,304 | 1.763200x, 1.780125x, 1.756685x, 1.777654x, 1.767932x |
| dense | 65,536 | 1.047958x, 1.042659x, 1.031240x, 1.040273x, 1.025550x |
| dense | 262,144 | 1.001838x, 1.001284x, 1.007341x, 1.000878x, 1.008837x |
| dense | 1,048,576 | 1.413909x, 1.427876x, 1.418802x, 1.418655x, 1.428558x |
| dense | 2,097,152 | 1.374869x, 1.352562x, 1.381828x, 1.383494x, 1.375955x |
| dense | 4,194,304 | 1.384759x, 1.389096x, 1.390017x, 1.393977x, 1.393713x |
| sparse | 65,536 | 0.987845x, 0.971382x, 1.037432x, 0.999250x, 0.980244x |
| sparse | 262,144 | 1.019390x, 1.010145x, 1.020377x, 1.003253x, 1.004694x |
| sparse | 1,048,576 | 2.947295x, 2.917671x, 2.915816x, 2.994215x, 2.971576x |
| sparse | 2,097,152 | 2.883709x, 2.876850x, 2.849965x, 2.863823x, 2.875570x |
| sparse | 4,194,304 | 2.807175x, 2.803521x, 2.795923x, 2.792998x, 2.792163x |

## Correctness and dynamic checks

The final audit requires all 150 observations / 1,800 measured steps, complete pair coverage,
identical final identity/position/velocity hashes and measured CFL/counter diagnostic hashes
across variants and repetitions. All pass. Every final host/device transfer still has its
original size. The separate twelve-step exact-state policy test retains XSPH, vorticity,
containment and diagnostics checks. CPU-reference and deterministic repeated-run checks
remain in the existing suites; no approximate comparison replaces the principal hashes.

Executed verification:

- Final-source strict CUDA Clippy (`--all-targets -- -D warnings`) and formatting passed.
- CUDA unit suites passed **50 tests per policy**, automatic compact grid and forced sort.
  New tests cover empty/one/large inputs, four repeated steps through 1,048,576 particles,
  staging and spare pointer/capacity reuse, growing/shrinking staging, capacity overflow,
  injected failures at each of three host growth points, intact accepted host/device state
  and successful exact retry. The allocation hook is thread-local and test-only.
- Public CUDA boundary/execution suites passed **10 per policy**, covering all supported
  cancellation boundaries, rollback/retry, error priority and replay. Existing deferred
  plane/numerical failure tests remain enabled in the unit suites.
- Native injected Driver tests passed, including allocation, launch, D2H, synchronization,
  poisoning, uncertain-completion ownership, cleanup and competing error priority. The same
  native suite passed combined ASan/UBSan with leak detection enabled.
- Compute Sanitizer memcheck and synccheck each passed all **three accepted-state residency
  tests**, zero errors. No kernel changes were made; racecheck was not run for this host
  change and no racecheck claim is made.
- The complete local CPU/viewer suite passed **392 tests, 25 opt-in skips**. The primary-PC
  ordinary CUDA/viewer suite passed **397 tests, 82 skips**, before the final equivalent
  public-Simulation allocation-failure assertions were added to the ignored test. The final
  selected CUDA runs above include those assertions. These ordinary-suite skips include
  explicitly opted-in graphics/encoder and hardware tests; selected CUDA hardware tests
  were executed separately, not assumed to have run in the ordinary suite.

The no-viewer local ordinary run failed one existing cache CLI exit-code expectation;
the untouched control independently reproduced that same failure. Viewer-enabled suites
pass. Local CUDA Clippy could not build without a toolkit; the required strict check ran
successfully on the PC. Logs retain both limitations and the corrected first Clippy
borrow-check error. No skipped or failed scope is described as passed.

## Resource observations

Separate allocator probes at 4,194,304 normal and dense particles each record twelve steps
after five warm-ups. Per step, all Rust allocation/free counts fall **6/6→3/3**; the remaining
small/summary allocations are unchanged scope. Particle-sized allocation/free counts fall
**3/3→0/0 on every sample**. No particle-sized capacity growth occurs after warm-up.
Encoded requested sizes and event order are retained, rather than inferred solely from RSS.

The four acceptance buffers require **369,098,768 bytes (352 MiB + 16 bytes)** at this size:
two 128 MiB particle vectors and two 48 MiB staging vectors plus trailer. Baseline acceptance
already required that simultaneous old/new/staging overlap, but returned to a 128 MiB snapshot
between steps. Candidate retains the 352 MiB between steps: **224 MiB + 16 bytes more persistent
host storage**. Across all traced Rust allocations, high-water rises only about 1 MiB,
**370,152,220→371,200,798 bytes** normal (dense differs by one byte), because existing summary
scratch now overlaps persistent staging. These counts exclude native/Driver/library memory.
The persistent allocations are freed once at solver teardown, outside the established step
clock; there is no recurring deferred destruction workload.

| Largest case | Peak RSS control/candidate (KiB, OS high-water) | Minor faults control/candidate | GPU sampled peak control/candidate (MiB) |
| --- | ---: | ---: | ---: |
| normal | 466,056 / 465,792 | 1,056,886 / 139,336 | 1,107 / 1,107 |
| dense | 465,856 / 465,992 | 1,056,885 / 139,338 | 2,071 / 2,071 |
| sparse | 466,056 / 465,996 | 1,056,886 / 139,333 | 821 / 821 |

RSS/faults include complete process setup, warm-up, steps, hashing and teardown, not only
acceptance. Each memory observation is a separate run and is excluded from timing. GPU
figures use the established 20 ms whole-device sampler, baseline 1 MiB; sampled peaks can
miss shorter transients and are not exact per-process maxima.

Explicit device reservation high-water is unchanged at **984,063,496 bytes normal** and
**1,997,654,148 bytes dense**. Requested old/new replacement overlap reaches **1,021,965,528**
and **2,033,426,172 bytes** respectively. These evolving-Simulation reservations differ from
the compact-grid static native probe. The audit requires identical reservation counts and
high-water values across variants for all fifteen diagnostic cases. No pinned storage was
introduced; the existing 32-byte mapped diagnostic mirror remains unchanged. The modest
peak overlap and unchanged RSS/GPU observations justify retaining bounded persistent host
capacity in exchange for substantial repeated-step savings.

## Reproduction, decision and limits

The [versioned evidence package](/docs/project/development/assets/accepted-state-v1/README.md)
retains the control source archive, production and tool manifests, implementation patch,
raw ordinary and diagnostic observations, all five pair ratios, allocation events, memory
samples, Nsight traces, failure/sanitizer/test logs, earlier campaigns and audit scripts.
Build/test/storage commands live in the implementation guide; collectors start new
simulations. Regenerate the report and validate raw data from EPQ root:

```sh
python3 -m tools.performance.accepted_state_report docs/project/development/assets/accepted-state-v1
```

**Retain** under the existing performance assessment policy: exact tested behaviour,
unchanged contracts, large reproducible complete-step savings and bounded peak resources
justify the simple ownership change. The acceptance reduction is accompanied by real outer
step reduction; it is not moved into another per-step timer. The sparse-small trade-off and
higher persistent host footprint remain explicit.

No claim is made for other GPUs/toolchains, long fluid trajectories, real device loss,
VRAM/physical-host exhaustion, viewer FPS, rendered timing or complete CLI speedup. Injected
recoverable host failures and native uncertain-completion paths do not demonstrate recovery
from actual hardware loss. The exact data and ownership reasoning cover the tested finite
trajectories and supported failures, not all possible memory corruption. No scientific
acceptance criteria, PBF work, rendering or CPU backend were revised. Final diff/source
review confirms unrelated tracked edits are unchanged; EPQ/Maelstrom HEADs, branches/tags,
index and parent gitlink were preserved. No commit or push was made.
