set -eu
cd /home/oliver/.local/share/maelstrom-experiments/accepted-state-v1
python3 acceptance_sanitizers.py > sanitizer-progress.log 2>&1
for source in profile candidate-profile control-alloc candidate-alloc; do
 (cd "$source" && CUDA_HOME=/usr/local/cuda cargo build --locked --offline --release --features cuda --example compact_grid_step_bench) > "$source-final-build.log" 2>&1
done
python3 collect_final_profiles.py > profile-progress.log 2>&1
mkdir -p allocations
for variant in control candidate; do
 for distribution in normal dense; do
  "$variant-alloc/target/release/examples/compact_grid_step_bench" 4194304 "$distribution" 12 5 > "allocations/$variant-$distribution.stdout" 2> "allocations/$variant-$distribution.stderr"
 done
done
python3 accepted_state_memory.py candidate/target/release/examples/compact_grid_step_bench control/target/release/examples/compact_grid_step_bench memory > memory-progress.log 2>&1
nsys profile --trace=cuda --sample=none --cpuctxsw=none -o candidate-normal candidate/target/release/examples/compact_grid_step_bench 4194304 normal 2 5 > candidate-normal.stdout 2> candidate-normal.stderr
nsys stats --report cuda_api_sum,cuda_gpu_mem_time_sum --format csv candidate-normal.nsys-rep > candidate-normal.api.csv 2> candidate-normal.stats.stderr
for variant in control candidate; do
 python3 acceptance_identity.py "$variant" > "$variant-identity.json"
done
