# Scalability qualification evidence

The [assessment](/docs/project/development/scalability-resource-limits.md) records the scope and
retention decision. This directory contains reports and small fixtures, not compiled executables,
source-tree copies, particle caches or generated image sequences.

## Source and environments

The control was built from Maelstrom `0fb28ca0548198f826965ada39b9ce4019390d05`. The candidate is the
uncommitted implementation identified by `source-manifest.json`, covering 263 source, native code,
Cargo, build-support, test, input and reference-fixture files. `verification.json` records the
measured tree's live primary-PC hash comparison, binary/build identities and legacy-cache identity check. This
receipt does not create a committed historical boundary. The measured success-path tree is
separately recorded in `measured-source-manifest.json`. `delivery-fix.patch` changes only the CLI
error mapping so cancellation during cache metadata loading returns 130; `delivery-verification.json`
checks that path on the delivered executable. The timed success paths are unchanged. No installed
executable or driver was replaced, and the parent gitlink was not advanced.

Primary measurements ran through `ssh pc` on the RTX 4070 PC, using release builds with
`--features viewer,cuda`. The PNG control identifies its actual adapter as `Gl`,
`D3D12 (NVIDIA GeForce RTX 4070)`, Mesa 25.2.8; these were hardware-rendered offscreen exports.
CPU/RSS figures describe the measured process, excluding VRAM, filesystem page cache and separate
encoder processes. They are not displayed FPS or solver-only timings.

Local verification used viewer-enabled debug builds, explicit software Vulkan
(`VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json`) and the locally available FFmpeg/ffprobe.
The local CUDA build could not run because this machine lacks the toolkit. The primary PC has the
CUDA toolkit but no FFmpeg on PATH, so the real encoder and complete cache-to-video integration
checks ran locally. Neither environment was silently substituted for the other.

## Files and methods

| Evidence | Meaning |
| --- | --- |
| `source-manifest.json`, `measured-source-manifest.json`, `verification.json`, `delivery-verification.json` | Checked source identities, final binary/build metadata, full legacy-cache/image validation and unchanged large-CUDA canonical states |
| `comparison.json` | Final complete-process samples, warm-ups, exact paired input/identity/diagnostic/canonical/payload/image hashes, graphics identity and resource failures |
| `threaded-comparison.json` | Separate two-worker CPU comparison with exact numerical/diagnostic hashes |
| `preliminary-*.json` | Earlier development campaigns, retained separately; they are not pooled into the final medians |
| `delivered-suite.log`, `delivered-clippy.log`, `handoff-suite.log` | Final ordinary primary-PC suite and strict release Clippy |
| `handoff-hardware-unit.log`, `handoff-cuda-execution.log` | Explicit hardware/graphics stages, cancellation, retry, ordering and rollback checks |
| `handoff-cache.*`, `handoff-manifest.*`, `handoff-schedule.*` | Synthetic extreme-limit assertions and `/usr/bin/time -v` resource receipts |
| `million-cuda-handoff*`, `large-cuda-scene.toml` | Above-million-particle CUDA bake/full validation and the small generating scene |
| `document-boundaries-handoff.json` | Exact 64 MiB scene boundaries, process memory exhaustion and retained JSON recursion rejection |
| `native-build.log`, `native-faults.log` | Injected-driver lifecycle/failure checks built with host AddressSanitizer and UndefinedBehaviorSanitizer |
| `local-final-tests.log`, `local-final-clippy.log`, `local-headless-clippy.log` | Local software PNG/MP4 and strict optional-feature checks |

Each comparison retained one warm-up per binary/workload, then ran three alternating pairs, reversing
control/candidate order on alternate pairs. No sample was removed. Destinations and XDG data/config
roots were isolated. `/usr/bin/time -f '%e %M'` supplied complete-process seconds and maximum RSS in
KiB; `elapsed_s`, where recorded, also includes the collector's subprocess boundary. The coarse
wall timer has 0.01-second resolution. Earlier campaigns showed substantial timing variation even
for the unchanged control binary; their outcomes remain visible and are not treated as a pooled
statistical experiment.

The matched workloads were:

- CPU and two-worker CPU: `cache bake builtin:falling-block-20 --steps 24 --frame-stride 4
  --backend serial-grid` or `--backend threaded-grid --threads 2`, with `--numerical-mode reference`.
- CUDA: `cache bake builtin:large-impact --steps 48 --frame-stride 4 --backend cuda
  --numerical-mode reference`.
- PNG: `compile builtin:falling-block-04 --steps 120 --frame-stride 1 --backend serial-grid
  --numerical-mode reference --width 127 --height 94`.
- Manifest indexing: a completed schema-1 synthetic manifest with 100,000 canonical frame rows,
  sampled timestamps `index * 0.25`, fixed valid digest strings and no PNG files. `play` must validate
  the complete index, then fail on the missing first PNG before constructing a window or renderer.

The resource-error cases constrained only child processes. `RLIMIT_AS=192 MiB` made a valid
8-million-particle lattice fail its scene reservation, while the 100,000-frame manifest still reached
the expected missing-image error. `RLIMIT_AS=256 MiB` made a 1.5-million-particle zero-step bake fail
record/key storage reservation without a completion marker. `RLIMIT_FSIZE=4096`, with `SIGXFSZ`
ignored in that test child, exercised a recoverable temporary-index write error. These are not
claims of universal survival under an OS OOM kill or physical device loss.

