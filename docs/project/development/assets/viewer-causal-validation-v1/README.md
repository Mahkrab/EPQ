# Viewer throughput causal validation v1

**Rendering demand has a demonstrated causal effect on accepted throughput.**
Within-process rate controls recover 6.1–7.5%; fixed-rate particle-draw controls
recover 1.6–8.1%; a separate fixed-rate consumer-lifetime control recovers1.8–3.3%.
GPU timestamp traces show longer CUDA kernel intervals under greater graphics
load, rather than merely longer solver wall time. Exact preemption/cache/driver
policy and the larger occasional slow regimes remain unresolved.

Read the [assessment](../../performance-viewer-causal-validation.md),
[all results](results.md), [plan and adaptations](plan.md),
[preserved attempts](attempts.md) and [final audit](final-audit.json).
Production remains unchanged. Diagnostic particle omission and caps are causal
interventions, not installed optimisations or rendering-equivalence claims.

## Source authority and identities

`starting-state.json` captures current delivered files and both Git states.
Production remains a8bba43415de4016be35df526fa8ba96427f9085, fingerprint
`d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662`.
The ordinary rejected byte-view comparator is the previously archived e3b039f...
source/executable. Its use does not change the earlier Reject decision.

`ordinary-identities.json` refers to the unchanged prior archives. New independent
sources/targets have `probe-identities.json`, `minimal-identities.json` and
`crossover-identities.json`, complete manifests and compressed executable artefacts.
`diagnostic-sources.tar.gz`, `minimal-sources.tar.gz` and
`crossover-sources.tar.gz` preserve the actual build sources. The original prepared
probe archive and prepared/unexecuted lifetime source are retained separately.
The archives/manifests are authoritative where historical preparation scripts
were refined; they avoid reconstructing production from a previous commit.

Source fingerprints embedded in each main executable are checked before launch.
Owned package artefacts are explicitly removed from copied Cargo targets before
rebuild, preventing the earlier investigation's cache-reuse error. CUDA PTX remains
`1451970eb82876fba1f93500d391f44ee97e698f826e3c127b8c3bcbf19d7c4f`.
Minimal/crossover worker, native and solver files are exactly production; lockfile
and WGSL identities match throughout. Portable compiled graphics-module bytes are
not exposed here; no such binary-equivalence claim is made.

## Collected campaigns

| Directory | Processes | Scope |
| --- | ---: | --- |
| ordinary | 8 | Three prespecified C/T pairs without viewer profiling, plus one variability cross-check |
| screen | 15 | Heavy native/worker-clock diagnostic controls |
| minimal-confirm | 10 | Five C-cap/T-cap pairs,42ms and no native clocks or sampler |
| minimal-mechanism | 6 | Three matched22ms T-full/T-no-particles pairs |
| crossover-rate | 4 | Within-process unlimited/42ms, fixed retained observation |
| crossover-draw | 4 | Within-process particle/no-particle draw,22ms and retained observation |
| crossover-lifetime | 4 | Within-process release/retain last drawn observation,42ms |
| crossover-rate-profile | 2 | Separate fixed-progress Nsight CUDA traces and1Hz NVML |
| crossover-draw-profile | 2 | Separate fixed-progress Nsight CUDA traces and1Hz NVML |

All 55 process command records and raw closed files are retained and mirrored.
The ordinary initial pairs and every later slow regime remain separate in the
summaries. There is no statistical significance claim or pooling of profiler
throughput into ordinary performance.

Crossover phase orders0/1/1/0 complement each exact accepted step. Phases switch
every50 accepted steps beginning at200; five steps after each boundary are excluded.
The measured intervals are205–249,255–299,305–349,355–399,405–449 and455–499.
Every process targets650 accepted steps and hashes state afterwards, outside the
measured range. The parent closes the window normally after that hash appears.
The retained observation never supplies rendering inputs; at most one extra
snapshot payload stays live. It is replaced/cleared and dropped normally.

Machine/configuration: primary RTX4070/Ryzen7900X, driver610.88, WSL2 Ubuntu,
Rust/Cargo1.96.0, CUDA13.3.73, wgpu30.0.1 GL/Mesa25.2.8 through D3D12,
normal1,048,576 public scene, fixed fitted camera, blue#2b9fd9,960x540,
scale1, requested impostors/original fallback, FIFO and16ms production scheduler.
`environment.log` and per-process stderr retain actual adapter/configuration.
Only explicit experimental controls change demand/lifetime.

## Raw analysis and interpretation

- `process-summary.json`: independent-process ordinary and diagnostic windows,
  equal accepted ranges and raw-derived CPU/publication observations.
