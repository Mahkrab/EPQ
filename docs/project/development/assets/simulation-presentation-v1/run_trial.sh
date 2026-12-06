#!/bin/sh
set -eu
cd /home/oliver/.local/share/maelstrom-experiments/simulation-presentation-v1
mkdir -p logs
cd candidate
export CUDA_HOME=/usr/local/cuda
cargo fmt --check > ../logs/format.log 2>&1
cargo clippy --locked --offline --features cuda,viewer --all-targets -- -D warnings > ../logs/clippy.log 2>&1
cargo test --locked --offline --features cuda --lib cuda:: -- --include-ignored --test-threads=1 > ../logs/cuda-grid.log 2>&1
MAELSTROM_CUDA_SPATIAL_INDEX=sort cargo test --locked --offline --features cuda --lib cuda:: -- --include-ignored --test-threads=1 > ../logs/cuda-sort.log 2>&1
cd ..
python3 collect_pairs.py control/target/release/examples/compact_grid_step_bench candidate/target/release/examples/compact_grid_step_bench final-steps > pairs-progress.log 2>&1
