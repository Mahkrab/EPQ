from pathlib import Path
import json,csv,statistics,sys
r=Path(__file__).resolve().parent;mode=sys.argv[1] if len(sys.argv)>1 else 'screen'
metadata=[(p,json.loads(p.read_text())) for p in (r/mode).glob('*.command.json')];groups={}
for p,m in metadata:groups.setdefault((m['distribution'],m['particles'],m['pair']),{})[m['variant']]=(p,m)
for key,group in sorted(groups.items(),key=lambda x:(x[0][0],x[0][1],x[0][2])):
 if set(group)!= {'control','candidate'}:continue
 values={}
 for v,(p,m) in group.items():
  assert m['exit']==0,(p,m['exit']);frames=[f for f in csv.DictReader(p.with_name(p.name.replace('.command.json','.csv')).open()) if m['window_s'][0]<=float(f['wall_s'])<m['window_s'][1]]
  span=float(frames[-1]['wall_s'])-float(frames[0]['wall_s']);values[v]={'redraw_ms':statistics.median(float(f['redraw_s'])*1000 for f in frames),'host_present_per_s':(len(frames)-1)/span,'observed_accepted_steps_per_s':(int(frames[-1]['step'])-int(frames[0]['step']))/span}
 print(key,json.dumps(values),flush=True)
print('completed_processes',len(metadata),flush=True)
