"""Wait for verification completion, then build final resource copies and screen serially."""
from pathlib import Path
import os,time,json,subprocess
r=Path(__file__).resolve().parent;w=r.parent
while Path('/proc/51096').exists():time.sleep(2)
required=['format','clippy','cuda-grid','cuda-sort','public-grid','public-sort','full','graphics','particle-analytic','export','cache-consumers','native','native-run','native-sanitizer-build','native-sanitizer-run']
for name in required:
 p=r/f'logs/{name}.command.json';assert p.exists(),('missing verification',p)
 assert json.loads(p.read_text())['exit']==0,('verification failed',p)
print('Verification complete',flush=True)
old=r/'identities.json'
if old.exists():(r/'identities-before-resource-scope.json').write_bytes(old.read_bytes())
for v in ['control','candidate']:
 log=r/f'logs/{v}-resource-whole-frame-build.log'
 cmd=['cargo','build','--manifest-path',str(w/f'{v}-resource/Cargo.toml'),'--locked','--offline','--release','--features','cuda,viewer']
 with log.open('w') as output:subprocess.run(cmd,check=True,stdout=output,stderr=subprocess.STDOUT,env=os.environ|{'CUDA_HOME':'/usr/local/cuda','CARGO_BUILD_JOBS':'1','CARGO_TARGET_DIR':str(w/f'{v}-resource-target')})
subprocess.run(['python3',str(r/'capture_identities.py')],check=True)
subprocess.run(['python3',str(r/'collect.py'),'screen'],check=True)
