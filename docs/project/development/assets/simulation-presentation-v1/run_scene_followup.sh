#!/bin/sh
set -eu
cd /home/oliver/.local/share/maelstrom-experiments/simulation-presentation-v1
while [ ! -f offscreen-command.json ]; do sleep 2; done
export CUDA_HOME=/usr/local/cuda
export CARGO_BUILD_JOBS=1
for source in control candidate-final; do
 cp scene_step_bench.rs "$source/examples/scene_step_bench.rs"
 rustfmt --edition 2024 "$source/examples/scene_step_bench.rs"
 (cd "$source" && cargo build --locked --offline --release --features cuda,viewer --example scene_step_bench) > "$source-scene-bench-build.log" 2>&1
done
python3 scene_followup.py > scene-followup-progress.log 2>&1
