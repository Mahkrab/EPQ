"""Keep Rust heap, requested CUDA bytes, RSS and sampled VRAM distinct."""
from pathlib import Path
import re,json,statistics
r=Path(__file__).resolve().parent;rows=[]
for d in ['normal','dense','sparse']:
 by_variant={}
 for v in ['control','candidate']:
  stderr=(r/'resource-observations'/f'{d}-{v}.stderr').read_text();stdout=json.loads((r/'resource-observations'/f'{d}-{v}.stdout').read_text())
  alloc=[json.loads(s.removeprefix('ALLOC ')) for s in stderr.splitlines() if s.startswith('ALLOC ')]
  if len(alloc)!=12 or any(x['events']>4096 or x['events']!=len(x['encoded_sizes']) for x in alloc):raise ValueError('allocator trace truncated')
  device=[dict(zip(['slot','requested','previous','live_before','transient_requested'],map(int,m))) for m in re.findall(r'DEVICE_ALLOC slot=(\d+) requested=(\d+) previous=(\d+) live_before=(\d+) transient_requested=(\d+)',stderr)]
  capacities={}
  for a in device:
   if a['previous']!=capacities.get(a['slot'],0):raise ValueError('replacement accounting')
   capacities[a['slot']]=a['requested']
  by_variant[v]={'state_sha256':stdout['accepted_state_sha256'],'diagnostics_sha256':stdout['diagnostics_sha256'],'rust_events_per_step':[x['events'] for x in alloc],'rust_allocation_events':sum(sum(n%2==0 for n in x['encoded_sizes']) for x in alloc),'rust_free_events':sum(sum(n%2==1 for n in x['encoded_sizes']) for x in alloc),'largest_rust_step_allocation_bytes':max(n//2 for x in alloc for n in x['encoded_sizes'] if n%2==0),'rust_live_bytes':sorted({x['live_rust_bytes'] for x in alloc}),'rust_peak_bytes':max(x['peak_rust_bytes'] for x in alloc),'requested_cuda_peak_overlap_bytes':max(x['transient_requested'] for x in device),'requested_cuda_final_slot_bytes':sum(capacities.values()),'requested_slot_capacities':capacities,'device_reservation_events':device,'encoded_allocations': [x['encoded_sizes'] for x in alloc]}
 c,t=by_variant['control'],by_variant['candidate']
 for key in ['state_sha256','diagnostics_sha256','device_reservation_events','encoded_allocations']:
  if c[key]!=t[key]:raise ValueError((d,key,'changed'))
 rows.append({'distribution':d,'variants':by_variant,'exact_requests_and_outcomes_match':True})
(r/'resource-summary.json').write_text(json.dumps(rows,indent=2)+'\n')
print('Audited exact Rust allocation events and requested CUDA reservations for all three large cases')
