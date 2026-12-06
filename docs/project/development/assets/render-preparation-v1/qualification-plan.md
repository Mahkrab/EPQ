# Prespecified investigation and qualification

Delivered authority: Maelstrom a8bba43415de4016be35df526fa8ba96427f9085,
production fingerprint d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662.
Untouched source archive and independent local/PC copies were made before any candidate edits.
Only the candidate copy may change. Parent tracked edits/index/gitlink and both repositories' refs must remain unchanged.

First collect low-perturbation coarse draw timing on the actual fixed 960x540 X11 viewer,
with separate reservation clocks, validation, centre loop, encoding, buffer API,
submission, polling, acquisition and present. A separate staged replay separates
position/subtraction, projection, conversion, colour, structured writes and encoding;
its extra arrays change traffic and its substage times are diagnostic rather than
an additive breakdown of the production loop. No production optimisation has yet
been selected at the time this plan is written.

Select exactly one local strategy after this attribution. Preserve exact native
bytes and all arithmetic/validation/fallback policy. Do not introduce another
strategy after a rejection. No CUDA edits, solver scheduling experiments or pacing changes.

Ordinary viewer measurements use independent uninstrumented control/candidate sources
and target directories, existing opt-in buffered viewer/acceptance profiles, and an
external normal WM_DELETE_WINDOW close after 45s/90s. No new timers, allocator hooks,
GPU timestamp queries or altered shutdown/pacing code are present in those binaries.
Windows: [10,40) seconds for <2M and [15,80) for >=2M. Ordinary profile rows supply
actual redraw, prepare/upload/submit, acquire/present and frame-return distributions.
Ordinary step advancement uses observed accepted-step differences; exact produced
and accepted timestamps, age and publication/acquisition metrics come from separate
telemetry companion processes, with a common monotonic clock. These two campaigns
are never pooled. Diagnostic component medians are not claimed as ordinary timing.

Screen one alternating process pair for each of normal/dense-initial/sparse and
65,536 / 262,144 / 1,048,576 / 2,097,152 / 4,194,304. Reuse established normal and
binary-exact dense scene/config files; sparse uses the established eight-separated
cluster construction with matching counts. All resolve via the public loader.
Final decision cases get five alternating independent pairs: normal 1M;
normal/dense-initial/sparse 4M. All three 65K cases are included in the screening
comparison; this strategy introduces no reuse/growth overhead or retained capacity. Retain the screening
campaign separately. A repeatable regression or correctness failure rejects this
single strategy without implementing another. No resampling to chase a desired result.

Run separate ordinary solver matrix: five alternating pairs, five warm-up and 12
measured accepted steps, all 15 cases. Evolved guard: same public viewer files,
123 accepted evolution steps, five warm-up and 12 measured, five alternating pairs
for normal 1M, normal 4M and dense-initial 4M. No graphics/cloning. Hash final
identity/position/velocity bits and measured CFL/diagnostics outside timing.

Resource/allocator and GPU timestamp runs are separate from ordinary qualification.
GPU timestamps bracket the existing scene and overlay passes; synchronous readback
perturbs pacing. Whole-device 20ms memory/utilisation sampling includes the desktop
and can miss transients. No GPU execution, scanout, DMA or photon-latency claim is
inferred from CPU clocks or host present calls.

Verify exact byte encoding against the original to_ne_bytes loop, including all
floating-point representations; draw fixtures and same-adapter pixel hashes cover
camera/count/colour/fallback/boundary/overlay/recreation/error cases. Preserve and
execute existing CPU/viewer/CUDA/native/offscreen/encoder checks where available.
An unexecuted opt-in scope remains explicitly unexecuted. A pre-existing failure
must reproduce on the control. The final independent audit checks raw samples,
source/executable/shader/PTX identities, pair order, monotonic chains, expected
coverage, Git refs/index/unrelated tracked files and parent gitlink.

## Order of final retention checks

After screening, collect the already planned five independent normal-1M pairs
first. The exploratory pair reduced observed accepted-step advancement by about
6.25%, so those five pairs resolve a specific possible rejection trigger. If they
show a consistent throughput loss beyond the ordinary run variation, reject the
single strategy and stop the remaining retention-only large viewer repetitions:
there would be no route to Retain under the user's requirements. Preserve all
screening cases, all five confirmation pairs, and explicitly mark the unexecuted
4M repetitions. Do not change implementation, pacing, renderer or workload in
response. Continue independent state/PTX, resource, latency/attribution and consumer
audits; they explain the rejected candidate, without reversing its decision.
If the concern does not repeat, continue the planned five pairs of each 4M case.
This conditional order is recorded before any final five-pair samples are collected.
