"""Recompute ordinary viewer distributions without inventing unavailable telemetry."""
from pathlib import Path
import csv,json,math,statistics,sys
r=Path(__file__).resolve().parent

def stats(values):
 a=sorted(values)
 if not a:return None
 def q(p):
  i=(len(a)-1)*p;lo=math.floor(i);hi=math.ceil(i);return a[lo]+(a[hi]-a[lo])*(i-lo)
 return {'p50':q(.5),'p95':q(.95),'p99':q(.99),'worst':max(a),'samples':len(a)}
rows=[]
for mode in ['screen','screen-repair','final']:
 for meta_path in sorted((r/mode).glob('*.command.json')):
  meta=json.loads(meta_path.read_text());stem=meta_path.name.removesuffix('.command.json');p=meta_path.with_name(stem+'.csv')
  assert meta['exit']==0,(stem,'exit')
  all_frames=list(csv.DictReader(p.open()));begin,end=meta['window_s']
  if float(all_frames[-1]['wall_s'])<end or float(all_frames[0]['wall_s'])>begin:
   rows.append({**{k:meta[k] for k in ['mode','variant','pair','distribution','particles','window_s','binary_sha256']},'qualified_window':False,'reason':'profile clock does not cover complete fixed window','first_wall_s':float(all_frames[0]['wall_s']),'last_wall_s':float(all_frames[-1]['wall_s'])});continue
  frames=[f for f in all_frames if begin<=float(f['wall_s'])<end];assert len(frames)>2 and all(f['status']=='Running' for f in frames),(stem,'not running')
  t=[float(f['wall_s']) for f in frames];steps=[int(f['step']) for f in frames];assert all(b>=a for a,b in zip(steps,steps[1:]));span=t[-1]-t[0]
  row={k:meta[k] for k in ['mode','variant','pair','distribution','particles','window_s','binary_sha256']};row.update(qualified_window=True,frames=len(frames),span_s=span,host_present_calls_per_s=(len(frames)-1)/span,observed_accepted_step_advancement_per_s=(steps[-1]-steps[0])/span,consumed_observations_per_s=sum(a!=b for a,b in zip(steps,steps[1:]))/span,reused_frames=sum(a==b for a,b in zip(steps,steps[1:])),coalesced_observations=sum(max(0,b-a-1) for a,b in zip(steps,steps[1:])),frame_interval_ms=stats([(b-a)*1000 for a,b in zip(t,t[1:])]),host_ms={k:stats([float(f[k])*1000 for f in frames]) for k in ['redraw_s','prepare_s','upload_s','submit_s','acquire_s','present_s']},telemetry_unavailable_in_delivered_profile=['produced boundary timestamps','observation age','step-start to present','fallback per frame','surface skip count','fine CPU attribution'])
  rows.append(row)
(r/'ordinary-viewer-summary.json').write_text(json.dumps(rows,indent=2)+'\n')
pairs=[]
for mode in ['screen','screen-repair','final']:
 for d in ['normal','dense','sparse']:
  for n in [65536,262144,1048576,2097152,4194304]:
   rs=[x for x in rows if x['mode']==mode and x['distribution']==d and x['particles']==n and x['qualified_window']]
   if not rs:continue
   result={'mode':mode,'distribution':d,'particles':n,'pairs':[]}
   for pair in sorted({x['pair'] for x in rs}):
    sources={x['variant']:x for x in rs if x['pair']==pair};
    if set(sources)!={'control','candidate'}:continue
    c,t=[sources[v] for v in ['control','candidate']]
    result['pairs'].append({'pair':pair,'redraw_ratio':c['host_ms']['redraw_s']['p50']/t['host_ms']['redraw_s']['p50'],'prepare_ratio':c['host_ms']['prepare_s']['p50']/t['host_ms']['prepare_s']['p50'],'upload_ratio':c['host_ms']['upload_s']['p50']/t['host_ms']['upload_s']['p50'],'interval_ratio':c['frame_interval_ms']['p50']/t['frame_interval_ms']['p50'],'present_rate_ratio':t['host_present_calls_per_s']/c['host_present_calls_per_s'],'accepted_rate_ratio':t['observed_accepted_step_advancement_per_s']/c['observed_accepted_step_advancement_per_s'],'p95_interval_ratio':c['frame_interval_ms']['p95']/t['frame_interval_ms']['p95'],'p99_interval_ratio':c['frame_interval_ms']['p99']/t['frame_interval_ms']['p99']})
   if not result['pairs']:continue
   result['median_ratios']={k:statistics.median(p[k] for p in result['pairs']) for k in result['pairs'][0] if k!='pair'};pairs.append(result)
(r/'ordinary-viewer-pairs.json').write_text(json.dumps(pairs,indent=2)+'\n')
print('Audited ordinary windows',len(rows),'matched cases',len(pairs))
for p in pairs: print(p['mode'],p['distribution'],p['particles'],p['median_ratios'])
