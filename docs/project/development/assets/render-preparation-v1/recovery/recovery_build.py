"""Serial post-restart rebuild; no timing until every required executable exists."""
from pathlib import Path
import subprocess,os,shutil,json
r=Path(__file__).resolve().parent;w=r.parent;logs=r/'logs';logs.mkdir(exist_ok=True)
base=os.environ|{'CUDA_HOME':'/usr/local/cuda','CARGO_BUILD_JOBS':'1'}
def purge_package(target):
 # Copied Cargo metadata can refer to the previous source package identity, so
 # cargo clean -p may find zero files. Remove only owned Maelstrom artefacts.
 removed=[]
 patterns=['release/.fingerprint/maelstrom-*','release/build/maelstrom-*','release/deps/libmaelstrom*','release/deps/maelstrom-*','release/examples/compact_grid_step_bench*','release/incremental/maelstrom-*','release/maelstrom','release/maelstrom.d','release/libmaelstrom*']
 for pattern in patterns:
  for p in target.glob(pattern):
   removed.append(p.relative_to(target).as_posix())
   if p.is_dir():shutil.rmtree(p)
   else:p.unlink()
 (logs/(target.name+'-purged.json')).write_text(json.dumps(removed,indent=2)+'\n')

for v in ['control','candidate']:
 target=w/f'{v}-target'
 if v=='candidate' and not target.exists():shutil.copytree(w/'control-target',target,copy_function=shutil.copy2)
 purge_package(target)
 cmd=['cargo','build','--manifest-path',str(w/v/'Cargo.toml'),'--locked','--offline','--release','--features','cuda,viewer','--bin','maelstrom','--example','compact_grid_step_bench']
 with (logs/f'{v}-ordinary-build.log').open('w') as log:p=subprocess.run(cmd,env=base|{'CARGO_TARGET_DIR':str(target)},stdout=log,stderr=subprocess.STDOUT)
 assert p.returncode==0,v
 cmd=['cargo','build','--manifest-path',str(w/f'{v}-guard/Cargo.toml'),'--locked','--offline','--release']
 with (logs/f'{v}-guard-build.log').open('w') as log:p=subprocess.run(cmd,env=base|{'CARGO_TARGET_DIR':str(target)},stdout=log,stderr=subprocess.STDOUT)
 assert p.returncode==0,(v,'guard')
 for mode in ['diagnostic','resource']:
  target=w/f'{v}-{mode}-target'
  if not target.exists():shutil.copytree(w/'control-target',target,copy_function=shutil.copy2)
  purge_package(target)
  cmd=['cargo','build','--manifest-path',str(w/f'{v}-{mode}/Cargo.toml'),'--locked','--offline','--release','--features','cuda,viewer']
  with (logs/f'{v}-{mode}-build.log').open('w') as log:p=subprocess.run(cmd,env=base|{'CARGO_TARGET_DIR':str(target)},stdout=log,stderr=subprocess.STDOUT)
  assert p.returncode==0,(v,mode)
print('All ordinary, diagnostic and resource builds complete',flush=True)
subprocess.run(['python3',str(r/'capture_identities.py')],check=True)
identities=json.loads((r/'identities.json').read_text())
for v in ['control','candidate','control-diagnostic','candidate-diagnostic','control-resource','candidate-resource']:
 assert identities[v]['executables']['maelstrom']['current_source_fingerprint_embedded'],('stale executable',v)
assert identities['control']['executables']['maelstrom']['sha256']!=identities['candidate']['executables']['maelstrom']['sha256']
(r/'builds-complete.json').write_text(json.dumps({'complete':True})+'\n')
