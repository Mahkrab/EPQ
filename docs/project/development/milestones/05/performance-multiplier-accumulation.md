# Neighbour-then-owner multiplier accumulation

**Retain `neighbours_then_owner_v1` as an opt-in numerical policy; keep `ordered` as the default.**
This implements recommendation two of the [CUDA architecture review](performance-cuda-architecture-review.md), on top of the retained [spatial working layout](performance-spatial-layout.md). Complete evolved steps improve by 1.083x at 110592 particles, 1.086x at 1M and 1.091x at 4M on the primary RTX 4070. The whole three-second large-impact solver improves by 1.067x. These are additional measured comparisons against the spatial-layout control, not multiplied estimates from earlier campaigns.

The new order changes binary32 rounding and produces different trajectories. Sampled large-impact coincident-particle counts rise from seven to ten. This does not establish a new collapse comparable to the previously rejected four-pass formulation, but it prevents an unconditional equivalence or default-admission claim. No visual-equivalence qualification is made.

The [evidence package](assets/multiplier-accumulation-v1/README.md) retains observations, sources, identities, tests, audits and reproduction details. The [protocol](assets/multiplier-accumulation-v1/protocol.md) and pre-collection plan files distinguish screens, final comparisons, profiling and quality observations. Assessment follows [performance-assessment.md](performance-assessment.md).

## Numerical contract and implementation

The historical multiplier denominator sums squared neighbour gradients below the owner's identity, then the squared owner gradient, then higher-identity neighbour gradients. CUDA computes density and owner gradients together, but revisits that final suffix to preserve the historical rounding and error order.

The explicit new policy accumulates **all neighbour gradient norms in ascending stable identity during the first traversal**, then adds the owner norm. Density, owner-gradient and correction sums keep their original order. In real arithmetic this is the same denominator; binary32 additions differ. Across symmetric complete rows it removes half a row traversal per owner on average: approximately 2.5 to 2 logical row visits per iteration including correction, a **20% logical traversal reduction**, not a 20% solver-speed claim.

Both CPU implementations use the selected policy through `PbfParameters`. The public `relaxed_multiplier` remains the historical reference; `relaxed_multiplier_with_policy` makes the alternative explicit. CUDA reuses the first pass's checked geometry and omits its suffix for this policy. No geometry is cached across position changes. A u32 policy code occupies the former native settings padding at offset 156; the ABI remains 160 bytes and rejects unknown codes. No extra working buffer, allocation class or launch is introduced.

The speculative result/publication boundary remains. Every row's geometry validation completes before numerical results/errors are exposed; density/constraint and reciprocal errors precede owner-gradient and norm errors. The variant's norm order is explicitly neighbours then owner. Stable-identity diagnostic priority, finite checks, complete membership, immutable Jacobi inputs, cancellation, retries and accepted-state ownership remain. Removing the publication launch would be a separate change to this carefully tested boundary; it was not needed for the measured saving.

No timestep, iteration count, signed constraint, support predicate, kernel, mass, artificial pressure, correction scale, velocity effect or arithmetic compiler flag changes. The default policy preserves historical numerical records and comparison keys. Non-default selection is included in canonical inspection, configuration identity, provenance and recorded input reconstruction. Unknown policies fail parsing. A public workflow test verifies an exact recorded rerun with the new policy.

This command starts a **new simulation**:

```sh
maelstrom run builtin:large-impact --backend cuda --numerical-mode experimental \
  --set 'multiplier_accumulation="neighbours_then_owner_v1"' \
  --steps 720 --unpaced --format json --output multiplier-run.json
```

The same field works in `[numerical]` configuration or scene overlays and with serial/threaded CPU execution. No preset selects it automatically. Use `ordered` to select the original reduction. The [standalone guide](/Maelstrom/docs/multiplier-accumulation.md) owns maintenance details and failure-order semantics.

## Identities and method

The independent control is the delivered spatial-layout working tree, not merely the common Git HEAD `04f52fb8c7c57a3f28d87b6a5785a751da29a3c5`. Its production fingerprint is `e18cd2a8559df4fc97fa0f23503da8114edbe6922f3e2c0525e012d251163345`. Final production is `c58abce0562b1250a5276d3cc60ce1c7e73c1f8df0617bcc8b7beb77fa124a46`. Separate source exports/targets and existing verified control binaries were used; complete corresponding production PTX was verified in every ordinary executable. Candidate PTX SHA-256 is `64786c47269c8a703e0210d825b2332573e367750aa16545344698e581e0b3ec`. Source fingerprints follow build.rs's path-component ordering and exclude examples/tests/docs; those are separately retained.

