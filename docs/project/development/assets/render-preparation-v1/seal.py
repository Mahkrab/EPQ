"""Hash the completed evidence package; no files are deleted or rewritten except the seal."""
from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parent
files={}
for p in sorted(r.rglob('*')):
 if p.is_file() and p.name!='evidence-sha256.json':
  h=hashlib.sha256()
  with p.open('rb') as f:
   while block:=f.read(1024*1024):h.update(block)
  files[str(p.relative_to(r))]={'sha256':h.hexdigest(),'bytes':p.stat().st_size}
(r/'evidence-sha256.json').write_text(json.dumps(files,indent=2)+'\n')
print('Sealed',len(files),'files;',sum(x['bytes'] for x in files.values()),'bytes')
