# Measured PBF comparison on the primary PC

This campaign compares Maelstrom's current CUDA PBF, SPlisHSPlasH's **PBF** CPU solver and
water-sim2's CUDA PBF on the Ryzen 9 7900X / RTX 4070 through `ssh pc`. The scene is a released
rectangular reservoir in a closed basin. It runs for two physical seconds. Performance is measured
headlessly; observations, common rendering and H.264 encoding are separate runs.

The evidence directory is `assets/comparative-pbf-20261111/`. Original particle data and isolated
third-party builds are retained on the PC in `~/benchmark-results/comparative-pbf-20261111`.
The source and reproduction driver are in [`tools/comparative_pbf`](../../../tools/comparative_pbf/README.md).

## Performance results

Median solver wall seconds for two simulated seconds, from three measured repetitions. Setup,
particle export, rendering and encoding are excluded. Native timesteps and iteration policies differ.

| Settings | Particles | Maelstrom CUDA | SPlisHSPlasH CPU PBF | water-sim2 CUDA |
|---|---:|---:|---:|---:|
| native | 8,000 | 1.065 s | 8.702 s | 1.127 s (unstable) |
| native | 32,000 | 1.327 s | 47.267 s | 2.855 s (unstable) |
| native | 101,200 | 3.795 s | 247.108 s | 24.151 s (unstable) |
| matched | 8,000 | 1.053 s | 4.336 s | 2.969 s |
| matched | 32,000 | 1.379 s | 17.137 s | 1.582 s |
| matched | 101,200 | 3.705 s | 58.932 s | 10.728 s |

[Full tables, ranges, steps/s, real-time factors, memory and utilisation](assets/comparative-pbf-20261111/tables.md).
The whole-device telemetry limitation described below applies to close GPU comparisons.

![Native throughput](assets/comparative-pbf-20261111/native.png)

![Matched throughput](assets/comparative-pbf-20261111/matched.png)

## Configuration and comparability

All three solvers use the same lattice counts, zero initial velocity, gravity `[0,-9.81,0]`,
origin `[0.08,0.04,0.08]`, and basin `[0,0,0]` to `[2.4,1.8,1.0]` metres. Spacing is `0.8/nx`:

| Target | Actual particles | Counts x/y/z | Spacing m |
|---|---:|---|---:|
| 8k | 8,000 | 20/20/20 | 0.04 |
| 32k | 32,000 | 32/40/25 | 0.025 |
| 100k | 101,200 | 46/50/44 | 0.017391304347826087 |

Reservoir aspect ratio varies between resolutions; geometry is matched between solvers at each
resolution. Lattice coordinates round independently to binary32. Maelstrom and water-sim2 initial positions
are bit-identical at 8k and 32k; at 101,200 their maximum coordinate difference is
1.1920928955078125e-07 m. SPlisHSPlasH's fluid-block bounds
account for its one-spacing initial offset and excluded edge layers, producing the exact requested
particle counts. Water-sim2's standard reservoir generator is replaced with that same lattice by
the adapter. There is no random jitter.

| Setting | Maelstrom native | SPlisHSPlasH native | water-sim2 native | Matched comparison |
|---|---|---|---|---|
| Solver | empirical PBF, experimental preset | PBF, method ID 2 | upstream CUDA PBF | same methods retained |
| Timestep | 1/240 s | adaptive CFL, initial 0.001 s | 1/120 s | fixed 1/240 s |
| Pressure iterations | 8 | adaptive, min 2, max 100, error 0.01% | 2 | 8 |
| Density/gradient kernel | poly6/spiky | precomputed cubic/precomputed cubic | poly6/spiky | poly6/spiky |
| Support/spacing | 2 | 2 | 1.7 | 2 |
| Optional viscosity/vorticity | off/off, inherited dam-break model | off/off | 0.000120/0.00250 | off/off |
| Boundary | static plane projection | Akinci boundary particles | box projection and bounce 0.2 | methods retained |

The scene-adapted native comparison preserves numerical defaults after adapting geometry, particle
radius, support scale and gravity. Water-sim2 uses its own upper-quartile density calibration on the
actual lattice, multiplied by its upstream factor 0.95. Its dimensional regularisation (1000),
artificial-pressure coefficient (0.000013), damping (1), bounce (0.2), speed clamp (100 m/s) and
correction clamp (0.0375 m) remain unchanged. Those coefficients need not transfer well to a
smaller-spacing scene. Native instability is reported rather than corrected by tuning.

The matched comparison aligns scheduling, support and kernels where supported. It does **not**
make the numerical methods equivalent: Maelstrom retains its empirical correction scale 0.25 and
regularisation 20; the competitors retain their own mass, density, regularisation, tensile-pressure
and boundary formulations. Maelstrom rebuilds neighbours once after prediction; water-sim2
rebuilds and sorts within every pressure iteration and caps neighbours at 96. SPlisHSPlasH uses
boundary particles rather than collision planes. Water-sim2 keeps particle centres one radius
inside its box; Maelstrom projects centres onto its planes. The same basin geometry therefore
has different admissible centre positions near the wall. There is no claim of equal physical accuracy.

