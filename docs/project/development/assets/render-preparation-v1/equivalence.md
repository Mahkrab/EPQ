# Exactness and ownership evidence

The candidate leaves the source centre-generation loop, camera/identity checks,
colour preparation/fraction arithmetic, fallback predicates, meshes, uniforms,
boundary construction, overlay validation, draw counts and shaders unchanged.
Its production diff is confined to make_buffer's float-to-byte representation and
a private helper. See implementation.patch and complete source manifests.

For an immutable f32 slice x, its contiguous memory consists of exactly four
initialised, padding-free bytes per element in native endian order. The original
encoder concatenates x[i].to_ne_bytes in element order. A byte view of that same
slice therefore returns the same sequence without evaluating floating-point
arithmetic. The view uses u8 alignment, is bounded by size_of_val(x), and borrows
x's lifetime. The caller still checks byte arithmetic and max_buffer_size before
constructing it. create_buffer_init copies its contents before returning; no
reference escapes and no mutable alias is created. Its GPU buffer remains owned
by wgpu. Uniform/static mesh encoders are outside this candidate.

The new ordinary unit test compares the view with the independent original loop
for empty, one-float, three/four/five-float, sentinel, overlay-stride, tail and large
slices, including offset slices and shrink/grow view sequences. Over four million
f32 bit patterns include both zero signs, subnormal/normal edges, finite extremes,
infinities, signalling/quiet NaNs and payloads. Pointer equality additionally
establishes that this helper borrows rather than allocating/copying.

Dedicated independent check-source copies add per-buffer exact assertions against
the original encoder and record SHA-256 of the supplied bytes. The same fixture
suite drives the untouched control and candidate on the same adapter/backend.
The observed 693 vertex-buffer records and 231 full RGBA pixel-hash records match
in order. There is no tolerated pixel difference, no padding ambiguity, and no
cross-GPU equivalence claim. Check-source instrumentation is excluded from timing.

Fixtures cover zero/one/tail/large particle counts; repeated changing counts;
translated cameras; positive/negative and large finite coordinates and f32 edges;
default fixed blue, another fixed colour and kinetic energy; all current renderer
selections including actual near-plane fallback; non-empty and empty boundaries;
one overlay triangle and empty overlay; sentinel data; resize/recreation; invalid
identity equality/order, non-finite positions, non-finite energy velocities,
invalid radius and incomplete overlay. Explicit device destruction must propagate
an error, then an independent Graphics instance can draw. These are controlled
resource checks, not induced physical device loss.

A thread-local test-only allocator returns null once for the existing centre-sized
try_reserve_exact call. Both control and candidate return the recoverable particle
draw allocation error and subsequently draw successfully. The byte view introduces
no allocation or growth point, retains no capacity, and cannot add an allocation
failure. Removed byte-vector allocation failures no longer arise at a site that
allocates no memory; all remaining validation, centre reservation and graphics
resource error paths retain their original ordering and propagation. Existing
hardware/software graphics, offscreen, cache and encoder tests supplement these
fixtures. Both ordinary offscreen export PNG files match exactly in recovery/offscreen/.
The legacy same-device checks additionally match27 viewer state/image records
and1200 particle still/motion records per variant. Final rebuilt check logs in
recovery/logs contain693 vertex records and231 RGBA records per variant; the
cache-reused image-only attempt is preserved separately and excluded.

Solver/native source, build flags, WGSL and PTX identity checks are independent
from rendering equivalence. Ordinary lattice and evolved-scene guards hash every
final particle identity and position/velocity bit, plus measured accepted-step and
CFL diagnostic outcomes, outside solver timing. Their raw observations and audits
own their result; passing rendering checks alone is not numerical evidence.
