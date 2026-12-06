"""Diagnostic-only snapshot lifetime intervention, independent of the worker."""
from pathlib import Path
import shutil,subprocess,json,hashlib,tarfile
r=Path(__file__).resolve().parent;w=Path('/home/mahkrab/.local/share/maelstrom-experiments/viewer-causal-validation-v1');src=w/'minimal/minimal-candidate';d=w/'lifetime-candidate';shutil.copytree(src,d)
def edit(name,a,b):
 p=d/name;s=p.read_text();assert s.count(a)==1,(name,a,s.count(a));p.write_text(s.replace(a,b))
edit('src/viewer/mod.rs','    profile: Option<profile::Profile>,','    profile: Option<profile::Profile>,\n    diagnostic_retained_observation: Option<crate::application::Observation>,')
edit('src/viewer/mod.rs','            profile: None,','            profile: None,\n            diagnostic_retained_observation: None,')
edit('src/viewer/mod.rs','        Ok(())\n    }\n}\nimpl ApplicationHandler for Viewer {','        if crate::rendering_intervention::retain_observation() {\n            self.diagnostic_retained_observation = observed;\n        }\n        Ok(())\n    }\n}\nimpl ApplicationHandler for Viewer {')
p=d/'src/rendering_intervention.rs';p.write_text(p.read_text()+'''\npub(crate) fn retain_observation()->bool{static X:OnceLock<bool>=OnceLock::new();*X.get_or_init(||std::env::var_os("MAELSTROM_DIAG_RETAIN_OBSERVATION").is_some())}\n''')
subprocess.run(['cargo','fmt','--manifest-path',str(d/'Cargo.toml')],check=True)
manifest={str(p.relative_to(d)):hashlib.sha256(p.read_bytes()).hexdigest() for p in d.rglob('*') if p.is_file()};(r/'lifetime-candidate-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
with tarfile.open(r/'lifetime-sources.tar.gz','w:gz') as t:
 for name in manifest:t.add(d/name,arcname=d.name+'/'+name,recursive=False)
# One bounded extra Observation/Arc. It never supplies render inputs; hash tests
# and the original worker/CUDA code remain independent from this GUI lifetime.
