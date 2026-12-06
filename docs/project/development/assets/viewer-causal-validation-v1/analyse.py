"""Regenerate process summaries from closed raw viewer/worker traces."""
from pathlib import Path
import json,csv,statistics as st,math
r=Path(__file__).resolve().parent
def load(p):return list(csv.DictReader(p.open()))
def stats(xs):
 if not xs:return None
 a=sorted(xs)
 def q(p):
  x=(len(a)-1)*p;l=math.floor(x);h=math.ceil(x);return a[l]+(a[h]-a[l])*(x-l)
 return {'mean':st.mean(a),'p50':q(.5),'p95':q(.95),'p99':q(.99),'worst':max(a),'samples':len(a)}
records=[]
for mode in ['ordinary','profiled','screen','confirm','minimal-screen','minimal-confirm','minimal-mechanism']:
 for meta in sorted((r/mode).glob('*.command.json')):
  x=json.loads(meta.read_text());stem=meta.name.removesuffix('.command.json');x['qualified']=False
  if x['exit']!=0:records.append(x);continue
  accepted=load(r/mode/(stem+'-accepted.csv'));clock_key='accepted_mono_ns' if 'accepted_mono_ns' in accepted[0] else 'wall_ns';step_times={int(z['step']):int(z[clock_key])/1e9 for z in accepted};x['equal_steps_200_500_per_s']=300/(step_times[500]-step_times[200]) if 500 in step_times else None;aw=[(n,t) for n,t in step_times.items() if 10<=t<40];x['worker_clock_accepted_steps_per_s']=(aw[-1][0]-aw[0][0])/(aw[-1][1]-aw[0][1]);frames=load(r/mode/(stem+'.csv')) if (r/mode/(stem+'.csv')).exists() else None
  if not frames:
   times={int(a['step']):int(a['wall_ns'])/1e9 for a in accepted};window=[(s,t) for s,t in times.items() if 10<=t<40]
   x['qualified']=max(times.values())>=40 and len(window)>2
   x['accepted_steps_per_s']=(window[-1][0]-window[0][0])/(window[-1][1]-window[0][1]);x['exact_steps_200_600_per_s']=400/(times[600]-times[200]) if 600 in times else None;x['window_clock']='worker acceptance trace origin';x['host_present_calls_per_s']=None
  else:
   all_frames=frames;frames=[a for a in all_frames if 10<=float(a['wall_s'])<40];x['qualified']=float(all_frames[-1]['wall_s'])>=40 and len(frames)>2 and all(a['status']=='Running' for a in frames)
   assert {(int(a.get('frame_width',960)),int(a.get('frame_height',540))) for a in frames}=={(960,540)}
   if 'frame_mono_ns' in frames[0]:
    first,last=int(frames[0]['frame_mono_ns']),int(frames[-1]['frame_mono_ns']);seconds=(last-first)/1e9;accepted_window=[a for a in accepted if first<int(a['accepted_mono_ns'])<=last];produced=[a for a in accepted if first<int(a['published_mono_ns'])<=last];x['accepted_steps_per_s']=len(accepted_window)/seconds;x['produced_observations_per_s']=len(produced)/seconds
    by_step={int(a['step']):a for a in accepted};x['accepted_age_ms']=stats([(int(a['frame_mono_ns'])-int(by_step[int(a['step'])]['accepted_mono_ns']))/1e6 for a in frames]);x['step_start_to_present_ms']=stats([(int(a['frame_mono_ns'])-int(by_step[int(a['step'])]['step_start_mono_ns']))/1e6 for a in frames]);x['exact_steps_200_600_per_s']=400/((int(by_step[600]['accepted_mono_ns'])-int(by_step[200]['accepted_mono_ns']))/1e9) if 600 in by_step else None;x['indexed_fallback_frames']=sum(a['used_impostor']!='true' for a in frames);x['payload_bytes_per_s']=sum(int(a['uploaded_bytes']) for a in frames)/seconds
   else:
    seconds=float(frames[-1]['wall_s'])-float(frames[0]['wall_s']);x['accepted_steps_per_s']=(int(frames[-1]['step'])-int(frames[0]['step']))/seconds;times={int(a['step']):int(a['wall_ns'])/1e9 for a in accepted};x['exact_steps_200_600_per_s']=400/(times[600]-times[200]) if 600 in times else None
   x['host_present_calls_per_s']=(len(frames)-1)/seconds;x['frame_interval_ms']=stats([(float(b['wall_s'])-float(a['wall_s']))*1000 for a,b in zip(frames,frames[1:])]);x['redraw_ms']=stats([float(a['redraw_s'])*1000 for a in frames]);x['consumed_observations_per_s']=sum(a['step']!=b['step'] for a,b in zip(frames,frames[1:]))/seconds;x['reused_frames']=sum(a['step']==b['step'] for a,b in zip(frames,frames[1:]));x['coalesced_observations']=sum(max(0,int(b['step'])-int(a['step'])-1) for a,b in zip(frames,frames[1:]))
   if (r/mode/(stem+'-worker.csv')).exists():
    worker=load(r/mode/(stem+'-worker.csv'));equal=[a for a in worker if 200<=float(a['step'])<=500];assert len(equal)==301,(mode,stem,len(equal));x['worker_equal_steps_200_500']={k:stats([float(a[k])*(1000 if 'wall' in k or 'cpu' in k or k in ['lock_wait','publication_body','validation','prediction','neighbours','jacobi','projection','acceptance'] else 1) for a in equal]) for k in equal[0] if k not in ['step','reserved0','reserved1']};x['worker_owner_counts']={str(i):sum(float(a['old_arc_count'])==i for a in equal) for i in [1,2,3,4]}
  records.append(x)
