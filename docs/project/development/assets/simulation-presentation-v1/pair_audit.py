"""Recompute every process median and matched ratio without pooling steps."""
from pathlib import Path
import json,statistics,hashlib
r=Path(__file__).resolve().parent
for name in ['final-steps','qualified-steps','delivered-steps','small-confirmation']:
 p=r/name
 if not p.exists():continue
 records=[json.loads(s) for s in (p/'samples.jsonl').read_text().splitlines()]
 expected=30 if name=='small-confirmation' else 150
 if len(records)!=expected:raise ValueError((name,'incomplete observations',len(records)))
 rows=[]
 for dist in ['normal','dense','sparse']:
  for n in ([65536] if name=='small-confirmation' else [65536,262144,1048576,2097152,4194304]):
   case=[s for s in records if s['distribution']==dist and s['particles']==n]
   if len(case)!=10:raise ValueError('case cardinality')
   for key in ['accepted_state_sha256','diagnostics_sha256']:
    if len({s[key] for s in case})!=1:raise ValueError((name,dist,n,key))
   medians={v:[] for v in ['control','candidate']};ratios=[]
   for pair in range(5):
    for variant in medians:
     s=next(x for x in case if x['pair']==pair and x['variant']==variant)
     if len(s['steps_s'])!=12 or s['warmup_steps']!=5 or s['stage_times']!=[None]*12:raise ValueError('primary protocol')
     medians[variant].append(statistics.median(s['steps_s'])*1000)
    ratios.append(medians['control'][-1]/medians['candidate'][-1])
   c,t=[statistics.median(medians[v]) for v in ['control','candidate']]
   rows.append({'distribution':dist,'particles':n,'process_medians_ms':medians,'control_ms':c,'candidate_ms':t,'absolute_delta_ms':c-t,'pair_speedups':ratios,'median_matched_speedup':statistics.median(ratios),'ratio_range':[min(ratios),max(ratios)],'exact_hashes_match':True})
 (p/'audited-summary.json').write_text(json.dumps(rows,indent=2)+'\n')
 print(name,len(records),'exact matched final observations; all process medians and ratios recomputed')
