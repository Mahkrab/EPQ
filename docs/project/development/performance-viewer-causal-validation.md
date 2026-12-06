# Causal validation of the viewer throughput regression

**Increased rendering demand causes an accepted-throughput penalty of the same
order as the rejected optimisation's approximately 5% regression.** Controlled
within-process tests recover 6.1–7.5% acceptance throughput when rendering demand
is reduced. The dominant measured mechanism is GPU-side interference: unchanged
CUDA kernels occupy longer GPU timestamp intervals under higher graphics demand,
with additional launch/start delay. The synchronous CUDA completion boundaries
propagate that delay into accepted-step throughput.

There is also a separate host-side effect. Retaining the last drawn immutable
observation through idle time improves acceptance by 1.8–3.3% at essentially the
same graphics cadence. Source and publication measurements identify expensive
last-reference snapshot destruction on the worker. These responses come from
separate interventions and must not be added into a percentage decomposition.

This justifies investigating **observation-aware admission of expensive render
work, with bounded ownership of the last drawn observation**. It does not qualify
a production implementation, a hard-coded42ms cap or the original encoding-only
candidate for retention. No production optimisation was installed.

The [evidence package](assets/viewer-causal-validation-v1/README.md) retains every
process, source/executable identity, failed assumption and adaptation. Its
[complete tables](assets/viewer-causal-validation-v1/results.md) include the slow
runs; the [final audit](assets/viewer-causal-validation-v1/final-audit.json) verifies
preservation and regeneration. The previous reports remain unchanged.

## Source, machine and reproduction

The actual latest working source remains Maelstrom
`a8bba43415de4016be35df526fa8ba96427f9085`, fingerprint
`d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662`.
It matches the prior untouched control. The original rejected native-byte-view
executable was reused only as an isolated experimental comparator. Fresh probes
were copied from current delivered files, built in independent directories and
bound to executable SHA256 and embedded source fingerprints. Copied package
artefacts were explicitly purged before rebuilding; a directory name or successful
Cargo return alone was not accepted as identity proof.

All measurements ran serially on the primary PC: Ryzen9 7900X, RTX4070,
driver610.88, Ubuntu/WSL2 kernel6.6.87.2, Rust/Cargo1.96.0, CUDA13.3.73,
wgpu30.0.1, GL through Mesa25.2.8/D3D12. The normal1M public scene, fitted camera
before worker start, blue#2b9fd9, configured/probed960x540 window, scale1, requested
impostors with original fallback, FIFO and production16ms scheduler were preserved.
Only explicitly named diagnostic controls change demand or consumer lifetime.
No shader, worker, solver, grid or physics implementation changed in the minimal
and crossover probes. No build or other experiment overlaps a measured process.
Closed-process files are SHA-verified locally before the next process starts.

The prespecified three ordinary alternating pairs used the unchanged C/T binaries,
45s active window lifetimes and the existing worker acceptance trace. Per-frame
viewer profiling was disabled. Fixed-worker-clock windows10<=t<40 gave:

| Pair | Control accepted/s | Fast comparator accepted/s | T/C |
| --- | ---: | ---: | ---: |
| 0 | 16.5943 | 15.5268 | 0.935672 |
| 1 | 16.5662 | 15.6781 | 0.946392 |
| 2 | 16.4599 | 15.5092 | 0.942242 |

Median loss is **5.775777%**. Comparing exact acceptance200→600 gives a median
loss of **5.940222%**. Thus the regression survives removal of per-frame profile
formatting and comparison at equal numerical progress.

## Why independent-process averages were insufficient

Later heavy-probe controls sometimes fell to about 13.3 accepted/s from16.4,
at nearly unchanged present cadence. A fourth ordinary cross-check also produced
a slow T process,12.555/s against16.407/s C. It was therefore incorrect to blame
this variability solely on added native clocks. Five minimally instrumented
C-cap/T-cap pairs had closely matched23.59–23.73 host presents/s but also showed
slow regimes. All are retained; no favourable subset replaces these observations.

The cause of those larger between-process regimes is not fully established.
Independent pooled means cannot isolate a5% rendering effect in their presence.
The investigation therefore changed design, rather than continuing to resample
independent pairs. One heavy T run ended at step572, so the original analyser's
requirement for200→600 everywhere was also unsuitable. Its script/partial summary
are preserved; the common final range is200→500, with200→600 reported wherever
available and null otherwise.

## Within-process causal tests

