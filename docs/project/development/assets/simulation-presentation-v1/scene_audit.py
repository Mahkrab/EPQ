"""Independently audit the prespecified scene-input follow-up; no pooling."""
from pathlib import Path
import json,statistics,hashlib,gzip
r=Path(__file__).resolve().parent;p=r/'scene-followup'
a=[json.loads(x) for x in (p/'samples.jsonl').read_text().splitlines()]
assert len(a)==30
ids=json.loads((r/'artifacts/scene-identities.json').read_text())
meta=json.loads((p/'metadata.json').read_text());assert meta['evolution_prefix']==123 and meta['pairs']==5
for v in ['control','candidate']:
 b=gzip.decompress((r/f'artifacts/{v}-scene.exe.gz').read_bytes())
 assert hashlib.sha256(b).hexdigest()==ids[v]['executable_sha256']==meta['executables'][v]
 assert hashlib.sha256((r/'scene_step_bench.rs').read_bytes()).hexdigest()==ids[v]['harness_sha256']
 assert gzip.decompress((r/f"artifacts/{ids[v]['ptx_sha256']}.ptx.gz").read_bytes()) in b
out=[]
for d,n in [('normal',1048576),('normal',4194304),('dense',4194304)]:
 rows=[s for s in a if s['distribution']==d and s['particles']==n];assert len(rows)==10
 for k in ['accepted_state_sha256','diagnostics_sha256']:
  assert len({s[k] for s in rows})==1
 med={'control':[],'candidate':[]};ratios=[];stages={}
 for i in range(5):
  for v in med:
   s=next(x for x in rows if x['pair']==i and x['variant']==v)
   assert s['source_sha256'].removeprefix('sha256:')==json.loads((r/'artifacts/identities.json').read_text())[v]['source_identity']['source_sha256']
   assert s['warmup_steps']==5 and s['evolution_prefix_steps']==123 and len(s['steps_s'])==12 and s['stage_times']==[None]*12
   med[v].append(statistics.median(s['steps_s'])*1000)
  ratios.append(med['control'][-1]/med['candidate'][-1])
 for v in med:
  s=json.loads((p/f'{d}-{n}-{v}-stage.stdout').read_text())
  assert all(s[k]==rows[0][k] for k in ['accepted_state_sha256','diagnostics_sha256'])
  assert len(s['stage_times'])==12
  assert all(t>=sum(stage.values())-1e-9 for t,stage in zip(s['steps_s'],s['stage_times']))
  stages[v]={k:statistics.median(t[k] for t in s['stage_times'])*1000 for k in s['stage_times'][0]}
 c,t=[statistics.median(med[v]) for v in med]
 out.append(dict(distribution=d,particles=n,process_medians_ms=med,control_ms=c,candidate_ms=t,absolute_delta_ms=c-t,pair_speedups=ratios,median_matched_speedup=statistics.median(ratios),ratio_range=[min(ratios),max(ratios)],coordinator_stages_ms=stages,exact_hashes_match=True))
(p/'audited-summary.json').write_text(json.dumps(out,indent=2)+'\n')
print('Scene follow-up: 30 ordinary observations, six separate stage processes, exact hashes and executable/PTX/harness identities verified')