SPlisHSPlasH runs with `OMP_NUM_THREADS=12`. All builds are Release/optimised; water-sim2 is
compiled directly with NVCC `-O3 -arch=sm_89`, bypassing its CMake file's forced Debug setting.
Maelstrom uses binary32 states with its existing precision-sensitive helpers and explicit
`--fmad=false --ftz=false --prec-div=true --prec-sqrt=true`; water-sim2 retains NVCC's default
contraction behaviour without `--use_fast_math`. SPlisHSPlasH has AVX enabled and double precision
disabled. These arithmetic differences remain in both comparisons.
Maelstrom's isolated build uses the exact current local tracked files, verified by SHA-256 against
the copied PC source. Neither original checkout nor its history is changed.

## Measurement method

One discarded process warm-up precedes three measured runs, reversing solver order each round.
Water-sim2 also executes 20 untimed steps and resets positions and velocities before each trial.
Solver wall time is the sum of Maelstrom's reported accepted-step durations, the synchronised
water-sim2 step durations, or the SPlisHSPlasH PBF step hook durations. Water-sim2's step still writes
its normal device-side render buffer; there is no OpenGL, device-to-host export or encoder in the
measured interval. SPlisHSPlasH CSV writes occur after the timed step. Process wall time is retained
separately and includes startup, calibration, allocation and teardown.

`Sim s/s` is physical simulated time divided by solver wall time. `Wall/sim` is its reciprocal;
these definitions avoid ambiguity about the term real-time factor. SPlisHSPlasH stops after crossing
two seconds, potentially adding a final step; its actual elapsed simulation time and step count are
used. Maelstrom and water-sim2 execute exactly 480 matched steps, water native 240.

RSS and CPU utilisation come from GNU time for the entire process. CPU percentages can exceed
100% because they sum CPU time across threads. GPU utilisation and VRAM are whole-device
100 ms `nvidia-smi` samples over the process, including startup. They include desktop and other
GPU consumers and are not solver-exclusive allocations or kernel-only utilisation. WSL driver
telemetry and ordinary desktop activity limit attribution. No driver, clock or power settings change.

Raw stdout, stderr, commands, individual step CSVs, GPU CSVs and per-trial JSON are retained.
Three trials estimate ordinary variation, not a controlled thermal or confidence-interval study.
An early calibration error in the water adapter and earlier unmatched-kernel trials are retained
under rejected evidence and excluded from the final summaries. Exploratory runs during build or
encoding work are also excluded.

## Videos and fluid quality

The common renderer consumes saved positions from all three solvers. It does not run Maelstrom
physics on competitor data. Rendering and encoding run locally on the saved states, separately from PC measurements.
Every panel uses identical orthographic projection, framing, colour
and particle size. Comparisons are 1920x1080 at 60 FPS; individual videos are 640x1080 panels.
These are particle views, not reconstructed water surfaces. Fixed pixel particle size makes dense
regions occlude and is unsuitable for judging surface smoothness.

Video time covers 0 through 1.983333 seconds in 120 frames; the terminal observation is omitted to
encode exactly two seconds. Maelstrom samples every fourth accepted step; native water-sim2 every
second step and matched water every fourth step. SPlisHSPlasH records the first state at or after
each 1/60-second export threshold. Maelstrom and water-sim2 use their nominal 60 Hz schedules; binary32 timestep
rounding introduces sub-microsecond timestamp offsets, which the sidecars preserve. SPlisHSPlasH
uses the latest recorded state at or before the requested physical timestamp. SPlisHSPlasH lacks an exact initial observation, so its first video frame uses
the first available state. No state interpolation is performed. JSON sidecars record every actual
source timestamp, including this initial exception. Original observations remain available.

Independent quality metrics use a common poly6 kernel of radius twice spacing, normalised to the
same infinite interior lattice density. They include self-density and naturally fall near free
surfaces. Density is evaluated at every particle for 8k and 32k, and at 2,048 evenly spaced particle
indices for 101,200 particles to bound work in severely collapsed clusters. Large-case maxima and
over-density fractions therefore describe that deterministic sample. Separation and geometric
metrics still cover every particle. They are diagnostic relative densities, not the solvers' native constraint residuals or
proof of incompressibility. Nearest-neighbour distance, 1%/99% extents, centroids, finite-state
checks and boundary penetrations over one micrometre are reported independently. Two seconds of
one dam-break does not qualify hydrostatics, long-term energy conservation or general stability.

## Revisions and retained limitations

