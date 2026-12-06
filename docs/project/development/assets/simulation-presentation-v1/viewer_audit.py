"""Audit monotonic viewer/worker intervals; reject unvalidated epoch age estimates."""
from pathlib import Path
import csv,json,statistics
r=Path(__file__).resolve().parent
rows=[]
def quantiles(values):
 a=sorted(values)
 return {'p50':a[round((len(a)-1)*.5)],'p95':a[round((len(a)-1)*.95)],'p99':a[round((len(a)-1)*.99)],'worst':a[-1],'mean':statistics.mean(a)}
for folder in ['viewer-v2','viewer-pairs']:
 for p in sorted((r/folder).glob('*.csv')):
  if p.name.endswith('-accepted.csv'):continue
  samples=list(csv.DictReader(p.open()))
  if not samples or 'frame_epoch_ns' not in samples[0]:continue
  frames=[s for s in samples if 10<=float(s['wall_s'])<40 and s['status']=='Running']
  if len(frames)<2:
   rows.append({'trace':str(p.relative_to(r)),'qualified_window':False,'reason':'fewer than two running frames in fixed window'});continue
  publications=list(csv.DictReader(p.with_name(p.stem+'-accepted.csv').open()))
  by_step={int(x['step']):x for x in publications}
  seconds=float(frames[-1]['wall_s'])-float(frames[0]['wall_s'])
  steps=[int(x['step']) for x in frames]
  produced=[x for x in publications if steps[0]<int(x['step'])<=steps[-1]]
  ages=[(int(x['frame_epoch_ns'])-int(by_step[int(x['step'])]['published_epoch_ns']))/1e6 for x in frames if int(x['step']) in by_step]
  intervals=[(float(b['wall_s'])-float(a['wall_s']))*1000 for a,b in zip(frames,frames[1:])]
  row={'trace':str(p.relative_to(r)),'qualified_window':True,'samples':len(frames),'window_s':seconds,'present_calls_per_s':(len(frames)-1)/seconds,'accepted_state_progression_per_s':(steps[-1]-steps[0])/seconds,'publication_count_between_first_last_drawn_steps':len(produced),'accepted_boundary_rate_per_s':(steps[-1]-steps[0])/((int(by_step[steps[-1]]['accepted_wall_ns'])-int(by_step[steps[0]]['accepted_wall_ns']))/1e9),'consumed_unique_observations_per_s':sum(a!=b for a,b in zip(steps,steps[1:]))/seconds,'reused_frames':sum(a==b for a,b in zip(steps,steps[1:])),'coalesced_between_presented_steps':sum(max(0,b-a-1) for a,b in zip(steps,steps[1:])),'frame_interval_ms':quantiles(intervals),'invalid_epoch_age_ms':quantiles(ages),'age_status':'unqualified: publication timestamp follows mutex release and epochs were not validated against one common monotonic origin','worker_solver_ms':quantiles([float(x['solver_s'])*1000 for x in produced]),'worker_clone_ms':quantiles([float(x['snapshot_s'])*1000 for x in produced]),'cpu_ms':{key:quantiles([float(x[key])*1000 for x in frames]) for key in ['redraw_s','prepare_s','upload_s','submit_s','acquire_s','present_s']},'particle_payload_bytes_per_frame':sorted({int(x['particles'])*16 for x in frames}),'boundary':'CPU host present-call return; visible scanout and graphics GPU duration not measured'}
  if 'uploaded_bytes' in frames[0]:row['all_graphics_api_payload_bytes_per_frame']=quantiles([int(x['uploaded_bytes']) for x in frames])
  row['negative_epoch_age_samples']=sum(a<0 for a in ages)
  row['epoch_age_rejected']=True
  rows.append(row)
(r/'viewer-age-summary.json').write_text(json.dumps(rows,indent=2)+'\n')
print('Audited',len(rows),'publication-correlated viewer traces')