- `crossover-process-summary.json`: every phase/block, acceptance intervals,
  present/consume/reuse counts and frame-return/CPU distributions.
- `crossover-comparison.json`: complementary same-step contrasts; process
  replicates are not inflated by treating each kernel/interval as independent.
- `cuda-timeline-summary.json`: GPU kernel timestamps, Driver spans, eligible
  start delay and clock/power samples. The Nsight format places Driver-named APIs
  in CUPTI_ACTIVITY_KIND_RUNTIME; analysis selects their exact cu* names.
- `profile-signatures-and-states.json`: all 16 final state hashes and all four
  ordered CUDA launch signatures match. Each trace has41,600 kernels/13,650 waits.
- `publication-attribution.json`: body and mutex-wait times split by old Arc count.
- `graphics-exactness.json`, `graphics-checks/`, `graphics-check-identities.json`
  and `graphics-check-sources.tar.gz`: fresh exact byte/pixel/error tests and their
  check-only source/executable identities, excluded from timing.

Kernel start/end intervals can contain preemption; launch-to-start also contains
own-stream dependence. Eligible delay removes the preceding CUDA kernel dependence
and starts after host API return, giving a lower bound on device/driver delay.
Signed CPU/GPU completion tails retain small calibration artefacts and are not
interpreted as negative CPU time. Do not add overlapping GPU/CPU intervals into a
frame or call queue-submit CPU time GPU execution.

NVML samples are whole-device, include desktop activity and miss short transients.
They run only in the four profiling processes. They are not exact per-process
residency. Primary crossover profiles lack common publication-age clocks; age and
interaction latency remain required measurements for a future optimisation.
Successful host present returns are not visible scanout FPS or photon latency.

## Reproduction

All collection commands start new simulations. Source archives and exact command/
environment/SHA records are retained; none represents playback or resumption.
The scripts use persistent PC storage under
`/home/oliver/.local/share/maelstrom-experiments/viewer-causal-validation-v1/`.
They intentionally refuse to overwrite campaign directories. For a fresh repeat,
copy archives/scripts/inputs into a new independent root and update the wrapper's
remote path. Use independent target directories, delivered lockfile and recorded
versions; verify embedded fingerprints, WGSL/native identity and PTX before timing.
Do not run builds/profilers/samplers concurrently with ordinary measurement.

The actual collector entry points were:

```sh
python3 run.py ordinary --pairs 3
python3 run.py screen --pairs 3
python3 run.py ordinary --resume --pairs 4
python3 run.py minimal-confirm --pairs 5
python3 run.py minimal-mechanism --pairs 3
python3 run_cross.py rate
python3 run_cross.py draw
python3 run_cross.py lifetime
python3 run_cross.py rate --profile
python3 run_cross.py draw --profile
```

These require the archived builds and matching identity JSON files; the wrappers
mirror and verify each completed process before acknowledging the next one.
`build_probes.py`, `build_minimal.py` and `build_crossover.py` retain exact build and
numerical-preflight commands. `verify_graphics.py` retains the separate check build/
execution commands. Original preparation scripts are history, not completion logs.

Regenerate from the repository root:

```sh
python3 docs/project/development/assets/viewer-causal-validation-v1/analyse.py
python3 docs/project/development/assets/viewer-causal-validation-v1/analyse_crossover.py
python3 docs/project/development/assets/viewer-causal-validation-v1/analyse_timeline.py
python3 docs/project/development/assets/viewer-causal-validation-v1/publication_report.py
python3 docs/project/development/assets/viewer-causal-validation-v1/report_tables.py
python3 docs/project/development/assets/viewer-causal-validation-v1/audit.py
```

## Executed verification and limits

Four selected Rust instances pass,0failed/0ignored; the unit command filters139
other tests. The crossover and doubled-scene checks each match693 vertex records
and231 exact same-device RGBA records against a fresh independent reference run.
Remaining allocation failure/retry, validation and controlled resource/error cases
are in those fixtures. Five numerical preflight processes match state and measured
CFL/counter outcomes. All 16 final650-step actual-viewer states match exactly.
Production format check passes.

Broader CPU/CUDA/forced-sort/Driver-sanitiser/export/encoder suites from the previous
work were preserved and reviewed, not rerun or counted as new passes. No new4M,
dense/sparse, cross-GPU, physical device-loss or active-SM/context-switch campaign
is claimed. No new implementation is retained; only this evidence and assessment
are delivered. Both Git histories/index/user changes/gitlink and both previous
sealed evidence packages are verified unchanged.
