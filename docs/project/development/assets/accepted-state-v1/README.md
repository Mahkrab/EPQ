# Accepted-state host storage evidence

The investigation starts from clean Maelstrom
`b495255e834946aeed18edb70c27e131e82a69be`, following retained compact-grid work.
The primary measurement machine is `ssh pc` (OliverPC, RTX 4070, Ryzen 9 7900X,
WSL2). The workspace is
`/home/oliver/.local/share/maelstrom-experiments/accepted-state-v1/`.
These are source exports and working-tree changes, not commits or tags.

`dataflow.md` was written before production edits. It records the actual boundary,
CPU consumers, storage ownership and initial attribution supporting the experiment.
The [implementation guide](/Maelstrom/docs/accepted-state.md) owns maintenance details;
the [performance assessment](/docs/project/development/performance-accepted-state.md)
owns the retention conclusion. Compact-grid evidence is preserved separately.

## Measurement boundaries

- `attribution/` is the initial baseline campaign, all fifteen size/distribution cases,
  five warm-up and twelve measured accepted steps. Instrumentation splits reserve,
  initialization, Driver completion and D2H calls, packing, validation and snapshot
  replacement/drop. It is not ordinary performance evidence.
- `attribution-control/` and `attribution-candidate/` refine those diagnostic observations
  with velocity-effects and staging-destruction timers. Their per-step serial categories
  reconcile against the outer acceptance clock; nested inner timers must not be summed
  again. CUDA-event-equivalent device transfer durations come from separate Nsight
  traces, not Rust timers. Synchronous API time includes Driver overhead and pageable
  staging; it is not labelled pure PCIe DMA time.
- `pre-test-hook-steps/` retains the complete first comparison. It predates the private
  allocation-failure test helper and final diagnostic hash encoding, so is excluded from
  final qualification. It is neither pooled with final observations nor overwritten.
- `final-steps/` contains the final five alternating matched process pairs for all fifteen
  cases: 65,536, 262,144, 1,048,576, 2,097,152 and 4,194,304 particles; normal, dense,
  sparse; five accepted warm-up and twelve measured steps. Both independent executables
  use automatic compact-grid selection, including the existing sparse fallback. Control
  is pre-optimisation production source in `control/`, candidate is `candidate/`; their
  Cargo targets are separate. Only the same diagnostic-outcome benchmark harness is
  added to control. There is no runtime flag standing in for an untouched control.
- The benchmark starts new Simulation trajectories using compact-grid's resolved physical
  configuration, refinement four, eight iterations, effects enabled, no planes and
  spacings 0.05/0.035/0.4 metres. Timing surrounds complete accepted steps. Hashing and
  JSON output follow timing. Hashes include all final particle identities and all six
  floating-point components, and every measured step's CFL/counter outcome using bits.
- `allocations/` uses separate allocator-instrumented executables. Encoded event size is
  `2*requested_bytes + is_free`; events retain order. Rust live/high-water bytes exclude
  Driver/native/library allocations, which RSS and device observations address separately.
  The 4096-event bound must not be exceeded. These timings are excluded from qualification.
- `memory/` uses the ordinary final executables, five warm-up/twelve measured steps, and
  separate 20 ms whole-device `nvidia-smi` sampling. These are sampled peaks, not exact
  maxima. `/usr/bin/time -v` retains process RSS high-water and page-fault observations.
  Diagnostic native allocation records also expose requested replacement overlap.
- `baseline-normal` / `candidate-normal` Nsight traces contain CUDA API and device transfer
  timestamps. Checked phases drain the private stream; final HostAccess waits are measured
  separately. No copy timer is presented as time waiting for earlier kernels.

## Reproduction and audit

`control-archive.sha256`, source identity JSON, executable hashes and matching PTX hashes
identify the actual exports. `source_identity.py` reproduces build.rs's fingerprint from
Cargo files, src, native, build_support, scenes and config, with separate tool/test hashes.
`environment.log` records GPU/driver, toolkit, Rust, native compiler and host identities.
Release uses the repository's ordinary build.rs flags; no clocks/power/driver settings
were changed. Normal execution contains none of the diagnostic instrumentation.

`instrument.py` applies baseline host/native timers to a fresh control export;
`refine_profile.py` adds output reserve/fill timers; `refine_acceptance_tail.py` adds
velocity effects/drop; `instrument_device_alloc.py` adds device allocation observations.
`instrument-candidate.py` applies corresponding timers to a fresh candidate export,
followed by tail and device-allocation instrumentation. The allocator probe source and
transform are retained separately. Paths in collection scripts identify the isolated PC
workspace and may need changing on another machine.

From EPQ root, audit raw observations and regenerate summaries:

```sh
python3 -m tools.performance.accepted_state_report docs/project/development/assets/accepted-state-v1
```

Variant medians follow the compact-grid convention: median of the five process
medians. Pair speedups are medians of matched process ratios. The executed collector
initially summarised pooled per-step variant medians; `collector-pooled-step-summary.json`
retains that arithmetic. Final `summary.json` is recomputed from the same raw observations
using process medians; pair ratios are unchanged. `collector-executed.py` preserves that
collector version; the maintained collector now uses process medians directly. The first
identity tool sorted full path strings; build.rs sorts path components. The audit caught
the mismatch, and `pre-audit-*-identity.json` retain the initial tool output. Component
sorting now reproduces both embedded production fingerprints exactly; file maps and
executable hashes were unchanged. These corrections changed no source or measurements.

The collector is `tools/performance/accepted_state_bench.py`; the memory collector is
`tools/performance/accepted_state_memory.py`. Run scripts record the actual verification
commands, including native injection/ASan/UBSan and Compute Sanitizer. No CUDA kernel
changed, so racecheck is not a qualification claim for this host-only change.

`logs/` preserves executed checks, skips, the first Clippy borrow-check correction and
local toolkit/feature limitations. Relevant final scopes supersede earlier failures;
no failed run is silently converted into a pass. Real device loss, other GPUs and long
fluid trajectories are outside this qualification.