Primary `ssh pc`: Ryzen 9 7900X, RTX 4070 with 12282 MiB reported VRAM, WSL2, driver 610.88, CUDA 13.3.73, Rust 1.96.0, compute_89 release, block 128. Precise flags remain `--fmad=false --ftz=false --prec-div=true --prec-sqrt=true -O3`. No driver, clock or permission setting changed.

The preliminary one-pair screen uses production `94e3fa74...`. Final source also repairs the explicit configuration-comparison identity and asserts the ABI offset; its screen is not pooled with final timing. Final ordinary collection ran sequentially without concurrent task builds, tests or GPU probes. Five alternating process pairs per case each perform five accepted warm-ups and twelve complete measured steps. Setup, evolution prefix, hashing, profiling, output and rendering are outside these step clocks. All requested samples remain, including slow pairs. Results are descriptive; no significance test or universal crossover is claimed.

## Ordinary complete-step results

Evolved scenes use identical initial geometry and the experimental schedule: 240 Hz, eight iterations, correction 0.25, relaxation 20, spacing 0.02 m, support 0.04 m, optional effects disabled. Only multiplier policy changes. The 8K/110592 cases evolve 600 steps; 1M/4M evolve 123 before warm-up. Changed rounding can also change later neighbour work; these compare complete matched-input trajectories, not an identical frozen numerical workload.

Times are medians of five process medians. Speedups are medians of within-pair ratios, so their ratios can differ from the displayed medians.

| Workload | Ordered ms | New policy ms | Paired speedup | Paired range | Slower pairs |
|---|---:|---:|---:|---:|---:|
| Evolved 8000 | 1.595988 | 1.497232 | 1.064302x | 1.049186–1.078119x | 0/5 |
| Evolved 110592 | 6.281073 | 5.788006 | 1.082692x | 1.078625–1.096429x | 0/5 |
| Evolved 1048576 | 58.504837 | 53.736283 | 1.085617x | 1.082847–1.092122x | 0/5 |
| Evolved 4194304 | 246.317979 | 225.748570 | 1.091364x | 1.083125–1.099640x | 0/5 |
| Normal lattice 262144 | 9.126360 | 8.757951 | 1.043581x | 1.034304–1.046002x | 0/5 |
| Sparse lattice 262144 | 3.751079 | 3.734223 | 1.007656x | 0.993895–1.030146x | 1/5 |

Lattices are a separate 480 Hz/refinement-four, support-0.1 m, no-plane configuration; spacings are 0.05 and 0.4 m. No useful sparse speedup is established. Every policy's final state and diagnostic hashes repeat exactly across all five processes. Cross-policy states differ except in the sparse case, as expected. A separate final-executable ordered-policy pair for each of all six cases matches the frozen control's state and diagnostics exactly; that single-pair check does not establish unchanged default performance.

Three additional alternating pairs run the entire 720-step/three-second built-in large-impact application, without checkpoint audits or rendering:

| Boundary | Ordered median s | New policy median s | Paired speedup | Paired range | Slower pairs |
|---|---:|---:|---:|---:|---:|
| Complete solver | 4.206481 | 3.944226 | 1.067443x | 1.052991–1.081508x | 0/3 |
| Complete CLI process | 5.722591 | 5.304308 | 1.087956x | 0.985437–1.112585x | 1/3 |

All runs complete. Each policy's endpoint and all 720 diagnostics repeat exactly. CFL-warning steps change from 654 to 636; this is a numerical outcome, not a quality certification. The median candidate solver advances about 0.761 simulated seconds per wall second, still below real time. One complete CLI pair regresses despite its solver improvement; no exclusive cause is assigned. Construction, output and teardown belong to that process boundary.

## Attribution and resource costs

Separate Nsight Systems 2026.1.3 captures verify all 617 steps against the source's 68-launch sequence. Aggregate mean device milliseconds over the final twelve steps are:

| Device work | Ordered | New policy |
|---|---:|---:|
| Density/multiplier computation, eight passes | 1.372778 | 0.919560 |
| Correction, eight passes | 1.502691 | 1.555231 |
| All kernels | 4.555361 | 4.212978 |

This supports the intended multiplier saving. Some remaining work becomes slower; it stays in the total. Both solver records use 56 registers/thread, zero reported local/shared memory, and 68 launches per step. No achieved occupancy, cache, bandwidth or dynamic traversal counter was collected. Profile clocks and host stage clocks are diagnostic and are not pooled with ordinary timing. They compare their respective evolved trajectories, not identical intermediate states.

