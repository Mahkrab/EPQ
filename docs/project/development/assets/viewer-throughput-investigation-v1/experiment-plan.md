# Targeted causal experiments, prepared before collection

Status: **not executed on the primary PC**. SSH timed out during this investigation.
This is an experiment plan and diagnostic source, not measured results or an
implemented production optimisation. The current production source fingerprint
matches the previous control, so its retained C/T executable identities remain
applicable to a fresh reproduction. All new measurements must stay separate from
retained November14 qualification.

Primary outcome: accepted steps per wall second under normal viewer operation.
Keep the old normal1M public scene, camera fitted before worker start,960x540,
blue, impostor/fallback, FIFO, GL/D3D12 backend and16ms scheduler. First reproduce
three alternating ordinary control/candidate pairs,45s lifetimes after window
creation, [10,40) windows. Use the worker acceptance trace with viewer profile
**disabled**, to test whether the previous per-frame opt-in profile contributes.
Repeat with the delivered viewer profile enabled if the loss fails to reproduce.
Do not infer present rate from acceptance rate.

The prepared isolated diagnostic sources add worker thread CPU clocks, existing
solver stage clocks, publication mutex-wait/body clocks, old-snapshot Arc count,
and native **host API wall clocks** for existing stream waits, downloads,
launches and device allocation. They do not add CUDA synchronisation, change
kernels, PTX, physics or numerical order. They are CUDA-viewer diagnostic builds,
not replacements for ordinary executables. Native sync time includes waiting,
CPU scheduling and driver activity; it is not a GPU execution timestamp.
No logging/formatting or shared telemetry lock occurs inside per-particle loops.
Worker records are bounded4096 and written on worker-thread teardown.

Counterfactuals, three repetitions initially, balanced process order:

| Label | Source | Intervention | Question |
| --- | --- | --- | --- |
| C | control probe | none | Diagnostic baseline |
| T | rejected candidate probe | none | Reproduce loss with attribution |
| T-cap | candidate probe |42ms total minimum redraw interval, after releasing observation | Does approximately matching C submission rate restore accepted throughput? |
| T-no-particles | candidate probe | omit particle draw only; keep CPU preparation, buffers, boundary/overlay, submit and present | Does removing particle GPU work restore throughput despite retained CPU preparation/upload demand? |
| C-double-scene | control probe | encode scene twice, clearing each time; one overlay, same buffers and one submit | Does extra scene GPU demand reproduce a loss while preparation/upload rate stays near C? |

Explicit diagnostic controls are MAELSTROM_DIAG_CAP_US=42000,
MAELSTROM_DIAG_OMIT_PARTICLES=1 and MAELSTROM_DIAG_SCENE_REPEATS=2.
All are off by default. Do not retain pacing, workload or rendering interventions.
The no-particles image is deliberately different and supplies no correctness or
candidate-retention evidence. Double-scene final output should still match the
same input; validate this separately if used. Native call counts must match in
C/T for equal accepted steps. Validate final physics at equal accepted steps,
using the existing guard harness; check embedded PTX identity before collecting.

For each process report actual accepted/produced/consumed/present rates, reused
frames, frame distributions, worker solver/clone/publication means and tails,
thread CPU versus wall, native API wall/counts and shader/fallback path. Compare
both fixed-wall windows and equal accepted-step ranges, not unequal physical
states. Verify every executable embeds its actual source fingerprint. Use clean
owned package artefacts in independent targets; previous copied-Cargo-cache
failures make a path or successful cargo return insufficient identity proof.

Interpretation rules:

- Throughput restoration with T-cap supports aggregate rendering rate as causal;
  it does not identify GPU, host allocator or memory as the sole resource.
- Restoration with T-no-particles, or a loss with C-double-scene, supports scene GPU
  demand/driver scheduling. Per-step native wait growth would strengthen that
  interpretation. Frame rate can change, so compare measured work rates.
- Predominant clone CPU/fault growth or publication body growth points towards
  host memory/allocation/destruction. Mutex wait and body must remain separate.
- If control and candidate still differ at matched work rates, investigate host
  mapping/allocation and code layout rather than forcing a GPU explanation.
- If needed, follow with a short separate Nsight CUDA API/kernel timeline on the
  same adapter. Record support/permission limits. Instrumented GPU timings cannot
  substitute for ordinary throughput or be added to CPU preparation.

Only expand the highest-information intervention to five alternating pairs after
screening. A useful result should recover the lost accepted throughput consistently
at equal physical work, retain useful redraw/latency benefit, avoid worsening
p95/p99/age and preserve exact vertex/state/error contracts. No statistical
significance claim is planned without an appropriate analysis. No production
optimisation is authorised by these counterfactual results alone.
