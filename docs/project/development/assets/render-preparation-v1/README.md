# CPU render preparation investigation v1

Decision: **Reject**. The one native-byte-view candidate approximately halves
normal-1M redraw CPU time, but all five verified matched pairs reduce observed
accepted-step advancement. Median matched redraw C/T is **2.049624**, and
candidate/control advancement is **0.947351**, a **5.264865% loss**. No candidate
code was installed in production. No second strategy was tried.

Read [decision.md](decision.md) for the assessment, [results.md](results.md) for
all process distributions, and [equivalence.md](equivalence.md) for byte/layout,
ownership and failure-path evidence. The focused project assessment is
[performance-render-preparation.md](../../performance-render-preparation.md).
The final machine-readable audit is [final-audit.json](final-audit.json).

## Source authority and scope

The delivered working files, rather than an older commit or rejected CUDA trial,
were copied into independent control and candidate sources before edits.
Maelstrom HEAD is `a8bba43415de4016be35df526fa8ba96427f9085`; its production
fingerprint remains `d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662`.
The isolated candidate fingerprint is
`e3b039f34f0f3caec9bd01f306b71bb88e3bce87028ae5c947ca3b3b2d230dac`.
Only candidate `src/render/gpu.rs` and `tests/render_preparation.rs` differ.

`control-source.tar.gz`, `candidate-source.tar.gz`, their checksum files,
`starting-git-state.json`, `*-starting-identity.json`, `implementation.patch` and
`recovery/identities.json` retain complete source manifests and exact identities.
Separate sources/targets are used for ordinary, attribution, common-clock,
allocator and check builds. Ordinary binaries contain no added diagnostic hooks.
Source fingerprints embedded in each executable are verified before timing.
Native sources, Cargo.lock, WGSL and embedded PTX match between variants.
Compiled graphics-module bytes are unavailable through this wgpu interface.

The one strategy borrows native bytes from existing f32 vertex slices at the
three draw-buffer initialisation sites. It removes redundant byte vectors and
encoding traversals. Centre arithmetic, colours, validation, vertex layout,
sentinels, renderer/fallback policy, shader inputs, wgpu lifetime, worker,
accepted-state reuse and CUDA remain unchanged. It adds no retained storage.
[selection.md](selection.md) records why profiling selected this strategy;
[dataflow.md](dataflow.md) traces live/offscreen/cache/headless consumers.

## Campaign separation and preserved failures

The authoritative final repeat is in `recovery/`: 40 ordinary viewer windows,
150 ordinary solver processes, 30 equal-state evolved guard processes, 30 CPU
attribution windows, ten GPU timestamp probes and ten resource runs. The ordinary
screen covers all 15 distributions/sizes; the final comparison is five alternating
normal-1M pairs. After its repeated throughput failure, 30 retention-only final
4M processes were omitted under the previously recorded conditional stop in
[qualification-plan.md](qualification-plan.md). Single screening pairs at 4M
are exploratory evidence, not five-pair retention claims.

Initial `/tmp` experiment data was lost during the WSL restart. The surviving
baseline raw records, source archives, test logs and derived progress observations
are retained at the package root. Lost ordinary raw data and its 5.583396% derived
loss are excluded from the final comparison. Recovery cache faults and their
corrections are preserved under `recovery/failed-*`; see
[failed-attempts.md](failed-attempts.md). No failed or superseded attempt is pooled
with qualification. Persistent storage and verified per-process local mirrors
now retain the final repeat.

## Reproduction and evidence

These commands start **new simulations**, rather than resuming old physical state.
On the primary PC, independent sources live under
`/home/oliver/.local/share/maelstrom-experiments/render-preparation-v1-recovery/`.
The collector's exact per-process commands, environment, executable SHA, monotonic
start/end, scene hashes and window limits accompany each raw record. Defaults are
960x540, fixed fitted camera before worker start, fixed blue #2b9fd9, requested
impostors with original automatic indexed fallback, GL/D3D12 RTX4070, FIFO,
scale1 and production16ms scheduling. External close counts45/90 seconds after
the X11 window appears; windows are [10,40) / [15,80). Measurements run serially.

To reproduce in a fresh evidence directory, use `recover.py` to expand the saved
sources, `recovery_build.py` to build independent package artefacts and verify
embedded fingerprints, then `run_mirrored.py recovery_campaign.py`. These scripts
contain host paths; inspect them before using another machine. They intentionally
refuse to overwrite some existing campaign directories. `repeat_exact_checks.py`
records the explicit check-library rebuild correction. `verify.py` retains the
broader test commands, and each executed check has its own log/command record.

To regenerate local summaries after retrieving the closed PC evidence:

```sh
python3 docs/project/development/assets/render-preparation-v1/guard_report.py
python3 docs/project/development/assets/render-preparation-v1/recovery/viewer_report.py
python3 docs/project/development/assets/render-preparation-v1/recovery/diagnostic_report.py
python3 docs/project/development/assets/render-preparation-v1/recovery/memory_report.py
python3 docs/project/development/assets/render-preparation-v1/report_tables.py
python3 docs/project/development/assets/render-preparation-v1/audit_recovery.py
```

`baseline/` and `logs/fine-attribution.log` precede candidate selection. Staged
replay adds intermediate traffic and is not an additive production breakdown.
`recovery/{screen,final}` contain ordinary raw windows; `{diagnostic,gpu,resource}`
contain separate probes; `{solver-guards,evolved-guards}` contain numerical guards.
`recovery/{offscreen,legacy-pixels,logs}` retain consumer and exactness checks.
`recovery/artifacts` retains compressed executables and PTX. Allocation traces,
RSS/page faults, CPU utilisation and sampled whole-device GPU memory/utilisation
are resource-only records. GPU peaks include the desktop, are not per-process
residency and may miss transients. No persistent CPU scratch is introduced.

Successful host present returns are not visible scanout FPS. No photon latency,
cross-GPU pixel identity, physical device-loss recovery or faster GPU upload is
established. Ordinary delivered telemetry lacks a shared publication clock and
per-frame fallback/surface-skip flags; those metrics are reported separately from
common-clock companion runs, never assigned to ordinary windows. No overlapping
CPU/worker/GPU timings are added together.
