# Target selection, before candidate source edits

Current-source ordinary complete-step medians (one process each, preliminary):
4,194,304 normal 160.546 ms; dense 320.852 ms. Diagnostic event build wall stages:
normal discovery 58.448 ms, Jacobi 64.034 ms, acceptance 27.931 ms;
dense discovery 123.504 ms, Jacobi 159.338 ms, acceptance 31.862 ms.
These stage medians are not summed into an ordinary latency.

Real hardware viewer: 960x540, fitted fixed camera, default fixed blue colouring, impostors,
FIFO, production 16ms scheduling. Normal 4M: 4.57 accepted steps/s, 6.68
presentations/s; median CPU packing 77.34ms, upload/buffer construction 48.32ms,
redraw 137.23ms. No graphics GPU execution measurement. Desktop/compositor
scheduling limits some smaller Wayland runs. Dense duplicate-group attempts were
rejected by scene separation checks; a binary-exact-spacing retry remains useful.
These are diagnostic baselines, not matched candidate qualification.

| Candidate | Measured cost at 4M normal / dense | Complete-path ceiling and ownership | Risk / memory / evidence |
|---|---|---|---|
| Neighbour fill | ~31.4 / 75.3 device ms per step | existing private stream; completed before row sort and Jacobi; removal ceiling about 20% / 23% of ordinary step | Local lane-to-owner scheduling trial; no new memory; ordered rows must match; high-quality event evidence plus Nsight ordinary timeline |
| Jacobi | ~64 / 159 wall ms, including correction ~33 / 86 device ms | serial iterations; removing complete stage ceiling ~40% / 50% | Numerical internals already heavily optimised; source repetition may compile away; materially higher correctness risk |
| Count | ~12.7 / 26.9 device ms | serial discovery; ceiling ~8% each | traversal redesign risks diagnostics and locality; no specific low-risk change established |
| Row sort | ~9.7 / 18.7 device ms | serial discovery; ceiling ~6% each | must retain full ascending rows; alternative algorithm has higher complexity |
| Grid/index/prefix | compact grid ~1ms, tiled offsets ~1.9ms | serial discovery; small ceiling | fallback remains necessary; no sufficient safe target |
| Launch/API | ordinary Nsight 1088 launches / 17 steps, median ~2.8us normal | CPU submission overlaps execution; aggregate API cannot be added to device time | no proved redundant boundary; checked waits protect diagnostic visibility and cancellation |
| Observation clone | ~0.059ms/step at 65K; cumulative viewer clocks retained for larger sizes | worker serial before publication | changing snapshot independence/ownership is higher risk than this cost justifies |
| Render packing | 77.34ms CPU at 4M normal | render thread, may overlap simulation worker | storage reuse removes allocations but not measured per-particle transform/colour work; meaningful alternative but not measured proof of allocation dominance |
| Frame buffers/upload | 48.32ms CPU at 4M normal, centres 67,108,864 bytes/frame plus lines/overlay/uniform | render thread, may overlap simulation; create_buffer_init includes byte encoding and Driver work | persistent buffer plausible, requires distinct wgpu ownership/failure qualification; GPU execution and allocation split unknown |
| Graphics draw | GPU duration unavailable; submit CPU ~0.8ms normal 4M | asynchronous, overlap unknown | shader changes unjustified |
| Present/scheduling | ~2.38ms present CPU at 4M; 16ms scheduler/FIFO | bounds small-frame rate, not 4M observed period | cannot infer GPU duration or scanout from CPU calls |

Select **neighbour fill lane scheduling** for one narrow experiment, following the
priority for a meaningful complete-simulation bottleneck. Test identity-order owner
scheduling for fill only; count stays spatially grouped. Hypothesis: contiguous
owner lanes improve tiled-row stores enough to outweigh less cell-local discovery
reads. Neither bandwidth nor occupancy limitation is established. If complete-step
timings do not improve reproducibly, reject the experiment. Do not try a second target.

