"""Existing opt-in image and motion checks; never concurrent with qualification."""
from pathlib import Path
import subprocess,os,json,hashlib
r=Path(__file__).resolve().parent;w=r.parent;out=r/'legacy-pixels';out.mkdir(exist_ok=False)
for test,name,var in [('viewer_pixels','hardware_images_and_accepted_states_for_matched_viewer_inputs','MAELSTROM_PIXEL'),('particle_rendering','matched_particle_stills_and_motion','MAELSTROM_PARTICLE')]:
 records=[]
 for v in ['control','candidate']:
  target=out/f'{test}-{v}';env=os.environ.copy();env.update(CUDA_HOME='/usr/local/cuda',CARGO_BUILD_JOBS='1',CARGO_TARGET_DIR=str(w/f'{v}-target'))
  env[var+'_INPUTS']=str(r/'legacy-inputs');env[var+'_OUTPUT']=str(target)
  cmd=['cargo','test','--locked','--offline','--release','--features','cuda,viewer','--test',test,name,'--','--exact','--ignored','--nocapture','--test-threads=1']
  with (out/f'{test}-{v}.log').open('w') as log:p=subprocess.run(cmd,cwd=w/v,env=env,stdout=log,stderr=subprocess.STDOUT)
  (out/f'{test}-{v}.command.json').write_text(json.dumps({'command':cmd,'cwd':str(w/v),'environment_overrides':{k:val for k,val in env.items() if k.startswith(('CARGO_','CUDA_','MAELSTROM_'))},'exit':p.returncode},indent=2)+'\n');assert p.returncode==0,(test,v)
  rec=json.loads((target/'images.json').read_text());records.append(rec)
  for row in rec:
   file=target/row['file'];assert file.exists()
   if file.suffix=='.rgba':assert hashlib.sha256(file.read_bytes()).hexdigest()==row['rgba_sha256']
  print(test,v,len(rec),flush=True)
 assert records[0]==records[1],(test,'exact accepted-state/pixel mismatch')
 (out/f'{test}-comparison.json').write_text(json.dumps({'exact_state_and_rgba_records':len(records[0]),'same_adapter_exact_pixels':True},indent=2)+'\n')
