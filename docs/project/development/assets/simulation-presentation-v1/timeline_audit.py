"""Map ordinary Nsight launches to the independently event-profiled launch sequence."""
from pathlib import Path
import sqlite3,re,json,collections,statistics,sys
r=Path(__file__).resolve().parent
out={}
distributions=['normal','dense'] + (['candidate-normal','candidate-dense'] if '--candidate' in sys.argv else [])
for distribution in distributions:
 path=r/'timelines'/f'{distribution}.sqlite'
 c=sqlite3.connect(f'file:{path}?mode=ro',uri=True);c.row_factory=sqlite3.Row
 kernels=[dict(x) for x in c.execute('select * from CUPTI_ACTIVITY_KIND_KERNEL order by start')]
 apis={x['correlationId']:dict(x) for x in c.execute('select * from CUPTI_ACTIVITY_KIND_RUNTIME')}
 strings=dict(c.execute('select id,value from StringIds'))
 event_path=(r/'candidate-attribution'/(distribution.removeprefix('candidate-')+'.stderr')) if distribution.startswith('candidate-') else (r/'profile-solver'/f'{distribution}-4194304.stderr')
 seq=[int(x) for x in re.findall(r'DEVICE op=(\d+)',event_path.read_text())]
 if len(seq)!=len(kernels) or len(seq)%17:raise ValueError('launch correspondence')
 count=len(seq)//17
 for step in range(17):
  if seq[step*count:(step+1)*count]!=seq[:count]:raise ValueError('changing launch sequence')
 groups=collections.defaultdict(list)
 for op,k in list(zip(seq,kernels))[5*count:]:
  api=apis[k['correlationId']]
  groups[op].append({'device_ms':(k['end']-k['start'])/1e6,'api_us':(api['end']-api['start'])/1e3,'post_api_queue_us':max(0,k['start']-api['end'])/1e3,'registers':k['registersPerThread'],'shared':k['staticSharedMemory']+k['dynamicSharedMemory'],'local_per_thread':k['localMemoryPerThread'],'name':strings[k['shortName']]})
 summary={}
 for op,g in groups.items():
  summary[op]={'launches_per_step':len(g)/12,'name':g[0]['name'],'median_device_ms':statistics.median(x['device_ms'] for x in g),'aggregate_device_ms_per_step':sum(x['device_ms'] for x in g)/12,'median_launch_api_us':statistics.median(x['api_us'] for x in g),'median_post_api_queue_us':statistics.median(x['post_api_queue_us'] for x in g),'registers':sorted({x['registers'] for x in g}),'shared_bytes':sorted({x['shared'] for x in g}),'local_bytes_per_thread':sorted({x['local_per_thread'] for x in g})}
 benchmark=next(json.loads(line) for line in (r/'timelines'/f'{distribution}.stdout').read_text().splitlines() if line.startswith('{'))
 windows=[]
 if len({k['streamId'] for k in kernels})!=1:raise ValueError('multiple streams need interval union')
 for step in range(5,17):
  ks=kernels[step*count:(step+1)*count]
  busy=sum(k['end']-k['start'] for k in ks)/1e6
  span=(ks[-1]['end']-ks[0]['start'])/1e6
  target=sum(k['end']-k['start'] for op,k in zip(seq[step*count:(step+1)*count],ks) if op==12)/1e6
  wall=benchmark['steps_s'][step-5]*1000
  windows.append({'complete_step_wall_ms':wall,'fill_device_ms':target,'fill_fraction_of_step_wall':target/wall,'fill_removal_speedup_ceiling':wall/(wall-target),'kernel_busy_ms':busy,'first_to_last_kernel_ms':span,'uncovered_gaps_ms':span-busy})
 out[distribution]={'operations':summary,'step_kernel_windows':windows,'boundary':'first through last kernel only; excludes final D2H, host validation, packing and inter-step work; queue/API intervals overlap device intervals'}
(r/'timeline-summary.json').write_text(json.dumps(out,indent=2)+'\n')
print('Audited ordinary timeline launch correspondence for normal and dense')
