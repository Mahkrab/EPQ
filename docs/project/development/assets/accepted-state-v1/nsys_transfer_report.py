"""Extract actual large D2H device activity, separately from synchronous API calls."""
from pathlib import Path
import sqlite3,json,statistics
root=Path('/home/oliver/.local/share/maelstrom-experiments/accepted-state-v1')
rows=[]
for variant,stem in [('control','baseline-normal'),('candidate','candidate-normal')]:
 db=sqlite3.connect(root/f'{stem}.sqlite')
 columns=[r[1] for r in db.execute('pragma table_info(CUPTI_ACTIVITY_KIND_MEMCPY)')]
 transfers=[dict(zip(columns,r)) for r in db.execute('select * from CUPTI_ACTIVITY_KIND_MEMCPY where bytes >= 50331648 and copyKind=2 order by start')]
 assert len(transfers)==14, len(transfers)
 transfers=transfers[10:] # five warm-up steps, two final transfers each
 rows.append({'variant':variant,'transfers':transfers,'median_device_transfer_ms':statistics.median((r['end']-r['start'])/1e6 for r in transfers)})
(root/'nsys-transfers.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps([{k:v for k,v in r.items() if k!='transfers'} for r in rows],indent=2))
