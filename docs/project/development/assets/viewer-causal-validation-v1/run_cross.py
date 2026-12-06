from pathlib import Path
import subprocess,sys,shlex,json,hashlib,time
r=Path(__file__).resolve().parent;remote='/home/oliver/.local/share/maelstrom-experiments/viewer-causal-validation-v1/evidence';ssh=['ssh','-n','-T','-o','BatchMode=yes','-o','ConnectTimeout=5','pc'];p=subprocess.Popen(ssh+['MAELSTROM_MIRROR_ACK=1 '+shlex.join(['python3',remote+'/collect_crossover.py',*sys.argv[1:]])],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
with (r/f'collector-{time.time_ns()}.log').open('w') as log:
 for line in p.stdout:
  print(line,end='',flush=True);log.write(line);log.flush()
  if line.startswith('READY '):
   _,mode,stem=line.split();subprocess.run(['rsync','-a','-e','ssh -o BatchMode=yes -o ConnectTimeout=5','pc:'+remote+'/'+mode+'/',str(r/mode)+'/'],check=True)
   code='from pathlib import Path;import hashlib,json;r=Path('+repr(remote+'/'+mode)+');print(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in r.glob('+repr(stem+'*')+') if p.is_file()}))'
   hashes=json.loads(subprocess.check_output(ssh+[shlex.join(['python3','-c',code])]))
   for name,digest in hashes.items():assert hashlib.sha256((r/mode/name).read_bytes()).hexdigest()==digest,name
   (r/mode/(stem+'.mirror.json')).write_text(json.dumps(hashes,indent=2)+'\n')
   code='from pathlib import Path;Path('+repr(remote+'/'+mode+'/'+stem+'.ack')+').touch()';subprocess.run(ssh+[shlex.join(['python3','-c',code])],check=True)
   print('MIRRORED',mode,stem,flush=True)
assert p.wait()==0,p.returncode
