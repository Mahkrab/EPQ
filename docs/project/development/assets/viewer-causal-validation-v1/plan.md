# Causal validation collection plan

Fresh primary-PC collection, separate from November14 qualification and November15
retained-data analysis. Production fingerprint is still d9fcfcd...; source, Git
and previous evidence are preserved. The current baseline GPU memory before launch
was2532MiB with utilisation0%; driver610.88, RTX4070. No builds or other experiment
processes overlap ordinary or diagnostic collection. Raw closed-process evidence
is mirrored and SHA-verified before the next process starts.

1. Three alternating ordinary C/T pairs,45s after actual window creation, worker
   acceptance trace only, no viewer-profile formatting. Fixed-wall [10,40) from
   acceptance origin and exact acceptance200→600 are reported separately.
2. Build independent diagnostic copies from the previously prepared source archive,
   adding only optional step650 hashing for later correctness processes. Preserve
   the prepared original archive. Explicitly purge owned package artefacts from
   copied targets; bind executable SHA, embedded source fingerprint and unchanged
   PTX before measurement. Verify independent numerical preflight.
3. Three balanced screening repetitions of C, T, T-cap42ms, T-no-particles and
   C-double-scene. Fixed geometry/colour/camera/window/renderer/presentation settings
   match previous normal1M. All actual submission rates must be reported: a cap
   value alone does not establish rate matching.
4. Based on screening, confirm the informative comparison with five alternating
   pairs and adapt the rate cap if observed rates do not match adequately. Preserve
   earlier screening; do not pool incompatible interventions or timing sources.
5. If needed, use separate CUDA Nsight traces for mechanism attribution. Driver API
   wall time is not GPU execution. Native wait and download timers stay separate
   from CUDA kernel durations; no overlapping CPU/GPU times are added into a frame.
6. Separate fixed-step actual-viewer physics hash and graphics fixture comparisons
   verify correctness. Hashing is disabled in all timing processes. No production
   optimisation, pacing policy, solver change or Git history operation is installed.

All new command records retain actual executable identity, environment overrides,
monotonic process ordering, exit status and window geometry. Diagnostic flags are
interventions only; suppressed particles deliberately change pixels and provide
no rendering-equivalence claim. Existing state/vertex/pixel evidence is preserved.

## Adaptation after screening, before the next campaign

The first three ordinary pairs reproduce the loss without viewer-profile formatting.
However, later heavy-probe C runs enter a much slower CUDA-wait regime, and the
fourth ordinary T run also slows to about12.55 accepted/s while its matched C is
about16.41/s. This is not excluded or blamed solely on added native clocks.
All runs remain preserved. Rendering path and drawable are unchanged in these
runs; exact mechanism of the slow regime remains unknown at this point.

One heavy T process ends at step572, so a200→600 analysis cannot cover all runs.
The initial analyser/script/summary are preserved. Subsequent common-progress
mechanism analysis uses200→500 for every process;200→600 remains reported where
available and is null otherwise. This change is a coverage correction, not removal
of a slow observation. Fixed-wall windows remain valid.

Prepare minimal rendering-only intervention sources: worker, native bridge and
solver code are exactly the delivered implementation, with no added worker/stage
or Driver clocks. Move diagnostic minimum-period sleep outside redraw, after its
normal cleanup, so cleanup is included before computing remaining delay. This
corrects the prepared probe cap's variable overshoot rather than changing any
production policy. Preserve both source versions.

Use three balanced minimal screening repetitions, with a separate1Hz whole-device
clock/power/utilisation sampler to investigate the variable regime. Then five
alternating C-cap/T-cap pairs with a common42ms minimum period and **no sampler**
will test matched measured submission rates. A separate matched22ms period
T-cap/T-cap-no-particles comparison isolates particle draw demand while holding
buffer/submission rate near constant. All are diagnostic interventions, not new
optimisations or retention qualification. Their actual rates determine matching;
no assumption that a cap value implies an exact measured cadence is made.

