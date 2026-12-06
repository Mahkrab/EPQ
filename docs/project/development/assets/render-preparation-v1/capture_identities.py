"""Recompute source, executable, WGSL, lockfile and native/PTX identities."""
from pathlib import Path
import os,subprocess,json,hashlib,gzip
r=Path(__file__).resolve().parent;w=r.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def source(p):
 files={}
 for base,dirs,names in os.walk(p):
  dirs[:]=sorted(d for d in dirs if d not in ['.git','target'])
  for name in sorted(names):
   file=Path(base)/name
   if file.is_file():files[file.relative_to(p).as_posix()]=sha(file.read_bytes())
 production=json.loads(subprocess.check_output(['python3',str(r/'source_identity.py'),str(p)]))
 return {'complete_manifest':files,'production':production,'lock_sha256':files['Cargo.lock'],'wgsl':{k:v for k,v in files.items() if k.endswith('.wgsl')},'native':{k:v for k,v in files.items() if k.startswith(('native/','build_support/')) or k=='build.rs'}}
result={};artifacts=r/'artifacts';artifacts.mkdir(exist_ok=True)
for v in ['control','candidate','attribution','attribution-viewer','control-diagnostic','candidate-diagnostic','control-resource','candidate-resource']:
 s=w/v;t=w/(('attribution' if v=='attribution-viewer' else v)+'-target')
 if not s.exists():continue
 record={'source':source(s),'executables':{},'ptx':{}}
 names=['maelstrom','examples/compact_grid_step_bench','scene_step_guard'] if v!='attribution' else [p.relative_to(t/'release').as_posix() for p in (t/'release/deps').glob('maelstrom-*') if p.is_file() and os.access(p,os.X_OK) and b'render_attribution_probe::staged_replay' in p.read_bytes()]
 for name in names:
  p=t/'release'/name
  if p.exists():
   b=p.read_bytes();record['executables'][name]={'sha256':sha(b),'bytes':len(b)}
   artifact=v+'-'+Path(name).name+'-'+sha(b)+'.gz';record['executables'][name]['artifact']='artifacts/'+artifact
   (artifacts/artifact).write_bytes(gzip.compress(b,mtime=0))
 for p in sorted((t/'release/build').glob('maelstrom-*/out/roundtrip.ptx')):
  b=p.read_bytes();record['ptx'][p.relative_to(t).as_posix()]=sha(b)
  (artifacts/(sha(b)+'.ptx.gz')).write_bytes(gzip.compress(b,mtime=0))
 for executable in record['executables']:
  binary=(t/'release'/executable).read_bytes(); record['executables'][executable]['exact_embedded_ptx']=[digest for digest in sorted(set(record['ptx'].values())) if gzip.decompress((artifacts/(digest+'.ptx.gz')).read_bytes()) in binary]
  record['executables'][executable]['current_source_fingerprint_embedded']=record['source']['production']['source_sha256'].encode() in binary
 record['compiled_graphics_module_identity']=None
 record['compiled_graphics_module_note']='wgpu exposes no portable compiled module bytes here; exact WGSL and device/backend are recorded, no compiled module equivalence claim'
 result[v]=record
assert result['control']['source']['production']['source_sha256']=='d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662'
for v in ['control','candidate','control-diagnostic','candidate-diagnostic','control-resource','candidate-resource']:
 if v in result and 'maelstrom' in result[v]['executables']:assert result[v]['executables']['maelstrom']['current_source_fingerprint_embedded'],('executable source mismatch',v)
assert result['control']['source']['native']==result['candidate']['source']['native']
assert result['control']['source']['wgsl']==result['candidate']['source']['wgsl']
ptx=[set(result[v]['ptx'].values()) for v in ['control','candidate']];assert ptx[0]==ptx[1] and len(ptx[0])==1,ptx
result['input_files']={p.relative_to(r).as_posix():sha(p.read_bytes()) for folder in ['inputs','legacy-inputs'] for p in (r/folder).rglob('*') if p.is_file()}
(r/'identities.json').write_text(json.dumps(result,indent=2)+'\n');print('Native, WGSL and PTX identities match',ptx[0])
