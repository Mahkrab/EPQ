from pathlib import Path
import subprocess,json,os,time,hashlib,argparse,signal
r=Path(__file__).resolve().parent;w=r.parent;p=argparse.ArgumentParser();p.add_argument('mode',choices=['rate','draw','lifetime']);p.add_argument('--profile',action='store_true');a=p.parse_args();mode='crossover-'+a.mode+('-profile' if a.profile else '');folder=r/mode;folder.mkdir(exist_ok=False);ids=json.loads((r/'crossover-identities.json').read_text());binary=w/'crossover-candidate-target/release/maelstrom';assert hashlib.sha256(binary.read_bytes()).hexdigest()==ids['candidate']['executable_sha256'];assert ids['candidate']['source_fingerprint'].encode() in binary.read_bytes()
for run,order in enumerate([0,1] if a.profile else [0,1,1,0]):
 stem=f'{run}-order{order}';env=os.environ.copy()
 for k in list(env):
  if k.startswith('MAELSTROM_'):env.pop(k)
 env.update(MAELSTROM_WINDOW_BACKEND='x11',MAELSTROM_PARTICLE_RENDERER='impostor',MAELSTROM_VIEW_PROFILE=str(folder/(stem+'.csv')),MAELSTROM_ACCEPTANCE_PROFILE=str(folder/(stem+'-accepted.csv')),MAELSTROM_DIAG_STATE_HASH=str(folder/(stem+'-state.csv')),MAELSTROM_CROSSOVER_MODE=a.mode,MAELSTROM_CROSSOVER_ORDER=str(order))
 cmd=[str(binary),'view',str(r/'inputs/normal/normal-1048576.toml'),'--backend','cuda','--device','0','--block-size','128','--numerical-mode','scene','--steps','650','--render-config',str(r/'inputs/render.toml'),'--width','960','--height','540','--fit-camera']
 if a.profile:cmd=['nsys','profile','--trace=cuda','--sample=none','--cpuctxsw=none','--cuda-memory-usage=false','--cuda-trace-all-apis=true','--export=sqlite','--force-overwrite=false','--output',str(folder/stem),*cmd]
 monitor=None;start=time.monotonic();epoch=time.time_ns();window=None
 with (folder/(stem+'.stdout')).open('w') as out,(folder/(stem+'.stderr')).open('w') as err,(folder/(stem+'.gpu.csv')).open('w') as gpu:
  if a.profile:monitor=subprocess.Popen(['nvidia-smi','--query-gpu=timestamp,clocks.sm,clocks.mem,pstate,power.draw,temperature.gpu,utilization.gpu,utilization.memory,memory.used','--format=csv','--loop-ms=1000'],stdout=gpu,stderr=err)
  proc=subprocess.Popen(cmd,env=env,stdout=out,stderr=err,start_new_session=True)
  while time.monotonic()-start<180 and proc.poll() is None:
   if window is None:
    q=subprocess.run(['python3',str(r/'close_window.py'),'--probe'],capture_output=True,text=True)
    if q.returncode==0:window={'after_s':time.monotonic()-start,'geometry':q.stdout}
   state=folder/(stem+'-state.csv')
   if state.exists() and state.stat().st_size>=69:
    q=subprocess.run(['python3',str(r/'close_window.py')],capture_output=True,text=True);(folder/(stem+'.close.json')).write_text(json.dumps({'exit':q.returncode,'stdout':q.stdout,'stderr':q.stderr}));break
   time.sleep(.25)
  try:code=proc.wait(timeout=120)
  except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGTERM);proc.wait(timeout=10);code=124
  finally:
   if monitor:monitor.terminate();monitor.wait(timeout=10)
 meta={'mode':mode,'run':run,'order':order,'command':cmd,'binary_sha256':ids['candidate']['executable_sha256'],'source_fingerprint':ids['candidate']['source_fingerprint'],'exit':code,'start_mono_s':start,'end_mono_s':time.monotonic(),'start_epoch_ns':epoch,'environment_overrides':{k:v for k,v in env.items() if k.startswith('MAELSTROM_')},'window':window,'measured_accepted_range':[200,500],'phase_steps':50,'washout_steps':5,'target_steps':650,'gpu_sampler_1hz':a.profile,'nsight_profile':a.profile};(folder/(stem+'.command.json')).write_text(json.dumps(meta,indent=2)+'\n');print('READY',mode,stem,flush=True)
 if os.environ.get('MAELSTROM_MIRROR_ACK')=='1':
  deadline=time.monotonic()+300
  while not (folder/(stem+'.ack')).exists():
   if time.monotonic()>deadline:raise RuntimeError('mirror ack timeout')
   time.sleep(.2)
 assert code==0 and (folder/(stem+'-state.csv')).exists(),(mode,stem,code)
print('COMPLETE',mode,flush=True)
