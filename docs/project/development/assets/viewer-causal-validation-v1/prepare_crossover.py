"""Within-process interventions to control context/regime variability."""
from pathlib import Path
import shutil,subprocess,json,hashlib,tarfile
r=Path(__file__).resolve().parent;w=Path('/home/mahkrab/.local/share/maelstrom-experiments/viewer-causal-validation-v1');d=w/'crossover-candidate';shutil.copytree(w/'lifetime-candidate',d)
p=d/'src/rendering_intervention.rs';s=p.read_text();hash_code=s[s.index('// Correctness-only'):];(r/'crossover-hash-helper.rs').write_text(hash_code)
config='''use std::sync::{OnceLock,atomic::{AtomicU64,Ordering}};
static STEP:AtomicU64=AtomicU64::new(0);
pub(crate) fn set_step(step:u64){STEP.store(step,Ordering::Relaxed);}
fn mode()->&'static str{static X:OnceLock<String>=OnceLock::new();X.get_or_init(||std::env::var("MAELSTROM_CROSSOVER_MODE").unwrap()).as_str()}
fn order()->bool{static X:OnceLock<bool>=OnceLock::new();*X.get_or_init(||std::env::var("MAELSTROM_CROSSOVER_ORDER").unwrap_or_default()=="1")}
// A/B/B/A, then A/B; the complement balances each exact accepted step.
fn phase_b()->bool{let step=STEP.load(Ordering::Relaxed);if !(200..500).contains(&step){return false;}matches!(((step-200)/50)%4,1|2)^order()}
pub(crate) fn cap_us()->u64{match mode(){"rate"=>if phase_b(){42000}else{0},"draw"=>22000,"lifetime"=>42000,_=>panic!("unknown crossover")}}
pub(crate) fn scene_repeats()->u64{1}
pub(crate) fn omit_particles()->bool{mode()=="draw"&&phase_b()}
pub(crate) fn retain_observation()->bool{if mode()=="lifetime"{phase_b()}else{true}}
'''
p.write_text(config+hash_code)
p=d/'src/viewer/mod.rs';s=p.read_text();needle='            let observation = s.handle.observe();';assert s.count(needle)==1;s=s.replace(needle,needle+'\n            crate::rendering_intervention::set_step(observation.snapshot.as_ref().map_or(0,|s|s.completed_steps()));');needle='            self.diagnostic_retained_observation = observed;\n        }';assert s.count(needle)==1;s=s.replace(needle,'            self.diagnostic_retained_observation = observed;\n        } else {\n            self.diagnostic_retained_observation = None;\n        }');p.write_text(s)
subprocess.run(['cargo','fmt','--manifest-path',str(d/'Cargo.toml')],check=True)
m={str(p.relative_to(d)):hashlib.sha256(p.read_bytes()).hexdigest() for p in d.rglob('*') if p.is_file()};(r/'crossover-candidate-manifest.json').write_text(json.dumps(m,indent=2)+'\n')
with tarfile.open(r/'crossover-sources.tar.gz','w:gz') as t:
 for name in m:t.add(d/name,arcname=d.name+'/'+name,recursive=False)
s=(r/'build_lifetime.py').read_text().replace('lifetime-','crossover-').replace('lifetime-sources','crossover-sources').replace('Lifetime numerical','Crossover numerical');(r/'build_crossover.py').write_text(s)