Source-to-kernel map: Simulation::step_inner -> CudaSolver::step ->
discover_with_width -> checked operation 12 -> bridge solver launch 12 followed
by operation 18 sorting. Only the owner index expression for operation 12 changes.
Count 4 still uses grouped indices. Every lane owns one complete row, the same
strict distance predicate runs, row sort 18 still completes before numerical work.
Diagnostic atomic minima remain identity-owned. No launch, arithmetic, allocation,
stream, ABI, cancellation boundary or reduction-order change is intended.
Zero input bypasses discovery; one input, tail blocks and largest supported N
retain the existing lane>=count gate and identity u32 range. Existing compact-grid
and sorted fallback row oracles must validate the scheduling trial.

## Policy refinement after the first complete-path campaign

The unrestricted fill schedule improves normal/dense large cases but regresses
sparse sorted fallback (1M matched ratio ~0.846), and dense 65K (~0.978). These
are measured regressions, not discarded noise. Preserve that source/patch and
all its observations. Refine this same target to **compact-grid input with
N >= 262,144** only, keeping original spatial scheduling elsewhere. This is the
first measured positive size for both normal/dense in the prescribed matrix;
it is a conservative qualification boundary, not a universal optimal crossover.
No gain is claimed at intermediate unmeasured sizes or in fallback.

Collect a fresh complete five-pair matrix for the revised source. Do not pool
campaigns or reuse initial passing numerical tests as proof of the revised PTX.
The grid/index layout, complete row order and failure contract remain unchanged.

The revised matrix shows a level shift during small dense/sparse processes: e.g.
dense control medians ~4.26/4.30/4.28 then 4.66/4.65ms, with the candidate first
moving to ~4.66ms in the intervening pair. Common run-level drift is an inference;
its cause is unestablished. Registers remain 59/thread with zero shared/local
memory for the ordinary solver kernel in both large normal traces. Prespecify
one additional 65,536-particle confirmation for all three distributions, using
five alternating pairs and the unchanged five-warmup/twelve-step protocol, after
compilation/testing finishes. Retain separately; do not replace or pool the main
matrix or keep resampling to meet a threshold. Report any remaining small-case
penalty as observed, including its absolute size and uncertainty.

## Viewer generality check

The fixed-window viewer comparison raises a material concern: normal-scene worker
solver medians rise from about 46.6 to 52.8ms at 1M and 172.7 to 180.6ms at 4M,
while some CPU rendering intervals also vary substantially. Do not attribute this
to one cause or retain from the prescribed lattice matrix alone.

Prespecify one separate ordinary scene-input follow-up: normal 1M, normal 4M and
dense-initial 4M, five alternating independent process pairs, a fixed 123 accepted
step evolution prefix followed by five warm-up and twelve measured steps. Both
binaries load the exact viewer TOML/configuration through the public scene resolver.
Hash final particles and measured diagnostics outside timing with the same harness.
Collect a separate coordinator-stage process per source/case. This tests the same
physical state window independently of graphics and observation clones. Keep it
separate from the original matrix; no second optimisation or policy tuning follows.

## Final decision

**Reject.** The final ordinary short lattice matrix improves 4M normal/dense by
1.070x/1.096x, but the equal-state evolved-scene follow-up is slower in every
pair: median matched ratios 0.994x (normal 1M), 0.978x (normal 4M), 0.918x
(dense-initial 4M). Discovery stage wall increases about 3.35ms and 12.28ms at
4M normal/dense-initial, respectively; the other stages do not explain away the
regression. Exact particle/diagnostic hashes match. No policy tuning or second
optimisation follows. Production was never edited and remains the starting source.

Documentation correction: the initial viewer configuration used default fixed blue,
not energy colouring. The scene/configuration and raw samples are unchanged. Final
v3 runs explicitly specify fixed colour and use a shared monotonic clock; earlier
v2 epoch-based age measurements failed ordering validation and are superseded.
