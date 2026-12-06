# Multiplier accumulation evidence

The [implementation report](../../performance-multiplier-accumulation.md) owns the
retention decision. [protocol.md](protocol.md) records the intended separation of
ordinary measurements, exact default-policy regression, changed-policy arithmetic,
physical observations and profiling.

## Retained observations and identities

- [timing-summary.json](timing-summary.json): five alternating process pairs for
  each of six cases, all medians/ratios and repeated state/diagnostic hashes.
- [cli-summary.json](cli-summary.json): three whole-application pairs, ordinary
  solver and process clocks, warnings and original snapshot/document identities.
- [quality-summary.json](quality-summary.json): all eleven observations for each
  policy in four five-second holdouts, independent current-geometry metrics and
  identity-matched trajectory differences.
- [profile-summary.json](profile-summary.json): source-verified Nsight Systems
  launch sequence, per-operation means and kernel resources. Original trace and
  SQLite hashes distinguish them from the reduced analytical rows.
- [identities.json](identities.json), [candidate-production-identity.json](candidate-production-identity.json)
  and [control-production-identity.json](control-production-identity.json):
  executable, complete embedded PTX and per-production-file SHA-256 identities.
- [environment.json](environment.json), [verification-summary.json](verification-summary.json)
  and [audit.json](audit.json): tools, actual checks and independent retained-data
  verification. The latter reproduces all final timing summaries and checks every
  archived file, default-policy endpoint agreement and all 720 CLI clocks/diagnostics.
- [cli-quality-endpoint-agreement.json](cli-quality-endpoint-agreement.json): all
  six timed application endpoints match their policy's saved production step 720.

[observations.tar.xz](observations.tar.xz) retains 488 files: all requested screen,
default-regression and final stdout/stderr/completion records; exact pre-collection
plan files; binary identities; compact full-run records with every step diagnostic
and measurement; per-sample quality metrics/metadata; measured Nsight kernel rows;
successful/failed development logs; native and sanitizer checks; and the actual
operational preparation/collection/audit scripts. `manifest.json` records original
and retained hashes separately. Private path prefixes become `$WORK`, `$SPATIAL_WORK`
and `$REPO`; those tokens are descriptive replacements, not shell expansion inside
archived JSON or Python strings. No numerical observation is altered by redaction.

[local-verification.tar.xz](local-verification.tar.xz) separately retains host-side
development failures and final verification logs, the incremental patch against
the frozen control, and the independent retained-data verification script. Its
manifest also distinguishes original and redacted hashes.

Large original CLI JSON documents with particle arrays, every saved `.bin` state,
Nsight `.nsys-rep`/SQLite files and experimental binaries remain on the primary PC
under `~/.local/share/maelstrom-experiments/multiplier-20261115/`. They are not an
installed application or Git checkpoint. This compact archive does not claim to
contain every original large file; original identities and reproducible inputs are
retained. Input TOMLs, derived values and all-plane definitions are included.

## Source snapshots

[control-source.tar.xz](control-source.tar.xz) freezes the delivered spatial-layout
working tree before this change. [candidate-source.tar.xz](candidate-source.tar.xz)
contains final source/tests/examples and its standalone maintenance guide. They
have production identities `e18cd2a8...` and `c58abce0...` respectively; both are
independently verified against the complete per-file identity records. The common
Git HEAD does not identify either uncommitted production tree by itself.

[screen-production-source.tar.xz](screen-production-source.tar.xz) reconstructs
the preliminary screen's **production** files, independently verified to hash
`94e3fa74...`. Its non-production files come from the later snapshot; it is not an
authentic archive of the screen's test/doc state. The screen omitted the new
comparison-key suffix and ABI offset assertions, repaired before final timing.
Screen measurements are not pooled with final source. Original failed build,
private-fixture and configuration-identity checks remain distinct from final passes.

## Reproduction

Use the versions and primary hardware in `environment.json`, or label other
environments as new comparisons. Extract source archives into separate directories
and use separate `CARGO_TARGET_DIR` values. Build both using:

```sh
CUDA_HOME=/usr/local/cuda MAELSTROM_CUDA_ARCH=89 \
  cargo build --release --locked --features cuda --bin maelstrom --examples
```

These benchmark and observation commands start **new simulations**; they do not
load observations or continue previous solver state. Adapt the retained plan's
`$WORK`/`$SPATIAL_WORK` executable and input prefixes to the two isolated exports.
Recompute the expected source/executable/PTX identities before admitting timings.
Set `MAELSTROM_CUDA_PARTICLE_LAYOUT=auto` for both variants. Candidate scene configs
add only `multiplier_accumulation="neighbours_then_owner_v1"`; lattice probes select
it through their optional final argument. Keep every other numerical value and the
declared prefix/warm-up/step counts unchanged.

From EPQ, the maintained collector/reader is:

```sh
python3 -m tools.performance.multiplier_bench /path/to/new-results --plan /path/to/adapted-plan.json
python3 -m tools.performance.multiplier_bench /path/to/extracted-evidence/final
python3 -m unittest tests.performance.test_multiplier_bench
```

The reader permits different cross-policy states, requires repeatable per-policy
states/diagnostics, verifies explicit work/source/policy/command expectations and
rejects failed, missing or contaminated samples. Do not use the exact-state layout
reader to qualify this changed numerical policy.

For hardware tests, use `cargo test --release --features cuda --lib cuda:: --
--include-ignored --test-threads=1`. Strict Clippy and injected-driver ASan/UBSan
commands/logs are retained. Five Compute Sanitizer calls cover the expanded
`hardware_neighbour_then_owner_intermediates_cover_spatial_tiles_and_coincidences`
oracle with memcheck/initcheck/racecheck/synccheck, plus memcheck on cancellation.
Their summaries are in stdout; both stdout and stderr are retained.

`multiplier_policy_audit SCENE 1200 120 OUTPUT_DIRECTORY` saves actual accepted
observations. Build the existing `tools/performance/frontier_quality.cpp` auditor
with C++17/O3, then use the recorded metadata/commands to reproduce binary64
metrics. `audit.py` additionally verifies all planes, unchanged physical inputs,
initial bytes and exact timed-CLI/saved-step endpoint agreement. This is separate
from ordinary timing. The volume proxy and finite sample cadence have the limits
stated in the report. Nsight captures also run separately; no hardware performance
counter or displayed-FPS result is implied.

`SHA256SUMS.json` covers the directly retained files; `observations.tar.xz` owns its
own per-file manifest. No source commit, branch/tag, parent gitlink or installation
was changed by this experiment.
