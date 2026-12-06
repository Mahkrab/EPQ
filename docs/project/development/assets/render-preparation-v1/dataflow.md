# Current delivered path and candidate boundary

The source authority is the archived delivered a8bba434 working tree, rather than
the parent's older indexed submodule revision. Initial source inspection covered
`src/application/worker.rs`, `src/viewer/{mod,profile,cached,windowing}.rs`,
`src/render/{gpu,geometry,particle,mod}.rs`, presentation camera/colour code,
`src/storage.rs`, and existing rendering/export/cache tests. See manifests for
individual hashes.

The simulation worker accepts a step, independently clones its host snapshot,
and publishes an immutable observation. Viewer redraw polls the model, obtains
an observation for the title, constructs its text/panel, polls graphics errors,
refreshes a surface if required, and acquires a surface image. It obtains a fresh
observation for drawing; this can differ from the title's earlier observation.
The worker can continue independently. Latest-slot observations can coalesce;
there is no render-owned particle queue or CUDA/wgpu sharing.

Graphics validates camera/aspect, overlay triangle completeness, camera basis,
display radius and prepared colour settings. Projection uniforms are native float
bytes supplied to Queue::write_buffer. It validates ascending particle identities,
u32 draw count, checked four-float centre count/byte size and max_buffer_size.
Centres are reserved with try_reserve_exact. For each accepted particle:

1. Widen its three f32 positions to f64; subtract the camera eye.
2. In the same existing operation order, dot against right/up/forward, divide by
   eye-target distance, cast each result to f32, reject non-finite results.
3. Evaluate existing near-plane/precision indexed-fallback predicates and adaptive
   radius selection. These determine meshes without reordering particles.
4. Append three centre floats, then the prepared colour fraction. Fixed colour
   emits 0.0; kinetic energy uses accepted velocities and configured mass/range.

Each centre is exactly four f32 values, stride 16 bytes, no struct padding. The
fourth value is a colour interpolation fraction, not a packed RGB integer. Shader
colour endpoints are uniforms. Particle identities/order and draw counts are
unchanged. Boundary positions use the same conversion closure, then flatten to
three-float line vertices; overlays are five-float vertices in complete triangles.

Originally each of three make_buffer calls substitutes a three-zero-float sentinel
for empty input, checks len*4 and the device limit, reserves an independent byte
vector, and traverses every float emitting to_ne_bytes. create_buffer_init then
copies those bytes into its mapped initialisation storage before returning. Its
VERTEX usage, padding, ranges and lifetime are owned by wgpu. The extra CPU byte
vector is then freed. The centre float vector survives until draw returns.

The single candidate only replaces that byte-vector emission with an immutable
native-byte view of the supplied float slice. It preserves every preceding step,
sentinel, size check and graphics API call. f32 is a padding-free four-byte type;
the byte view is exactly the old to_ne_bytes sequence. It neither retains storage
nor borrows past the synchronous contents copy. It removes a memory traversal,
allocation and destruction; it does not remove the wgpu initialisation copy or
prove faster physical GPU transfer.

Scene rendering chooses the same indexed mesh or impostor quad; boundary lines
follow in the scene pass. The optional overlay is a separate existing pass.
Queue submission and error polling follow. The viewer issues pre_present_notify
and queue.present; measurements end at the host return. The production scheduler
still requests redraw at 16ms intervals, with FIFO presentation and maximum frame
latency 2. Requested impostors retain automatic indexed fallback.

Offscreen export calls the same Graphics::draw path, copies padded texture rows
to a readback buffer, waits for mapping, strips row padding and sends pixels to
the existing bounded encoding/hash worker. Cached-particle rendering and video
from particles also use Graphics. Image playback/video from saved images consume
pixels without centre generation. Headless simulation does not construct graphics.
Each Graphics instance owns independent resources; the candidate adds no fields
or shared scratch, so concurrent/offscreen instances have no new ownership link.
Resize, recreation, polling and asynchronous error propagation are untouched.

Coarse timers surround whole serial stages, without per-particle clocks or logging.
The separate staged replay deliberately adds intermediate arrays to distinguish
operations; its numbers are not an additive decomposition of the fused loop.
Allocator hooks and GPU query readback exist only in isolated diagnostic sources.
Ordinary qualification uses the delivered profile interfaces and unmodified pacing,
with an external normal window close. Companion common-clock telemetry is kept
separate and cannot be substituted for ordinary viewer measurements.
