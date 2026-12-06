#!/bin/sh
set -eu
cd /home/oliver/.local/share/maelstrom-experiments/simulation-presentation-v1
mkdir -p timelines stage-wall
for distribution in normal dense; do
 nsys profile --sample=none --cpuctxsw=none --trace=cuda --force-overwrite=true --output="timelines/$distribution" control/target/release/examples/compact_grid_step_bench 4194304 "$distribution" 12 5 > "timelines/$distribution.stdout" 2> "timelines/$distribution.stderr"
 nsys stats --report cuda_api_sum,cuda_gpu_kern_sum --format csv "timelines/$distribution.nsys-rep" > "timelines/$distribution.stats.csv" 2> "timelines/$distribution.stats.stderr"
done
for distribution in normal dense sparse; do
 for size in 65536 262144 1048576 2097152 4194304; do
  MAELSTROM_GRID_BENCH_PROFILE=1 control/target/release/examples/compact_grid_step_bench "$size" "$distribution" 12 5 > "stage-wall/$distribution-$size.stdout" 2> "stage-wall/$distribution-$size.stderr"
 done
done
python3 collect_viewer_dense.py > viewer-dense-progress.log 2>&1
