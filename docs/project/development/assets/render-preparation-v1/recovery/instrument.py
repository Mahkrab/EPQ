"""Diagnostic-only transforms; no candidate production logic is installed here."""
from pathlib import Path
import runpy,sys
r=Path(sys.argv[1]); here=Path(__file__).resolve().parent
old=here/'prior-instrumentation'
for name in ['viewer_instrument_v3.py','graphics_timestamps.py','viewer_cpu_instrument.py','viewer_upload_instrument.py','viewer_publication_instrument.py','viewer_config_instrument.py','viewer_chain_clock.py']:
 runpy.run_path(str(old/name),run_name='__main__')
def edit(file,a,b):
 p=r/file;s=p.read_text();assert s.count(a)==1,(file,a,s.count(a));p.write_text(s.replace(a,b))
p=r/'src/path_profile.rs';p.write_text(p.read_text()+'''
thread_local! {static DETAIL:std::cell::Cell<[f64;5]>=const{std::cell::Cell::new([0.0;5])};}
pub(crate) fn detail(i:usize,s:f64){DETAIL.with(|v|{let mut a=v.get();a[i]=s;v.set(a);});}
pub(crate) fn details()->[f64;5]{DETAIL.with(std::cell::Cell::get)}
''')
edit('src/render/gpu.rs','        scene\n            .camera','        let validation_start=Instant::now();\n        scene\n            .camera')
edit('src/render/gpu.rs','        let packing_start=Instant::now();','        crate::path_profile::detail(0,validation_start.elapsed().as_secs_f64());\n        let packing_start=Instant::now();\n        let allocation_start=Instant::now();')
edit('src/render/gpu.rs','        let mut indexed_fallback = false;','        crate::path_profile::detail(1,allocation_start.elapsed().as_secs_f64());\n        let mut indexed_fallback = false;')
edit('src/render/gpu.rs','            for value in data {','            let allocation_s=encoding_start.elapsed().as_secs_f64();\n            if label=="accepted centres" {crate::path_profile::detail(2,allocation_s);}\n            for value in data {')
edit('src/viewer/profile.rs','        self.rows.push(format!','        let [validation_s,centre_allocation_s,encoding_allocation_s,unused3,unused4]=crate::path_profile::details();\n        self.rows.push(format!')
edit('src/viewer/profile.rs','{acquired_mono_ns}"','{acquired_mono_ns},{validation_s},{centre_allocation_s},{encoding_allocation_s},{unused3},{unused4}"')
edit('src/viewer/profile.rs','scale_factor,acquired_mono_ns"','scale_factor,acquired_mono_ns,validation_s,centre_allocation_s,encoding_allocation_s,unused3,unused4"')

edit('src/viewer/model.rs','        self.start(spec, presentation, camera.clone())?;','        eprintln!("PROFILE fitted_camera={camera:?}");\n        self.start(spec, presentation, camera.clone())?;')
