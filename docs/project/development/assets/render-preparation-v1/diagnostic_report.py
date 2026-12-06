"""Audit complete fixed windows and common-clock simulation-to-presentation intervals."""
from pathlib import Path
import csv,json,math,re,statistics
r=Path(__file__).resolve().parent

def quantile(a,p):
 a=sorted(a);index=(len(a)-1)*p;lo=math.floor(index);hi=math.ceil(index)
 return a[lo]+(a[hi]-a[lo])*(index-lo)
def stats(a):
 if not a:return None
 return dict(p50=quantile(a,.5),p95=quantile(a,.95),p99=quantile(a,.99),worst=max(a),mean=statistics.mean(a),samples=len(a))
def intervals(frames,key):return stats([float(x[key])*1000 for x in frames])
rows=[]
for mode in ['baseline','diagnostic','gpu','resource']:
 folder=r/mode
 for meta_path in sorted(folder.glob('*.command.json')):
  meta=json.loads(meta_path.read_text());stem=meta_path.name.removesuffix('.command.json')
  row={'case':stem,'mode':mode,'exit':meta['exit'],'quantile_method':'linear interpolation at (n-1)*p','qualified_window':False}
  path=folder/(stem+'.csv')
  if meta['exit'] or not path.exists() or not path.stat().st_size:
   row['reason']='process failed or no frame trace';rows.append(row);continue
  all_frames=list(csv.DictReader(path.open()));begin,end=meta['window_s']
  frames=[x for x in all_frames if begin<=float(x['wall_s'])<end]
  if len(frames)<2 or float(all_frames[-1]['wall_s'])<end or any(x['status']!='Running' for x in frames):
   row['reason']='fixed running window incomplete';rows.append(row);continue
  if {(int(x['frame_width']),int(x['frame_height'])) for x in frames}!={(960,540)}:raise ValueError((stem,'drawable changed'))
  publications=list(csv.DictReader((folder/(stem+'-accepted.csv')).open()))
  by_step={int(x['step']):x for x in publications}
  steps=[int(x['step']) for x in frames]
  if any(b<a for a,b in zip(steps,steps[1:])):raise ValueError('step order')
  first,last=[int(x['frame_mono_ns']) for x in [frames[0],frames[-1]]];seconds=(last-first)/1e9
  produced=[x for x in publications if first<int(x['published_mono_ns'])<=last]
  accepted=[x for x in publications if first<int(x['accepted_mono_ns'])<=last]
  ages=[];chains=[];handoff=[];accepted_pub=[];acquire_present=[]
  for f in frames:
   p=by_step[int(f['step'])]
   b,a,pub=[int(p[k]) for k in ['step_start_mono_ns','accepted_mono_ns','published_mono_ns']]
   acquired,queued=int(f['acquired_mono_ns']),int(f['frame_mono_ns'])
   if not 0<b<=a<=pub<=acquired<=queued:raise ValueError((stem,'non-monotonic chain',b,a,pub,acquired,queued))
   ages.append((queued-a)/1e6);chains.append((queued-b)/1e6);handoff.append((acquired-pub)/1e6);accepted_pub.append((pub-a)/1e6);acquire_present.append((queued-acquired)/1e6)
  cadence=[(int(b['frame_mono_ns'])-int(a['frame_mono_ns']))/1e6 for a,b in zip(frames,frames[1:])]
  gaps=[(int(b['frame_mono_ns'])-int(a['frame_mono_ns']))/1e6-float(b['redraw_s'])*1000 for a,b in zip(frames,frames[1:])]
  row.update(qualified_window=True,window_s=[begin,end],observed_span_s=seconds,frames=len(frames),accepted_steps_per_s=len(accepted)/seconds,produced_observations_per_s=len(produced)/seconds,consumed_observations_per_s=sum(a!=b for a,b in zip(steps,steps[1:]))/seconds,present_calls_per_s=(len(frames)-1)/seconds,simulated_seconds_per_wall_second=(float(frames[-1]['simulated_s'])-float(frames[0]['simulated_s']))/seconds,reused_frames=sum(a==b for a,b in zip(steps,steps[1:])),coalesced_observations=sum(max(0,b-a-1) for a,b in zip(steps,steps[1:])),surface_skips=int(frames[-1]['skipped_surfaces'])-int(frames[0]['skipped_surfaces']),frame_interval_ms=stats(cadence),between_redraw_ms=stats(gaps),accepted_state_age_at_present_return_ms=stats(ages),step_start_to_present_return_ms=stats(chains),acceptance_to_publication_ms=stats(accepted_pub),publication_to_acquisition_ms=stats(handoff),acquisition_to_present_return_ms=stats(acquire_present),worker_solver_ms=stats([float(x['solver_s'])*1000 for x in produced]),worker_clone_ms=stats([float(x['snapshot_s'])*1000 for x in produced]),worker_publication_ms=stats([float(x['publication_s'])*1000 for x in produced]),host_ms={k:intervals(frames,k) for k in ['redraw_s','prepare_s','upload_s','submit_s','acquire_s','present_s','centres_s','boundaries_s','uniform_s','encoding_s','buffer_api_s','observe_s','overlay_s','check_s','queue_s']},graphics_api_payload_bytes=stats([int(x['uploaded_bytes']) for x in frames]),vertex_buffer_creations=sorted({int(x['vertex_buffer_creations']) for x in frames}),vertex_buffer_capacity_bytes=stats([int(x['vertex_buffer_capacity_bytes']) for x in frames]),indexed_fallback_frames=sum(x['used_impostor']!='true' for x in frames),scale_factors=sorted({float(x['scale_factor']) for x in frames}))
  if mode=='gpu':
   row['graphics_timestamp_scene_ms']=stats([float(x['gpu_scene_s'])*1000 for x in frames]);row['graphics_timestamp_overlay_ms']=stats([float(x['gpu_overlay_s'])*1000 for x in frames])
  stderr=(folder/(stem+'.stderr')).read_text()
  match=re.search(r'Maximum resident set size \(kbytes\):\s*(\d+)',stderr)
  if match:row['process_rss_high_water_kib']=int(match[1])
  row['present_boundary']='successful host present-call return; visible scanout is not measured'
  rows.append(row)
(r/'diagnostic-viewer-summary.json').write_text(json.dumps(rows,indent=2)+'\n')
print('Audited',len(rows),'viewer runs;',sum(x['qualified_window'] for x in rows),'complete fixed windows')
