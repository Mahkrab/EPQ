#!/bin/sh
set -eu
cd /home/oliver/.local/share/maelstrom-experiments/simulation-presentation-v1
export CUDA_HOME=/usr/local/cuda
export CARGO_BUILD_JOBS=1
for variant in control candidate; do
 source="viewer-$variant-v3"
 mkdir -p "$source"
 tar xzf control-source.tar.gz -C "$source"
 if [ "$variant" = candidate ]; then cp candidate-final/native/solver.cu "$source/native/solver.cu"; fi
 python3 viewer_instrument_v3.py "$source"
 python3 viewer_upload_instrument.py "$source"
 python3 graphics_timestamps.py "$source"
 python3 viewer_cpu_instrument.py "$source"
 python3 viewer_publication_instrument.py "$source"
 python3 viewer_config_instrument.py "$source"
 python3 viewer_chain_clock.py "$source"
 (cd "$source" && CARGO_TARGET_DIR="/home/oliver/.local/share/maelstrom-experiments/simulation-presentation-v1/viewer-$variant-v3-target" cargo build --locked --offline --release --features cuda,viewer --bin maelstrom) > "viewer-$variant-v3-final-build.log" 2>&1
 source="resources-$variant"
 mkdir -p "$source"
 tar xzf control-source.tar.gz -C "$source"
 if [ "$variant" = candidate ]; then cp candidate-final/native/solver.cu "$source/native/solver.cu"; fi
 python3 make_alloc_probe.py "$source"
 python3 -c 'from pathlib import Path; import sys; p=Path(sys.argv[1])/"native/bridge.cpp"; p.write_text(p.read_text().replace("#include <cuda.h>","#include <cuda.h>\n#include <cstdio>"))' "$source"
 python3 instrument_device_alloc.py "$source"
 (cd "$source" && CARGO_TARGET_DIR="/home/oliver/.local/share/maelstrom-experiments/simulation-presentation-v1/resources-$variant-target" cargo build --locked --offline --release --features cuda --example compact_grid_step_bench) > "resources-$variant-final-build.log" 2>&1
done
