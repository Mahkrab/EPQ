# Why faster render preparation reduced simulation advancement

The most likely explanation is **increased rendering demand per second competing
with the CUDA worker**, rather than a slower solver implementation. Removing the
CPU encoding pass lets the existing redraw loop submit roughly twice as often.
The application spends the saved time on more buffer initialisation, staging
copies, drawing and presentation. Most of the additional worker time is recorded
inside its synchronous solver call; snapshot cloning contributes a smaller part.
GPU/driver interference is the leading explanation for the dominant part, while
host memory and scheduling remain plausible contributors.

This is a supported diagnosis, **not a completed causal hardware attribution**.
SSH to the primary RTX4070 PC timed out throughout this investigation. No new
hardware experiments ran. The findings below come from independent current-source
analysis, executable disassembly and new analyses of retained raw observations.
Isolated diagnostic sources and explicit counterfactual experiments are prepared,
but their native probes have not been compiled or run. The distinction matters:
existing GPU timestamps and whole-device utilisation do not prove which shared
resource causes the slowdown.

The [evidence index](assets/viewer-throughput-investigation-v1/README.md) links raw
inputs, scripts and the [preservation audit](assets/viewer-throughput-investigation-v1/final-audit.json).
The [previous assessment](performance-render-preparation.md) remains unchanged.
No production optimisation or pacing change was implemented.

## Current source and independent dataflow review

The latest delivered Maelstrom checkout remains clean at
`a8bba43415de4016be35df526fa8ba96427f9085`, fingerprint
`d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662`.
It matches the previous untouched control. Independent source review covered the
worker/observation slot, redraw scheduling, render preparation/submission, CUDA
step coordination and native Driver completion boundary. The locked wgpu30.0.1
implementation was inspected as well.

The [worker](../../../Maelstrom/src/application/worker.rs) repeatedly:

1. Calls `step_with_cancellation`, which returns only after acceptance or failure.
2. Clones the accepted host snapshot into a new immutable Arc.
3. Replaces the published observation under a mutex and starts the next step.

The viewer clones the observation and Arc while holding that mutex briefly. It
releases the lock before particle preparation and graphics submission. No solver
storage is protected by the observation mutex, and no viewer callback runs in the
worker. However, replacing the old Arc can destroy its particle vector on the
worker if no viewer reference remains. Publication timing therefore includes
possible destruction as well as lock acquisition; it cannot be called pure mutex
wait. Observation ownership and timing can change even with identical source.

The [redraw loop](../../../Maelstrom/src/viewer/mod.rs) requests another frame when
its16ms deadline expires. It has no accepted-observation-driven admission policy.
When redraw costs about42ms or20ms, both exceed the16ms interval, so faster
preparation permits more redraws. There is no newly introduced worker command or
physics dependency. The fixed camera, FIFO mode and renderer policy are unchanged.

The byte-view candidate changes an application CPU representation only.
`create_buffer_init(VERTEX)` still creates mapped-at-creation initialisation
storage and copies supplied bytes. Because the buffer has no MAP_WRITE usage,
wgpu-core uses a staging buffer; unmap queues a staging-to-destination copy in
pending writes. Queue submission subsequently processes those writes and render
commands. The GL backend also performs buffer creation/destruction and GL command
processing. Source excerpts and hashes are retained in `dependency-source/`.
The exact low-level GL map/emulation branch depends on adapter capabilities; no
unmeasured physical DMA volume is asserted.

The [CUDA solver](../../../Maelstrom/src/cuda/solver.rs) has repeated ordered
observation/diagnostic boundaries, plus final host downloads and acceptance.
The [native bridge](../../../Maelstrom/native/bridge.cpp) drains pending work with
`cuStreamSynchronize` at observation/host-access boundaries. Its recorded solver
wall time includes host preparation/validation, launches, waits, downloads,
descheduling and acceptance work. It is not pure kernel execution time. CUDA and
wgpu use independent contexts/resources without application-level interop, but
share the physical GPU and host memory/driver resources. Nothing here guarantees
that more graphics submissions leave CUDA completion latency unchanged.

## New analysis of retained ordinary measurements

