"""Ordinary timeline CPU API intervals; overlaps GPU execution and is not additive."""
from pathlib import Path
import json,sqlite3,collections,statistics
r=Path(__file__).resolve().parent;out={}
for d in ['normal','dense','candidate-normal','candidate-dense']:
 c=sqlite3.connect(f'file:{r}/timelines/{d}.sqlite?mode=ro',uri=True);c.row_factory=sqlite3.Row
 s=dict(c.execute('select id,value from StringIds'))
 apis=[dict(x) for x in c.execute('select * from CUPTI_ACTIVITY_KIND_RUNTIME order by start')]
 launches=[x for x in apis if s[x['nameId']]=='cuLaunchKernel'];assert len(launches)==17*64
 result=collections.defaultdict(list)
 for i in range(5,16):
  begin=launches[i*64]['start'];end=launches[(i+1)*64]['start'];a=[x for x in apis if begin<=x['start']<end]
  for name in ['cuLaunchKernel','cuStreamSynchronize','cuMemcpyDtoH_v2','cuMemAlloc_v2','cuMemFree_v2']:
   calls=[x for x in a if s[x['nameId']]==name]
   result[name].append(dict(calls=len(calls),cpu_wall_ms=sum(x['end']-x['start'] for x in calls)/1e6))
 out[d]={'boundary':'11 measured inter-first-launch intervals; final measured step excluded to avoid teardown; API waits overlap device busy time','api':{name:dict(calls_per_window=sorted({x['calls'] for x in rows}),median_aggregate_cpu_wall_ms=statistics.median(x['cpu_wall_ms'] for x in rows)) for name,rows in result.items()}}
(r/'timeline-api-summary.json').write_text(json.dumps(out,indent=2)+'\n');print('Four ordinary timeline CPU/API sets audited; waits/queue/device intervals remain overlapping')
