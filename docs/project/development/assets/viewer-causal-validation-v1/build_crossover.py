"""Build independent diagnostic sources; explicitly purge copied package artefacts."""
from pathlib import Path
import subprocess,os,shutil,json,hashlib,gzip,tarfile
r=Path(__file__).resolve().parent;w=r.parent;old=Path('/home/oliver/.local/share/maelstrom-experiments/render-preparation-v1-recovery');logs=r/'logs';logs.mkdir(exist_ok=True)
if not (w/'crossover-control').exists():
 with tarfile.open(r/'crossover-sources.tar.gz') as t:t.extractall(w,filter='data')
result={};sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();art=r/'artifacts';art.mkdir(exist_ok=True)
for v in ['candidate']:
 source=w/('crossover-'+v);target=w/f'crossover-{v}-target'
 if not target.exists():subprocess.run(['cp','-a','--reflink=auto',str(old/'control-target'),str(target)],check=True)
 removed=[]
 for pattern in ['release/.fingerprint/maelstrom-*','release/build/maelstrom-*','release/deps/libmaelstrom*','release/deps/maelstrom-*','release/examples/compact_grid_step_bench*','release/incremental/maelstrom-*','release/maelstrom','release/maelstrom.d','release/libmaelstrom*']:
  for p in target.glob(pattern):
   removed.append(str(p.relative_to(target)))
   if p.is_dir():shutil.rmtree(p)
   else:p.unlink()
 (logs/('crossover-'+v+'-purged.json')).write_text(json.dumps(removed,indent=2)+'\n')
 cmd=['cargo','build','--manifest-path',str(source/'Cargo.toml'),'--locked','--offline','--release','--features','cuda,viewer','--bin','maelstrom','--example','compact_grid_step_bench']
 env=os.environ|{'CUDA_HOME':'/usr/local/cuda','CARGO_BUILD_JOBS':'1','CARGO_TARGET_DIR':str(target)}
 with (logs/('crossover-'+v+'-build.log')).open('w') as f:proc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 assert proc.returncode==0,v
 identity=json.loads(subprocess.check_output(['python3',str(r/'source_identity.py'),str(source)]));exe=target/'release/maelstrom';fingerprint=identity['source_sha256'];assert fingerprint.encode() in exe.read_bytes(),('cached wrong executable',v)
 ptx={sha(p) for p in (target/'release/build').glob('maelstrom-*/out/roundtrip.ptx')};assert ptx=={'1451970eb82876fba1f93500d391f44ee97e698f826e3c127b8c3bcbf19d7c4f'},ptx
 manifest={str(p.relative_to(source)):sha(p) for p in source.rglob('*') if p.is_file()};artifact='crossover-'+v+'-'+sha(exe)+'.gz';(art/artifact).write_bytes(gzip.compress(exe.read_bytes(),mtime=0));result[v]={'source_fingerprint':fingerprint,'source_identity':identity,'manifest':manifest,'executable_sha256':sha(exe),'ptx_sha256':sorted(ptx),'artifact':'artifacts/'+artifact,'command':cmd}
 print('Built and verified',v,fingerprint,flush=True)
(r/'crossover-identities.json').write_text(json.dumps(result,indent=2)+'\n')
# Equal-work numerical preflight, stage clocks on, independent of viewer timings.
for v in ['candidate']:
 env=os.environ|{'MAELSTROM_GRID_BENCH_PROFILE':'1'};cmd=[str(w/f'crossover-{v}-target/release/examples/compact_grid_step_bench'),'1048576','normal','12','5'];p=subprocess.run(cmd,env=env,capture_output=True,text=True,check=True);(logs/('crossover-'+v+'-numeric-preflight.stdout')).write_text(p.stdout);(logs/('crossover-'+v+'-numeric-preflight.stderr')).write_text(p.stderr)
a=json.loads((logs/'crossover-candidate-numeric-preflight.stdout').read_text());b=json.loads((r/'minimal-numeric-preflight.json').read_text());assert (a['accepted_state_sha256'],a['diagnostics_sha256'])==(b['state'],b['diagnostics'])
(r/'crossover-numeric-preflight.json').write_text(json.dumps({'exact_match':True,'state':b['state'],'diagnostics':b['diagnostics']},indent=2)+'\n');print('Crossover numerical preflight matches',flush=True)
