"""Separate Rust allocator and requested CUDA reservation observations."""
from pathlib import Path
import subprocess,json
r=Path(__file__).resolve().parent;out=r/'resource-observations';out.mkdir(exist_ok=False)
for dist in ['normal','dense','sparse']:
 for variant in ['control','candidate']:
  binary=r/f'resources-{variant}-target/release/examples/compact_grid_step_bench'
  result=subprocess.run([str(binary),'4194304',dist,'12','5'],capture_output=True,text=True,timeout=240)
  stem=out/f'{dist}-{variant}';stem.with_suffix('.stdout').write_text(result.stdout);stem.with_suffix('.stderr').write_text(result.stderr)
  if result.returncode:raise RuntimeError((dist,variant,result.returncode))
  record=json.loads(result.stdout)
  print(dist,variant,record['accepted_state_sha256'],flush=True)
