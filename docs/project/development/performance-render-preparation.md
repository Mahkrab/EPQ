# CPU viewer render preparation: rejected native byte view

Decision: **Reject**. Borrowing the existing float vertex slices as native bytes
removes a measured serial encoding cost and improves complete viewer redraws.
However, all five final normal-1M pairs lose accepted simulation advancement,
with a median matched loss of **5.264865%**. The task requires solver throughput
within ordinary variation, so the candidate was not installed. Production remains
the delivered Maelstrom source. No second optimisation was attempted.

The [evidence package](assets/render-preparation-v1/README.md) retains source
archives, independent executable identities, raw windows, failed attempts,
reproduction scripts and [final audit](assets/render-preparation-v1/final-audit.json).
[Full results](assets/render-preparation-v1/results.md) report every process,
including tails, rates, latency, fallback, allocation and solver guards.
[Executed tests](assets/render-preparation-v1/tests.md) distinguish passes from
ignored and unexecuted scopes. The repository instructions reference
`performance-assessment.md`, which is absent in this delivered tree; this focused
record applies their evidence-based retention approach without inventing that file.

## One measured candidate

Before candidate edits, independent copies were made from delivered working files
at Maelstrom `a8bba43415de4016be35df526fa8ba96427f9085`, production fingerprint
`d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662`.
The candidate fingerprint is
`e3b039f34f0f3caec9bd01f306b71bb88e3bce87028ae5c947ca3b3b2d230dac`.
Only isolated candidate `src/render/gpu.rs` and directly related
`tests/render_preparation.rs` differ. The implementation patch is retained;
production files were never edited.

Fresh normal-4M baseline diagnostic medians were70.719988ms centre preparation,
37.641825ms byte encoding,6.265262ms buffer construction API and136.796891ms
complete redraw. Reserve calls themselves were0.031813ms/0.014111ms for float/byte
outputs. The separate staged replay distinguishes position/projection arithmetic,
f32 conversion, colour, structured writes and byte emission, but introduces extra
arrays. Its timings cannot be added as a production-loop decomposition. These
measurements justify attacking the extra encoding pass; they do not establish
memory-bandwidth saturation or isolate first-touch from stores/instruction costs.

Each centre is four contiguous f32 values,16 bytes. The original encoder emits
`to_ne_bytes` for each value into another Vec. The one strategy borrows the exact
padding-free native byte representation instead, for centres, boundary and overlay
at the existing three buffer calls. At4M it removes one67,108,864-byte centre
allocation plus a full read/write encoding pass. Centre transformation order,
colour fraction, layout, ordering, sentinel, fallback and validation remain intact.
`create_buffer_init` still copies contents synchronously and owns the GPU buffer.
No scratch storage, growth policy, API, synchronisation or CUDA change is added.

In the separate verified normal-4M diagnostic repeat, medians were:

| Component, ms | Control | Candidate |
| --- | ---: | ---: |
| Centres | 73.621982 | 74.043367 |
| Encoding / byte-view construction | 39.009359 | 0.000140 |
| Buffer construction API | 6.243329 | 6.246930 |
| Complete redraw | 142.197230 | 96.491708 |

These are separate component distributions, not terms to add into a frame model.
The unchanged buffer API time does not establish faster physical GPU upload.

## Complete viewer evidence

Measurements ran serially on `ssh pc`: RTX4070, driver610.88, WSL2 Ubuntu,
Rust/Cargo1.96.0, wgpu30.0.1 GL via D3D12/Mesa25.2.8, WSLg/XWayland. Both use960x540,
scale1, fixed fitted camera before worker start, blue#2b9fd9, requested impostors
with unchanged indexed fallback, FIFO and production16ms scheduler. Small windows
are[10,40)s in45s active lifetimes; >=2M windows are[15,80)s in90s lifetimes.
External close waits for the X11 window, so setup does not shorten the window.
Ordinary sources have only the delivered opt-in buffered profiles. Added clocks,
allocator hooks and GPU timestamp readback are confined to separate processes.

The final normal-1M result uses five alternating independent pairs:

| Metric | Control | Candidate |
| --- | ---: | ---: |
| Median process redraw CPU, ms | 38.895174 | 19.007104 |
| Median observed accepted advancement/s | 15.774526 | 14.907663 |
| Median successful host present calls/s | 24.029415 | 49.204582 |
| Median process frame p50, ms | 41.980477 | 19.542063 |
| Median process frame p95, ms | 45.123765 | 23.232687 |
| Median process frame p99, ms | 49.274030 | 27.302715 |
| Worst frame interval over five windows, ms | 56.064583 | 32.897445 |

Matched redraw C/T ratios are2.049624,2.064973,2.042195,2.046349,2.073293;
candidate/control advancement ratios are0.942111,0.949056,0.947351,0.941060,0.955946.
All five lose4.405–5.894% advancement. Control process rates15.7043–15.8237/s and
candidate14.8448–15.0733/s have separated ranges beyond within-variant variation.
This is a descriptive matched result; no statistical significance claim is made.
Frame tails improve, yet the simulation-throughput requirement fails.

Screening covers all15 normal/dense-initial/sparse cases at65K/262K/1M/2M/4M.
The exploratory4M pairs give:

| Case | Redraw C/T, ms | Host presents C/T per s | Observed advancement C/T per s |
| --- | --- | --- | --- |
| Normal | 141.193720 / 97.679134 | 6.559275 / 9.506260 | 4.321405 / 4.267802 |
| Dense-initial | 141.590317 / 98.610301 | 6.517378 / 9.381571 | 4.679540 / 4.621464 |
| Sparse | 140.058549 / 97.831978 | 6.682160 / 9.591787 | 3.941550 / 3.901482 |

