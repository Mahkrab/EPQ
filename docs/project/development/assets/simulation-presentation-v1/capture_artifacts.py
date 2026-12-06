"""Freeze source, executable, shader and embedded PTX identities and artefacts."""
from pathlib import Path
import hashlib,json,subprocess,gzip
r=Path(__file__).resolve().parent;out=r/'artifacts';out.mkdir(exist_ok=True)
variants={'control':('control','control/target','examples/compact_grid_step_bench'),'candidate':('candidate-final','candidate-final/target','examples/compact_grid_step_bench'),'viewer-control':('viewer-control-v3','viewer-control-v3-target','maelstrom'),'viewer-candidate':('viewer-candidate-v3','viewer-candidate-v3-target','maelstrom'),'resources-control':('resources-control','resources-control-target','examples/compact_grid_step_bench'),'resources-candidate':('resources-candidate','resources-candidate-target','examples/compact_grid_step_bench')}
rows={}
for variant,(source,target,exe) in variants.items():
 identity=json.loads(subprocess.check_output(['python3',str(r/'source_identity.py'),str(r/source)],text=True))
 binary=r/target/'release'/exe;data=binary.read_bytes()
 ptx={}
 for p in (r/target/'release/build').glob('maelstrom-*/out/roundtrip.ptx'):
  code=p.read_bytes();h=hashlib.sha256(code).hexdigest()
  if code in data:
   ptx[h]=len(code);(out/(h+'.ptx.gz')).write_bytes(gzip.compress(code,mtime=0))
 if not ptx:raise ValueError((variant,'no matching embedded PTX'))
 (out/(variant+'.exe.gz')).write_bytes(gzip.compress(data,mtime=0))
 rows[variant]={'source':source,'target':target,'executable':str(binary.relative_to(r)),'executable_sha256':hashlib.sha256(data).hexdigest(),'embedded_ptx_sha256':ptx,'source_identity':identity,'shader_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (r/source/'src/render').glob('*.wgsl')}}
for name in ['viewer-control','resources-control']:
 if rows[name]['embedded_ptx_sha256']!=rows['control']['embedded_ptx_sha256']:raise ValueError((name,'unexpected control PTX'))
for name in ['viewer-candidate','resources-candidate']:
 if rows[name]['embedded_ptx_sha256']!=rows['candidate']['embedded_ptx_sha256']:raise ValueError((name,'unexpected candidate PTX'))
if rows['control']['shader_sha256']!=rows['candidate']['shader_sha256']:raise ValueError('shader changed')
(out/'identities.json').write_text(json.dumps(rows,indent=2)+'\n')
print('Frozen six independent executables; PTX embedding and shader identities verified')