- Maelstrom: `eb8e97a70d870b34b897c9fb27252d66e3a2be10`, clean tracked source at capture.
- SPlisHSPlasH: `dba6b26b9387ab6bdd187d6df0a7c9d490d03500`, with retained timing/export patch.
- water-sim2: `284b9bb610f5e0e1b4228e3e6627cbb04e7445a4`, with external driver.
- PositionBasedFluids: `5081b3ef3a2749994f5b4f2cddd06ee0b33191df`, inspected but not benchmarked;
  the independent GPU requirement is met by water-sim2. No unsupported-performance claim is made.

Upstream projects: [SPlisHSPlasH](https://github.com/InteractiveComputerGraphics/SPlisHSPlasH),
[water-sim2](https://github.com/ConfusedSky/water-sim2),
[PositionBasedFluids](https://github.com/minnakan/PositionBasedFluids).
The SPlisHSPlasH Python wheels 2.19.1 and 2.15.1 failed with import-time segmentation faults in the
isolated Python 3.11 environment, including after trying numpy 1.26.4; the measured executable is
built from C++ source and does not use those wheels.

The CPU comparison uses 12 OpenMP workers, one per physical core. It does not establish the fastest
possible SPlisHSPlasH thread count on this SMT machine. The GPU comparison uses the same RTX 4070
but distinct solver architectures. The current workload cannot isolate a language, precision or
GPU-versus-CPU effect from the algorithms and numerical contracts.

## Video files

Each link opens a rendered MP4. The three-way comparison preserves the same scale across panels.

| Particles | Settings | Comparison | Individual simulations |
|---:|---|---|---|
| 8,000 | native | [Three solvers](assets/comparative-pbf-20261111/videos/8000-native-comparison.mp4) | [Maelstrom](assets/comparative-pbf-20261111/videos/8000-native-maelstrom.mp4), [SPlisHSPlasH](assets/comparative-pbf-20261111/videos/8000-native-splish.mp4), [water-sim2](assets/comparative-pbf-20261111/videos/8000-native-water.mp4) |
| 8,000 | matched | [Three solvers](assets/comparative-pbf-20261111/videos/8000-matched-comparison.mp4) | [Maelstrom](assets/comparative-pbf-20261111/videos/8000-matched-maelstrom.mp4), [SPlisHSPlasH](assets/comparative-pbf-20261111/videos/8000-matched-splish.mp4), [water-sim2](assets/comparative-pbf-20261111/videos/8000-matched-water.mp4) |
| 32,000 | native | [Three solvers](assets/comparative-pbf-20261111/videos/32000-native-comparison.mp4) | [Maelstrom](assets/comparative-pbf-20261111/videos/32000-native-maelstrom.mp4), [SPlisHSPlasH](assets/comparative-pbf-20261111/videos/32000-native-splish.mp4), [water-sim2](assets/comparative-pbf-20261111/videos/32000-native-water.mp4) |
| 32,000 | matched | [Three solvers](assets/comparative-pbf-20261111/videos/32000-matched-comparison.mp4) | [Maelstrom](assets/comparative-pbf-20261111/videos/32000-matched-maelstrom.mp4), [SPlisHSPlasH](assets/comparative-pbf-20261111/videos/32000-matched-splish.mp4), [water-sim2](assets/comparative-pbf-20261111/videos/32000-matched-water.mp4) |
| 101,200 | native | [Three solvers](assets/comparative-pbf-20261111/videos/101200-native-comparison.mp4) | [Maelstrom](assets/comparative-pbf-20261111/videos/101200-native-maelstrom.mp4), [SPlisHSPlasH](assets/comparative-pbf-20261111/videos/101200-native-splish.mp4), [water-sim2](assets/comparative-pbf-20261111/videos/101200-native-water.mp4) |
| 101,200 | matched | [Three solvers](assets/comparative-pbf-20261111/videos/101200-matched-comparison.mp4) | [Maelstrom](assets/comparative-pbf-20261111/videos/101200-matched-maelstrom.mp4), [SPlisHSPlasH](assets/comparative-pbf-20261111/videos/101200-matched-splish.mp4), [water-sim2](assets/comparative-pbf-20261111/videos/101200-matched-water.mp4) |

At the final displayed 32k matched state, the common relative density median/p95/max is approximately
1.046/1.126/1.240 for Maelstrom, 0.986/0.994/0.999 for SPlisHSPlasH, and
0.953/0.961/0.979 for water-sim2. This separates Maelstrom's compression from its comparatively
large nearest-neighbour separation. The minimum/1%/median nearest spacing ratios are about
0.589/0.771/0.935, 0.046/0.291/0.806, and 0/0.530/0.859 respectively. A healthy aggregate density
does not rule out close pairs. SPlisHSPlasH has 100 particle centres outside the basin by more than
one micrometre at that observation; the projection-based implementations have none.

Native water-sim2 is severely unstable at these scene scales, with coincident particles accumulating
at boundaries and very large common-density estimates. Its native speed is therefore not evidence
of speed at comparable fluid quality. Matched water-sim2 retains a recognisable fluid body when its
optional viscosity/vorticity are disabled; this is the separately requested matched configuration,
not a silent repair of the native result. At 32k, SPlisHSPlasH has more scattered high particles,
while Maelstrom's body appears smoother and more damped. The point views establish visible behaviour;
they do not independently identify a damping coefficient or establish an energy budget.

The device reported roughly 19% mean GPU utilisation during the large **CPU-only** native
SPlisHSPlasH trials, and device VRAM varied substantially across the campaign. The WSL compute-app
query did not identify another process, and the user reported no known GPU workload. The cause of
this device-level activity remains unexplained. GPU results therefore describe this recorded desktop
session, not an exclusive idle-device qualification. Close GPU timing differences should be treated
as provisional; raw device traces and individual timing ranges are retained to make that limitation
visible. This does not turn the CPU solver into a GPU implementation.


## Assessment and optimisation opportunities

In this recorded session Maelstrom has the lowest median solver time at every matched size. The
matched wall-time ratios relative to Maelstrom are approximately 4.12/12.43/15.90 for the CPU solver
and 2.82/1.15/2.90 for water-sim2 at 8k/32k/101,200 particles. The small 32k GPU difference needs
particular caution because of unexplained device telemetry and the limited repetition count.
These ratios compare the declared workloads, not equal-quality incompressible solvers.

At 101,200 particles and the final displayed time, Maelstrom's sampled common relative density
median/p95/max is 1.144/1.362/1.501. It has coincident nearest neighbours, a 1% separation ratio of
0.662 and no centre penetration over one micrometre. Its visible body is coherent, but its speed
comes with appreciable compression and local separation failures. Matched water-sim2 has sampled
density 0.955/0.963/0.973, also has coincident nearest neighbours, and has no centre penetration over
one micrometre. Matched SPlisHSPlasH has density 0.990/1.000/1.008, but 874 centres escape the basin;
the largest penetration outside the declared box is about 15.35 m. The common camera clips some
escaped particles, so the quantitative boundary metrics matter. Native adaptive SPlisHSPlasH has
no such centre escapes at this observation and sampled density 0.954/0.991/0.995, at much higher
computational cost. Its native comparison supports a different quality/cost tradeoff from its
fixed-step matched configuration.

A separate single stage-profile run of the same Maelstrom build measured 3.836 s at 101,200 particles:
neighbour search 1.581 s (41.2%), Jacobi 1.583 s (41.3%), projection 0.227 s (5.9%), acceptance
0.320 s (8.4%), validation/acceleration 0.103 s and prediction 0.021 s. At 8k, neighbour search is
30.3%, Jacobi 42.4% and projection 15.8%. These are coarse host-visible stage boundaries, including
synchronisation and checks, rather than kernel-exclusive GPU timings. Profiled totals are retained
separately from ordinary trial medians.

The strongest performance investigation targets are neighbour construction and Jacobi arithmetic,
memory access and synchronisation: together they account for about 82.5% of the large-scene profile.
Any cooperation, layout or fusion experiment should preserve the existing numerical ordering,
cancellation and accepted-state contract, then demonstrate a complete-step win. The measurements
do not support treating video encoding or cache I/O as the primary headless solver bottleneck.
Acceptance and host transfers remain secondary targets, with their measured share shown above.

The most important numerical opportunity is to reduce large-scene compression and close pairs while
retaining the convincing bulk motion. Reducing iterations or increasing timestep would need a new
quality comparison; this campaign supplies no authority to trade away those properties. No proposed
optimisation has been implemented or assigned a speculative speedup. The results establish a
competitive computational baseline for Maelstrom and concrete quality limitations for all three
chosen configurations, rather than a universal ranking of PBF implementations.

## Verification and retained evidence

All 72 trials returned success; 54 supply the statistics and 18 are discarded warm-ups. All six
Maelstrom observation caches passed full validation with 121 committed observations each. All
24 MP4s have 120 decoded frames, 60 FPS and exactly two seconds duration; all streams undergo a
complete decode check. Comparison streams are 1920x1080, individual streams 640x1080. The adapter
Python files pass Ruff and syntax checks. Original source, scenes, per-trial records, exact patches,
build receipts, sampling mappings and quality diagnostics are retained. There is no hosted test
claim and no Maelstrom production implementation change.

[Evidence index](assets/comparative-pbf-20261111/README.md),
[fluid-quality table](assets/comparative-pbf-20261111/quality-table.md),
[independent metrics](assets/comparative-pbf-20261111/quality-independent.json),
[stage profile](assets/comparative-pbf-20261111/profiles/summary.json).
