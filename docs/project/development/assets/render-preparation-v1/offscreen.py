"""Independent ordinary export comparison; run after all viewer timing collectors stop."""
from pathlib import Path
import subprocess,os,hashlib,json
r=Path(__file__).resolve().parent;w=r.parent;out=r/'offscreen';out.mkdir(exist_ok=False)
manifest=[]
for v in ['control','candidate']:
 target=out/v;binary=w/f'{v}-target/release/maelstrom'
 cmd=[str(binary),'compile',str(r/'inputs/normal/normal-65536.toml'),'--backend','cuda','--device','0','--block-size','128','--numerical-mode','scene','--steps','1','--frame-stride','1','--output',str(target),'--render-config',str(r/'inputs/render.toml'),'--width','960','--height','540','--fit-camera','--format','json']
 env=os.environ.copy()
 for key in list(env):
  if key.startswith('MAELSTROM_'):env.pop(key)
 with (out/(v+'.stdout')).open('w') as stdout,(out/(v+'.stderr')).open('w') as stderr:p=subprocess.run(cmd,env=env,stdout=stdout,stderr=stderr)
 (out/(v+'.command.json')).write_text(json.dumps({'command':cmd,'exit':p.returncode,'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest()},indent=2)+'\n');assert p.returncode==0,v
 files={p.relative_to(target).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in target.rglob('*.png')};assert files;manifest.append(files)
assert manifest[0]==manifest[1],'PNG bytes changed'
(out/'comparison.json').write_text(json.dumps({'identical_png_sha256':manifest[0],'same_adapter_policy':'exact; see independent ordinary stderr adapter records','note':'manifests retain different production source provenance as expected'},indent=2)+'\n');print('Exact PNG file matches',len(manifest[0]))