Normal2M also loses advancement7.901→6.964/s despite redraw73.064→66.690ms;
sparse1M loses15.064→14.116/s. Small65K cases stay close to cadence/throughput
parity. All negative observations remain in the tables. After five-pair normal1M
rejection,30 additional retention-only4M processes were omitted under the recorded
conditional stop. No robust five-pair4M retention claim is established.
The windows render physically evolving scenes; the independent equal-state solver
guard below additionally controls physical state without graphics.

Ordinary profiles lack a shared publication clock and per-frame fallback/skip
flags. Common-clock companion processes separately report accepted, produced and
consumed rates, reuse/coalescing, ages and step-start-to-host-return latency.
Normal1M companion rates C→T are15.992923→15.016732 accepted/s,
15.959535→15.016732 produced/s,15.992923→15.016732 consumed/s and
23.939302→49.788811 host returns/s. Age p50/p95/p99 improves
85.754940/112.520809/117.634111→69.339139/98.328209/103.114857ms;
step-start-to-host-return improves131.471119/158.572697/163.313563→
117.844031/147.316026/152.048753ms. These are companion results, not metrics
assigned to the ordinary five-pair windows. Full per-case latency/fallback/error
records are linked above. Normal1M and all three4M diagnostic cases take impostors with zero indexed
fallback. Dense65K,262K and1M also exercise fallback: C/T counts are1869/1869,
1866/1870 and34/26 respectively, reflecting their actual evolving process frames.
All diagnostic windows have zero surface skips. Dedicated fixtures compare both
render paths for identical inputs.

The advancement loss is measured; its full cause is unestablished. Companion
worker solver/clone medians increase45.370516→48.432103ms and
16.728622→17.507434ms while redraws become more frequent. This suggests interaction
between viewer and worker/device work, but does not isolate one resource or prove
an allocator, bandwidth or GPU scheduling cause. No pacing/renderer/workload change
was made to remove the loss.

## Exactness, consumers and resources

The final independent check builds compare693 actual vertex-buffer records and231
same-device full RGBA hashes exactly. The candidate also asserts each supplied byte
against the original encoder. The unit test covers over4M float representations,
including NaNs/infinities and signed zero, without changing validation behaviour.
Fixtures cover counts/tails/large arrays, translated/edge cameras, colour modes,
invalid identities/non-finite inputs, both render paths, boundary/overlay/sentinels,
shrink/grow, independent instances, resize/recreation and controlled resource errors.
Existing centre-allocation failure returns its recoverable error, then retries.
No new allocation/growth failure point is introduced; removed byte allocation has
no failure site left. Physical hardware device loss was not induced.

Ordinary offscreen exports match both PNG files exactly. Existing legacy checks
match27 viewer state/image and1200 particle still/motion records per variant.
Existing graphics, CPU, export, cache/video, CUDA, native Driver and ASan/UBSan
checks passed within their recorded scopes. Ignored/filtered tests remain reported
separately. See the complete [test table](assets/render-preparation-v1/tests.md).
No cross-GPU pixel claim, Compute Sanitizer or Rust Miri claim is made.

Five alternating pairs over all15 ordinary solver cases (5 warm-up,12 measured)
and three evolved cases (123 evolution,5 warm-up,12 measured) give150+30 processes.
Every final identity/position/velocity bit and measured CFL/counter hash matches.
Evolved median C/T is0.999831 normal1M,1.002997 normal4M,1.011840 dense4M;
these are ordinary process variation, not viewer speedup. Native/WGSL/lock identities
match and embedded PTX SHA256 is
`1451970eb82876fba1f93500d391f44ee97e698f826e3c127b8c3bcbf19d7c4f`.
Compact-grid indexing, original neighbour-fill scheduling and accepted-state reuse
remain unchanged.

Separate resource runs show251→248 median Rust allocations/redraw, with two→one
centre-sized allocations at4M. Persistent CPU scratch increase is zero; lexical
teardown frees per-frame floats and wgpu retains its original ownership. Normal4M
requested Rust peak is1,177,463,630→978,306,570 bytes and RSS high-water
1,355,584→1,283,832KiB. Process overlap varies, so these peaks are not simply the
64MiB removal. Whole-device sampled GPU peaks are4772→4780MiB normal,
5651→5971MiB dense,5323→4982MiB sparse. Initial samples are about3312MiB;
these include desktop allocations, are not per-process residency and may miss
transients. The dense increase is preserved, without attributing its cause.

Separate synchronous GPU timestamp probes report scene/overlay p50/p95/p99 in
the full table. Normal1M scene medians are1.142304/1.135984ms and overlay medians
0.014336ms. Such readback perturbs pacing. Queue-submit CPU duration is not GPU
execution; no GPU acceleration or upload gain is inferred.

## Evidence limits and preservation

The WSL restart erased original `/tmp` raw viewer data. Surviving earlier derived
progress is preserved and excluded from the verified final repeat. Copied Cargo
metadata initially reused control binaries; source-fingerprint checks exposed it.
Affected attempts and failed clean correction are retained separately. A later
check-library cache reuse produced images but no vertex records, so explicit
rebuild repeated those checks. Final qualification uses only verified independent
binaries; all failed/superseded instrumentation remains identified.

The final audit regenerates summaries from raw records, checks complete windows,
matched ordering, hashes/mirrors, exact vertices/pixels, shader/PTX identity and
production source preservation. Both repositories' HEADs, branches, refs, index,
staged and pre-existing tracked changes remain unchanged. The parent gitlink stays
`0fb28ca0548198f826965ada39b9ce4019390d05`; no commit, push or history change occurred.
The only delivered additions are this assessment and its new evidence package.
Successful host returns are not measured visible FPS; scanout/photon latency,
compiled graphics-module binary equivalence and actual hardware device-loss recovery
remain unestablished.
