"""Alternating real-viewer source comparisons; diagnostic age clocks in both builds."""
from pathlib import Path
import subprocess,os,json
r=Path(__file__).resolve().parent;out=r/'viewer-pairs';out.mkdir(exist_ok=False)
work=0
for mode in ['normal','dense']:
 for n in [65536,262144,1048576,2097152,4194304]:
  order=['control','candidate'] if work%2==0 else ['candidate','control'];work+=1
  for variant in order:
   stem=f'{mode}-{n}-{variant}'
   scene=r/('viewer-wayland' if mode=='normal' else 'viewer-dense-exact-spacing')/f'{mode}-{n}.toml'
   env=os.environ.copy();env.update(MAELSTROM_WINDOW_BACKEND='x11' if n<=262144 else 'wayland',MAELSTROM_PARTICLE_RENDERER='impostor',MAELSTROM_VIEW_PROFILE=str(out/(stem+'.csv')),MAELSTROM_ACCEPTANCE_PROFILE=str(out/(stem+'-accepted.csv')))
   binary=r/('viewer-profile-v2' if variant=='control' else 'viewer-final-v2')/'target/release/maelstrom'
   cmd=[str(binary),'view',str(scene),'--backend','cuda','--steps','1000000','--width','960','--height','540','--fit-camera']
   try:
    result=subprocess.run(cmd,capture_output=True,text=True,env=env,timeout=100)
    stdout,stderr,code=result.stdout,result.stderr,result.returncode
   except subprocess.TimeoutExpired as e:
    stdout=(e.stdout or b'').decode();stderr=(e.stderr or b'').decode()+'\nCollector: timeout at 100 seconds\n';code=124
   (out/(stem+'.stdout')).write_text(stdout);(out/(stem+'.stderr')).write_text(stderr)
   (out/(stem+'.command.json')).write_text(json.dumps({'command':cmd,'environment_overrides':{k:v for k,v in env.items() if k.startswith('MAELSTROM_')},'exit':code},indent=2))
   print(stem,code,flush=True)
