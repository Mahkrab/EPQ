"""Current-source ordinary and diagnostic solver campaigns, kept separate."""
import json, subprocess, os, hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
for variant in ['control','profile']:
 binary=root/variant/'target/release/examples/compact_grid_step_bench'
 out=root/(variant+'-solver');out.mkdir(exist_ok=False)
 for distribution in ['normal','dense','sparse']:
  for count in [65536,262144,1048576,2097152,4194304]:
   env=os.environ.copy()
   env.pop('MAELSTROM_CUDA_SPATIAL_INDEX',None)
   if variant=='profile':env['MAELSTROM_GRID_BENCH_PROFILE']='1'
   result=subprocess.run([str(binary),str(count),distribution,'12','5'],capture_output=True,text=True,env=env,timeout=300)
   stem=out/f'{distribution}-{count}'
   stem.with_suffix('.stdout').write_text(result.stdout);stem.with_suffix('.stderr').write_text(result.stderr)
   if result.returncode:raise RuntimeError((stem,result.returncode))
   print(variant,distribution,count,flush=True)
