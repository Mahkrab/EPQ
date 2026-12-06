#!/bin/sh
set -eu
cd /tmp/maelstrom-render-preparation-v1
export CUDA_HOME=/usr/local/cuda CARGO_BUILD_JOBS=1
for variant in control candidate; do
    if [ ! -d "$variant-check-target" ]; then cp -a --reflink=auto "$variant-target" "$variant-check-target"; fi
    CARGO_TARGET_DIR="/tmp/maelstrom-render-preparation-v1/$variant-check-target" cargo test --manifest-path "$variant-check/Cargo.toml" --locked --offline --release --features cuda,viewer --test render_preparation -- --ignored --nocapture --test-threads=1 > "evidence/logs/$variant-exact-graphics.log" 2>&1
    CARGO_TARGET_DIR="/tmp/maelstrom-render-preparation-v1/$variant-target" cargo build --manifest-path "$variant-guard/Cargo.toml" --locked --offline --release > "evidence/logs/$variant-guard-build.log" 2>&1
done
