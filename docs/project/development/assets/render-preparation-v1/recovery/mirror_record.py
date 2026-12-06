"""Hash only a closed process's evidence; acknowledge after local verified transfer."""
from pathlib import Path
import sys,json,hashlib,time
r=Path(__file__).resolve().parent;args=sys.argv[1:];ack=False
if args[0]=='--ack':ack=True;args=args[1:]
mode,stem=args;assert mode in ['screen','screen-repair','final','diagnostic','gpu','resource','solver-guards','evolved-guards']
assert all(c.isalnum() or c=='-' for c in stem)
files={p.relative_to(r).as_posix():{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in (r/mode).glob(stem+'.*') if p.is_file() and not p.name.endswith(('.mirrored','.mirror.json'))}
# Worker acceptance filenames use a hyphen suffix rather than stem+'.*'.
# Include every already-closed worker trace; active processes have no command JSON.
for group in ['screen','screen-repair','final','diagnostic','gpu','resource']:
 for meta in (r/group).glob('*.command.json'):
  accepted=meta.with_name(meta.name.replace('.command.json','-accepted.csv'))
  if accepted.exists():files[accepted.relative_to(r).as_posix()]={'sha256':hashlib.sha256(accepted.read_bytes()).hexdigest(),'bytes':accepted.stat().st_size}
assert mode+'/'+stem+'.command.json' in files
if ack:(r/mode/(stem+'.mirrored')).write_text(json.dumps({'acknowledged_epoch_ns':time.time_ns(),'files':files},indent=2)+'\n')
else:print(json.dumps(files))
