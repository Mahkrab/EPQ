"""Sequential independent processes; no build or resource probe overlaps timing."""
from pathlib import Path
import os,json,subprocess,time,hashlib,argparse,signal
r=Path(__file__).resolve().parent; w=r.parent
p=argparse.ArgumentParser();p.add_argument('mode',choices=['baseline','screen','screen-repair','final','diagnostic','gpu','resource']);p.add_argument('--case');p.add_argument('--resume',action='store_true');a=p.parse_args()
old=r/'inputs'; shapes={65536:(64,32,32),262144:(64,64,64),1048576:(128,128,64),2097152:(128,128,128),4194304:(256,128,128)}
folder=r/a.mode;folder.mkdir(exist_ok=a.resume)
def scene(d,n):return old/d/f'{d}-{n}.toml'
if a.mode=='baseline':work=[('normal',4194304,0,'attribution')]
elif a.mode in ['screen','screen-repair']: work=[(d,n,0,v) for d in ['normal','dense','sparse'] for n in shapes for v in (['control','candidate'] if list(shapes).index(n)%2==0 else ['candidate','control'])]
elif a.mode=='final':work=[(d,n,pair,v) for d,n in [('normal',1048576),('normal',4194304),('dense',4194304),('sparse',4194304)] for pair in range(5) for v in (['control','candidate'] if pair%2==0 else ['candidate','control'])]
else:work=[(d,n,0,v) for d,n in ([('normal',4194304),('dense',4194304),('sparse',4194304),('normal',65536),('normal',1048576)] if a.mode!='diagnostic' else [(d,n) for d in ['normal','dense','sparse'] for n in shapes]) for v in ['control','candidate']]
if a.case:
 distribution,count=a.case.split(':');work=[row for row in work if row[:2]==(distribution,int(count))];assert work
for d,n,pair,v in work:
 stem=f'{d}-{n}-{pair}-{v}';assert not (folder/(stem+'.command.json')).exists(),stem;ordinary=a.mode in ['screen','screen-repair','final'];seconds=(90 if n>=2097152 else 45) if ordinary or a.mode in ['baseline','diagnostic'] else 30
 binary=w/(f'{v}-target' if ordinary else ('attribution-target' if v=='attribution' else f'{v}-'+('resource-target' if a.mode=='resource' else 'diagnostic-target')))/'release/maelstrom'
 env=os.environ.copy()
 for k in list(env):
  if k.startswith('MAELSTROM_'):env.pop(k)
 env.update(MAELSTROM_WINDOW_BACKEND='x11',MAELSTROM_PARTICLE_RENDERER='impostor',MAELSTROM_VIEW_PROFILE=str(folder/(stem+'.csv')),MAELSTROM_ACCEPTANCE_PROFILE=str(folder/(stem+'-accepted.csv')),MAELSTROM_PROFILE_SECONDS=str(seconds))
 if a.mode=='gpu':env['MAELSTROM_PROFILE_GPU']='1'
 cmd=['/usr/bin/time','-v',str(binary),'view',str(scene(d,n)),'--backend','cuda','--device','0','--block-size','128','--numerical-mode','scene','--steps','1000000','--render-config',str(old/'render.toml'),'--width','960','--height','540','--fit-camera']
 monitor=None
 with (folder/(stem+'.stdout')).open('w') as stdout,(folder/(stem+'.stderr')).open('w') as stderr,(folder/(stem+'.gpu.csv')).open('w') as gpu:
  if a.mode=='resource':monitor=subprocess.Popen(['nvidia-smi','--query-gpu=timestamp,memory.used,utilization.gpu,utilization.memory','--format=csv','--loop-ms=20'],stdout=gpu,stderr=stderr)
  start=time.monotonic();wall_start_ns=time.time_ns();proc=subprocess.Popen(cmd,stdout=stdout,stderr=stderr,env=env,start_new_session=True)
  try:
   if ordinary:
    # Existing production profiles flush on the normal window-close path.
    while True:
     probe=subprocess.run(['python3',str(r/'close_window.py'),'--probe'],capture_output=True,text=True)
     if probe.returncode==0:break
     if proc.poll() is not None:raise RuntimeError(('viewer exited before window',stem,proc.returncode))
     if time.monotonic()-start>120:raise RuntimeError(('no viewer window',stem,probe.stderr))
     time.sleep(.25)
    window_observed_s=time.monotonic()-start
    (folder/(stem+'.window.json')).write_text(json.dumps({'window_observed_after_process_start_s':window_observed_s,'probe':probe.stdout,'close_delay_after_window_s':seconds}))
    time.sleep(seconds)
    close=subprocess.run(['python3',str(r/'close_window.py')],capture_output=True,text=True)
    (folder/(stem+'.close.json')).write_text(json.dumps({'exit':close.returncode,'stdout':close.stdout,'stderr':close.stderr,'at_elapsed_s':time.monotonic()-start}))
   code=proc.wait(timeout=seconds+90 if not ordinary else 90)
  except subprocess.TimeoutExpired:
   os.killpg(proc.pid,signal.SIGTERM);code=124;proc.wait(timeout=10)
  finally:
   if monitor:monitor.terminate();monitor.wait(timeout=10)
 meta={'command':cmd,'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),'environment_overrides':{k:v for k,v in env.items() if k.startswith('MAELSTROM_')},'exit':code,'window_s':([15,80] if seconds==90 else ([10,40] if seconds==45 else [5,25])),'mode':a.mode,'variant':v,'pair':pair,'distribution':d,'particles':n,'ordinary_unmodified_source':ordinary,'duration_s':time.monotonic()-start,'run_started_mono_s':start,'run_ended_mono_s':time.monotonic(),'run_started_epoch_ns':wall_start_ns}
 (folder/(stem+'.command.json')).write_text(json.dumps(meta,indent=2)+'\n')
 if os.environ.get('MAELSTROM_MIRROR_ACK')=='1':
  print('READY',a.mode,stem,flush=True);deadline=time.monotonic()+300
  while not (folder/(stem+'.mirrored')).exists():
   if time.monotonic()>deadline:raise RuntimeError(('local evidence mirror not acknowledged',stem))
   time.sleep(.2)
 print(stem,code,flush=True)
 if code:raise RuntimeError(stem)