Separate fixed650-step Nsight CUDA traces are planned to measure actual CUDA
kernel timeline durations and launch-to-start delays at equal physical progress.
They are mechanism probes only; do not pool their throughput with ordinary runs.
Optional state hashes are enabled only in separate correctness/profiling runs.

The first matched-rate confirmation uses minimal C-cap and T-cap at42ms for five
alternating pairs, without sampling. The optional full minimal screening matrix
is not needed before this direct test. Whole-device clocks/power will instead be
sampled1Hz during the separate fixed650-step CUDA timeline runs, limiting extra
sampling to mechanism probes. The timeline conditions are C, T and T-no-particles,
once each; no search for a preferred profiler outcome is planned. Later matched
particle-draw tests use the same22ms period on both candidate cases.

## Host lifetime counterfactual, specified before collection

Matched minimal runs show a smaller residual deficit, while heavy clocks show
publication body time around2ms when cap idle periods leave the worker as sole
owner. Prepare an independent candidate-only GUI lifetime diagnostic: optionally
retain the last drawn immutable Observation across the idle interval. Rendering
continues to acquire the current observation exactly as before; the retained field
is never used as a rendering source. It keeps at most one extra accepted snapshot
alive (32MiB particle payload at1M). The worker/native/solver remain unchanged.

Three alternating T-cap/T-cap-retain pairs in the same executable at42ms will test
whether consumer lifetime/destruction placement explains the residual. No GPU
sampler or native/stage clocks run in these measurements. This is a diagnostic
counterfactual, not an installed optimisation. Optional final state hashing is
only enabled in separate fixed650-step correctness processes. No timing run hashes
state. Preserve this new source and executable separately from minimal sources.

## Within-process crossover adaptation, before collection

The matched-rate series also shows occasional slower regimes at almost unchanged
submission rates. Rather than select only stable processes, add within-process
crossovers on an independent GUI-only candidate source. The worker/native/solver
stay delivered; the original rejected encoding change is the common base.
The already prepared independent lifetime probe remains unexecuted and preserved.

Measure accepted intervals205–249,255–299,305–349,355–399,405–449,455–499.
Phases switch every50 accepted steps beginning at200. Order0 is A/B/B/A/A/B;
order1 is its complement. Exclude five accepted steps after each boundary for
washout. Run order0/order1, then order1/order0: two complementary independent
process pairs per mode. Each process targets650 accepted steps and hashes its
final snapshot after the measured range. A normal WM_DELETE_WINDOW closes after
that correctness hash appears. No state hashing occurs in measured intervals.

- rate: A=unlimited; B=42ms minimum callback period. Hold the last drawn observation
  in both phases so destruction placement does not confound rate changes.
- draw: A=particle draw; B=omit particle draw. Both use22ms minimum period and hold
  the last observation. CPU preparation, buffer initialisation and submission stay.
- lifetime: A=release observation after redraw; B=retain the last drawn observation
  across idle. Both use42ms period and normal particle draw. The retained field
  never supplies rendering data and is bounded to one Observation.

Outside200..500 use A. For each mode, report actual rates, per-step acceptance
intervals and complementary same-step contrasts. Keep results separate from
independent-process series. No GPU sampler runs in ordinary crossover collection.
Separate Nsight CUDA traces for draw order0/order1, with1Hz clock/power sampling,
will measure actual CUDA kernel durations, launch/start delays and host Driver
waits at the same accepted steps. These profiled results are not ordinary timings.
This fixed plan does not resample until a preferred mode/outcome appears.

For direct linkage to the rate intervention, collect the same two complementary
Nsight traces for rate as well as draw: four profiled processes total, one order0
and one order1 per mode. No repeats are added based on profiler outcome. Kernel
start/end and Driver API timestamps will be reported separately, with1Hz sampled
whole-device clocks/power only in these profiling processes. The earlier prepared
static C/T timeline script remains unexecuted; the crossover design supersedes it.