A fresh GUI-only probe keeps the delivered worker, native bridge and solver exactly
unchanged. It switches one intervention every50 accepted steps between200 and500.
Two complementary phase orders are run twice:0/1/1/0. Five steps after every
boundary are excluded, leaving135 accepted intervals per phase per process.
Same-step signed contrasts between complementary processes balance physical
progress and a fixed between-process offset. Each process completes650 accepted
steps and hashes every final identity/position/velocity bit after measurement.
No GPU sampler, native clock or solver-stage instrumentation runs in these primary
crossover processes. The retained observation is never used to supply render data.

| Test | A | B | Observed result in all four processes |
| --- | --- | --- | --- |
| Rendering rate | Unlimited, about49.8–50.2 host presents/s |42ms minimum, about23.7/s | B improves accepted throughput6.09–7.47% |
| Particle demand | Particle draw, about44.7–45.0/s | Omit particle draw, about44.9–45.1/s | B improves1.61–8.13% |
| Consumer lifetime | Release observation after redraw | Retain last drawn observation across idle | B improves1.77–3.25%, both about23.7/s |

Rate and draw tests retain the last observation in **both** phases, controlling
that ownership effect. The draw test keeps centre preparation, buffer construction,
boundaries, overlay and submission in place. It changes the particle draw command;
a driver may consequently optimise unused transfer work, so it does not isolate
vertex/fragment shader arithmetic alone. Particle omission deliberately changes
its image and is not a proposed optimisation.

Complementary same-step B-minus-A acceptance-cycle differences are:

| Test | Process pair0/1 | Process pair2/3 | Mean within-process difference |
| --- | ---: | ---: | ---: |
| Rate | -4.020721ms | -4.691746ms | -4.356233ms |
| Draw | -3.401156ms | -1.228988ms | -2.315072ms |
| Lifetime | -1.890632ms | -1.599907ms | -1.745270ms |

These are descriptive controlled responses. Kernel events or per-step intervals
are not treated as independent process replicates; no statistical significance
claim is made. The rate response establishes that extra rendering demand can
cause a throughput penalty on the scale of the ordinary regression. It does not
uniquely apportion every original percentage point or explain every larger regime.

## GPU execution/scheduling interference is the dominant measured path

Separate Nsight CUDA traces repeat complementary rate and draw orders. Each trace
contains exactly 41,600 CUDA kernel records and13,650 stream-synchronisation calls
for650 accepted steps:64 launches and21 waits per step. Ordered kernel names,
grid/block dimensions, register counts and shared-memory launch signatures match
exactly across all four traces. PTX and the final state also match.

The same washed-out accepted intervals give these mean per-step values:

| Profiled test/order | Kernel GPU intervals A/B | Driver sync spans A/B | Eligible start delay A/B |
| --- | --- | --- | --- |
| Rate0 | 38.5854 / 36.0688ms | 40.3008 / 37.4031ms | 2.0313 / 1.6536ms |
| Rate1 | 38.5660 / 35.8668ms | 40.3444 / 37.1990ms | 2.0622 / 1.6236ms |
| Draw0 | 36.4865 / 34.4014ms | 38.2547 / 35.7348ms | 2.0382 / 1.6044ms |
| Draw1 | 36.0379 / 33.9826ms | 37.6724 / 35.1944ms | 1.9342 / 1.5105ms |

The high-rate phase adds **2.52/2.70ms** to the sum of CUDA kernel start-to-end
intervals and **2.90/3.15ms** to Driver synchronisation spans. Omitting particle
draws at matched cadence reduces GPU kernel intervals by **2.09/2.06ms**.
There is therefore an effect on the GPU timeline itself, beyond an inference
from solver wall time. Unchanged mathematical work is completing later when
more graphics work competes with it.

Kernel intervals can include preemption or contention; they are not pure active-SM
computation. Eligible start delay is a conservative gap after the host launch API
returns and the previous CUDA kernel ends. It excludes that own-stream dependency
but does not identify which other GPU/driver work occupies the gap. These metrics
overlap Driver waits; they are not added to reconstruct a frame or solver cycle.
Small negative CPU/GPU completion-tail values reveal timestamp calibration limits,
so those tails are not used to assign negative CPU cost or a precise host budget.

Selected1Hz samples show broadly similar SM clocks around 2.75–2.78GHz and memory
clock10251MHz in both phases. They do not support a large sampled clock drop as
the explanation of these profiled phase contrasts, but can miss transients.
They do not establish the cause of every unprofiled slow regime. No GPU saturation,
PCIe-bandwidth exhaustion or faster-upload claim follows from utilisation or bytes.

