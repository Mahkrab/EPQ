from pathlib import Path
import subprocess,sys,json,statistics,os,hashlib,time
r=Path(__file__).resolve().parent;w=r.parent
subprocess.run([sys.executable,str(r/'solver_pairs.py'),str(w/'control-target/release/examples/compact_grid_step_bench'),str(w/'candidate-target/release/examples/compact_grid_step_bench'),str(r/'solver-guards')],check=True)
out=r/'evolved-guards';out.mkdir(exist_ok=False);rows=[]
env=os.environ.copy();env.pop('MAELSTROM_GRID_BENCH_PROFILE',None);env.pop('MAELSTROM_CUDA_SPATIAL_INDEX',None)
for d,n in [('normal',1048576),('normal',4194304),('dense',4194304)]:
 expected=None;medians={v:[] for v in ['control','candidate']}
 for pair in range(5):
  for v in (['control','candidate'] if pair%2==0 else ['candidate','control']):
   cmd=[str(w/f'{v}-target/release/scene_step_guard'),str(r/f'inputs/{d}/{d}-{n}.toml'),'12','5','123'];p=out/f'{d}-{n}-{pair}-{v}'
   result=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=300);p.with_suffix('.stdout').write_text(result.stdout);p.with_suffix('.stderr').write_text(result.stderr)
   p.with_suffix('.command.json').write_text(json.dumps({'command':cmd,'executable_sha256':hashlib.sha256(Path(cmd[0]).read_bytes()).hexdigest(),'exit':result.returncode}))
   if result.returncode:raise RuntimeError(p)
   rec=json.loads(result.stdout);identity=rec['accepted_state_sha256'],rec['diagnostics_sha256'];expected=expected or identity;assert identity==expected,p
   assert rec['evolution_prefix_steps']==123 and rec['warmup_steps']==5 and len(rec['steps_s'])==12
   medians[v].append(statistics.median(rec['steps_s'])*1000)
   if os.environ.get('MAELSTROM_MIRROR_ACK')=='1':
    print('READY',out.name,p.name,flush=True);deadline=time.monotonic()+300
    while not p.with_suffix('.mirrored').exists():
     if time.monotonic()>deadline:raise RuntimeError(('mirror not acknowledged',p))
     time.sleep(.2)
  print('evolved',d,n,pair,flush=True)
 ratios=[c/t for c,t in zip(medians['control'],medians['candidate'])]
 rows.append({'distribution':d,'particles':n,'process_medians_ms':medians,'pair_ratios':ratios,'median_ratio':statistics.median(ratios),'exact_hashes':expected});(out/'summary.json').write_text(json.dumps(rows,indent=2)+'\n')