`reanalyse.py` independently reads the original five alternating normal1M pairs.
Besides the original fixed-wall comparison, it measures worker acceptance times
for exactly steps200 through600. This avoids comparing different physical
progress reached at equal elapsed time and bypasses observation coalescing.

Candidate/control accepted-rate ratios over that equal-step range are:

`0.940033, 0.948464, 0.944912, 0.940854, 0.953907`.

Their median is **0.944912**, a **5.508831% loss**. All five still regress.
The prior fixed-wall median loss was5.264865%; this is a different, explicitly
labelled analysis of the same raw processes, not a new replication campaign.
The slowdown therefore persists in actual worker acceptance timestamps and at
equal numerical progression. It is not explained by a changed observation count
or solely by the slower variant reaching an earlier physical state.

Cumulative worker intervals also locate the lost time. These are means over
accepted steps, followed by an arithmetic mean across the five processes:

| Ordinary normal1M interval | Control, ms/step | Candidate, ms/step | Difference |
| --- | ---: | ---: | ---: |
| Observed worker cycle | 63.413902 | 66.957260 | +3.543358 |
| Inside solver call | 45.900348 | 48.622239 | +2.721892 |
| Snapshot clone | 17.358667 | 17.994384 | +0.635716 |
| Unattributed residual | 0.154887 | 0.340637 | +0.185750 |

About77% of the recorded increase is inside the solver,18% in cloning and5% in
the residual. This is timing location, not causal resource attribution. Solver
and clone intervals are serial on one worker thread, so their cumulative means
can be compared with its cycle. The ordinary residual also includes publication,
unrecorded work and observation-endpoint mismatch; it is not an exact lock timer.
No overlapping viewer, worker and GPU medians are added together.

## More work per second despite cheaper frames

The separate common-clock diagnostic C/T processes, restricted to the same
steps200–600, show:

| Quantity | Control | Candidate |
| --- | ---: | ---: |
| Successful host present calls/s | 23.927882 | 49.795119 |
| Graphics API payload supplied/s | 454.344 MB | 945.527 MB |
| Sum of redraw CPU wall intervals / elapsed second | 0.947578 s | 0.953324 s |
| Centre preparation wall intervals / elapsed second | 0.451639 s | 0.522931 s |
| Encoding wall intervals / elapsed second | 0.242025 s | 0.000003 s |
| Buffer API wall intervals / elapsed second | 0.052857 s | 0.105020 s |
| Queue-submit CPU wall intervals / elapsed second | 0.019688 s | 0.037241 s |

MB here is decimal. Payload is the supplied logical byte count, not measured bus
traffic. Redraw intervals include blocking calls; they are not thread CPU-time
measurements. Nevertheless, the loop remains occupied about95% of wall time in
both variants. The CPU saving does not become a comparable idle budget.
Unchanged per-frame backend work is repeated about twice as often.

In the original diagnostic fixed windows, reused frames rise from238/717 frame
transitions to1042/1492, about33% to70%. More rendering is of an already observed
accepted state with the fixed camera. This is expected from the current scheduler,
not snapshot corruption. Overlay/status rendering still has its existing purpose.

The same diagnostic equal-step range gives mean solver45.513→48.702ms,
clone17.070→17.695ms and publication0.098→0.419ms. Publication has occasional
multi-millisecond events in both variants, more often in the candidate. Its total
increase is too small to explain the dominant solver interval growth. Existing
publication timers do not separate waiting, update or old-snapshot destruction;
the prepared probe does.

## What alternative explanations survive

- **Changed numerical work or solver implementation:** unsupported by the source
  diff, unchanged native/PTX identities, equal-state guard hashes and ordinary
  headless parity in the prior evidence. New disassembly comparisons also match
  worker, Simulation step and all six retained CUDA-step monomorphisations after
  relocation addresses are normalised. This comparison does not prove identical
  runtime data, GOT bindings, code placement or cache behaviour.
- **Observer counting or physical evolution:** the equal accepted-step analysis
  independently reproduces the loss. First invalid diagnostic clock rows are not
  used. Ordinary worker acceptance traces are independent of frame acquisition.
- **A different renderer or visual workload per normal1M frame:** prior per-frame
  records show the same impostor path without indexed fallback. Exact vertex and
  image comparisons remain valid. More total frames are a real workload change.
