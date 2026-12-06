"""Coarse CPU/API attribution, with no per-particle timer calls."""
from pathlib import Path
import sys
r=Path(sys.argv[1])
def edit(file,old,new):
 p=r/file;s=p.read_text();assert s.count(old)==1,(file,old,s.count(old));p.write_text(s.replace(old,new))
p=r/'src/path_profile.rs';p.write_text(p.read_text()+'''
thread_local! { static CPU:std::cell::Cell<([f64;7],usize,u64)>=const{std::cell::Cell::new(([0.0;7],0,0))}; }
pub(crate) fn reset_cpu(){CPU.with(|v|v.set(([0.0;7],0,0)));}
pub(crate) fn cpu_interval(i:usize,s:f64){CPU.with(|v|{let(mut a,n,b)=v.get();a[i]+=s;v.set((a,n,b));});}
pub(crate) fn buffer(encoding:f64,api:f64,capacity:u64){CPU.with(|v|{let(mut a,n,b)=v.get();a[3]+=encoding;a[4]+=api;v.set((a,n+1,b+capacity));});}
pub(crate) fn cpu_stats()->([f64;7],usize,u64){CPU.with(std::cell::Cell::get)}
''')
edit('src/render/gpu.rs','        let start = Instant::now();\n        self.check()?;','        let start = Instant::now();\n        crate::path_profile::reset_cpu();\n        let check_start=Instant::now();\n        self.check()?;\n        crate::path_profile::cpu_interval(5,check_start.elapsed().as_secs_f64());')
edit('src/render/gpu.rs','        self.queue.write_buffer(&self.uniform, 0, &bytes(&uniform));','        let uniform_start=Instant::now();\n        self.queue.write_buffer(&self.uniform, 0, &bytes(&uniform));\n        crate::path_profile::cpu_interval(2,uniform_start.elapsed().as_secs_f64());')
edit('src/render/gpu.rs','        let mut centres = Vec::new();','        let packing_start=Instant::now();\n        let mut centres = Vec::new();')
edit('src/render/gpu.rs','        let mesh_level = if indexed_fallback {','        crate::path_profile::cpu_interval(0,packing_start.elapsed().as_secs_f64());\n        let mesh_level = if indexed_fallback {')
edit('src/render/gpu.rs','        let lines = scene','        let boundary_start=Instant::now();\n        let lines = scene')
edit('src/render/gpu.rs','        let make_buffer = |label, data: &[f32]|','        crate::path_profile::cpu_interval(1,boundary_start.elapsed().as_secs_f64());\n        let make_buffer = |label, data: &[f32]|')
edit('src/render/gpu.rs','            let mut encoded = crate::storage::vector(size)','            let encoding_start=Instant::now();\n            let mut encoded = crate::storage::vector(size)')
edit('src/render/gpu.rs','            Ok(self\n                .device\n                .create_buffer_init','            let encoding_s=encoding_start.elapsed().as_secs_f64();\n            let api_start=Instant::now();\n            let buffer=self\n                .device\n                .create_buffer_init')
edit('src/render/gpu.rs','                    usage: wgpu::BufferUsages::VERTEX,\n                }))','                    usage: wgpu::BufferUsages::VERTEX,\n                });\n            crate::path_profile::buffer(encoding_s,api_start.elapsed().as_secs_f64(),buffer.size());\n            Ok(buffer)')
edit('src/viewer/mod.rs','        let lines = self.lines();','        let overlay_start=Instant::now();\n        let lines = self.lines();')
edit('src/viewer/mod.rs','        let display = self\n            .display','        let overlay_s=overlay_start.elapsed().as_secs_f64();\n        let display = self\n            .display')
edit('src/viewer/mod.rs','        let mut observed = None;','        let mut observed = None;\n        let mut observe_s=0.0;')
edit('src/viewer/mod.rs','            let observation = s.handle.observe();','            let observe_start=Instant::now();\n            let observation = s.handle.observe();\n            observe_s=observe_start.elapsed().as_secs_f64();')
edit('src/viewer/mod.rs','                frame_start.elapsed().as_secs_f64(),','                frame_start.elapsed().as_secs_f64(),observe_s,overlay_s,')
edit('src/viewer/profile.rs','        frame_s: f64,','        frame_s: f64,observe_s:f64,overlay_s:f64,')
edit('src/viewer/profile.rs','        self.rows.push(format!','        let (cpu,buffers,capacity)=crate::path_profile::cpu_stats();\n        let [centres_s,boundaries_s,uniform_s,encoding_s,buffer_api_s,check_s,queue_s]=cpu;\n        self.rows.push(format!')
edit('src/viewer/profile.rs','{gpu_scene},{gpu_overlay}"','{gpu_scene},{gpu_overlay},{centres_s},{boundaries_s},{uniform_s},{encoding_s},{buffer_api_s},{observe_s},{overlay_s},{check_s},{queue_s},{buffers},{capacity}"')
edit('src/viewer/profile.rs','gpu_scene_s,gpu_overlay_s"','gpu_scene_s,gpu_overlay_s,centres_s,boundaries_s,uniform_s,encoding_s,buffer_api_s,observe_s,overlay_s,check_s,queue_s,vertex_buffer_creations,vertex_buffer_capacity_bytes"')

edit('src/render/gpu.rs','        self.queue.submit([encoder.finish()]);','        let command=encoder.finish();\n        let queue_start=Instant::now();\n        self.queue.submit([command]);\n        crate::path_profile::cpu_interval(6,queue_start.elapsed().as_secs_f64());')
edit('src/render/gpu.rs','        self.check()?;\n        Ok(DrawTimings {','        let check_start=Instant::now();\n        self.check()?;\n        crate::path_profile::cpu_interval(5,check_start.elapsed().as_secs_f64());\n        Ok(DrawTimings {')
