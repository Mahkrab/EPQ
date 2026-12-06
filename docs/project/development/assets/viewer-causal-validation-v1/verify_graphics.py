"""Separate exactness/error fixtures; no qualification measurements overlap."""
from pathlib import Path
import subprocess,shutil,os,json,hashlib,gzip
r=Path(__file__).resolve().parent;w=r.parent;old=Path('/home/oliver/.local/share/maelstrom-experiments/render-preparation-v1-recovery');out=r/'graphics-checks';out.mkdir(exist_ok=False)
env=os.environ.copy()
for k in list(env):
 if k.startswith('MAELSTROM_'):env.pop(k)
env.update(CUDA_HOME='/usr/local/cuda',CARGO_BUILD_JOBS='1')
# Run the previously verified independent reference executable, without rebuilding it.
prior=json.loads((old/'evidence/exact-check-rebuild.json').read_text())['control']['executable']['sha256'];matches=[p for p in (old/'control-check-target/release/deps').glob('render_preparation-*') if p.is_file() and os.access(p,os.X_OK) and hashlib.sha256(p.read_bytes()).hexdigest()==prior];assert len(matches)==1,matches
with (out/'control.log').open('w') as f:subprocess.run([str(matches[0]),'--ignored','--nocapture','--test-threads=1'],env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
for name,base in [('crossover','crossover-candidate'),('double-scene','minimal-control')]:
 source=w/(name+'-check');shutil.copytree(w/base,source);shutil.copy2(r/'render_preparation.rs',source/'tests/render_preparation.rs')
 p=source/'src/render/gpu.rs';s=p.read_text();marker='            Ok(self\n                .device\n                .create_buffer_init';assert s.count(marker)==1
 block='''            use sha2::Digest as _;
            let hash:String=sha2::Sha256::digest(&encoded[..]).iter().map(|b|format!("{b:02x}")).collect();
            eprintln!("VERTEX {label} {size} {hash}");
'''
 if name=='crossover':block+='''            let reference:Vec<_>=data.iter().flat_map(|v|v.to_ne_bytes()).collect();
            assert_eq!(encoded,reference,"exact original encoder");
'''
 s=s.replace(marker,block+marker)
 if name=='crossover':s+='\n'+(r/'vertex_byte_tests.rs').read_text()
 p.write_text(s)
 target=w/(name+'-check-target');subprocess.run(['cp','-a','--reflink=auto',str(w/(base+'-target')),str(target)],check=True)
 for pattern in ['release/.fingerprint/maelstrom-*','release/build/maelstrom-*','release/deps/libmaelstrom*','release/deps/maelstrom-*','release/deps/render_preparation-*','release/incremental/maelstrom-*']:
  for p in target.glob(pattern):
   if p.is_dir():shutil.rmtree(p)
   else:p.unlink()
 e=env|{'CARGO_TARGET_DIR':str(target),'MAELSTROM_CROSSOVER_MODE':'rate','MAELSTROM_CROSSOVER_ORDER':'0'}
 if name=='double-scene':e['MAELSTROM_DIAG_SCENE_REPEATS']='2'
 cmd=['cargo','test','--manifest-path',str(source/'Cargo.toml'),'--locked','--offline','--release','--features','cuda,viewer','--test','render_preparation','--','--ignored','--nocapture','--test-threads=1']
 with (out/(name+'.log')).open('w') as f:subprocess.run(cmd,env=e,stdout=f,stderr=subprocess.STDOUT,check=True)
 (out/(name+'.command.json')).write_text(json.dumps({'command':cmd,'environment_overrides':{k:v for k,v in e.items() if k.startswith(('MAELSTROM_','CARGO_','CUDA_'))}},indent=2)+'\n')
 if name=='crossover':
  cmd=['cargo','test','--manifest-path',str(source/'Cargo.toml'),'--locked','--offline','--release','--features','cuda,viewer','--lib','vertex_byte_tests','--','--test-threads=1']
  with (out/'byte-view-unit.log').open('w') as f:subprocess.run(cmd,env=e,stdout=f,stderr=subprocess.STDOUT,check=True)
 for prefix,n in [('VERTEX ',693),('EQUIV ',231)]:
  reference=[x for x in (out/'control.log').read_text().splitlines() if x.startswith(prefix)];candidate=[x for x in (out/(name+'.log')).read_text().splitlines() if x.startswith(prefix)];assert len(reference)==n and reference==candidate,(name,prefix,len(reference),len(candidate))
 print(name,'exact693 vertices/231 RGBA records',flush=True)
(r/'graphics-exactness.json').write_text(json.dumps({'fresh_control_reference_executable_sha256':prior,'crossover_exact_vertex_records':693,'crossover_exact_rgba_records':231,'double_scene_exact_vertex_records':693,'double_scene_exact_rgba_records':231,'byte_view_unit_passed':True,'same_device_policy':'exact GL/D3D12 RTX4070; no pixel tolerance'},indent=2)+'\n')
