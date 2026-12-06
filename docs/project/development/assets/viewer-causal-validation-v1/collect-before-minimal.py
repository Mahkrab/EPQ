"""Serial hardware collection; mirror and acknowledge every closed process."""
from pathlib import Path
import os,sys,json,subprocess,time,hashlib,argparse,signal
r=Path(__file__).resolve().parent;w=r.parent;old=Path('/home/oliver/.local/share/maelstrom-experiments/render-preparation-v1-recovery');p=argparse.ArgumentParser();p.add_argument('mode',choices=['ordinary','profiled','screen','confirm','correctness']);p.add_argument('--resume',action='store_true');p.add_argument('--condition');p.add_argument('--pairs',type=int,default=3);a=p.parse_args();folder=r/a.mode;folder.mkdir(exist_ok=a.resume)
identity=json.loads((r/'ordinary-identities.json').read_text())
if a.mode in ['ordinary','profiled']:conditions=['C','T']
elif a.mode=='confirm':conditions=['T','T-cap']
else:conditions=['C','T','T-cap','T-no-particles','C-double-scene']
for pair in range(a.pairs):
 order=conditions if pair%2==0 else list(reversed(conditions))
 for cond in order:
  if a.condition and cond!=a.condition:continue
  stem=f'{pair}-{cond}';meta_path=folder/(stem+'.command.json')
  if meta_path.exists():assert a.resume;continue
  v='control' if cond.startswith('C') else 'candidate';ordinary=a.mode in ['ordinary','profiled'];binary=(old/f'{v}-target/release/maelstrom') if ordinary else w/f'{v}-target/release/maelstrom'
  b=binary.read_bytes();sha=hashlib.sha256(b).hexdigest()
  if ordinary:assert sha==identity[v]['executables']['maelstrom']['sha256'] and identity[v]['source']['production']['source_sha256'].encode() in b
  else:
   ids=json.loads((r/'probe-identities.json').read_text());assert sha==ids[v]['executable_sha256'] and ids[v]['source_fingerprint'].encode() in b
  env=os.environ.copy()
  for k in list(env):
   if k.startswith('MAELSTROM_'):env.pop(k)
  env.update(MAELSTROM_WINDOW_BACKEND='x11',MAELSTROM_PARTICLE_RENDERER='impostor',MAELSTROM_ACCEPTANCE_PROFILE=str(folder/(stem+'-accepted.csv')))
  if a.mode!='ordinary':env['MAELSTROM_VIEW_PROFILE']=str(folder/(stem+'.csv'))
  if not ordinary:env.update(MAELSTROM_DIAG_WORKER=str(folder/(stem+'-worker.csv')),MAELSTROM_PROFILE_SECONDS='60' if a.mode=='correctness' else '45')
  if a.mode=='correctness':env['MAELSTROM_DIAG_STATE_HASH']=str(folder/(stem+'-state.csv'))
  if cond=='T-cap':env['MAELSTROM_DIAG_CAP_US']='42000'
  if cond=='T-no-particles':env['MAELSTROM_DIAG_OMIT_PARTICLES']='1'
  if cond=='C-double-scene':env['MAELSTROM_DIAG_SCENE_REPEATS']='2'
  cmd=['/usr/bin/time','-v',str(binary),'view',str(r/'inputs/normal/normal-1048576.toml'),'--backend','cuda','--device','0','--block-size','128','--numerical-mode','scene','--steps','650' if a.mode=='correctness' else '1000000','--render-config',str(r/'inputs/render.toml'),'--width','960','--height','540','--fit-camera']
  start=time.monotonic();epoch=time.time_ns()
  with (folder/(stem+'.stdout')).open('w') as out,(folder/(stem+'.stderr')).open('w') as err:
   proc=subprocess.Popen(cmd,env=env,stdout=out,stderr=err,start_new_session=True)
   while True:
    probe=subprocess.run(['python3',str(r/'close_window.py'),'--probe'],capture_output=True,text=True)
    if probe.returncode==0:break
    if proc.poll() is not None or time.monotonic()-start>120:raise RuntimeError(('window unavailable',stem,proc.poll(),probe.stderr))
    time.sleep(.2)
   window_elapsed=time.monotonic()-start
   if ordinary:
    time.sleep(45);close=subprocess.run(['python3',str(r/'close_window.py')],capture_output=True,text=True);(folder/(stem+'.close.json')).write_text(json.dumps({'exit':close.returncode,'stdout':close.stdout,'stderr':close.stderr}))
   try:code=proc.wait(timeout=100)
   except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGTERM);proc.wait(timeout=10);code=124
  meta={'mode':a.mode,'pair':pair,'condition':cond,'variant':v,'command':cmd,'binary_sha256':sha,'environment_overrides':{k:v for k,v in env.items() if k.startswith('MAELSTROM_')},'exit':code,'measurement_window_s':[10,40],'run_started_mono_s':start,'run_ended_mono_s':time.monotonic(),'run_started_epoch_ns':epoch,'window_observed_after_s':window_elapsed,'window_geometry':probe.stdout,'ordinary_unmodified_executable':ordinary}
  meta_path.write_text(json.dumps(meta,indent=2)+'\n');print('READY',a.mode,stem,flush=True)
  if os.environ.get('MAELSTROM_MIRROR_ACK')=='1':
   deadline=time.monotonic()+300
   while not (folder/(stem+'.ack')).exists():
    if time.monotonic()>deadline:raise RuntimeError('local mirror timed out')
    time.sleep(.2)
  assert code==0,(a.mode,stem,code)
print('COMPLETE',a.mode,flush=True)
