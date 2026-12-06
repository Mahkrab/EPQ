# CPU render-preparation decision

Decision: **Reject**. One exact native-byte-view strategy was implemented in an
independent candidate source. It substantially improves complete ordinary viewer
redraws, including frame tails, but consistently reduces normal-1M accepted-step
advancement. That violates the requested retention criterion. Production remains
the delivered source, including compact-grid indexing, original neighbour-fill
scheduling and reusable accepted-state host storage.

## Measured ordinary result

The final decision uses the verified recovery campaign, with complete raw windows,
per-run executable SHA-256, embedded source fingerprints and independently checked
local mirrors. It does not pool the lost pre-restart progress observations or the
invalid copied-target cache attempt.

Normal1M, five alternating independent control/candidate pairs:

| Quantity | Pair0 | Pair1 | Pair2 | Pair3 | Pair4 | Median matched ratio |
| --- | --- | --- | --- | --- | --- | --- |
| Redraw CPU C/T | 2.049624 | 2.064973 | 2.042195 | 2.046349 | 2.073293 | 2.049624 |
| Candidate/control advancement | 0.942111 | 0.949056 | 0.947351 | 0.941060 | 0.955946 | 0.947351 |

The median matched advancement loss is **5.264865%**. All five pairs lose
advancement. Control process rates range15.7043–15.8237/s; candidate rates
14.8448–15.0733/s. The ranges are separated beyond within-variant process variation.
This is a descriptive matched comparison, not a statistical significance test.

Medians of the five process summaries are38.895174→19.007104ms redraw CPU and
24.029415→49.204582 successful host present calls/s. Median process frame-return
p50/p95/p99 improve41.980477/45.123765/49.274030→19.542063/23.232687/27.302715ms;
worst across all five windows improves56.064583→32.897445ms. Faster host returns
therefore do not conceal a frame-tail regression, but do accompany slower
simulation advancement. Host returns are not measured visible scanout FPS.

Screening covers all15 normal/dense-initial/sparse size cases. At4M, control/candidate
median redraw CPU is141.193720/97.679134ms normal,141.590317/98.610301ms dense-initial,
and140.058549/97.831978ms sparse. These are one exploratory pair each, rather than
five-pair retention claims. Following the conditional stop recorded before final
sampling,30 additional retention-only4M processes were not run after the repeated
normal1M failure. No replacement strategy, size guard or pacing change follows.

## Exact scope and attribution

The candidate changes `src/render/gpu.rs` and adds directly related tests in
`tests/render_preparation.rs`. Its one strategy borrows the existing float vertex
slices as native bytes for the three existing vertex-buffer initialisation calls.
It removes the encoded byte vectors and full float-to-byte traversals, while
preserving centre generation, arithmetic order, colours, identities, fallback,
stride, sentinel, shader source, buffer API and ownership/lifetime rules.

Fresh pre-selection normal4M diagnostic medians were70.719988ms centres,
37.641825ms byte emission,6.265262ms buffer API and136.796891ms complete redraw.
Reservation calls themselves were0.031813/0.014111ms for floats/bytes. The separate
staged replay distinguishes arithmetic, conversion, colour and writes but adds
intermediate traffic, so its stage times are not an additive production breakdown.

Verified recovery normal4M diagnostic medians are73.621982→74.043367ms centres,
39.009359→0.000140ms encoding/view creation,6.243329→6.246930ms buffer API and
142.197230→96.491708ms redraw. Accepted-state age at host return p50 improves
335.283351→290.634192ms in those separate diagnostic windows. No diagnostic clock
is substituted for the ordinary five-pair result.

The source establishes removal of a67,108,864-byte read/write encoding pass and
one centre-sized byte allocation at4M, plus the same encoding removal for lines
and overlay. It does not remove wgpu's contents copy. Unchanged supplied bytes and
similar buffer API time do not establish faster physical GPU upload.

## Numerical and interpretation limits

All150 ordinary solver and30 equal-state evolved guard observations match final
identity/position/velocity and measured diagnostic hashes exactly. No graphics or
observation cloning occurs in the evolved guard. Median C/T ratios are0.999831,
1.002997 and1.011840 for normal1M, normal4M and dense-initial4M. Those descriptive
ratios are not a graphics-induced solver speedup; native sources and PTX are identical.

The ordinary advancement loss is measured. Its full cause is **unestablished**.
The normal1M diagnostic worker solver/clone intervals also increase while rendering
more frequently. These intervals include interacting CPU/device work; they do not
isolate one resource or prove a GPU scheduling, allocator or bandwidth cause.
No overlapping CPU/worker/GPU intervals are added to manufacture a frame time.

The candidate adds no persistent scratch storage or growth policy. Allocation,
RSS, device-memory, timestamp and graphics-consumer evidence belongs to the
separate runs and final tables. Physical device loss, visible scanout/photon latency,
cross-GPU pixel identity and compiled graphics-module binary identity are not claimed.

The final audit passed:40 complete ordinary windows,50 complete diagnostic
windows,150 ordinary solver processes,30 evolved processes and270 verified mirror
records. All exact vertex/pixel records, source archives, measured executable
bindings, shader/PTX identities and regenerated summaries verify. Both Git states,
pre-existing tracked/staged changes and parent gitlink are preserved. Executed Rust
logs total936 passed instances,0failed and109 ignored entries, with repeats counted
explicitly; native/format/strict-Clippy checks also passed. See results.md, tests.md,
equivalence.md and final-audit.json.
