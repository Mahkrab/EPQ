"""Rebuild check-only libraries after detecting reused ordinary library metadata."""
from pathlib import Path
import subprocess,os,shutil,json,hashlib,gzip
r=Path(__file__).resolve().parent;w=r.parent
assert (r/'campaign-complete.json').exists()
failed=r/'failed-check-library-cache';failed.mkdir(exist_ok=False)
patterns=['release/.fingerprint/maelstrom-*','release/build/maelstrom-*','release/deps/libmaelstrom*','release/deps/maelstrom-*','release/incremental/maelstrom-*','release/maelstrom','release/maelstrom.d','release/libmaelstrom*','release/deps/render_preparation-*']
meta={}
for v in ['control','candidate']:
 log=r/f'logs/{v}-exact-graphics.log';shutil.copy2(log,failed/log.name)
 target=w/f'{v}-check-target'
 for p in (target/'release/deps').glob('render_preparation-*'):
  if p.is_file() and os.access(p,os.X_OK):
   b=p.read_bytes();(failed/(v+'-'+p.name+'.gz')).write_bytes(gzip.compress(b,mtime=0))
 removed=[]
 for pat in patterns:
  for p in target.glob(pat):
   removed.append(str(p.relative_to(target)))
   if p.is_dir():shutil.rmtree(p)
   else:p.unlink()
 cmd=['cargo','test','--manifest-path',str(w/f'{v}-check/Cargo.toml'),'--locked','--offline','--release','--features','cuda,viewer','--test','render_preparation','--','--ignored','--nocapture','--test-threads=1']
 env=os.environ|{'CUDA_HOME':'/usr/local/cuda','CARGO_BUILD_JOBS':'1','CARGO_TARGET_DIR':str(target)}
 with log.open('w') as out:p=subprocess.run(cmd,env=env,stdout=out,stderr=subprocess.STDOUT)
 meta[v]={'removed_package_artifacts':removed,'command':cmd,'exit':p.returncode,'source_files':{str(p.relative_to(w/f'{v}-check')):hashlib.sha256(p.read_bytes()).hexdigest() for p in (w/f'{v}-check').rglob('*') if p.is_file() and 'target' not in p.parts}}
 assert p.returncode==0
 s=log.read_text();assert s.count('VERTEX ')==693 and s.count('EQUIV ')==231
 print(v,'693 exact vertex records and 231 image records',flush=True)
 for p in (target/'release/deps').glob('render_preparation-*'):
  if p.is_file() and os.access(p,os.X_OK):
   b=p.read_bytes();h=hashlib.sha256(b).hexdigest();name=v+'-exact-check-'+h+'.gz';(r/'artifacts'/name).write_bytes(gzip.compress(b,mtime=0));meta[v]['executable']={'sha256':h,'artifact':'artifacts/'+name}
(r/'exact-check-rebuild.json').write_text(json.dumps(meta,indent=2)+'\n')
