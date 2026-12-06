#!/usr/bin/env bash
set -eu -o pipefail
cd "$(dirname "$0")"
root=$PWD
mkdir -p evidence/final-checks
logs=$root/evidence/final-checks
cd final-fixed
export CARGO_TARGET_DIR=$root/candidate-target
export CARGO_BUILD_JOBS=8 CUDA_HOME=/usr/local/cuda MAELSTROM_CUDA_ARCH=89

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

check cuda-check cargo check --workspace --locked --offline --release --features cuda,viewer --all-targets
check cuda-clippy cargo clippy --workspace --locked --offline --release --features cuda,viewer --all-targets -- -D warnings
check cuda-suite cargo test --workspace --locked --offline --release --features cuda,viewer --all-targets
check cuda-unit cargo test --locked --offline --release --features cuda,viewer --lib cuda:: -- --include-ignored --test-threads=1
check cuda-public cargo test --locked --offline --release --features cuda,viewer --test cuda_boundary --test cuda_execution -- --include-ignored --test-threads=1
check cuda-sorted env MAELSTROM_CUDA_SPATIAL_INDEX=sort cargo test --locked --offline --release --features cuda,viewer --test cuda_boundary --test cuda_execution -- --include-ignored --test-threads=1
check cuda-effects-worker cargo test --locked --offline --release --features cuda,viewer --test xsph_viscosity --test vorticity_confinement --test application_lifecycle -- --include-ignored --test-threads=1
check native-configure cmake -S tests/native -B "$root/delivered-native" -G Ninja -DCMAKE_BUILD_TYPE=Release "-DCUDAToolkit_ROOT=$CUDA_HOME"
check native-build cmake --build "$root/delivered-native"
check native-ctest ctest --test-dir "$root/delivered-native" --output-on-failure
check native-host-sanitizer-build c++ -std=c++17 -O1 -g -Wall -Wextra -Werror -I/usr/local/cuda/include -fsanitize=address,undefined -fno-omit-frame-pointer tests/native/tests.cpp -ldl -o "$root/delivered-native-tests-sanitized"
check native-host-sanitizers env ASAN_OPTIONS=detect_leaks=1 UBSAN_OPTIONS=halt_on_error=1 "$root/delivered-native-tests-sanitized"

check cuda-test-binary cargo test --locked --offline --release --features cuda,viewer --lib --no-run --message-format=json
lib_test=$(python3 - "$logs/cuda-test-binary.log" <<'PY'
import json
import sys
from pathlib import Path

rows = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines() if line.startswith("{")]
paths = [row["executable"] for row in rows if row["reason"] == "compiler-artifact" and row["target"]["kind"] == ["lib"] and row["profile"]["test"]]
assert len(paths) == 1, paths
print(paths[0])
PY
)
sanitizer=$CUDA_HOME/bin/compute-sanitizer
membership=cuda::solver::layout_tests::hardware_spatial_members_and_self_slots_match_independent_complete_rows
recover=cuda::solver::layout_tests::hardware_spatial_cancellation_restores_identity_inputs_on_retry
check cuda-memcheck "$sanitizer" --tool memcheck --leak-check full --error-exitcode 97 "$lib_test" --ignored --exact "$recover"
check cuda-access-memcheck "$sanitizer" --tool memcheck --error-exitcode 97 "$lib_test" --ignored --exact "$recover"
check cuda-racecheck "$sanitizer" --tool racecheck --error-exitcode 97 "$lib_test" --ignored --exact "$membership"
check cuda-synccheck "$sanitizer" --tool synccheck --error-exitcode 97 "$lib_test" --ignored --exact "$membership"
check cuda-initcheck "$sanitizer" --tool initcheck --error-exitcode 97 "$lib_test" --ignored --exact "$membership"
