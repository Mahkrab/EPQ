"""CUDA GPU timestamps and Driver spans, independently of ordinary timing."""
from pathlib import Path
import sqlite3,json,csv,statistics as st,bisect,datetime,math
r=Path(__file__).resolve().parent

def phase(step,order):return ((step-200)//50%4 in [1,2])^bool(order)
def stats(xs):
 a=sorted(xs)
 if not a:return None
 def q(p):v=(len(a)-1)*p;l=math.floor(v);h=math.ceil(v);return a[l]+(a[h]-a[l])*(v-l)
 return {'mean':st.mean(a),'p50':q(.5),'p95':q(.95),'p99':q(.99),'min':min(a),'max':max(a),'n':len(a)}
result=[]
for mode in ['rate','draw']:
 for file in sorted((r/('crossover-'+mode+'-profile')).glob('*.sqlite')):
  c=sqlite3.connect(file);c.row_factory=sqlite3.Row;meta=json.loads(file.with_suffix('.command.json').read_text());order=meta['order']
  kernels=[dict(x) for x in c.execute('select start,end,correlationId from CUPTI_ACTIVITY_KIND_KERNEL order by start')];assert len(kernels)==650*64,(file,len(kernels))
  apis=[dict(x) for x in c.execute('select r.start,r.end,r.correlationId,s.value as name from CUPTI_ACTIVITY_KIND_RUNTIME r join StringIds s on s.id=r.nameId order by r.start')]
  launches={x['correlationId']:x for x in apis if x['name']=='cuLaunchKernel'};assert len(launches)==len(kernels)
  for i,k in enumerate(kernels):k['step']=i//64+1;k['launch']=launches[k['correlationId']]
  assert all(a['launch']['start']<b['launch']['start'] for a,b in zip(kernels,kernels[1:])),file
  launch_times=[x['launch']['start'] for x in kernels]
  bystep={i:[] for i in range(1,651)}
  for k in kernels:bystep[k['step']].append(k)
  syncs={i:[] for i in range(1,651)}
  for api in apis:
   if api['name']=='cuStreamSynchronize':
    idx=bisect.bisect_right(launch_times,api['start'])-1;assert idx>=0
    k=kernels[idx];api['last_kernel_end']=k['end'];syncs[k['step']].append(api)
  assert all(len(x)==21 for x in syncs.values()),(file,[(s,len(x)) for s,x in syncs.items() if len(x)!=21][:4])
  selected=[]
  for interval in range(200,500):
   if interval%50<5:continue
   step=interval+1;ks=bystep[step];ss=syncs[step];prev=kernels[(step-1)*64-1]['end'] if step>1 else 0
   eligible=[]
   for k in ks:eligible.append(max(0,k['start']-max(k['launch']['end'],prev))/1e6);prev=k['end']
   selected.append({'interval':interval,'phase':'B' if phase(interval,order) else 'A','gpu_kernel_ms':sum(k['end']-k['start'] for k in ks)/1e6,'driver_sync_ms':sum(a['end']-a['start'] for a in ss)/1e6,'signed_post_last_kernel_sync_tail_ms':sum(a['end']-max(a['start'],a['last_kernel_end']) for a in ss)/1e6,'eligible_start_delay_ms':sum(eligible),'launch_api_ms':sum(k['launch']['end']-k['launch']['start'] for k in ks)/1e6,'kernel_launch_to_start_us':[(k['start']-k['launch']['end'])/1000 for k in ks],'sync_tail_us':[(a['end']-max(a['start'],a['last_kernel_end']))/1000 for a in ss],'gpu_start_ns':ks[0]['start'],'gpu_end_ns':ks[-1]['end']})
  epoch=c.execute('select utcEpochNs from TARGET_INFO_SESSION_START_TIME').fetchone()[0];gpu=list(csv.DictReader(file.with_suffix('.gpu.csv').open()));clock_rows=[]
  for x in gpu:
   timestamp=datetime.datetime.strptime(x['timestamp'],'%Y/%m/%d %H:%M:%S.%f').replace(tzinfo=datetime.timezone.utc).timestamp()*1e9-epoch
   # Only samples within one of the already washed-out CUDA step intervals.
   match=next((s for s in selected if s['gpu_start_ns']<=timestamp<=s['gpu_end_ns']),None)
   if match:
    data={'phase':match['phase']}
    for key,value in x.items():
     if key=='timestamp':continue
     try:data[key.strip()]=float(value.strip().split()[0])
     except ValueError:data[key.strip()]=value.strip()
    clock_rows.append(data)
  row={'mode':mode,'run':meta['run'],'order':order,'file':str(file.relative_to(r)),'gpu_kernels':len(kernels),'sync_calls':sum(len(x) for x in syncs.values()),'phases':{},'clock_rows':clock_rows,'per_step':selected}
  for ph in ['A','B']:
   z=[s for s in selected if s['phase']==ph];row['phases'][ph]={k:stats([s[k] for s in z]) for k in ['gpu_kernel_ms','driver_sync_ms','signed_post_last_kernel_sync_tail_ms','eligible_start_delay_ms','launch_api_ms']};row['phases'][ph]['launch_to_start_us']=stats([v for s in z for v in s['kernel_launch_to_start_us']]);row['phases'][ph]['sync_tail_us']=stats([v for s in z for v in s['sync_tail_us']]);row['phases'][ph]['clock_summary']={k:stats([x[k] for x in clock_rows if x['phase']==ph and isinstance(x.get(k),float)]) for k in ['clocks.current.sm [MHz]','clocks.current.memory [MHz]','power.draw [W]','temperature.gpu']}
  result.append(row)
  print(mode,meta['run'],[(ph,{k:round(row['phases'][ph][k]['mean'],4) for k in ['gpu_kernel_ms','driver_sync_ms','signed_post_last_kernel_sync_tail_ms','eligible_start_delay_ms','launch_api_ms']}) for ph in ['A','B']])
(r/'cuda-timeline-summary.json').write_text(json.dumps({'processes':result,'notes':['Nsight profiling and1Hz sampling are separate from ordinary qualification.','GPU kernel start/end intervals can include preemption; they are not pure active-SM time.','Launch-to-start includes own-stream dependencies. Eligible delay removes previous CUDA kernel dependence and measures a lower bound after host launch API return.','Sync tail is signed time after last recorded CUDA kernel, not proof that every device fence/coherence operation has completed. Small negative values show cross-domain timestamp calibration limits.','Clock samples use the exported UTC session origin and the same washed-out CUDA step ranges;1Hz samples can miss transients.']},indent=2)+'\n')
