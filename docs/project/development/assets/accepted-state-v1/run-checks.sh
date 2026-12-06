set -eu
cd /home/oliver/.local/share/maelstrom-experiments/accepted-state-v1
mkdir -p logs
cd candidate
export CUDA_HOME=/usr/local/cuda
cargo fmt --check > ../logs/format.log 2>&1
cargo clippy --locked --offline --features cuda --all-targets -- -D warnings > ../logs/clippy.log 2>&1
cargo test --locked --offline --features cuda --lib cuda:: -- --include-ignored --test-threads=1 > ../logs/cuda-grid.log 2>&1
MAELSTROM_CUDA_SPATIAL_INDEX=sort cargo test --locked --offline --features cuda --lib cuda:: -- --include-ignored --test-threads=1 > ../logs/cuda-sort.log 2>&1
cargo test --locked --offline --features cuda --test cuda_boundary --test cuda_execution -- --include-ignored --test-threads=1 > ../logs/integration-grid.log 2>&1
MAELSTROM_CUDA_SPATIAL_INDEX=sort cargo test --locked --offline --features cuda --test cuda_boundary --test cuda_execution -- --include-ignored --test-threads=1 > ../logs/integration-sort.log 2>&1
c++ -std=c++17 -O2 -Wall -Wextra -Werror -I/usr/local/cuda/include tests/native/tests.cpp -ldl -o ../native-tests
../native-tests > ../logs/native.log 2>&1
c++ -std=c++17 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -I/usr/local/cuda/include tests/native/tests.cpp -ldl -o ../native-sanitized
ASAN_OPTIONS=detect_leaks=1 ../native-sanitized > ../logs/native-sanitizers.log 2>&1
cargo test --locked --offline --features cuda,viewer > ../logs/full-tests.log 2>&1
