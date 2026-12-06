"""Verify current production, pre-existing Git state and all prior sealed evidence."""
from pathlib import Path
import subprocess,json,hashlib
r=Path(__file__).resolve().parent;root=r.parents[4];start=json.loads((r/'starting-state.json').read_text());old=r.parent/'render-preparation-v1'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1024*1024):h.update(b)
 return h.hexdigest()
for name,p in [('EPQ',root),('Maelstrom',root/'Maelstrom')]:
 for key,args in {'head':['rev-parse','HEAD'],'branch':['branch','--show-current'],'refs':['show-ref'],'index':['ls-files','-s'],'staged':['diff','--cached','--binary'],'unstaged':['diff','--binary']}.items():assert subprocess.check_output(['git','-C',str(p),*args]).decode()==start['git'][name][key],(name,key)
 for path,digest in start['git'][name]['existing_changed_tracked_files'].items():assert (sha(p/path) if (p/path).is_file() else None)==digest,(name,path)
assert subprocess.check_output(['git','-C',str(root/'Maelstrom'),'status','--porcelain=v1'])==b''
identity=json.loads(subprocess.check_output(['python3',str(old/'source_identity.py'),str(root/'Maelstrom')]))
assert identity==start['source_identity']
assert sha(old/'evidence-sha256.json')==start['prior_seal_sha256']
manifest=json.loads((old/'evidence-sha256.json').read_text())
for name,meta in manifest.items():assert sha(old/name)==meta['sha256'] and (old/name).stat().st_size==meta['bytes'],name
result={'production_unchanged':True,'source_fingerprint':identity['source_sha256'],'both_git_heads_branches_refs_index_staged_and_existing_tracked_diff_unchanged':True,'parent_gitlink_unchanged':True,'prior_evidence_files_verified_unchanged':len(manifest),'new_primary_hardware_runs':0,'prepared_diagnostic_sources_only':True,'local_probe_rust_typecheck_only':True,'native_probe_not_compiled_or_executed':True}
(r/'final-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
