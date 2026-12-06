"""Single repeat after involuntary /tmp loss; keep this campaign separate."""
from pathlib import Path
import subprocess,time,json,os,shutil
r=Path(__file__).resolve().parent;w=r.parent
while not (r/'builds-complete.json').exists():time.sleep(2)
for script,args in [('collect.py',['screen']),('collect.py',['final','--case','normal:1048576']),('solver_guards.py',[]),('collect.py',['diagnostic']),('collect.py',['gpu']),('collect.py',['resource']),('offscreen.py',[]),('legacy_pixels.py',[]),('diagnostic_report.py',[]),('memory_report.py',[]),('viewer_report.py',[])]:
 print('START',script,*args,flush=True)
 subprocess.run(['python3',str(r/script),*args],check=True)
 print('DONE',script,*args,flush=True)
for v in ['control','candidate']:
 target=w/f'{v}-check-target';shutil.copytree(w/f'{v}-target',target)
 cmd=['cargo','test','--manifest-path',str(w/f'{v}-check/Cargo.toml'),'--locked','--offline','--release','--features','cuda,viewer','--test','render_preparation','--','--ignored','--nocapture','--test-threads=1']
 with (r/f'logs/{v}-exact-graphics.log').open('w') as log:subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True,env=os.environ|{'CUDA_HOME':'/usr/local/cuda','CARGO_BUILD_JOBS':'1','CARGO_TARGET_DIR':str(target)})
cmd=['cargo','test','--manifest-path',str(w/'candidate/Cargo.toml'),'--locked','--offline','--release','--features','cuda,viewer','--lib','vertex_byte_tests','--','--test-threads=1']
with (r/'logs/vertex-byte-test.log').open('w') as log:subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True,env=os.environ|{'CUDA_HOME':'/usr/local/cuda','CARGO_BUILD_JOBS':'1','CARGO_TARGET_DIR':str(w/'candidate-target')})
subprocess.run(['python3',str(r/'capture_identities.py')],check=True)
(r/'campaign-complete.json').write_text(json.dumps({'complete':True})+'\n')
