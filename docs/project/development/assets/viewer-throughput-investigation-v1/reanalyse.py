"""Independent analysis of retained observations; does not mutate prior evidence."""
from pathlib import Path
import csv,json,statistics as st
r=Path(__file__).resolve().parent;p=r.parent/'render-preparation-v1/recovery'
def load(path):return list(csv.DictReader(path.open()))
ordinary=[]
for pair in range(5):
 for v in ['control','candidate']:
  rows=load(p/'final'/f'normal-1048576-{pair}-{v}.csv');window=[x for x in rows if 10<=float(x['wall_s'])<40]
  out={'pair':pair,'variant':v}
  for label,arr in [('fixed_wall',window),('equal_steps',[x for x in rows if 200<=int(x['step'])<=600])]:
   a,b=arr[0],arr[-1];steps=int(b['step'])-int(a['step']);seconds=float(b['wall_s'])-float(a['wall_s']);solver=(float(b['solver_s'])-float(a['solver_s']))/steps;snapshot=(float(b['snapshot_s'])-float(a['snapshot_s']))/steps
   accepted=load(p/'final'/f'normal-1048576-{pair}-{v}-accepted.csv');times={int(x['step']):int(x['wall_ns'])/1e9 for x in accepted};exact_rate=400/(times[600]-times[200])
   out[label]={'first_step':int(a['step']),'last_step':int(b['step']),'observed_steps_per_s':steps/seconds,'cycle_ms':1000*seconds/steps,'worker_solver_ms':1000*solver,'worker_snapshot_ms':1000*snapshot,'unattributed_residual_ms':1000*(seconds/steps-solver-snapshot),'host_present_calls_per_s':(len(arr)-1)/seconds,'actual_accepted_rate_steps_200_to_600':exact_rate}
  ordinary.append(out)
common=[]
for v in ['control','candidate']:
 rows=load(p/'diagnostic'/f'normal-1048576-0-{v}-accepted.csv');rows=[x for x in rows if 200<=int(x['step'])<=600]
 frames=load(p/'diagnostic'/f'normal-1048576-0-{v}.csv');first=int(rows[0]['accepted_mono_ns']);last=int(rows[-1]['accepted_mono_ns']);frames=[x for x in frames if first<=int(x['frame_mono_ns'])<=last];span=(last-first)/1e9
 record={'variant':v,'steps':len(rows),'accepted_rate':400/span,'host_present_rate':len(frames)/span,'worker_ms':{k:{'mean':st.mean(float(x[k])*1000 for x in rows),'median':st.median(float(x[k])*1000 for x in rows),'over_1ms_count':sum(float(x[k])>.001 for x in rows)} for k in ['solver_s','snapshot_s','publication_s']},'graphics_per_second':{k:sum(float(x[k]) for x in frames)/span for k in ['centres_s','encoding_s','buffer_api_s','queue_s','redraw_s']},'api_payload_bytes_per_s':sum(int(x['uploaded_bytes']) for x in frames)/span}
 common.append(record)
resource=[]
for v in ['control','candidate']:
 rows=load(p/'resource'/f'normal-1048576-0-{v}.gpu.csv');gpu=[float(x[' utilization.gpu [%]'].split()[0]) for x in rows];resource.append({'variant':v,'whole_lifetime_gpu_util_mean':st.mean(gpu),'whole_lifetime_gpu_util_median':st.median(gpu),'scope':'whole device, includes setup and desktop; descriptive only'})
result={'ordinary':ordinary,'common_clock_equal_steps':common,'resource':resource,'notes':['Cumulative worker solver and snapshot intervals are serial on the same thread. Their average deltas can be compared with average worker cycle duration; medians of overlapping viewer/worker/GPU intervals cannot be added.','Ordinary residual includes publication, unrecorded work and observation-endpoint misalignment; it is not an exact mutex wait.','Equal accepted ranges use the same deterministic work progression rather than equal elapsed physical evolution. Actual accepted rates independently use worker acceptance timestamps.']}
rates=[]
for pair in range(5):
 c=next(x for x in ordinary if x['pair']==pair and x['variant']=='control')
 t=next(x for x in ordinary if x['pair']==pair and x['variant']=='candidate')
 rates.append(t['equal_steps']['actual_accepted_rate_steps_200_to_600']/c['equal_steps']['actual_accepted_rate_steps_200_to_600'])
result['equal_accepted_step_matched_rate_ratios']=rates
result['median_equal_step_rate_ratio']=st.median(rates)
result['ordinary_process_mean_intervals_ms']={v:{k:st.mean(x['fixed_wall'][k] for x in ordinary if x['variant']==v) for k in ['cycle_ms','worker_solver_ms','worker_snapshot_ms','unattributed_residual_ms']} for v in ['control','candidate']}
(r/'retained-trace-analysis.json').write_text(json.dumps(result,indent=2)+'\n')
for variant in ['control','candidate']:
 items=[x['fixed_wall'] for x in ordinary if x['variant']==variant];print(variant,{k:st.mean(x[k] for x in items) for k in items[0]})
for x in common:print(x)