The supported diagnosis is **shared-GPU execution/scheduling interference**,
propagated through synchronous CUDA completion. Distinguishing context preemption,
concurrent resource/cache/memory contention, compositor activity and a particular
WSLg/D3D12/WDDM driver policy would require further context/engine tracing.
No such exact hardware mechanism is claimed here.

## The host-side effect is snapshot destruction, rather than a long lock wait

The worker clones and publishes each accepted host snapshot. Replacing the old
Arc under the observation mutex destroys its particle vector if it is the last
reference. Drawing happens after releasing that mutex.

In the first stable heavy-probe samples over steps200–500, mean mutex wait is
about 0.20–0.34 microseconds. Publication body time with two references is about
0.0005ms. With one reference it is about 3.1–3.8ms. The capped fast case has197 of301
publications with sole ownership, against6/301 for C and24/301 for uncapped T.
Its publication body consequently averages about2ms. `publication-attribution.json`
retains all processes and ownership groups, including the variable regimes.

The code guarantees destruction at sole ownership; the measurements locate its
cost in the body, not lock acquisition. The lifetime crossover then changes only
the consumer lease at fixed cadence and consistently recovers about1.6–1.9ms
per accepted interval. Changed memory overlap/allocation timing can contribute,
so that entire contrast is not labelled a pure allocator microbenchmark.

One extra retained observation can extend the lifetime of one extra particle
payload: **32MiB at1M**, potentially128MiB at4M. That is a source-level bound,
not a measured RSS increase. The field is replaced/cleared normally and never
feeds stale data into rendering. No production persistent storage was added.

## What optimisation is justified for investigation

The evidence supports a new isolated candidate for **observation-aware expensive
render admission**: avoid repeating particle preparation/submission when accepted
data and visible inputs are unchanged, and keep bounded consumer ownership of
the last drawn observation. Camera, presentation, UI and resource changes must
still receive the required redraws. This targets measured redundant demand while
preserving the worker and numerical path.

A hard-coded42ms cap is only a causal control. Independent capped processes did
not uniformly recover throughput, and lifetime/latency trade-offs remain. Merely
making CPU packing faster again, or caching bytes while allowing more particle
draws, would not address the demonstrated demand feedback. No production design,
implementation or end-to-end cache benefit has been established by this task.
The original encoding-only rejection remains intact.

Success should be measured against fresh ordinary current-source controls:
accepted steps/s first, both fixed-wall and equal-state progress, then new-state
age, interaction-to-host-present latency, frame tails, exact images/vertices and
bounded CPU/GPU memory. Repeat normal/dense/sparse and representative larger/evolved
scenes. Fewer duplicate host presents may be intentional; their count is not a
visible-FPS measurement or a substitute for freshness and responsiveness.

## Correctness, executed scope and preservation

There are 55 retained viewer processes:8 ordinary,15 heavy diagnostics,10 minimal
matched-rate,6 minimal matched-draw,12 unprofiled crossovers and4 Nsight crossovers.
All exit successfully and all closed-process mirrors verify. All 16 crossover/
profiling processes match their entire final650-step accepted state. Five separate
numerical preflight processes match final state and measured CFL/counter hashes.

Four selected Rust test instances pass with0failures/0ignored: a fresh independent
reference graphics fixture, crossover fixture, doubled-scene fixture and byte-view
unit. Each new graphics fixture matches693 vertex records and231 same-device RGBA
hashes exactly; crossover buffer checks also assert against the original encoder.
Coverage includes camera/colour/count edges, sentinel, boundary/overlay, invalid
inputs, allocation failure/retry, controlled device destruction and recreation.
Physical hardware device loss was not induced.

The broad CPU/CUDA/forced-sorted/native-sanitiser/export/video suites from the prior
investigation were preserved and reviewed, not rerun or relabelled as new passes.
The unit command filters139 other tests. No new full-matrix, cross-GPU, visible
scanout, photon-latency, active-SM-counter or exact context-switch attribution is
claimed. Primary crossover profiles do not add publication-age clocks; exact age
and interactive response remain requirements for a future candidate.

The final audit verifies production fingerprint, both repositories' HEADs,
branches, refs, index, staged and pre-existing tracked differences, unchanged
parent gitlink, source/shader/lock/PTX identities, raw mirrors, process ordering
and reproducible summaries. It also verifies all 4,606 files in the prior render
package and 44 files in the prior investigation package unchanged. Production
remains clean; no commit, push, branch/tag/history or gitlink change occurred.
