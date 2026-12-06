"""Prespecified equal-state viewer-scene headless follow-up, not pooled with lattices."""
from pathlib import Path
import subprocess,json,statistics,os,hashlib
r=Path(__file__).resolve().parent;out=r/'scene-followup';out.mkdir(exist_ok=False)
bins={v:r/s/'target/release/examples/scene_step_bench' for v,s in [('control','control'),('candidate','candidate-final')]}
(out/'metadata.json').write_text(json.dumps({'evolution_prefix':123,'warmup':5,'measured':12,'pairs':5,'executables':{v:hashlib.sha256(p.read_bytes()).hexdigest() for v,p in bins.items()}},indent=2))
rows=[]
with (out/'samples.jsonl').open('w') as samples:
 for d,n in [('normal',1048576),('normal',4194304),('dense',4194304)]:
  scene=r/('viewer-wayland' if d=='normal' else 'viewer-dense-exact-spacing')/f'{d}-{n}.toml';medians={'control':[],'candidate':[]};expected=None;ratios=[]
  for pair in range(5):
   for v in (['control','candidate'] if pair%2==0 else ['candidate','control']):
    env=os.environ.copy();env.pop('MAELSTROM_GRID_BENCH_PROFILE',None);env.pop('MAELSTROM_CUDA_SPATIAL_INDEX',None)
    result=subprocess.run([str(bins[v]),str(scene),'12','5','123'],capture_output=True,text=True,env=env,timeout=300)
    stem=out/f'{d}-{n}-{pair}-{v}';stem.with_suffix('.stdout').write_text(result.stdout);stem.with_suffix('.stderr').write_text(result.stderr)
    if result.returncode:raise RuntimeError((stem,result.returncode))
    rec=json.loads(result.stdout);identity=(rec['accepted_state_sha256'],rec['diagnostics_sha256'])
    if expected is None:expected=identity
    if identity!=expected:raise ValueError('exact scene outcome mismatch')
    rec.update(variant=v,pair=pair,distribution=d);samples.write(json.dumps(rec)+'\n');samples.flush();medians[v].append(statistics.median(rec['steps_s'])*1000)
   ratios.append(medians['control'][-1]/medians['candidate'][-1])
  row={'distribution':d,'particles':n,'process_medians_ms':medians,'control_ms':statistics.median(medians['control']),'candidate_ms':statistics.median(medians['candidate']),'pair_speedups':ratios,'median_speedup':statistics.median(ratios),'range':[min(ratios),max(ratios)]};rows.append(row)
  (out/'summary.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(row),flush=True)
  for v in bins:
   env=os.environ.copy();env['MAELSTROM_GRID_BENCH_PROFILE']='1';env.pop('MAELSTROM_CUDA_SPATIAL_INDEX',None)
   result=subprocess.run([str(bins[v]),str(scene),'12','5','123'],capture_output=True,text=True,env=env,timeout=300)
   (out/f'{d}-{n}-{v}-stage.stdout').write_text(result.stdout);(out/f'{d}-{n}-{v}-stage.stderr').write_text(result.stderr)
   if result.returncode or (json.loads(result.stdout)['accepted_state_sha256'],json.loads(result.stdout)['diagnostics_sha256'])!=expected:raise ValueError('stage scene outcome mismatch')
