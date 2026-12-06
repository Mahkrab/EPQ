from pathlib import Path
import subprocess,os
root=Path('/home/oliver/.local/share/maelstrom-experiments/accepted-state-v1')
for variant,source in [('control','profile'),('candidate','candidate-profile')]:
 out=root/f'attribution-{variant}';out.mkdir(exist_ok=False)
 for d in ['normal','dense','sparse']:
  for n in [65536,262144,1048576,2097152,4194304]:
   env=os.environ.copy();env['MAELSTROM_GRID_BENCH_PROFILE']='1'
   p=subprocess.run([str(root/source/'target/release/examples/compact_grid_step_bench'),str(n),d,'12','5'],capture_output=True,text=True,env=env,timeout=300)
   (out/f'{d}-{n}.stdout').write_text(p.stdout);(out/f'{d}-{n}.stderr').write_text(p.stderr)
   print(variant,d,n,p.returncode,flush=True)
   if p.returncode: raise RuntimeError(p.stderr)
