# Scalability and resource limits

The implementation removes fixed scene, schedule and cache-input ceilings and replaces growing
history arrays with streamed documents and private temporary indexes. Larger valid work now reaches
checked storage, format and device constraints. Numerical equations, modes, native CUDA sources,
shaders, cache payloads and checkpoint semantics are unchanged.

This is the later amendment to the one-million-frame ceiling in the
[application contract](/docs/project/development/milestones/04/application-contract.md) and the
256-group, million-particle and 4,096-explicit-particle restrictions recorded in the
[authoring implementation](/docs/project/development/milestones/05/scene-authoring.md).
The existing endpoint, identity, geometry, comparison, corruption and rollback requirements remain.
Earlier implementation/performance records retain their original assessed behaviour.

## Limits and implementation

The [application audit](/Maelstrom/docs/scalability.md) lists every inspected limit, code owner,
classification, rationale and effective constraint. The principal changes are:

- Scene construction uses checked count products and recoverable reservations. Large explicit
  sources reuse spatial separation validation; small documents retain their original diagnostic
  ordering. Groups retain names, order, stable identities and overlap checks without a fixed count cap.
- Both accepted-step schedules use constant storage. A partial cache indexes only committed receipts,
  even when its requested schedule approaches `u64::MAX` observations.
- Cache input JSON and identity tables stream through their original hashes. Full validation still
  independently rehashes every canonical observation, one frame at a time.
- Receipt pins use 32 temporary bytes per committed observation; PNG metadata uses 120 temporary
  bytes per frame. PNG clocks, CLI manifests and MP4 provenance consume those indexes without a
  history-length array. Geometric PNG progress snapshots replace repeated full-history rewrites.
- Large working vectors, record copies, comparison-key construction, graphics uploads and PNG output
  use recoverable reservations on the revised paths. Graphics requests the selected adapter's actual
  buffer limit. Image writers reject timestamps that collide at binary64 precision before completion.

Protective limits remain for plane feasibility work, numerical configuration, CPU workers, small
metadata documents, image decoding and explicitly budgeted cache read-ahead/profiling. The profiling
row ceilings now report incomplete traces rather than silently dropping observations. No neighbour
cap, precision reduction, timestep omission, new dependency or persistent index was introduced.

All persisted schemas and CLI response fields remain compatible. The compact Rust schedule and
fallible timestamp accessor require source-level caller adjustments, described in the application
audit. Legacy APIs returning complete JSON values retain that shape and its memory cost; new summary
APIs serve the CLI. MP4 JSON output streams its complete existing sidecar.

## Assessment boundary and evidence

The starting commits were EPQ `97ac1849ff4934ca30265371f3a686fb666c854d` and Maelstrom
`0fb28ca0548198f826965ada39b9ce4019390d05`. Qualification used isolated exports and executables on the
primary PC reached through `ssh pc`, with its RTX 4070. PNG comparisons used the recorded `Gl`
backend, D3D12 NVIDIA renderer and Mesa 25.2.8. These are complete-process measurements on that
machine, not displayed FPS, kernel timings or a universal capacity guarantee.

The parent cache-review probe was adapted to the new schedule/index API and compiled in a
disposable export; its earlier experimental conclusions were not remeasured or rewritten.

The [evidence index](/docs/project/development/assets/scalability-v1/README.md) identifies the assessed
source files, binary/build identities, commands, raw samples, checks and environments. The working
tree remains uncommitted; no historical completion checkpoint is claimed. Git history, gitlink,
installed executables, drivers and system settings were not changed. The user's existing deletion
of `output.mp4` was preserved.

## Verification

Boundary tests cover 4,095/4,096/4,097 explicit particles, 255/256/257 groups,
999,999/1,000,000/1,000,001 lattice particles and schedule/frame-size calculations. TOML documents
of 67,108,863, 67,108,864 and 67,108,865 bytes all parsed successfully. The JSON recursion guard still
rejects a deeply nested request. Checked overflow, identity ranges, spatial overlap/coincidence,
non-finite values and timestamp precision remain explicit failure paths.

The primary-PC extreme fixtures established:

| Fixture | Evidence |
| --- | --- |
| 1,000,001-particle cache | 276,112,116-byte input JSON and 24,000,184-byte binary frame; exact canonical digest and full validation passed |
| 1,000,001-frame manifest | 356,833,860-byte manifest opened with a temporary index; exact endpoint lookup passed and a missing PNG failed without reconstruction |
| 1,000,001 accepted steps | Empty numerical fixture streamed 101,888,999 diagnostic bytes; four exact selected boundaries and terminal step passed full validation |
| 1,000,001-particle CUDA simulation | A sparse, exactly spaced line completed one accepted step and full cache validation; this is a resource fixture, not dense-fluid performance/quality authority |
| Resource failures | Address-space limits produced scene/record reservation errors; a 4 KiB file limit produced a temporary-index error; no success marker was invented |

Memory/timing values and final test counts are recorded in the evidence index. The tests also retain
corruption and changed-receipt rejection, partial-cache handling, cancellation, false canonical-claim
rejection, output exclusivity, encoder teardown and legacy image/cache compatibility. Old caches keep
their original cache identities when opened. New builds still deliberately contribute build/source
provenance to newly produced cache IDs; matched physical input, identity, diagnostic, payload and
canonical hashes remain unchanged across the controls.

## Performance and retention

The final comparison uses one retained warm-up per binary/workload followed by three alternating
pairs. Its raw samples and medians are in the evidence index. Every paired PNG and decoded-pixel
hash matched, as did every paired particle payload and canonical snapshot. Earlier development
campaigns remain separate; their control timings also varied, so the campaigns are not pooled.

**Retain.** Bounded history memory, larger admitted workloads, recoverable storage errors and preserved
integrity justify the additional temporary-storage dependency. PNG progress/publication work improves
in the matched application workload. Manifest opening trades extra I/O/CPU time for substantially
lower resident memory. CPU cache baking has a small measured cost, and no general CUDA throughput
improvement is claimed. These costs are explicit engineering trade-offs, not hidden by a percentage
cutoff or overlapping timing ranges.

In the final matched samples, median serial CPU bake time increased from 2.81 to 2.92 seconds
(3.9%), and two-worker time increased from 1.80 to 1.84 seconds (2.2%). Hardware PNG compile time
fell from 1.13 to 0.93 seconds (17.7%). Indexing 100,000 manifest rows increased from 0.12 to
0.19 seconds while median peak RSS fell from 49.69 to 8.44 MiB. The million-frame fixture used
8.06 MiB peak RSS; the million-particle cache fixture used 236.22 MiB. These are workload-specific
observations, with sample arrays and source identities retained in the evidence index.

Remaining limits are actual address/index/precision ranges, memory/VRAM, filesystem bytes/inodes,
per-frame graphics/readback costs and the retained protective budgets. Dense neighbour sets can
still require quadratic storage/work. Typed initial state and its legacy comparison key remain
linear in particle count; legacy request checkpoint vectors grow with their recorded count.
Explicit inspection, legacy result records and complete-document library
returns can still require large memory. Temporary indexes need writable storage. Third-party
allocations and an OS OOM kill cannot be made universally recoverable by these changes. Deliberate
VRAM exhaustion, physical display timing and very large rendered scenes were not attempted.
