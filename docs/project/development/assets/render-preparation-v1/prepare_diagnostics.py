from pathlib import Path
import shutil,subprocess,sys
r=Path(__file__).resolve().parent;w=Path(sys.argv[1])
for v in ['control','candidate']:
 dst=w/(v+'-diagnostic');shutil.copytree(w/'control',dst)
 subprocess.run([sys.executable,str(r/'instrument.py'),str(dst)],check=True)
 if v=='candidate':subprocess.run([sys.executable,str(r/'apply_candidate.py'),str(dst)],check=True)
 resource=w/(v+'-resource');shutil.copytree(dst,resource)
 p=resource/'src/lib.rs';p.write_text(p.read_text()+'\npub(crate) mod allocation_probe;\n')
 shutil.copy(r/'allocation_probe.rs',resource/'src/allocation_probe.rs')
 p=resource/'src/render/gpu.rs';s=p.read_text().replace('        let start = Instant::now();\n        crate::path_profile::reset_cpu();','        crate::allocation_probe::Frame::particles(scene.particles.len());\n        let start = Instant::now();\n        crate::path_profile::reset_cpu();');p.write_text(s)

 p=resource/'src/viewer/mod.rs';s=p.read_text().replace('        let frame_start = Instant::now();','        let _allocation_frame=crate::allocation_probe::Frame::begin(0);\n        let frame_start = Instant::now();');p.write_text(s)
