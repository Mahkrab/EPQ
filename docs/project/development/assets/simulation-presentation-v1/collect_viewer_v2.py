"""Publication-age probes; epochs correlated after shutdown, no per-frame file I/O."""
from pathlib import Path
import os,subprocess,json
r=Path(__file__).resolve().parent
import time
while (r/'hold-viewer-v2').exists(): time.sleep(2)
out=r/'viewer-v2';out.mkdir(exist_ok=False)
for mode,n,uncapped in [('normal',4194304,False),('dense',4194304,False),('normal',65536,True)]:
 stem=f'{mode}-{n}-'+('uncapped' if uncapped else 'fifo')
 scene=r/('viewer-wayland' if mode=='normal' else 'viewer-dense-exact-spacing')/f'{mode}-{n}.toml'
 env=os.environ.copy();env.update(MAELSTROM_WINDOW_BACKEND='x11' if uncapped else 'wayland',MAELSTROM_PARTICLE_RENDERER='impostor',MAELSTROM_VIEW_PROFILE=str(out/(stem+'.csv')),MAELSTROM_ACCEPTANCE_PROFILE=str(out/(stem+'-accepted.csv')))
 if uncapped:env['MAELSTROM_PROFILE_UNCAPPED']='1'
 cmd=[str(r/'viewer-profile-v2/target/release/maelstrom'),'view',str(scene),'--backend','cuda','--steps','1000000','--width','960','--height','540','--fit-camera']
 try:
  result=subprocess.run(cmd,capture_output=True,text=True,env=env,timeout=100)
  stdout,stderr,code=result.stdout,result.stderr,result.returncode
 except subprocess.TimeoutExpired as e:
  stdout=(e.stdout or b'').decode();stderr=(e.stderr or b'').decode()+'\nCollector: timeout at 100 seconds\n';code=124
 (out/(stem+'.stdout')).write_text(stdout);(out/(stem+'.stderr')).write_text(stderr)
 (out/(stem+'.command.json')).write_text(json.dumps({'command':cmd,'environment_overrides':{k:v for k,v in env.items() if k.startswith('MAELSTROM_')},'exit':code},indent=2))
 print(stem,code,flush=True)

subprocess.run(["sh",str(r/"run_remaining.sh")],cwd=r,check=True)
