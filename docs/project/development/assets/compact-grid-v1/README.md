# Compact GPU uniform-grid evidence

The [assessment](/docs/project/development/performance-compact-grid.md) owns the
retention decision and limitations. Measurements were collected on `ssh pc`
(Ryzen 9 7900X, RTX 4070, WSL2) during 12–13 November 2026. These files describe
uncommitted source exports, not Git checkpoints or hosted verification.

- `source-identity.json` identifies the delivered production source and verification
  tools; `original-identity.json` identifies the initially clean Maelstrom HEAD
  reconstructed with `git archive` and an independent Cargo target.
- `timings/` contains 150 final native observations: five alternating pairs at five
  sizes and three distributions, CUDA-event stages and ordinary discovery clocks.
- `original-control-steps/` contains the final 150 complete Simulation observations:
  five accepted warm-up steps and twelve measured steps per process, comparing the
  untouched source control with the delivered automatic grid implementation.
- `representative-steps/` additionally checks 8,000 and 110,592 particles with the
  final binary's two policies. These observations are separate from the main matrix.
- `pre-growth-confirmation-{sparse,normal,dense}/` retains the specified follow-up: five accepted
  warm-up steps, twelve measured steps and five alternating pairs. Sparse 262,144
  and 4,194,304, normal 4,194,304, and dense 262,144 particles were selected after
  the short campaign exposed acceptance-stage variability. This campaign does not
  replace the short observations or change scientific acceptance criteria.
- `memory/` records separate 20 ms `nvidia-smi` whole-device memory samples for
  both executables and all three 4,194,304-particle distributions, with the same
  five warm-up plus twelve measured steps. Its elapsed values are not admitted
  ordinary timing samples. `short-memory/` retains the earlier four-step probe.
- `stage-profiles.jsonl` and `kernel-resources.jsonl` separate final stage attribution
  and JIT register/shared/local resource costs. The three compressed Nsight reports
  and corresponding API CSVs show sorted, pre-growth grid, and delivered geometric
  growth allocation counts. Instrumented samples are not pooled into wall timings.
- `growth-hardware-*.log`, `delivered-*.log`, `memcheck.log`, `racecheck.log`,
  `synccheck.log` and `native-host-sanitizers.log` retain final affected test output. Graphics/encoder opt-ins in the
  full ordinary suite remained skipped; selected CUDA tests were run separately.
- `preliminary-*` preserves the first implementation before the diagnostic-slot
  correction. `pre-growth-*` preserves the correct grid before geometric capacity
  growth, including short same-binary/original-control campaigns, warm-up follow-up
  and profiles. Both are excluded from the final retention summary.
- `compact-grid-local-tests.log` preserves an early no-viewer cache CLI failure;
  `full-tests-mixed-features.log` preserves the rejected overlapping-feature run.
  The isolated PC `final-full-tests.log` and final local
  `compact-grid-final-local-full.log` supersede those as broad test results; the
  assessment states their feature sets and source boundaries.
- `implementation.patch` records the simulator changes, including new files,
  against the unchanged original HEAD. The working tree is the implementation;
  this patch is retained evidence, not a commit.

Regenerate and audit the main numerical summaries from the EPQ repository root:

```sh
python3 -m tools.performance.compact_grid_report docs/project/development/assets/compact-grid-v1
```

The audit requires all expected pairs, matching neighbour allocation totals,
physical settings and source identities, exact final-state hashes across both
policies and repetitions, and actual sparse fallback selection. `summary.json`
retains all variant medians/ranges and paired-ratio medians/ranges. Native explicit
reservations and driver memory observations have different boundaries from the
sampled whole-device peaks; keep them separate.

`Maelstrom/docs/compact-grid.md` owns build, test, layout and collector commands.
The primary-PC workspace is
`/home/oliver/.local/share/maelstrom-experiments/compact-grid-v1/`; `source/` contains
the delivered backend, and `original-source/` contains the original control. The
optional warm-up argument extends the benchmark example only. The subsequent
allocation-growth fix changes Rust orchestration, leaving native source, attribution
executable and PTX unchanged; complete Simulation observations were re-collected.
Each campaign records its own executable hashes and production source fingerprint.
