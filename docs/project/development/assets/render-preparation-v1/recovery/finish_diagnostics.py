"""Run only after ordinary viewer collection ends; every operation is serial."""
from pathlib import Path
import os,subprocess,json,shutil
r=Path(__file__).resolve().parent;w=r.parent
for v in ['control','candidate']:
 for mode in ['diagnostic','resource']:
  if mode=='resource':shutil.copy(r/'allocation_probe.rs',w/f'{v}-resource/src/allocation_probe.rs')
  cmd=['cargo','build','--manifest-path',str(w/f'{v}-{mode}/Cargo.toml'),'--locked','--offline','--release','--features','cuda,viewer']
  with (r/f'logs/{v}-{mode}-final-build.log').open('w') as log:p=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,env=os.environ|{'CUDA_HOME':'/usr/local/cuda','CARGO_BUILD_JOBS':'1','CARGO_TARGET_DIR':str(w/f'{v}-{mode}-target')})
  assert p.returncode==0,(v,mode)
old=r/'identities.json'
if old.exists():shutil.copy(old,r/'identities-before-realloc-probe.json')
for script,args in [('capture_identities.py',[]),('solver_guards.py',[]),('collect.py',['diagnostic']),('collect.py',['gpu']),('collect.py',['resource']),('offscreen.py',[]),('legacy_pixels.py',[]),('diagnostic_report.py',[]),('memory_report.py',[]),('viewer_report.py',[])]:
 print('START',script,*args,flush=True)
 subprocess.run(['python3',str(r/script),*args],check=True)
 print('DONE',script,*args,flush=True)
(r/'diagnostics-complete.json').write_text(json.dumps({'complete':True})+'\n')
