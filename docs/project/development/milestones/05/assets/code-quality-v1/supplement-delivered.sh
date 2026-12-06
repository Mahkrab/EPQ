#!/usr/bin/env bash
set -eu -o pipefail
cd "$(dirname "$0")"
root=$PWD
cd final-fixed
logs=$root/evidence/final-checks
export CARGO_TARGET_DIR=$root/candidate-target
export CARGO_BUILD_JOBS=8
export CUDA_HOME=/usr/local/cuda MAELSTROM_CUDA_ARCH=89
check() {
    local name=$1
    shift
    printf '%q ' "$@" >> "$logs/commands.txt"
    printf '\n' >> "$logs/commands.txt"
    if "$@" > "$logs/$name.log" 2>&1; then
        printf '%s passed\n' "$name" | tee -a "$logs/results.txt"
    else
        local status=$?
        printf '%s failed (%s)\n' "$name" "$status" | tee -a "$logs/results.txt"
        tail -45 "$logs/$name.log"
    fi
}
check cpu-release-check cargo check --workspace --locked --offline --release --no-default-features --all-targets
check cpu-release-clippy cargo clippy --workspace --locked --offline --release --no-default-features --all-targets -- -D warnings
check cpu-release-tests cargo test --workspace --locked --offline --release --no-default-features --all-targets
check feature-rustdoc env RUSTDOCFLAGS="-D warnings" cargo doc --locked --offline --no-deps --features cuda,viewer --lib
check feature-doctests cargo test --locked --offline --release --features cuda,viewer --doc
check restore-cuda-executable cargo build --locked --offline --release --features cuda,viewer --bin maelstrom

ptx=$(cat "$root/evidence/final-out-dir.txt")/roundtrip.ptx
check native-attribution python3 tests/native/compact_grid_bench.py "$root/delivered-native/compact_grid_bench" "$ptx" "$root/evidence/native-attribution" --sizes 262144 --distributions dense sparse --pairs 2

for variant in control candidate; do
    executable=$root/$variant-target/release/maelstrom
    check "density-audit-$variant" "$executable" --quiet run builtin:falling-block-04 --backend cuda --device 0 --block-size 128 --steps 120 --unpaced --checkpoints 0,1,120 --format json
done
check density-compare python3 - "$logs" <<'PY'
import json
from pathlib import Path
import sys
path = Path(sys.argv[1])
data = [json.loads((path / f"density-audit-{v}.log").read_text()) for v in ("control", "candidate")]
for field in ("checkpoints", "steps", "final_snapshot"):
    assert data[0][field] == data[1][field], field
print(json.dumps([p["density"] for p in data[1]["checkpoints"]], indent=2))
PY
check isolated-dfsph-build "$CUDA_HOME/bin/nvcc" --std=c++17 --ftz=false --prec-div=true --prec-sqrt=true -O3 --gpu-architecture=compute_89 --fmad=false experiments/dfsph/prototype.cu -o "$root/final-dfsph-prototype"
check native-power-check-build "$CUDA_HOME/bin/nvcc" --std=c++17 --ftz=false --prec-div=true --prec-sqrt=true -O3 --gpu-architecture=compute_89 --fmad=false native/device/power_exhaustive.cu -o "$root/final-power-exhaustive"
check software-render-device cargo test --locked --offline --release --features cuda,viewer --test render_device software_vulkan_draws_known_geometry_depth_and_retains_input_bits -- --ignored --test-threads=1
check cuda-software-render-export cargo test --locked --offline --release --features cuda,viewer --test render_device cuda_worker_snapshots_draw_on_an_independent_graphics_device -- --ignored --test-threads=1
