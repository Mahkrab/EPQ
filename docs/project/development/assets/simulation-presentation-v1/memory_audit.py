"""Keep RSS, explicit allocation accounting and whole-device samples separate."""
from pathlib import Path
import json,re,csv,statistics
r=Path(__file__).resolve().parent
out=[]
for mode in ['solver','viewer']:
 for d in ['normal','dense','sparse']:
  for v in ['control','candidate']:
   stem=(r/'memory'/f'{d}-{v}') if mode=='solver' else (r/'viewer-v3-resource'/f'{d}-4194304-{v}')
   s=stem.with_suffix('.stderr').read_text()
   assert re.search(r'Exit status: 0',s)
   rss=int(re.search(r'Maximum resident set size \(kbytes\): (\d+)',s)[1])
   cpu=int(re.search(r'Percent of CPU this job got: (\d+)%',s)[1])
   rows=list(csv.reader(stem.with_suffix('.gpu.csv').open()))
   if mode=='viewer': rows=rows[1:]
   vals=[[float(re.search(r'[\d.]+',c)[0]) for c in row[1:]] for row in rows]
   x=dict(mode=mode,distribution=d,variant=v,rss_high_water_kib=rss,cpu_percent_process_lifetime=cpu,sampled_whole_device_peak_mib=max(x[0] for x in vals),samples=len(vals),requested_sample_interval_ms=20)
   if mode=='viewer':
    x.update(sampled_gpu_utilization_median_percent=statistics.median(t[1] for t in vals),sampled_memory_utilization_median_percent=statistics.median(t[2] for t in vals))
   out.append(x)
(r/'memory-summary.json').write_text(json.dumps(out,indent=2)+'\n')
print('12 RSS/CPU/whole-device sample sets audited; these are process-lifetime/sample observations, not exact device maxima')
