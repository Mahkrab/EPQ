"""Rendering interventions without worker/native/stage instrumentation."""
from pathlib import Path
import subprocess,shutil,json,tarfile,hashlib
r=Path(__file__).resolve().parent;root=r.parents[4];w=Path('/home/mahkrab/.local/share/maelstrom-experiments/viewer-causal-validation-v1/minimal');w.mkdir(parents=True,exist_ok=True)
for v in ['control','candidate']:
 d=w/('minimal-'+v);d.mkdir(exist_ok=False)
 for name in subprocess.check_output(['git','-C',str(root/'Maelstrom'),'ls-files','-z']).decode().split('\0'):
  if name and (root/'Maelstrom'/name).is_file():p=d/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/'Maelstrom'/name,p)
 if v=='candidate':subprocess.run(['python3',str(r.parent/'render-preparation-v1/apply_candidate.py'),str(d)],check=True)
 p=d/'src/lib.rs';p.write_text(p.read_text()+'\npub(crate) mod rendering_intervention;\n')
 (d/'src/rendering_intervention.rs').write_text('''use std::sync::OnceLock;
fn number(name:&str,default:u64)->u64{std::env::var(name).map(|s|s.parse().unwrap()).unwrap_or(default)}
pub(crate) fn cap_us()->u64{static X:OnceLock<u64>=OnceLock::new();*X.get_or_init(||number("MAELSTROM_DIAG_CAP_US",0))}
pub(crate) fn scene_repeats()->u64{static X:OnceLock<u64>=OnceLock::new();*X.get_or_init(||number("MAELSTROM_DIAG_SCENE_REPEATS",1))}
pub(crate) fn omit_particles()->bool{static X:OnceLock<bool>=OnceLock::new();*X.get_or_init(||std::env::var_os("MAELSTROM_DIAG_OMIT_PARTICLES").is_some())}
''')
 def edit(name,a,b):
  p=d/name;s=p.read_text();assert s.count(a)==1,(name,a,s.count(a));p.write_text(s.replace(a,b))
 edit('src/viewer/mod.rs','            WindowEvent::RedrawRequested => {\n                if let Err(e) = self.redraw() {\n                    self.close(Some(e));\n                }\n            }','''            WindowEvent::RedrawRequested => {
                let started=Instant::now();
                if let Err(e)=self.redraw(){self.close(Some(e));}
                let cap=crate::rendering_intervention::cap_us();
                if cap>0 {if let Some(remaining)=Duration::from_micros(cap).checked_sub(started.elapsed()){std::thread::sleep(remaining);}}
            }''')
 edit('src/render/gpu.rs','        {\n            let mut pass = encoder.begin_render_pass','        for _ in 0..crate::rendering_intervention::scene_repeats() {\n            let mut pass = encoder.begin_render_pass')
 edit('src/render/gpu.rs','            pass.draw_indexed(0..particle_mesh.count, 0, 0..count);','            if !crate::rendering_intervention::omit_particles(){pass.draw_indexed(0..particle_mesh.count,0,0..count);}')
 subprocess.run(['cargo','fmt','--manifest-path',str(d/'Cargo.toml')],check=True)
 manifest={str(p.relative_to(d)):hashlib.sha256(p.read_bytes()).hexdigest() for p in d.rglob('*') if p.is_file()};(r/f'minimal-{v}-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
with tarfile.open(r/'minimal-sources.tar.gz','w:gz') as t:
 for v in ['control','candidate']:
  d=w/('minimal-'+v)
  for name in json.loads((r/f'minimal-{v}-manifest.json').read_text()):t.add(d/name,arcname=d.name+'/'+name,recursive=False)
