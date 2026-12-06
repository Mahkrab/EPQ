"""Record actual drawable geometry, scale factor, and resolved surface configuration."""
from pathlib import Path
import sys
r=Path(sys.argv[1])
def edit(file,old,new):
 p=r/file;s=p.read_text();assert s.count(old)==1,(file,old,s.count(old));p.write_text(s.replace(old,new))
p=r/'src/path_profile.rs';p.write_text(p.read_text()+'''
thread_local! { static FRAME:std::cell::Cell<(u32,u32,bool)>=const{std::cell::Cell::new((0,0,false))}; }
pub(crate) fn frame_config(w:u32,h:u32,impostor:bool){FRAME.with(|v|v.set((w,h,impostor)));}
pub(crate) fn get_frame_config()->(u32,u32,bool){FRAME.with(std::cell::Cell::get)}
''')
edit('src/render/gpu.rs','        let particle_mesh = if use_impostor {','        crate::path_profile::frame_config(scene.width,scene.height,use_impostor);\n        let particle_mesh = if use_impostor {')
edit('src/viewer/mod.rs','        surface.configure(&graphics.device, &config);','        eprintln!("PROFILE surface_config={config:?} scale_factor={}", window.scale_factor());\n        surface.configure(&graphics.device, &config);')
edit('src/viewer/mod.rs','frame_start.elapsed().as_secs_f64(),observe_s,overlay_s,','frame_start.elapsed().as_secs_f64(),observe_s,overlay_s,window.scale_factor(),')
edit('src/viewer/profile.rs','frame_s: f64,observe_s:f64,overlay_s:f64,','frame_s: f64,observe_s:f64,overlay_s:f64,scale_factor:f64,')
edit('src/viewer/profile.rs','        self.rows.push(format!','        let (frame_width,frame_height,used_impostor)=crate::path_profile::get_frame_config();\n        self.rows.push(format!')
edit('src/viewer/profile.rs','{capacity},{skipped}"','{capacity},{skipped},{frame_width},{frame_height},{used_impostor},{scale_factor}"')
edit('src/viewer/profile.rs','vertex_buffer_capacity_bytes,skipped_surfaces"','vertex_buffer_capacity_bytes,skipped_surfaces,frame_width,frame_height,used_impostor,scale_factor"')