The new policy adds no fixed device scratch or host particle buffer. Actual neighbour reservation can differ when trajectories differ; no new peak-VRAM or exhaustion qualification is claimed. The spatial layout's existing resource costs remain. CPU policy correctness is tested; CPU performance, other GPUs, live viewer throughput and displayed FPS are unmeasured.

## Independent numerical evidence

The production observation example saves actual accepted states every 120 steps for five simulated seconds in slope-slide, shallow-tank, two-blocks and large-impact. No interpolation or native surrogate supplies these states. Both policies start from identical bytes, retain identical unrelated numerical settings/derived values/planes, and complete 1200 steps. All six ordinary three-second CLI endpoints exactly match their policy's saved production step 720.

The existing independent binary64 auditor rebuilds current neighbours and reports density, separation, energy and an occupied support-cube volume proxy. A separate calculation checks all planes, including the slope. Eleven samples per policy/scene cannot exclude intervening transients.

| Scene | Peak p95 positive compression, ordered → new | Minimum separation m, ordered → new | Peak coincident particles, ordered → new |
|---|---:|---:|---:|
| Slope-slide, 1680 | 11.461% → 11.531% | 0.024832 → 0.026083 | 0 → 0 |
| Shallow-tank, 3360 | 7.165% → 7.038% | 0.030330 → 0.030147 | 0 → 0 |
| Two-blocks, 3456 | 9.574% → 9.725% | 0.027119 → 0.026997 | 0 → 0 |
| Large-impact, 110592 | 86.832% → 86.761% | 0 → 0 | 7 → 10 |

Final occupied support-volume proxies change by approximately −0.57%, −0.48%, −0.22% and −0.08% respectively. This observable is clipped to the same container and uses one sampling pitch; it is not a reconstructed interface or a resolution-independent volume certificate. All-plane binary64 penetration peaks are below 2.7e−8 m in slope-slide and zero in the other cases. Neither trajectory exhibits sampled mechanical-energy excess above its initial total beyond round-off; gravity, collision and dissipation limit what that establishes about quiet fluid.

Identity-matched final RMS position differences are 10.76, 2.09, 4.37 and 21.83 particle spacings respectively. The trajectories are **not close particle by particle**. Small single-stage rounding changes must not be presented as a long-horizon positional tolerance. Compression, separation, energy and volume therefore remain separate observations, with full samples and warning counts in [quality-summary.json](assets/multiplier-accumulation-v1/quality-summary.json). Hydrostatic accuracy, matched rendered appearance, long-duration behaviour and overlap-free flow are not qualified.

## Verification and decision

Primary hardware: 58 CUDA library checks passed with ignored hardware tests explicitly enabled. The new intermediate oracle compares density, constraint and multiplier bits against independently constructed CPU directions for both indices, both particle layouts, CSR/tiled rows, blocks 32/64/128/256, empty/tail and 258-particle coincident rows, and changed current support. Existing multi-step effects and cancellation/retry tests run both policies. Staged diagnostic-priority tests also cover both policies. Native injected-driver tests pass ASan/UBSan, including unknown-policy rejection. Strict release CUDA Clippy passes.

Compute Sanitizer 2026.2.1 memcheck/initcheck/racecheck/synccheck pass the expanded intermediate oracle with zero errors or hazards. A separate memcheck passes cancellation/retry. Local viewer-enabled release verification records 395 passes and 25 existing ignored graphics/resource tests. Six parent evidence-reader tests pass, including changed command/work/policy/source, non-repeatable state/diagnostics, profiling contamination and incomplete/failed samples. Formatting and whitespace checks pass. No live rendering qualification follows from the viewer-enabled test suite.

During development, the new configuration-identity test caught a missing comparison-key suffix; it was repaired before final collection. A synthetic directions test initially used private fields from an integration test and was relocated into a private unit-test module. Build invocation and audit-formatting errors were fixed; failed logs remain separate from successful final checks. Packaging initially matched a summary as a full run document; narrowing that file selector required no simulation rerun. No scientific assertion or historical expected output was weakened.

**Retain as opt-in.** The small implementation removes a demonstrated repeated traversal, improves complete evolved and full-solver timings consistently, adds no fixed scratch and has independently checked per-policy arithmetic/ownership. Changed trajectories and the additional three sampled coincident particles are material limits. Preserve `ordered` as default and avoid promoting this option on timing or aggregate density alone. No commit, push, branch/tag change, installed executable or parent gitlink was made; the working-tree source requires a rebuild to use the option.
