"""Removal bounds from intervals within the SAME observations, not summed medians."""
from pathlib import Path
import json,statistics,csv,sqlite3
r=Path(__file__).resolve().parent;out={}
def summarize(a):
 assert a and all(0<=cost<wall for wall,cost in a)
 return dict(median_fraction=statistics.median(c/t for t,c in a),median_removal_speedup_ceiling=statistics.median(t/(t-c) for t,c in a),observations=len(a))
for d in ['normal','dense']:
 st=json.loads((r/f'stage-wall/{d}-4194304.stdout').read_text());o={}
 for stage in st['stage_times'][0]:o[stage]=summarize([(t,s[stage]) for t,s in zip(st['steps_s'],st['stage_times'])])
 c=sqlite3.connect(f'file:{r}/timelines/{d}.sqlite?mode=ro',uri=True);c.row_factory=sqlite3.Row
 ks=[dict(x) for x in c.execute('select * from CUPTI_ACTIVITY_KIND_KERNEL order by start')]
 t=next(json.loads(line) for line in (r/f'timelines/{d}.stdout').read_text().splitlines() if line.startswith('{'))
 # The full 64-launch sequence is independently validated by timeline_audit.
 import re
 ops=[int(x) for x in re.findall(r'DEVICE op=(\d+)',(r/f'profile-solver/{d}-4194304.stderr').read_text())]
 for name,selected in [('count',[4]),('fill',[12]),('row_sort',[18]),('compact_grid',[27,28,29,30,31,32]),('prefix_and_tile',[21,22,23,25])]:
  a=[]
  for i in range(5,17):
   cost=sum((k['end']-k['start'])/1e9 for op,k in zip(ops[i*64:(i+1)*64],ks[i*64:(i+1)*64]) if op in selected)
   a.append((t['steps_s'][i-5],cost))
  o[name]=summarize(a)
 out[d]=o
# A CPU-thread removal bound, not a prediction of FPS or combined pipeline gain.
frames=list(csv.DictReader((r/'viewer-v3-comparison/normal-4194304-control.csv').open()))
inside=[(p,s) for p,s in zip(frames,frames[1:]) if 15<=float(s['wall_s'])<80]
o={}
for key in ['centres_s','encoding_s','buffer_api_s','present_s','acquire_s','overlay_s']:
 o[key]=summarize([((int(s['frame_mono_ns'])-int(p['frame_mono_ns']))/1e9,float(s[key])) for p,s in inside])
steps=list(csv.DictReader((r/'viewer-v3-comparison/normal-4194304-control-accepted.csv').open()))
a=[]
for s in steps:
 if not 15e9<=int(s['accepted_mono_ns'])<80e9:continue
 a.append(((int(s['published_mono_ns'])-int(s['step_start_mono_ns']))/1e9,float(s['snapshot_s'])))
o['worker_clone_in_step_start_to_publication']=summarize(a)
out['normal-4M-viewer-host-interval-bounds']=o
out['limitations']='Same-observation perfect removal bounds only; no dependency, overlap or workload changes assumed. Viewer thread/worker bounds do not establish a combined FPS bound; visible scanout remains unmeasured.'
(r/'ceiling-summary.json').write_text(json.dumps(out,indent=2)+'\n')
print('Same-observation CUDA/stage/host interval removal bounds audited')
