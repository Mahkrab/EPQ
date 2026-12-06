from pathlib import Path
import subprocess,json,hashlib,re
r=Path(__file__).resolve().parent;root=r.parents[4];initial=json.loads((r/'starting-git-state.json').read_text())
def git(p,*a):return subprocess.check_output(['git','-C',str(p),*a]).decode()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
result={}
for key,p in [('EPQ',root),('Maelstrom',root/'Maelstrom')]:
 s=initial[key];observed={name:git(p,*args) for name,args in {'head':['rev-parse','HEAD'],'branch':['branch','--show-current'],'refs':['show-ref'],'index':['ls-files','-s'],'staged':['diff','--cached','--binary'],'unstaged':['diff','--binary']}.items()}
 for name,value in observed.items():assert value==s[name],(key,name)
 for name,digest in s['tracked_working_files'].items():assert (sha(p/name) if (p/name).is_file() else None)==digest,(key,name)
 result[key]={'head':observed['head'].strip(),'branch':observed['branch'].strip(),'head_refs_index_staged_and_existing_tracked_diff_unchanged':True}
prod=json.loads(subprocess.check_output(['python3',str(r/'source_identity.py'),str(root/'Maelstrom')]))
assert prod['source_sha256']=='d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662'
result['production_fingerprint']=prod['source_sha256'];result['parent_gitlink_unchanged']=True
(r/'preservation-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
