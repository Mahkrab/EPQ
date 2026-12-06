#!/bin/sh
set -eu
cd /home/oliver/.local/share/maelstrom-experiments/simulation-presentation-v1/candidate-final
export CUDA_HOME=/usr/local/cuda
export CARGO_BUILD_JOBS=1
export CARGO_TARGET_DIR=/home/oliver/.local/share/maelstrom-experiments/simulation-presentation-v1/verification-target
cargo fmt --check > ../logs/qualified-format.log 2>&1
cargo clippy --locked --offline --features cuda,viewer --all-targets -- -D warnings > ../logs/qualified-clippy.log 2>&1
cargo test --locked --offline --features cuda --lib cuda:: -- --include-ignored --test-threads=1 > ../logs/qualified-cuda-grid.log 2>&1
MAELSTROM_CUDA_SPATIAL_INDEX=sort cargo test --locked --offline --features cuda --lib cuda:: -- --include-ignored --test-threads=1 > ../logs/qualified-cuda-sort.log 2>&1
cargo test --locked --offline --features cuda --test cuda_boundary --test cuda_execution -- --include-ignored --test-threads=1 > ../logs/qualified-integration-grid.log 2>&1
MAELSTROM_CUDA_SPATIAL_INDEX=sort cargo test --locked --offline --features cuda --test cuda_boundary --test cuda_execution -- --include-ignored --test-threads=1 > ../logs/qualified-integration-sort.log 2>&1
cargo test --locked --offline --features cuda,viewer > ../logs/full-tests.log 2>&1
# Select the CUDA-only library executable by asking Cargo, rather than guessing
# among potentially stale test artefacts from other feature sets.
cargo test --locked --offline --features cuda --lib --no-run --message-format=json > ../test-artifacts.jsonl 2> ../logs/sanitizer-build.log
TEST_BINARY=$(python3 -c 'import json; from pathlib import Path; a=[json.loads(x) for x in Path("../test-artifacts.jsonl").read_text().splitlines()]; print(next(x["executable"] for x in a if x.get("reason")=="compiler-artifact" and x.get("executable") and x["target"]["kind"]==["lib"]))')
for sanitizer in memcheck synccheck racecheck; do
 /usr/local/cuda/bin/compute-sanitizer --tool "$sanitizer" --error-exitcode=88 "$TEST_BINARY" cuda::solver::compact_grid_tests::hardware_large_fill_rejection_keeps_lowest_identity_and_exact_retry --exact --ignored --test-threads=1 > "../logs/$sanitizer-large-retry.log" 2>&1
 /usr/local/cuda/bin/compute-sanitizer --tool "$sanitizer" --error-exitcode=88 "$TEST_BINARY" cuda::solver::compact_grid_tests::hardware_fill_scheduling_preserves_interleaved_empty_rows_and_tail_tiles --exact --ignored --test-threads=1 > "../logs/$sanitizer-large-fill.log" 2>&1
 /usr/local/cuda/bin/compute-sanitizer --tool "$sanitizer" --error-exitcode=88 "$TEST_BINARY" cuda::solver::tests::hardware_spatial_schedule_keeps_identity_rows_and_error_priority --exact --ignored --test-threads=1 > "../logs/$sanitizer.log" 2>&1
 /usr/local/cuda/bin/compute-sanitizer --tool "$sanitizer" --error-exitcode=88 "$TEST_BINARY" cuda::solver::compact_grid_tests::hardware_grid_fill_errors_keep_lowest_identity_across_blocks --exact --ignored --test-threads=1 > "../logs/$sanitizer-grid-fill.log" 2>&1
done
