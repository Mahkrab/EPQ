from pathlib import Path
import json,re,statistics,csv
r=Path(__file__).resolve().parent;rows=[]
for meta_path in sorted((r/'resource').glob('*.command.json')):
 meta=json.loads(meta_path.read_text());stem=meta_path.name.removesuffix('.command.json');assert meta['exit']==0
 text=(meta_path.with_name(stem+'.stderr')).read_text();events=[json.loads(line.removeprefix('ALLOC_FRAME ')) for line in text.splitlines() if line.startswith('ALLOC_FRAME ')]
 frames=[x for x in events if x['particles']==meta['particles']];assert frames
 assert all(not x['truncated'] for x in frames)
 def median(key):return statistics.median(key(x) for x in frames[10:])
 allocations=[{'allocations':sum(s>0 for s in f['sizes'])-f['reallocations'],'frees':sum(s<0 for s in f['sizes'])-f['reallocations'],'reallocations':f['reallocations'],'allocated_bytes':sum(s for s in f['sizes'] if s>0)-sum(f['reallocation_old_new_sizes'][1::2]),'freed_bytes':-sum(s for s in f['sizes'] if s<0)-sum(f['reallocation_old_new_sizes'][::2]),'reallocated_new_bytes':sum(f['reallocation_old_new_sizes'][1::2]),'reallocated_old_bytes':sum(f['reallocation_old_new_sizes'][::2]),'particle_sized_allocations':sum(s==meta['particles']*32 for s in f['sizes']),'particle_sized_frees':sum(s==-meta['particles']*32 for s in f['sizes']),'centre_sized_allocations':sum(s==meta['particles']*16 for s in f['sizes']),'centre_sized_frees':sum(s==-meta['particles']*16 for s in f['sizes'])} for f in frames[10:]]
 row={k:meta[k] for k in ['variant','distribution','particles']};row['sampled_draws']=len(allocations);row['per_draw_medians']={k:statistics.median(f[k] for f in allocations) for k in allocations[0]};row['per_draw_ranges']={k:[min(f[k] for f in allocations),max(f[k] for f in allocations)] for k in allocations[0]};row['per_draw_means']={k:statistics.mean(f[k] for f in allocations) for k in allocations[0]};row['per_draw_totals']={k:sum(f[k] for f in allocations) for k in allocations[0]}
 row['peak_rust_requested_bytes']=max(f['peak_rust_requested_bytes'] for f in frames);row['live_requested_bytes_median']=median(lambda f:f['live_rust_requested_bytes'])
 for label,pattern in [('rss_high_water_kib',r'Maximum resident set size \(kbytes\):\s*(\d+)'),('minor_faults',r'Minor \(reclaiming a frame\) page faults:\s*(\d+)'),('major_faults',r'Major \(requiring I/O\) page faults:\s*(\d+)'),('cpu_percent',r'Percent of CPU this job got:\s*(\d+)%')]:
  m=re.search(pattern,text);row[label]=int(m[1]) if m else None
 samples=list(csv.DictReader(meta_path.with_name(stem+'.gpu.csv').open()))
 def numeric(key):
  return [float(s[key].strip().split()[0]) for s in samples if s[key].strip().split()[0] not in ['[N/A]','N/A']]
 for key in samples[0]:
  if key.strip()=='memory.used [MiB]':
   values=numeric(key);row['whole_device_sampled_peak_mib']=max(values);row['whole_device_first_sample_mib']=values[0];row['whole_device_sampled_peak_minus_first_mib']=max(values)-values[0]
  if key.strip()=='utilization.gpu [%]':row['whole_device_gpu_util_median_percent']=statistics.median(numeric(key))
 row['persistent_candidate_scratch_bytes']=0
 rows.append(row)
(r/'memory-summary.json').write_text(json.dumps(rows,indent=2)+'\n');print('Audited resource processes',len(rows))
