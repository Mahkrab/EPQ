"""Restore exact delivered/candidate archives into persistent independent work copies."""
from pathlib import Path
import sys,tarfile,subprocess,json,shutil,hashlib
r=Path(__file__).resolve().parent;w=Path(sys.argv[1]).resolve();w.mkdir(parents=True,exist_ok=True)
for v in ['control','candidate']:
 source=w/v;source.mkdir(exist_ok=False)
 archive=r/f'{v}-source.tar.gz';expected=(r/f'{v}-archive.sha256').read_text().split()[0];assert hashlib.sha256(archive.read_bytes()).hexdigest()==expected
 with tarfile.open(archive) as tar:tar.extractall(source,filter='data')
 identity=json.loads(subprocess.check_output([sys.executable,str(r/'source_identity.py'),str(source)]));expected='d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662' if v=='control' else 'e3b039f34f0f3caec9bd01f306b71bb88e3bce87028ae5c947ca3b3b2d230dac';assert identity['source_sha256']==expected
 print(v,identity['source_sha256'])
subprocess.run([sys.executable,str(r/'prepare_diagnostics.py'),str(w)],check=True)
subprocess.run([sys.executable,str(r/'prepare_guard.py'),str(w)],check=True)
subprocess.run([sys.executable,str(r/'prepare_checks.py'),str(w)],check=True)