## Results

The final delivered ordinary primary-PC suite passed **395 tests**, with no failures and 74 ignored
opt-ins. A further **45 CUDA/component/graphics opt-ins** and the **three extreme fixtures** passed
on the measured tree. The remaining specialised opt-ins were not all run. Strict release Clippy
passed on the delivered tree. The local selected library, CLI and cache-workflow suites passed
100 tests, including software graphics, real FFmpeg and cache-to-PNG/MP4 integration. The parent
probe's four Python tests and isolated Rust compilation also passed. Host ASan/UBSan injected-driver
tests passed. The final executable returned exit 130 during interrupted full-cache opening, left
cache metadata unchanged, and then passed full validation; an ordinary missing cache still returned 3.

The three measured samples per binary produce these medians. RSS is the median of the three process
maxima, converted from KiB to MiB; it excludes VRAM and other processes.

| Complete-process workload | Control seconds | Candidate seconds | Control peak RSS MiB | Candidate peak RSS MiB | Interpretation |
| --- | ---: | ---: | ---: | ---: | --- |
| Serial CPU bake, 8,000 particles | 2.81 | 2.92 | 15.59 | 15.49 | 3.9% longer elapsed time |
| Two-worker CPU bake, 8,000 particles | 1.80 | 1.84 | 16.66 | 15.65 | 2.2% longer elapsed time |
| CUDA bake, 110,592 particles | 0.88 | 0.87 | 160.02 | 127.73 | About 20% lower host RSS; timing variance precludes a throughput-gain claim |
| Hardware PNG compile, 121 frames | 1.13 | 0.93 | 175.61 | 175.65 | 17.7% shorter elapsed time on this workload |
| Parse/index 100,000-frame manifest | 0.12 | 0.19 | 49.69 | 8.44 | About 83% lower RSS, with 70 ms extra elapsed time |

Every paired input, identity, diagnostic, canonical-particle and payload digest matched. PNG file,
decoded-pixel and snapshot digests matched. Existing caches retained their cache IDs when opened;
newly baked caches continue to include the producing build's provenance in their identities.

| Extreme fixture | Complete test seconds | Peak RSS KiB | Peak RSS MiB |
| --- | ---: | ---: | ---: |
| 1,000,001-particle input/cache and full validation | 2.58 | 241,888 | 236.22 |
| 1,000,001-frame manifest and endpoint checks | 5.47 | 8,256 | 8.06 |
| 1,000,001 accepted steps and full validation | 1.10 | 9,024 | 8.81 |
| 1,000,001-particle sparse CUDA bake | 1.89 | 259,768 | 253.68 |

The first three timers include generating their synthetic fixture, exercising it and cleanup, but
exclude compilation. The CUDA timer covers the bake; the separately logged full validation passed.
These small or sparse fixtures establish resource behaviour, not a dense-fluid speedup or quality claim.

## Extreme fixtures and reproducibility

The Rust fixtures generate their data and clean it on release. On the primary PC the commands were:

```sh
cargo test --release --features viewer,cuda
cargo clippy --release --all-targets --features viewer,cuda -- -D warnings
cargo test --release --features viewer,cuda --lib million_particle_cache_streams_large_input_and_full_validation -- --ignored --nocapture --test-threads=1
cargo test --release --features viewer,cuda --lib million_frame_manifest_uses_disk_index_without_retaining_provenance -- --ignored --nocapture --test-threads=1
cargo test --release --features viewer,cuda --lib long_empty_bake_has_bounded_diagnostics_and_exact_terminal_step -- --ignored --nocapture --test-threads=1
```

Resource timers wrapped the resulting test executable, excluding Cargo compilation. The first
fixture writes 276,112,116 input bytes and a 24,000,184-byte frame for 1,000,001 particles. The second
writes a 356,833,860-byte manifest for 1,000,001 frames, using 120 temporary index bytes per row rather
than a million retained strings. It deliberately creates no million-file image set. The long empty
bake accepts 1,000,001 timesteps and records steps `0,500000,1000000,1000001`, streaming 101,888,999
diagnostic bytes. It is a duration/memory test, not fluid performance evidence.

The CUDA resource fixture starts a new simulation from `large-cuda-scene.toml`, using
`cache bake SCENE --steps 1 --frame-stride 1 --backend cuda --set particle_spacing_m=0.125` and a new
output directory, followed by `cache validate CACHE --full`. Its million-particle line deliberately
avoids a dense three-dimensional neighbour allocation. It demonstrates admitted capacity and
integrity, not convincing water behaviour or a production scene-size recommendation.

Native injected-driver verification used:

```sh
g++ -std=c++17 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer \
  -I/usr/local/cuda/include tests/native/tests.cpp -ldl -o NATIVE_TEST
NATIVE_TEST
```

These host sanitizers do not establish Compute Sanitizer/device-memory coverage. Deliberate VRAM
exhaustion, very large rendered scenes, power-loss durability, physical display timing and the
remaining specialised opt-ins were not qualified by this work.
