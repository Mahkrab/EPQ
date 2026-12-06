from pathlib import Path
import gzip,json,hashlib
r=Path(__file__).resolve().parent;old=r.parent/'render-preparation-v1/recovery';w=Path('/home/mahkrab/.local/share/maelstrom-experiments/viewer-throughput-investigation-v1');w.mkdir(parents=True,exist_ok=True);identity=json.loads((old/'identities.json').read_text());records={}
for v in ['control','candidate']:
 meta=identity[v]['executables']['maelstrom'];b=gzip.decompress((old/meta['artifact']).read_bytes());assert hashlib.sha256(b).hexdigest()==meta['sha256'];p=w/(v+'-maelstrom');p.write_bytes(b);p.chmod(0o755);records[v]=meta
(r/'examined-binaries.json').write_text(json.dumps(records,indent=2)+'\n')
