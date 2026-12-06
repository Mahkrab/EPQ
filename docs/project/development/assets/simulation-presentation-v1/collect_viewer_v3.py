"""Fixed-window real-viewer comparisons and separate GPU/resource probes."""
import argparse,csv,hashlib,json,os,subprocess,time,signal
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['comparison','gpu','resource']);args=p.parse_args()
r=Path(__file__).resolve().parent
out=r/('viewer-v3-'+args.mode);out.mkdir(exist_ok=False)
render=r/'viewer-render-v3.toml'
render.write_text('schema_version=2\nwidth=960\nheight=540\nformat="png"\nstep_stride=8\ncamera_mode="fit"\n[particles]\ncolour_mode="fixed"\ncolour="#2b9fd9"\n')
shapes={65536:(64,32,32),262144:(64,64,64),1048576:(128,128,64),2097152:(128,128,128),4194304:(256,128,128)}
def scene(mode,n):
 if mode!='sparse':return r/('viewer-wayland' if mode=='normal' else 'viewer-dense-exact-spacing')/f'{mode}-{n}.toml'
 folder=r/'viewer-sparse-v3';folder.mkdir(exist_ok=True)
 (folder/'config.toml').write_bytes((r/'viewer-wayland/config.toml').read_bytes())
 counts=[v//2 for v in shapes[n]]
 text='schema_version=2\nname="Sparse-clusters"\ndescription="Eight separated lattice clusters; sorted fallback domain"\nrandomness="none"\n[configuration]\nsource="file"\npath="config.toml"\n[particles]\nconstruction="groups"\n'
 for k in range(8):
  origin=[1000.0 if k&(1<<axis) else -1000.0 for axis in range(3)]
  text+=f'\n[[particles.groups]]\nname="cluster{k}"\nconstruction="lattice"\norigin_m={origin}\ncounts={counts}\nendpoint_rule="counted_half_open"\norder="x_then_y_then_z"\ninitial_velocity_m_s=[0.0,0.0,0.0]\n'
 path=folder/f'sparse-{n}.toml';path.write_text(text);return path
if args.mode=='comparison':
 work=[(d,n,v,False) for i,(d,n) in enumerate([(d,n) for d in ['normal','dense'] for n in shapes]+[('sparse',262144),('sparse',4194304)]) for v in (['control','candidate'] if i%2==0 else ['candidate','control'])]
elif args.mode=='gpu':work=[(d,n,v,False) for i,(d,n) in enumerate([('normal',65536),('normal',4194304),('dense',4194304)]) for v in (['control','candidate'] if i%2==0 else ['candidate','control'])]+[('normal',65536,v,True) for v in ['candidate','control']]
else:work=[(d,4194304,v,False) for d in ['normal','dense','sparse'] for v in ['control','candidate']]
for d,n,v,uncapped in work:
 stem=f'{d}-{n}-{v}'+('-unpaced' if uncapped else '')
 seconds=(90 if n>=2097152 else 45) if args.mode=='comparison' else 25
 binary=r/f'viewer-{v}-v3-target/release/maelstrom'
 env=os.environ.copy()
 for key in ['MAELSTROM_PROFILE_GPU','MAELSTROM_PROFILE_UNCAPPED','MAELSTROM_CUDA_SPATIAL_INDEX','MAELSTROM_GRID_BENCH_PROFILE']:env.pop(key,None)
 env.update(MAELSTROM_WINDOW_BACKEND='x11',MAELSTROM_PARTICLE_RENDERER='impostor',MAELSTROM_VIEW_PROFILE=str(out/(stem+'.csv')),MAELSTROM_ACCEPTANCE_PROFILE=str(out/(stem+'-accepted.csv')),MAELSTROM_PROFILE_SECONDS=str(seconds))
 if args.mode=='gpu':env['MAELSTROM_PROFILE_GPU']='1'
 if uncapped:env['MAELSTROM_PROFILE_UNCAPPED']='1'
 cmd=['/usr/bin/time','-v',str(binary),'view',str(scene(d,n)),'--backend','cuda','--device','0','--block-size','128','--numerical-mode','scene','--steps','1000000','--render-config',str(render),'--width','960','--height','540','--fit-camera']
 monitor=None
 with (out/(stem+'.gpu.csv')).open('w') as sample:
  if args.mode=='resource':
   monitor=subprocess.Popen(['nvidia-smi','--query-gpu=timestamp,memory.used,utilization.gpu,utilization.memory','--format=csv','--loop-ms=20'],stdout=sample,stderr=subprocess.PIPE,text=True)
  try:
   process=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env,start_new_session=True)
   stdout,stderr=process.communicate(timeout=seconds+90)
   code=process.returncode
  except subprocess.TimeoutExpired as e:
   os.killpg(process.pid,signal.SIGTERM)
   try:stdout,stderr=process.communicate(timeout=5)
   except subprocess.TimeoutExpired:
    os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate()
   stderr+='\nCollector timeout\n';code=124
  finally:
   if monitor:monitor.terminate();monitor.communicate(timeout=10)
 (out/(stem+'.stdout')).write_text(stdout);(out/(stem+'.stderr')).write_text(stderr)
 (out/(stem+'.command.json')).write_text(json.dumps({'command':cmd,'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),'environment_overrides':{k:v for k,v in env.items() if k.startswith('MAELSTROM_')},'exit':code,'window_s':[15,80] if seconds==90 else ([10,40] if seconds==45 else [5,20]),'mode':args.mode},indent=2))
 print(stem,code,flush=True)
