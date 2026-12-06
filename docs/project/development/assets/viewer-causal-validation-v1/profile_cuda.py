"""Separate fixed-progress CUDA timeline probes. Not ordinary timing evidence."""
from pathlib import Path
import subprocess,json,os,time,hashlib
r=Path(__file__).resolve().parent;w=r.parent;folder=r/'cuda-timeline';folder.mkdir(exist_ok=False)
for condition,v,flags in [('C','control',{}),('T','candidate',{}),('T-no-particles','candidate',{'MAELSTROM_DIAG_OMIT_PARTICLES':'1'})]:
 stem=condition;binary=w/f'{v}-target/release/maelstrom';env=os.environ.copy()
 for key in list(env):
  if key.startswith('MAELSTROM_'):env.pop(key)
 env.update(MAELSTROM_WINDOW_BACKEND='x11',MAELSTROM_PARTICLE_RENDERER='impostor',MAELSTROM_VIEW_PROFILE=str(folder/(stem+'.csv')),MAELSTROM_ACCEPTANCE_PROFILE=str(folder/(stem+'-accepted.csv')),MAELSTROM_DIAG_WORKER=str(folder/(stem+'-worker.csv')),MAELSTROM_DIAG_STATE_HASH=str(folder/(stem+'-state.csv')),MAELSTROM_PROFILE_SECONDS='60',**flags)
 cmd=['nsys','profile','--trace=cuda','--sample=none','--cpuctxsw=none','--cuda-memory-usage=false','--cuda-trace-all-apis=true','--export=sqlite','--force-overwrite=false','--output',str(folder/stem),str(binary),'view',str(r/'inputs/normal/normal-1048576.toml'),'--backend','cuda','--device','0','--block-size','128','--numerical-mode','scene','--steps','650','--render-config',str(r/'inputs/render.toml'),'--width','960','--height','540','--fit-camera']
 sampler=['nvidia-smi','--query-gpu=timestamp,clocks.sm,clocks.mem,pstate,power.draw,temperature.gpu,utilization.gpu,utilization.memory,memory.used','--format=csv','--loop-ms=1000'];start=time.monotonic();epoch=time.time_ns()
 with (folder/(stem+'.stdout')).open('w') as out,(folder/(stem+'.stderr')).open('w') as err,(folder/(stem+'.gpu.csv')).open('w') as gpu:
  monitor=subprocess.Popen(sampler,stdout=gpu,stderr=err)
  try:proc=subprocess.run(cmd,env=env,stdout=out,stderr=err,timeout=180)
  finally:monitor.terminate();monitor.wait(timeout=10)
 meta={'condition':condition,'command':cmd,'sampler_command':sampler,'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),'environment_overrides':{k:v for k,v in env.items() if k.startswith('MAELSTROM_')},'exit':proc.returncode,'start_epoch_ns':epoch,'start_mono_s':start,'end_mono_s':time.monotonic(),'purpose':'fixed650 accepted steps; Nsight CUDA timeline, not ordinary throughput'};(folder/(stem+'.command.json')).write_text(json.dumps(meta,indent=2)+'\n');print('PROFILE COMPLETE',condition,proc.returncode,flush=True)
 # Preserve and stop a failed profiler attempt rather than silently changing flags.
 if proc.returncode:raise RuntimeError((condition,proc.returncode))
