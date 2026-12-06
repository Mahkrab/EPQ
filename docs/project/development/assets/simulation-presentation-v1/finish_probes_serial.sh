#!/bin/sh
set -eu
cd /home/oliver/.local/share/maelstrom-experiments/simulation-presentation-v1
export CUDA_HOME=/usr/local/cuda
export CARGO_BUILD_JOBS=1
for variant in control candidate; do
 source="viewer-$variant-v3"
 python3 viewer_chain_clock.py "$source"
 (cd "$source" && CARGO_TARGET_DIR="/home/oliver/.local/share/maelstrom-experiments/simulation-presentation-v1/viewer-$variant-v3-target" cargo build --locked --offline --release --features cuda,viewer --bin maelstrom) > "viewer-$variant-v3-clock-build.log" 2>&1
done
cd candidate-final
c++ -std=c++17 -O2 -Wall -Wextra -Werror -I/usr/local/cuda/include tests/native/tests.cpp -ldl -o ../native-tests
../native-tests > ../logs/qualified-native.log 2>&1
c++ -std=c++17 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -I/usr/local/cuda/include tests/native/tests.cpp -ldl -o ../native-sanitized
ASAN_OPTIONS=detect_leaks=1 ../native-sanitized > ../logs/qualified-native-sanitizers.log 2>&1
cd ..
python3 final_measurements.py > final-measurements.log 2>&1
