"""Real viewer profiling: fixed 45s lifetime, analyse 10 <= wall_s < 40 only."""
from pathlib import Path
import subprocess,os,json
r=Path(__file__).resolve().parent
out=r/'viewer-dense-exact-spacing';out.mkdir(exist_ok=False)
shapes=[(64,32,32),(64,64,64),(128,128,64),(128,128,128),(256,128,128)]
for mode in ['dense']:
 for dims in shapes:
  n=dims[0]*dims[1]*dims[2]; scene=out/f'{mode}-{n}.toml'
  # Dense: two coincident counted lattices with half as many sites each.
  group_dims=dims if mode=='normal' else (dims[0]//2,dims[1],dims[2])
  groups=''
  for i in range(1 if mode=='normal' else 2):
   groups+=f'\n[[particles.groups]]\nname="block{i}"\nconstruction="lattice"\norigin_m=[0.0,1.0,0.0]\ncounts={list(group_dims)}\nendpoint_rule="counted_half_open"\norder="x_then_y_then_z"\ninitial_velocity_m_s=[0.0,0.0,0.0]\n'
  scene.write_text('schema_version=2\nname="profile"\ndescription="Fixed profiling lattice"\nrandomness="none"\nallow_coincident_particles=true\n[configuration]\nsource="file"\npath="config.toml"\n[particles]\nconstruction="groups"\n'+groups)
  (out/'config.toml').write_text('schema_version=2\nname="profile-model"\ndescription="Profiling model"\n[numerical]\nparticle_spacing_m=0.0625\nfixed_timestep_s=0.0020833333333333333\nsolver_iterations=8\ncorrection_scale=0.0625\nrelaxation_scale=20.0\nexternal_acceleration_m_s2=[0.0,0.0,0.0]\nxsph_viscosity_enabled=false\nvorticity_confinement_enabled=false\n')
  env=os.environ.copy();env.update(MAELSTROM_WINDOW_BACKEND='wayland',MAELSTROM_PARTICLE_RENDERER='impostor',MAELSTROM_VIEW_PROFILE=str(out/f'{mode}-{n}.csv'),MAELSTROM_ACCEPTANCE_PROFILE=str(out/f'{mode}-{n}-accepted.csv'))
  cmd=[str(r/'viewer-profile/target/release/maelstrom'),'view',str(scene),'--backend','cuda','--steps','1000000','--width','960','--height','540','--fit-camera']
  result=subprocess.run(cmd,capture_output=True,text=True,env=env,timeout=100)
  (out/f'{mode}-{n}.stdout').write_text(result.stdout);(out/f'{mode}-{n}.stderr').write_text(result.stderr)
  (out/f'{mode}-{n}.command.json').write_text(json.dumps({'command':cmd,'environment_overrides':{k:v for k,v in env.items() if k.startswith('MAELSTROM_')},'exit':result.returncode},indent=2))
  print(mode,n,result.returncode,flush=True)

