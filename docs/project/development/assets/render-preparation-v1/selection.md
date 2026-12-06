# Single candidate selection, after baseline attribution

The actual viewer normal 4M diagnostic window measured medians: centre loop
70.719988ms, encoding 37.6418245ms, buffer API 6.265262ms, complete redraw
136.796891ms. Reservation calls were 0.031813ms for centres and 0.014111ms for
centre bytes. Validation/setup including uniform write was 4.1081545ms;
boundaries 0.0008455ms, panel preparation 0.480268ms. Raw records are in baseline/.
These independent medians must not be added to reconstruct a frame.

Separate staged replay records are in logs/fine-attribution.log. They distinguish
position arithmetic, projection/division, f32 conversion/validation, fixed-colour
fraction, structured writes and encoding. These extra-array stages change memory
traffic and first-touch costs. They do not establish an additive decomposition of
the original fused centre loop. In the five post-first iterations, byte emission
still takes about 35–36ms. Allocation reservation itself is not the dominant cost.

Source proof: centres are a contiguous Vec<f32>, four floats per particle. The
original encoder calls to_ne_bytes on each f32, then writes those four bytes to a
second independently reserved Vec<u8>. No padding exists in either element type.
The encoder therefore adds a complete 67,108,864-byte read and write at 4M, plus
one centre-sized allocation and free. Its cost includes first-touch and stores;
the evidence does not separate those from instruction costs or prove bandwidth
saturation. wgpu 30.0.1 util/device.rs copies the supplied contents into a mapped
buffer before returning, so borrowing the source slice for this call preserves
ownership and lifetime requirements. That driver/API copy remains.

Select exactly one strategy: borrow the existing float vertex slices as native
byte slices for the three existing vertex-buffer initialisation calls. This
removes the redundant encoded Vec and full encoding pass without changing centre
construction, any arithmetic/colour/fallback/validation order, shaders, uniforms,
wgpu resources or buffer lifetime. It also applies the same representation rule
to boundary and overlay float slices. This is one encoding strategy, not an
allocation-reuse or geometry-generation optimisation. No persistent scratch,
new dependency, synchronisation or API is introduced. Empty-data substitution
remains the existing three-float sentinel. Size/limit checks remain before the view.

A small, private unsafe slice view is required: f32 has no padding or uninitialised
bytes, u8 accepts every bit pattern and requires only byte alignment, the byte
length is size_of_val of an existing valid slice, and the returned immutable view
is tied to its input lifetime. The original floating-point storage remains alive
through create_buffer_init's copy. Exact tests compare against the old encoder
including signed zero, subnormals, infinities and NaN payloads; invalid geometry
must still reject before encoding. The remaining fallible centre reservation
must retain recoverable failure/retry. A removed allocation cannot fail and adds
no new growth point. Retention depends on ordinary real-viewer results.
