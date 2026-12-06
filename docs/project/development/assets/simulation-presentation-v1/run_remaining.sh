#!/bin/sh
set -eu
cd /home/oliver/.local/share/maelstrom-experiments/simulation-presentation-v1
mkdir -p candidate-attribution
mkdir candidate-final-profile
tar xzf control-source.tar.gz -C candidate-final-profile
cp candidate-final/native/solver.cu candidate-final-profile/native/solver.cu
python3 instrument.py candidate-final-profile
(cd candidate-final-profile && CUDA_HOME=/usr/local/cuda cargo build --locked --offline --release --features cuda --example compact_grid_step_bench) > candidate-final-profile-build.log 2>&1
for distribution in normal dense; do
 MAELSTROM_GRID_BENCH_PROFILE=1 candidate-final-profile/target/release/examples/compact_grid_step_bench 4194304 "$distribution" 12 5 > "candidate-attribution/$distribution.stdout" 2> "candidate-attribution/$distribution.stderr"
 nsys profile --sample=none --cpuctxsw=none --trace=cuda --force-overwrite=true --output="timelines/candidate-$distribution" candidate-final/target/release/examples/compact_grid_step_bench 4194304 "$distribution" 12 5 > "timelines/candidate-$distribution.stdout" 2> "timelines/candidate-$distribution.stderr"
 nsys stats --report cuda_api_sum,cuda_gpu_kern_sum --format csv "timelines/candidate-$distribution.nsys-rep" > "timelines/candidate-$distribution.stats.csv" 2> "timelines/candidate-$distribution.stats.stderr"
done
cd candidate-final
export CUDA_HOME=/usr/local/cuda
cargo fmt --check > ../logs/final-format.log 2>&1
cargo clippy --locked --offline --features cuda,viewer --all-targets -- -D warnings > ../logs/final-clippy.log 2>&1
cargo test --locked --offline --features cuda --lib cuda:: -- --include-ignored --test-threads=1 > ../logs/final-cuda-grid.log 2>&1
MAELSTROM_CUDA_SPATIAL_INDEX=sort cargo test --locked --offline --features cuda --lib cuda:: -- --include-ignored --test-threads=1 > ../logs/final-cuda-sort.log 2>&1
cargo test --locked --offline --features cuda --lib hardware_fill_scheduling -- --include-ignored --test-threads=1 > ../logs/fill-scheduling.log 2>&1
cargo test --locked --offline --features cuda --test cuda_boundary --test cuda_execution -- --include-ignored --test-threads=1 > ../logs/integration-grid.log 2>&1
MAELSTROM_CUDA_SPATIAL_INDEX=sort cargo test --locked --offline --features cuda --test cuda_boundary --test cuda_execution -- --include-ignored --test-threads=1 > ../logs/integration-sort.log 2>&1
cargo test --locked --offline --features cuda,viewer > ../logs/full-tests.log 2>&1
# Select the CUDA-only library executable by asking Cargo, rather than guessing
# among potentially stale test artefacts from other feature sets.
cargo test --locked --offline --features cuda --lib --no-run --message-format=json > ../test-artifacts.jsonl 2> ../logs/sanitizer-build.log
TEST_BINARY=$(python3 -c 'import json; from pathlib import Path; a=[json.loads(x) for x in Path("../test-artifacts.jsonl").read_text().splitlines()]; print(next(x["executable"] for x in a if x.get("reason")=="compiler-artifact" and x.get("executable") and x["target"]["kind"]==["lib"]))')
for sanitizer in memcheck synccheck racecheck; do
 /usr/local/cuda/bin/compute-sanitizer --tool "$sanitizer" --error-exitcode=88 "$TEST_BINARY" cuda::solver::compact_grid_tests::hardware_fill_scheduling_preserves_interleaved_empty_rows_and_tail_tiles --exact --ignored --test-threads=1 > "../logs/$sanitizer-large-fill.log" 2>&1
 /usr/local/cuda/bin/compute-sanitizer --tool "$sanitizer" --error-exitcode=88 "$TEST_BINARY" cuda::solver::tests::hardware_spatial_schedule_keeps_identity_rows_and_error_priority --exact --ignored --test-threads=1 > "../logs/$sanitizer.log" 2>&1
 /usr/local/cuda/bin/compute-sanitizer --tool "$sanitizer" --error-exitcode=88 "$TEST_BINARY" cuda::solver::compact_grid_tests::hardware_grid_fill_errors_keep_lowest_identity_across_blocks --exact --ignored --test-threads=1 > "../logs/$sanitizer-grid-fill.log" 2>&1
done
cd ..
mkdir viewer-final-v2
tar xzf control-source.tar.gz -C viewer-final-v2
cp candidate-final/native/solver.cu viewer-final-v2/native/solver.cu
python3 viewer_instrument_v2.py viewer-final-v2
python3 viewer_upload_instrument.py viewer-final-v2
(cd viewer-final-v2 && CUDA_HOME=/usr/local/cuda cargo build --locked --offline --release --features cuda,viewer --bin maelstrom) > viewer-final-v2-build.log 2>&1
python3 collect_small_confirmation.py control/target/release/examples/compact_grid_step_bench candidate-final/target/release/examples/compact_grid_step_bench small-confirmation > small-confirmation-progress.log 2>&1
python3 collect_viewer_pairs.py > viewer-pairs-progress.log 2>&1
python3 collect_memory.py candidate-final/target/release/examples/compact_grid_step_bench control/target/release/examples/compact_grid_step_bench memory > memory-progress.log 2>&1
if timeout 180 /usr/bin/time -v control/target/release/maelstrom compile viewer-wayland/normal-65536.toml --backend cuda --steps 1 --frame-stride 1 --output offscreen-control --width 960 --height 540 --fit-camera --format json > offscreen.stdout 2> offscreen.stderr; then
 echo 0 > offscreen.exit
else
 echo $? > offscreen.exit
fi
