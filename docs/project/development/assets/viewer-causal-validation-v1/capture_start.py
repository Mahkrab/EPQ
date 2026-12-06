from pathlib import Path
import subprocess,json,hashlib,datetime
r=Path(__file__).resolve().parent;root=r.parents[4]
x={'captured_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'git':{}}
for name,p in [('EPQ',root),('Maelstrom',root/'Maelstrom')]:
 s={k:subprocess.check_output(['git','-C',str(p),*args]).decode() for k,args in {'head':['rev-parse','HEAD'],'branch':['branch','--show-current'],'refs':['show-ref'],'status':['status','--porcelain=v1','--untracked-files=all'],'index':['ls-files','-s'],'staged':['diff','--cached','--binary'],'unstaged':['diff','--binary']}.items()}
 names=subprocess.check_output(['git','-C',str(p),'diff','--name-only','HEAD']).decode().splitlines();s['existing_changed_tracked_files']={n:hashlib.sha256((p/n).read_bytes()).hexdigest() if (p/n).is_file() else None for n in names if (p/n).is_file() or not (p/n).exists()};x['git'][name]=s
x['source_identity']=json.loads(subprocess.check_output(['python3',str(r.parent/'render-preparation-v1/source_identity.py'),str(root/'Maelstrom')]))
x['prior_seal_sha256']=hashlib.sha256((r.parent/'render-preparation-v1/evidence-sha256.json').read_bytes()).hexdigest()
(r/'starting-state.json').write_text(json.dumps(x,indent=2)+'\n');print(x['source_identity']['source_sha256'])