(r/'process-summary.json').write_text(json.dumps(records,indent=2)+'\n')
ordinary=[x for x in records if x['mode']=='ordinary'];paired=[]
for pair in sorted({x['pair'] for x in ordinary}):
 c=next(x for x in ordinary if x['pair']==pair and x['condition']=='C');t=next(x for x in ordinary if x['pair']==pair and x['condition']=='T');paired.append({'pair':pair,'fixed_wall_T_over_C':t['worker_clock_accepted_steps_per_s']/c['worker_clock_accepted_steps_per_s'],'equal_200_500_T_over_C':t['equal_steps_200_500_per_s']/c['equal_steps_200_500_per_s'],'equal_200_600_T_over_C':t['exact_steps_200_600_per_s']/c['exact_steps_200_600_per_s'] if t['exact_steps_200_600_per_s'] else None})
(r/'ordinary-comparison.json').write_text(json.dumps({'prespecified_pairs':paired[:3],'later_crosscheck_pairs':paired[3:],'prespecified_median_fixed_wall':st.median(x['fixed_wall_T_over_C'] for x in paired[:3]),'prespecified_median_equal_200_600':st.median(x['equal_200_600_T_over_C'] for x in paired[:3]),'all_pairs_median_fixed_wall':st.median(x['fixed_wall_T_over_C'] for x in paired)},indent=2)+'\n')
rows=[x for x in records if x['mode']=='minimal-mechanism'];comparisons=[]
for pair in range(3):
 c=next(x for x in rows if x['pair']==pair and x['condition']=='T-cap');t=next(x for x in rows if x['pair']==pair and x['condition']=='T-cap-no-particles');comparisons.append({'pair':pair,'no_particles_over_full_equal_rate':t['equal_steps_200_500_per_s']/c['equal_steps_200_500_per_s'],'present_ratio':t['host_present_calls_per_s']/c['host_present_calls_per_s']})
(r/'matched-draw-independent-comparison.json').write_text(json.dumps(comparisons,indent=2)+'\n')
for x in records:print(x['mode'],x['pair'],x['condition'],x['qualified'],'accepted',round(x.get('accepted_steps_per_s',0),4),'equal',round(x.get('exact_steps_200_600_per_s') or 0,4),'present',round(x.get('host_present_calls_per_s') or 0,4))
