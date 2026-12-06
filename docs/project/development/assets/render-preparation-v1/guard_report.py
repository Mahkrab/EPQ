"""Recompute guard summaries directly from retained per-process stdout."""
from pathlib import Path
import json,statistics
r=Path(__file__).resolve().parent/'recovery'
rows=[]
for distribution in ['normal','dense','sparse']:
 for size in [65536,262144,1048576,2097152,4194304]:
  medians={v:[] for v in ['control','candidate']};identities=set()
  for pair in range(5):
   for v in medians:
    x=json.loads((r/f'solver-guards/{distribution}-{size}-{pair}-{v}.stdout').read_text());assert x['warmup_steps']==5 and len(x['steps_s'])==12
    identities.add((x['accepted_state_sha256'],x['diagnostics_sha256']));medians[v].append(statistics.median(x['steps_s']))
  assert len(identities)==1
  ratios=[c/t for c,t in zip(medians['control'],medians['candidate'])]
  rows.append({'distribution':distribution,'particles':size,'control_ms':statistics.median(medians['control'])*1000,'candidate_ms':statistics.median(medians['candidate'])*1000,'pair_speedups':ratios,'median_speedup':statistics.median(ratios),'range':[min(ratios),max(ratios)],'state_and_diagnostics':list(identities.pop())})
(r/'solver-guards/summary.json').write_text(json.dumps(rows,indent=2)+'\n')
rows=[]
for distribution,size in [('normal',1048576),('normal',4194304),('dense',4194304)]:
 medians={v:[] for v in ['control','candidate']};identities=set()
 for pair in range(5):
  for v in medians:
   x=json.loads((r/f'evolved-guards/{distribution}-{size}-{pair}-{v}.stdout').read_text());assert x['evolution_prefix_steps']==123 and x['warmup_steps']==5 and len(x['steps_s'])==12
   identities.add((x['accepted_state_sha256'],x['diagnostics_sha256']));medians[v].append(statistics.median(x['steps_s'])*1000)
 assert len(identities)==1
 ratios=[c/t for c,t in zip(medians['control'],medians['candidate'])]
 rows.append({'distribution':distribution,'particles':size,'process_medians_ms':medians,'pair_ratios':ratios,'median_ratio':statistics.median(ratios),'exact_hashes':list(identities.pop())})
(r/'evolved-guards/summary.json').write_text(json.dumps(rows,indent=2)+'\n')
print('Recomputed 150 ordinary and 30 evolved guard observations; exact hashes match')
for x in rows:print(x['distribution'],x['particles'],x['process_medians_ms'],x['median_ratio'])
