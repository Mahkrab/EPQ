"""Drive serial PC campaigns and verify a local copy before allowing the next run."""
from pathlib import Path
import subprocess,sys,json,hashlib,tempfile,shlex,time
r=Path(__file__).resolve().parent;local=r/'recovery';remote='/home/oliver/.local/share/maelstrom-experiments/render-preparation-v1-recovery/evidence'
ssh=['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','pc']
command=['python3',remote+'/'+sys.argv[1],*sys.argv[2:]]
proc=subprocess.Popen(ssh+['MAELSTROM_MIRROR_ACK=1 '+shlex.join(command)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
log_path=r/('recovery-'+Path(sys.argv[1]).stem+'-'+str(time.time_ns())+'.log')
with log_path.open('w') as log:
 for line in proc.stdout:
  log.write(line);log.flush();print(line,end='',flush=True)
  if not line.startswith('READY '):continue
  _,mode,stem=line.strip().split()
  raw=subprocess.check_output(ssh+[shlex.join(['python3',remote+'/mirror_record.py',mode,stem])]);manifest=json.loads(raw)
  with tempfile.NamedTemporaryFile('w',prefix='maelstrom-mirror-',delete=True) as listing:
   listing.write('\n'.join(manifest)+'\n');listing.flush()
   subprocess.run(['rsync','-a','-e','ssh -o BatchMode=yes -o ConnectTimeout=8','--files-from',listing.name,'pc:'+remote+'/',str(local)+'/'],check=True)
  for name,meta in manifest.items():
   p=local/name;assert p.stat().st_size==meta['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==meta['sha256'],name
  (local/mode/(stem+'.mirror.json')).write_bytes(raw)
  subprocess.run(ssh+[shlex.join(['python3',remote+'/mirror_record.py','--ack',mode,stem])],check=True)
  print('MIRRORED',mode,stem,flush=True)
code=proc.wait();assert code==0,('remote campaign failed',code,log_path)