- **One large observation lock:** the lock is released before drawing. Existing
  publication time is a small contributor; the entire3.54ms cannot be assigned to
  that path. Smaller lock/destruction effects remain possible.
- **Simply more CPU byte allocations or page faults:** the prior resource probes
  show fewer bytes/faults and lower RSS in the candidate. Per-redraw allocation
  count falls251→248, but almost doubling redraw rate increases the number of
  small allocations per second. Native/driver allocation traffic is outside those
  Rust counters. This evidence does not rule out allocator/memory interference.
- **GPU saturation as a proved fact:** unestablished. Scene timestamp medians per
  normal1M frame remain around1.14ms, while more frames require more scene work.
  Those separate synchronous probes omit parts of upload/presentation and perturb
  pacing. Whole-device utilisation medians56→58% are neither per-engine occupancy
  nor a CUDA scheduling trace. GPU/driver waits, host memory pressure, OS scheduling
  and clock/power behaviour have not been separated.
- **One universal percentage for every particle count:** not supported.65K/262K
  viewers already run near the16ms scheduler cadence and show throughput parity.
  The one ordinary normal2M candidate screening run is much worse than its later
  diagnostic companion, which also has a different redraw rate. This unmatched
  variability remains an open observation; it is not silently explained by the
  normal1M diagnosis. The robust repeated case is normal1M.

The strongest causal chain supported by code and observations is thus: cheaper
CPU preparation permits more submissions; the same backend/scene work happens
more often; the worker spends longer in an otherwise unchanged synchronous solver
and clone path. **GPU/driver interference is the leading dominant-resource
hypothesis**, with host memory/scheduling/destruction as possible secondary or
alternative contributors. It would be premature to label the full5% specifically
as slower CUDA kernels, PCIe bandwidth exhaustion or a mutex bottleneck.

## Most valuable next step and success measure

First restore primary-PC SSH and reproduce ordinary C/T with viewer profiling
disabled, using the worker acceptance trace only. Then run the prepared
[causal experiment plan](assets/viewer-throughput-investigation-v1/experiment-plan.md):
match candidate submission cadence to the control; omit particle draws while
retaining CPU preparation/buffers; and double the control scene pass while retaining
its buffer/preparation rate. Coarse worker CPU/stage, native host-wait/download and
publication wait/body clocks distinguish the resource paths without changing
kernel work or adding GPU synchronisation. All interventions are diagnostic-only.

The first discriminating result is whether matching graphics demand restores the
lost accepted throughput consistently over equal-step and fixed-wall windows.
A restoration should bring candidate/control acceptance close to ordinary baseline
variation, rather than just improve host present rate. If it does, GPU-work-only
interventions and native wait deltas can separate scene/driver pressure from host
allocation/CPU effects. If it does not, investigate source-buffer allocation/map
behaviour and scheduling before proposing render-demand control.

Confirm the informative comparison with five alternating independent pairs on
normal1M, then representative2M/4M scenes. Retain exact physics/diagnostic and vertex
inputs; report accepted steps/s first, with observation age, p95/p99 frame-return
latency, redraw CPU, real fallback and memory alongside it. A useful future change
must recover throughput without sacrificing correctness or responsiveness.
No production pacing policy, cache, buffer reuse or solver change is justified for
installation by the present investigation alone.

## Executed scope and preservation

Executed here: fresh Git/source inspection; independent worker/renderer/native and
locked-backend code review; equal-step and cumulative-interval analyses of all five
ordinary pairs; common-clock demand/publication analysis; eight normalised function
comparisons; and Rust `cargo check --locked --offline --features viewer` for the
isolated control probe. The latter is a local type check, not a CUDA link, native
probe test or performance measurement. Existing correctness tests were reviewed,
not rerun or relabelled as new results.

Unexecuted: all new RTX4070 ordinary/counterfactual runs, native probe compilation,
new CUDA timeline/CPU-scheduler/clock/power attribution and new rendered/state
comparisons. SSH failures and prepared sources are retained explicitly.

The audit checks production source identity, both repositories' HEAD/branch/refs,
index, staged and pre-existing tracked changes, unchanged parent gitlink, and every
file in the previous sealed evidence package. All additions belong to this new
assessment/evidence package. No branch, commit, tag, push, reset or gitlink change
was made.
