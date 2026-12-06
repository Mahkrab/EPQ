import subprocess,json,hashlib,tarfile,shutil
from pathlib import Path
root=Path.cwd(); out=root/'docs/project/development/assets/render-preparation-v1'; out.mkdir(exist_ok=False)
work=Path('/tmp/maelstrom-render-preparation-v1');work.mkdir(exist_ok=False)
def git(p,*args):return subprocess.check_output(['git','-C',str(p),*args]).decode()
state={}
for key,p in [('EPQ',root),('Maelstrom',root/'Maelstrom')]:
 state[key]={a:git(p,*cmd) for a,cmd in {'head':['rev-parse','HEAD'],'branch':['branch','--show-current'],'status':['status','--porcelain=v2','--branch','--untracked-files=all'],'staged':['diff','--cached','--binary'],'unstaged':['diff','--binary'],'refs':['show-ref'],'index':['ls-files','-s']}.items()}
 state[key]['tracked_working_files']={name:hashlib.sha256((p/name).read_bytes()).hexdigest() if (p/name).is_file() else None for name in git(p,'ls-files').splitlines() if name!='Maelstrom'}
(out/'starting-git-state.json').write_text(json.dumps(state,indent=2)+'\n')
paths=[p for p in (root/'Maelstrom').rglob('*') if p.is_file() and not any(x in {'.git','target'} for x in p.relative_to(root/'Maelstrom').parts)]
with tarfile.open(out/'control-source.tar.gz','w:gz') as archive:
 for p in sorted(paths):archive.add(p,arcname=p.relative_to(root/'Maelstrom'),recursive=False)
for name in ['control','candidate','attribution']:
 d=work/name;d.mkdir()
 with tarfile.open(out/'control-source.tar.gz') as archive:archive.extractall(d,filter='data')
shutil.copy(root/'docs/project/development/assets/simulation-presentation-v1/source_identity.py',out/'source_identity.py')
for name in ['control','candidate','attribution']:
 (out/(name+'-starting-identity.json')).write_bytes(subprocess.check_output(['python3',str(out/'source_identity.py'),str(work/name)]))
identity=json.loads((out/'control-starting-identity.json').read_text());assert identity['source_sha256']=='d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662',identity['source_sha256']
(out/'control-archive.sha256').write_text(hashlib.sha256((out/'control-source.tar.gz').read_bytes()).hexdigest()+'  control-source.tar.gz\n')
(out/'workspace.json').write_text(json.dumps({'local':str(work),'remote':'/tmp/maelstrom-render-preparation-v1'},indent=2)+'\n')
print('captured source and Git state; fingerprint matches')
