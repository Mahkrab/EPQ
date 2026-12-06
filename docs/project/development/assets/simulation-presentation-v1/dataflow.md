# Delivered-source map (before production changes)

Source authority: archived clean Maelstrom a8bba43415de4016be35df526fa8ba96427f9085;
see control-identity.json, starting-git-state.json and control-source.tar.gz.

- `Simulation::step_inner` validates accepted host particles, then calls private
  `CudaSolver::step`. First attempt uploads immutable inputs; later attempts begin
  from resident accepted device buffers. Operations 0/1 observe acceleration/CFL
  and prediction/bounds. Both have checked completion before host summary reads.
- Bounds select compact-grid admission (bounded by cells and population) or sorted
  fallback. Grid operations 27-32 build histogram/ranges/scatter; fallback 2 and
  13 use cell generation and tiled merge sort. Operation 4 counts, 21-23 form
  prefixes, 25 forms tiled offsets. A completed scalar read determines storage
  reservation. Operation 12 fills, then operation 18 orders entire rows ascending.
- Eight iterations call checked group 5 (operations 5-8: staged density/lambda,
  publication, correction, physical-density validation), then group 9 (9-10:
  candidate addition and ordered projection). Each group completes and exposes
  ordered diagnostics before the Rust cancellation poll. Numerical reductions
  consume identity-ordered rows. Removing those boundaries needs separate proof.
- Operation 24 reconstructs velocity; optional 16/17/15 vorticity and 14/15 XSPH
  follow, with checked completion and coordinator cancellation polls. Acceptance
  includes these effects, synchronous D2H into reusable positions/velocity staging,
  packing into private spare particles and host validation. Simulation's final
  cancellation check precedes device promotion, infallible snapshot installation
  and recycling the previous accepted particle allocation. Rejection cannot publish
  scratch. Native uncertain completion poisons ownership until context destruction.
- Native `solver_call` pushes the owned context. Observe drains pending stream work
  before reading the mapped diagnostic. HostAccess drains before storage changes
  or synchronous copy; Submit does not. Completion failure supersedes immediate
  operation failure. Allocation replacement preserves the old slot on failure.
- `application::worker::ActiveRun::step` times solver execution, independently clones
  its complete snapshot into an Arc, then publishes under SharedRun's mutex. This
  is a single latest-observation slot, with no particle queue/back-pressure policy.
  `RunHandle::observe` clones observation metadata and Arc references. Intermediate
  publications can be coalesced by a slow viewer; public owned snapshots stay independent.
- Viewer redraw polls model/observations, prepares overlay and acquires a surface
  texture. It observes latest state for draw (which may be newer than the title),
  builds DrawScene from immutable host particles, calls Graphics::draw_timed,
  then presents. FIFO and a 16 ms redraw scheduler both constrain rates; frames
  can reuse an observation. Profile solver/snapshot columns are cumulative totals,
  not durations for that displayed step. Existing CSV lacks publication timestamps.
- Graphics owns a separate wgpu device/queue. Each draw validates camera and
  identity order; converts centres to camera-relative f32; computes the configured colour fraction;
  allocates/encodes centres (16 bytes/particle), boundary lines and overlay buffers.
  All three use create_buffer_init(VERTEX), even when empty (12-byte sentinel).
  Uniform uses Queue::write_buffer. Scene pass draws particles then boundaries;
  optional overlay pass follows. Submit is CPU wall time, not graphics GPU time.
  Graphics::check polls errors; it does not establish pass execution duration.
- Offscreen export draws to a new colour/depth target, copies padded rows into a
  MAP_READ buffer, submits and polls to completed map, strips padding, and hands
  pixels to bounded CPU PNG/hash worker. PNG work overlaps export-thread work.
  Headless Simulation benchmark avoids worker publication and all graphics.

Diagnostic export instruments individual launches using CUDA events on the existing
stream, reading deltas only after an existing successful completion. It adds no
per-kernel synchronisation, but event creation/recording and stderr reporting perturb
submission and gaps. Its stage walls are diagnostic. Ordinary control stage clocks
and Nsight traces provide independent checks; event/API/kernel quantities overlap
and must not be summed to reconstruct complete latency.

Workflow::run_with_observer captures portable input during setup, appends step
diagnostics outside the solver clock, captures requested audit/checkpoint records,
and creates a final SnapshotRecord. The ordinary headless harness excludes these
CLI records and I/O. Headless CLI avoids the worker's per-step snapshot clone but
is not equivalent to timing Simulation::step alone. At 4M, healthy steady-state
explicit D2H requests are 24*N+16 bytes for position/velocity/trailers, 64*ceil(N/128)
bytes for summaries, and 8 bytes for the prefix scalar: 102,760,472 bytes per step.
This counts API-requested payload, not measured PCIe traffic or mapped diagnostics.
