"""Audit current source solver observations and summarise disjoint measurement modes."""
from pathlib import Path
import json,statistics,re,collections,csv,sys
r=Path(__file__).resolve().parent
rows=[]
for d in ['normal','dense','sparse']:
 for n in [65536,262144,1048576,2097152,4194304]:
  records=[json.loads((r/(v+'-solver')/f'{d}-{n}.stdout').read_text()) for v in ['control','profile']]
  c,p=records
  wall=json.loads((r/'stage-wall'/f'{d}-{n}.stdout').read_text())
  if wall['accepted_state_sha256']!=c['accepted_state_sha256'] or wall['diagnostics_sha256']!=c['diagnostics_sha256']:raise ValueError('stage wall hash mismatch')
  for key in ['accepted_state_sha256','diagnostics_sha256']:
   if c[key]!=p[key]:raise ValueError((d,n,key))
  if len(c['steps_s'])!=12 or c['warmup_steps']!=5:raise ValueError('protocol')
  stages={k:statistics.median(s[k] for s in p['stage_times'])*1000 for k in p['stage_times'][0]}
  residual=[t-sum(s.values()) for t,s in zip(p['steps_s'],p['stage_times'])]
  if min(residual)<-1e-6:raise ValueError('invalid contiguous stage clocks')
  ops=collections.defaultdict(list)
  for op,grid,block,ms,api,result in re.findall(r'DEVICE op=(\d+) grid=(\d+) block=(\d+) ms=([\d.e+-]+) api_ns=(\d+) result=(\d+)',(r/'profile-solver'/f'{d}-{n}.stderr').read_text()):
   if result!='0':raise ValueError('event timing failed')
   ops[int(op)].append((int(grid),int(block),float(ms),int(api)))
  # Whole trace includes 5 warmups and 12 measured steps. Discard first five
  # occurrences per once-per-step operation; eight times that for iteration ops.
  device={}
  for op,values in ops.items():
   per_step=8 if op in [5,6,7,8,9,10] else (len(values)//17 if op==20 else 1)
   if len(values)!=17*per_step:raise ValueError((d,n,op,len(values)))
   values=values[5*per_step:]
   device[op]={'launches_per_step':per_step,'grid':sorted({v[0] for v in values}),'block':sorted({v[1] for v in values}),'median_device_ms':statistics.median(v[2] for v in values),'aggregate_device_ms_per_step':sum(v[2] for v in values)/12,'median_launch_api_us':statistics.median(v[3] for v in values)/1000}
  rows.append({'distribution':d,'particles':n,'ordinary_process_median_ms':statistics.median(c['steps_s'])*1000,'profile_process_median_ms':statistics.median(p['steps_s'])*1000,'profile_stages_ms':stages,'coordinator_only_stages_ms':{k:statistics.median(s[k] for s in wall['stage_times'])*1000 for k in wall['stage_times'][0]},'device':device,'exact_hashes_match':True})
(r/'baseline-summary.json').write_text(json.dumps(rows,indent=2)+'\n')
if '--solver-only' in sys.argv:
 print('Audited',len(rows),'ordinary/event/coordinator solver cases; exact final hashes match')
 raise SystemExit(0)
view=[]
for p in sorted(r.glob('viewer-*/*.csv')):
 if p.name.endswith('-accepted.csv'):continue
 samples=list(csv.DictReader(p.open()))
 if not samples:continue
 samples=[s for s in samples if 10<=float(s['wall_s'])<40 and s['status']=='Running']
 if len(samples)<2:continue
 def q(key):
  a=sorted(float(s[key])*1000 for s in samples)
  return {str(q):a[round((len(a)-1)*q)] for q in [.5,.95,.99,1]}
 seconds=float(samples[-1]['wall_s'])-float(samples[0]['wall_s'])
 steps=[int(s['step']) for s in samples]
 view.append({'trace':str(p.relative_to(r)),'samples':len(samples),'window_s':seconds,'displayed_fps':(len(samples)-1)/seconds,'accepted_steps_per_s':(steps[-1]-steps[0])/seconds,'observed_transitions':sum(a!=b for a,b in zip(steps,steps[1:])),'reused_observation_frames':sum(a==b for a,b in zip(steps,steps[1:])),'coalesced_steps':sum(max(0,b-a-1) for a,b in zip(steps,steps[1:])),'clone_ms_per_produced_step':(float(samples[-1]['snapshot_s'])-float(samples[0]['snapshot_s']))/(steps[-1]-steps[0])*1000,'host_ms':{key:q(key) for key in ['redraw_s','prepare_s','upload_s','submit_s','acquire_s','present_s']}})
(r/'viewer-summary.json').write_text(json.dumps(view,indent=2)+'\n')
print('Audited',len(rows),'solver cases;',len(view),'viewer traces')
