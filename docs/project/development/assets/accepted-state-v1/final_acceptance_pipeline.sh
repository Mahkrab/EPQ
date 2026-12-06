set -eu
cd /home/oliver/.local/share/maelstrom-experiments/accepted-state-v1
while kill -0 74144 2>/dev/null; do sleep 2; done
cd candidate
export CUDA_HOME=/usr/local/cuda
cargo fmt --check > ../logs/final-format.log 2>&1
cargo clippy --locked --offline --features cuda --all-targets -- -D warnings > ../logs/final-clippy.log 2>&1
cargo test --locked --offline --features cuda --lib cuda:: -- --include-ignored --test-threads=1 > ../logs/final-cuda-grid.log 2>&1
MAELSTROM_CUDA_SPATIAL_INDEX=sort cargo test --locked --offline --features cuda --lib cuda:: -- --include-ignored --test-threads=1 > ../logs/final-cuda-sort.log 2>&1
cargo build --locked --offline --release --features cuda --example compact_grid_step_bench > ../candidate-final-build.log 2>&1
cd ../control
cargo build --locked --offline --release --features cuda --example compact_grid_step_bench > ../control-final-build.log 2>&1
cd ..
python3 accepted_state_bench.py control/target/release/examples/compact_grid_step_bench candidate/target/release/examples/compact_grid_step_bench final-steps > final-progress.log 2>&1
sh run_remaining.sh
