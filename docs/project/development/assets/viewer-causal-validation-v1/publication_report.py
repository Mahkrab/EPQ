from pathlib import Path
import csv,json,statistics as st
r=Path(__file__).resolve().parent;rows=[]
for p in sorted((r/'screen').glob('*-worker.csv')):
 a=[x for x in csv.DictReader(p.open()) if 200<=float(x['step'])<=500];groups={}
 for n in sorted({int(float(x['old_arc_count'])) for x in a}):
  g=[x for x in a if int(float(x['old_arc_count']))==n];groups[n]={'samples':len(g),'publication_body_mean_ms':st.mean(float(x['publication_body'])*1000 for x in g)}
 rows.append({'process':p.stem,'samples':len(a),'lock_wait_mean_ms':st.mean(float(x['lock_wait'])*1000 for x in a),'publication_body_mean_ms':st.mean(float(x['publication_body'])*1000 for x in a),'old_arc_count_groups':groups})
(r/'publication-attribution.json').write_text(json.dumps(rows,indent=2)+'\n')
