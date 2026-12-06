from pathlib import Path
import json,tarfile,hashlib
r=Path(__file__).resolve().parent;w=Path('/home/mahkrab/.local/share/maelstrom-experiments/viewer-throughput-investigation-v1/sources')
with tarfile.open(r/'diagnostic-sources.tar.gz','w:gz') as t:
 for v in ['control','candidate']:
  manifest=json.loads((r/f'{v}-probe-manifest.json').read_text())
  for name,digest in sorted(manifest.items()):
   p=w/v/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==digest
   t.add(p,arcname=v+'/'+name,recursive=False)
print('Archived isolated diagnostic sources; no targets included')
