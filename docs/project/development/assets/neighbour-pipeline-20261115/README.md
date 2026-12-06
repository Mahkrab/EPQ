# CUDA neighbour pipeline revalidation evidence

Collected on 15 November 2026, primary `ssh pc`, RTX 4070. The
[simulator report](/Maelstrom/docs/neighbour-pipeline-validation.md) owns the
interpretation, tables, limitations and retention decision. The production
optimisations were already committed at the starting Maelstrom HEAD
`a8bba43415de4016be35df526fa8ba96427f9085`; new source changes affect verification
and attribution only. These files are observations, not a new Git checkpoint.

- `source-identity.json` records both repository identities, the unchanged parent
  gitlink and production file hashes. `environment-and-hashes.txt` records the
  measurement machine, toolchain, executable/PTX and tested source hashes.
  `changed-files-sha256.json` identifies the delivered test/tool/document files.
- `baseline-native-samples/` contains 120 observations from the original harness,
  collected before edits, using both existing GPU policies.
- `final-stage-samples/` contains 120 final native observations with added event
  stages and separately counted actual Driver calls. `final-step-samples/` has
  120 complete-step observations: five alternating process pairs at four sizes
  and three distributions, five warm-up and twelve measured accepted steps.
  Collectors retain raw stdout/stderr, metadata and JSON observations.
- `stage-samples/` and `step-samples/` retain exploratory campaigns. The earlier
  native run could overlap finishing integration checks; a later baseline CLI
  check could overlap the end of exploratory steps. Neither campaign enters
  final summaries. There is no sample selection within final campaigns.
- `summary.json` contains final native medians for every event stage, discovery
  wall clocks, explicit reservations and full-step paired ratios/ranges.
  `audit.json` records coverage, native entry-count agreement, exact final-state
  and diagnostic hashes, and every native steady-discovery traffic tuple.
  Step medians are the median of five per-process twelve-step medians; paired
  speedups are the median of five matched process-median ratios.
- `memory/` samples whole-device memory at 20 ms in separate complete-step runs.
  Its clocks are excluded from ordinary timing. Reported peaks include a
  1,002 MiB baseline; they are sampled absolute device usage, not process maxima.
- `cuda-{grid,sort}.log`, `cuda-integration-{grid,sort}.log` and `cpu-viewer.log`
  record passing suites. `cpu-no-viewer.log` and
  `baseline-no-viewer-failure.log` preserve the unrelated cache/viewer CLI failure
  reproduced without production changes. `retained-grid-audit.log` records the
  fresh audit of the earlier compact-grid campaign, kept separate from new data.
- `memcheck-{prefix,grid}.log`, `racecheck-{prefix,grid}.log` and
  `synccheck-{prefix,grid}.log` record actual Compute Sanitizer executions.
  `native-sanitized.log` records native injected-driver ASan/UBSan checks;
  `clippy.log` records strict release CUDA Clippy.
- `verification.patch` captures the new test/benchmark changes relative to HEAD.
  `solver.ptx.gz` retains the exact standalone PTX used by native attribution;
  production source and numerical build flags are unchanged.

The isolated PC workspace is
`/home/oliver/.local/share/maelstrom-experiments/neighbour-pipeline-20261115/`.
`source/` was exported with `git archive HEAD`; `target/` is independent of the
installed application and normal checkout. The production fingerprint embedded
in every complete-step result agrees with the current local production tree.

Reproduce from the exported Maelstrom root; these commands start new simulations:

```sh
CUDA_HOME=/usr/local/cuda CARGO_TARGET_DIR=../target cargo build --locked --offline --release --no-default-features --features cuda --example compact_grid_step_bench
c++ -std=c++17 -O2 -Wall -Wextra -Werror -I/usr/local/cuda/include tests/native/compact_grid_bench.cpp -ldl -o ../stages-native
/usr/local/cuda/bin/nvcc --ptx --std=c++17 --fmad=false --ftz=false --prec-div=true --prec-sqrt=true -O3 --gpu-architecture=compute_89 native/kernels.cu -o ../baseline.ptx
python3 tests/native/compact_grid_bench.py ../stages-native ../baseline.ptx ../new-stage-samples --sizes 65536 262144 1048576 4194304 --pairs 5
python3 tests/native/compact_grid_bench.py ../target/release/examples/compact_grid_step_bench ../baseline.ptx ../new-step-samples --sizes 65536 262144 1048576 4194304 --pairs 5 --warmup 5 --steps 12
```

Run correctness, instrumented samples and ordinary samples sequentially. The
[maintenance guide](/Maelstrom/docs/compact-grid.md) owns CUDA test commands.
For sanitizers, use the library test executable emitted by this build, with
`--include-ignored --test-threads=1`:

| Tool | Test filter |
| --- | --- |
| memcheck | `cuda::solver::observation_tests::` |
| memcheck, synccheck | `cuda::solver::compact_grid_tests::hardware_` |
| racecheck, synccheck | `hardware_checked_prefix_matches_integer_oracle_and_rejects_bad_counts` |
| racecheck | `hardware_compact_grid_matches_sorted_and_bruteforce_complete_rows` |

Pass `--error-exitcode 99` to Compute Sanitizer. Native host checks used
`-std=c++17 -O1 -g -Wall -Wextra -Werror -fsanitize=address,undefined` with CUDA
headers and `-ldl`; CUDA Clippy used `--release --features cuda --lib --tests -- -D warnings`.
