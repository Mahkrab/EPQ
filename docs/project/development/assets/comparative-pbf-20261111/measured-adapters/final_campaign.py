"""Serial repeated three-solver campaign. Exports never enter measured runs."""
import pathlib,json,subprocess,time,os,threading
R=pathlib.Path(__file__).resolve().parents[1];O=R/'final';O.mkdir(exist_ok=True)
M=R/'maelstrom-target/release/maelstrom';S=R/'vendor/SPlisHSPlasH/bin/SPHSimulator'
if not S.exists(): S=next((R/'splish-build').rglob('SPHSimulator'))
rows=json.loads((O/'runs.json').read_text()) if (O/'runs.json').exists() else []
for shape in [(20,20,20),(32,40,25),(46,50,44)]:
 nx,ny,nz=shape;n=nx*ny*nz;d=.8/nx
 for mode in ['native','matched']:
  config=dict(particleRadius=d/2,simulationMethod=2,gravitation=[0,-9.81,0],stopAt=2.,boundaryHandlingMethod=0,enablePartioExport=False)
  if mode=='matched':config.update(timeStepSize=1/240,cflMethod=0,kernel=2,gradKernel=3,PBF=dict(minIterations=8,maxIterations=8))
  lo=[.08-d,.04-d,.08-d];hi=[lo[i]+(shape[i]+1)*d for i in range(3)]
  scene=dict(Configuration=config,Materials=[dict(id='Fluid',density0=1000,viscosityMethod=0)],RigidBodies=[dict(geometryFile=str(R/'vendor/SPlisHSPlasH/data/models/UnitBox.obj'),translation=[1.2,.9,.5],scale=[2.4,1.8,1.],isDynamic=False,isWall=True,mapInvert=True)],FluidBlocks=[dict(denseMode=0,start=lo,end=hi)])
  sp=R/f'splish-{n}-{mode}.json';sp.write_text(json.dumps(scene,indent=2))
  commands={
   'maelstrom':[str(M),'run',str(R/f'scene-{n}.toml'),'--backend','cuda','--numerical-mode','experimental','--unpaced','--duration','2','--measure','--format','json'],
   'water':[str(R/'water-headless'),*map(str,shape),mode,'-',str(480 if mode=='matched' else 240)],
   'splish':[str(S),str(sp),'--no-gui','--no-initial-pause','--stopAt','2','--output-dir',str(O/f'splish-work-{n}-{mode}')]
  }
  for repeat in range(4):
   for solver in (['maelstrom','splish','water'] if repeat%2==0 else ['water','splish','maelstrom']):
    if any(x['solver']==solver and x['n']==n and x['mode']==mode and x['repeat']==repeat for x in rows):continue
    prefix=O/f'{solver}-{n}-{mode}-{repeat}';cmd=commands[solver];env=os.environ.copy();env['OMP_NUM_THREADS']='12';env['PBF_TRACE']=str(prefix)+'.csv'
    monitor=subprocess.Popen(['nvidia-smi','--query-gpu=timestamp,utilization.gpu,utilization.memory,memory.used','--format=csv','-lms','100'],stdout=open(str(prefix)+'.gpu.csv','w'),stderr=subprocess.DEVNULL)
    t=time.perf_counter()
    try:
     with open(str(prefix)+'.stdout','w') as out,open(str(prefix)+'.stderr','w') as err:p=subprocess.run(['/usr/bin/time','-v',*cmd],env=env,stdout=out,stderr=err,timeout=600)
     row=dict(n=n,mode=mode,solver=solver,repeat=repeat,warmup=repeat==0,returncode=p.returncode,process_wall_s=time.perf_counter()-t,command=cmd)
    except subprocess.TimeoutExpired:row=dict(n=n,mode=mode,solver=solver,repeat=repeat,returncode='timeout')
    finally:monitor.terminate();monitor.wait()
    rows.append(row);(O/'runs.json').write_text(json.dumps(rows,indent=2));print(row,flush=True)
  env=os.environ.copy();env['OMP_NUM_THREADS']='12';env['PBF_FRAMES']=str(O/f'{n}-{mode}.splish.bin');env['PBF_TRACE']=str(O/f'{n}-{mode}.splish-times.csv')
  if not (O/f'{n}-{mode}.splish.bin').exists():subprocess.run(commands['splish'],env=env,stdout=open(str(O/f'{n}-{mode}.splish-export.log'),'w'),stderr=subprocess.STDOUT,timeout=600)
  cmd=commands['water'].copy();cmd[-2]=str(O/f'{n}-{mode}.water.f32');
  if not (O/f'{n}-{mode}.water.f32').exists():subprocess.run(cmd,stdout=open(str(O/f'{n}-{mode}.water.json'),'w'),check=True)
  if not (O/f'{n}-{mode}.maelstrom.cache').exists():subprocess.run([str(M),'cache','bake',str(R/f'scene-{n}.toml'),'--backend','cuda','--numerical-mode','experimental','--duration','2','--frame-stride','4','-o',str(O/f'{n}-{mode}.maelstrom.cache')],stdout=open(str(O/f'{n}-{mode}.cache.log'),'w'),stderr=subprocess.STDOUT,check=True)
