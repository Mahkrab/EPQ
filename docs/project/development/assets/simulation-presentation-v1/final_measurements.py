"""Sequential final measurements; builds and sanitizer work finish before timing."""
from pathlib import Path
import subprocess,json,os
r=Path(__file__).resolve().parent
stages=[('identities',['python3','capture_artifacts.py']),('ordinary-steps',['python3','collect_pairs.py','control/target/release/examples/compact_grid_step_bench','candidate-final/target/release/examples/compact_grid_step_bench','delivered-steps']),('small-confirmation',['python3','collect_small_confirmation.py','control/target/release/examples/compact_grid_step_bench','candidate-final/target/release/examples/compact_grid_step_bench','small-confirmation']),('allocations',['python3','collect_resources.py']),('solver-memory',['python3','collect_memory.py','candidate-final/target/release/examples/compact_grid_step_bench','control/target/release/examples/compact_grid_step_bench','memory']),('graphics-timestamps',['python3','collect_viewer_v3.py','gpu']),('viewer-comparison',['python3','collect_viewer_v3.py','comparison']),('viewer-resources',['python3','collect_viewer_v3.py','resource'])]
for name,cmd in stages:
 (r/'measurement-progress.json').write_text(json.dumps({'stage':name,'state':'running'})+'\n')
 with (r/(name+'-progress.log')).open('w') as log:
  result=subprocess.run(cmd,cwd=r,stdout=log,stderr=subprocess.STDOUT)
 if result.returncode:
  (r/'measurement-progress.json').write_text(json.dumps({'stage':name,'state':'failed','exit':result.returncode})+'\n');raise SystemExit(result.returncode)
(r/'measurement-progress.json').write_text(json.dumps({'stage':'complete','state':'complete'})+'\n')
