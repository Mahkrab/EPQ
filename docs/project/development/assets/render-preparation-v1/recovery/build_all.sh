#!/bin/sh
set -eu
cd /tmp/maelstrom-render-preparation-v1
export CUDA_HOME=/usr/local/cuda CARGO_BUILD_JOBS=1
for variant in control candidate; do
    for mode in diagnostic resource; do
        cp -a --reflink=auto attribution-target "$variant-$mode-target"
        CARGO_TARGET_DIR="/tmp/maelstrom-render-preparation-v1/$variant-$mode-target" cargo build --manifest-path "$variant-$mode/Cargo.toml" --locked --offline --release --features cuda,viewer > "evidence/logs/$variant-$mode-build.log" 2>&1
    done
done
