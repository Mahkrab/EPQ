from pathlib import Path
import json,csv,statistics as st,math
r=Path(__file__).resolve().parent
def load(p):return list(csv.DictReader(p.open()))
def phase(step,order):return (int((step-200)//50)%4 in [1,2])^bool(order)
def stats(xs):
 a=sorted(xs)
 if not a:return None
 def q(p):x=(len(a)-1)*p;l=math.floor(x);h=math.ceil(x);return a[l]+(a[h]-a[l])*(x-l)
 return {'mean':st.mean(a),'p50':q(.5),'p95':q(.95),'p99':q(.99),'worst':max(a),'n':len(a)}
rows=[];summaries=[]
for mode in ['rate','draw','lifetime']:
 all_runs=[]
 for meta in sorted((r/('crossover-'+mode)).glob('*.command.json')):
  m=json.loads(meta.read_text());stem=meta.name.removesuffix('.command.json');accepted=load(meta.parent/(stem+'-accepted.csv'));t={int(x['step']):int(x['wall_ns'])/1e9 for x in accepted};assert max(t)==650
  frames=load(meta.parent/(stem+'.csv'));state=(meta.parent/(stem+'-state.csv')).read_text().strip();assert state.startswith('650,')
  per_step={i:(t[i+1]-t[i])*1000 for i in range(200,500) if i%50>=5}
  row={'mode':mode,'run':m['run'],'order':m['order'],'state':state,'intervals_ms':per_step,'phases':{},'blocks':[]}
  for b in [False,True]:
   a=[v for i,v in per_step.items() if phase(i,m['order'])==b];f=[x for x in frames if 200<=int(x['step'])<500 and int(x['step'])%50>=5 and phase(int(x['step']),m['order'])==b]
   # Disjoint phase blocks need their own time spans; never divide total frames
   # by the entire A/B observation span including intervening opposite phases.
   counts=0;seconds=0;cadence=[];reused=0;consumed=0;coalesced=0
   for k in range(6):
    ff=[x for x in f if 200+50*k<=int(x['step'])<250+50*k]
    if len(ff)>1:
     counts+=len(ff)-1;seconds+=float(ff[-1]['wall_s'])-float(ff[0]['wall_s']);cadence.extend((float(b['wall_s'])-float(a['wall_s']))*1000 for a,b in zip(ff,ff[1:]));reused+=sum(a['step']==b['step'] for a,b in zip(ff,ff[1:]));consumed+=sum(a['step']!=b['step'] for a,b in zip(ff,ff[1:]));coalesced+=sum(max(0,int(b['step'])-int(a['step'])-1) for a,b in zip(ff,ff[1:]))
   row['phases']['B' if b else 'A']={'accepted_interval_ms':stats(a),'accepted_steps_per_s':1000/st.mean(a),'host_presents_per_s':counts/seconds,'frames':len(f),'frame_return_ms':stats(cadence),'reused_frames':reused,'consumed_observations_per_s':consumed/seconds,'coalesced_observations':coalesced,'surface_acquire_ms':stats([float(x['acquire_s'])*1000 for x in f]),'host_present_call_ms':stats([float(x['present_s'])*1000 for x in f]),'redraw_ms':stats([float(x['redraw_s'])*1000 for x in f]),'centre_payload_bytes_per_frame':16777216}
  for k in range(6):
   a=[v for i,v in per_step.items() if 200+50*k<=i<250+50*k];row['blocks'].append({'steps':[205+50*k,250+50*k],'phase':'B' if phase(205+50*k,m['order']) else 'A','accepted_interval_ms':stats(a),'accepted_steps_per_s':1000/st.mean(a)})
  rows.append(row);all_runs.append(row)
 if not all_runs:continue
 contrasts=[]
 for run0,run1 in [(0,1),(2,3)]:
  a=next((x for x in all_runs if x['run']==run0),None);b=next((x for x in all_runs if x['run']==run1),None)
  if not a or not b:continue
  diffs=[]
  for i,v in a['intervals_ms'].items():
   av,bv=v,b['intervals_ms'][i]
   # Same accepted step, B minus A. Complementary order cancels a fixed
   # between-process offset when equally weighted over the balanced phases.
   diffs.append(av-bv if phase(i,a['order']) else bv-av)
  contrasts.append({'runs':[run0,run1],'B_minus_A_cycle_ms':st.mean(diffs),'same_step_intervals':len(diffs)})
 summaries.append({'mode':mode,'processes':len(all_runs),'paired_same_step_contrasts':contrasts,'mean_within_process_B_minus_A_ms':st.mean(x['phases']['B']['accepted_interval_ms']['mean']-x['phases']['A']['accepted_interval_ms']['mean'] for x in all_runs),'per_process_B_over_A_accepted_rates':[x['phases']['B']['accepted_steps_per_s']/x['phases']['A']['accepted_steps_per_s'] for x in all_runs],'all_state_hashes_exact':len({x['state'] for x in all_runs})==1})
(r/'crossover-process-summary.json').write_text(json.dumps(rows,indent=2)+'\n');(r/'crossover-comparison.json').write_text(json.dumps(summaries,indent=2)+'\n')
for x in rows:print(x['mode'],x['run'],'order',x['order'],[(p,round(a['accepted_steps_per_s'],4),round(a['host_presents_per_s'],3)) for p,a in x['phases'].items()])
for x in summaries:print('CONTRAST',x)
