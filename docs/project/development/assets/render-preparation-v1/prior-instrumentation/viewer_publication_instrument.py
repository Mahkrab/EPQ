"""Publication locking/drop wall time and cumulative skipped-surface attempts."""
from pathlib import Path
import sys
r=Path(sys.argv[1])
def edit(file,old,new):
 p=r/file;s=p.read_text();assert s.count(old)==1,(file,old,s.count(old));p.write_text(s.replace(old,new))
edit('src/application/worker.rs','rows: Vec<(u64, u128, u128, f64, f64)>,','rows: Vec<(u64, u128, u128, f64, f64, f64)>,')
edit('src/application/worker.rs','published_mono_ns: u128, solver_s: f64, snapshot_s: f64) {','published_mono_ns: u128, solver_s: f64, snapshot_s: f64, publication_s:f64) {')
edit('src/application/worker.rs','published_mono_ns, solver_s, snapshot_s));','published_mono_ns, solver_s, snapshot_s, publication_s));')
edit('src/application/worker.rs','published_mono_ns,solver_s,snapshot_s"','published_mono_ns,solver_s,snapshot_s,publication_s"')
edit('src/application/worker.rs','for (step, time, epoch, solver, snapshot) in &self.rows {','for (step, time, epoch, solver, snapshot, publication) in &self.rows {')
edit('src/application/worker.rs','"{step},{time},{epoch},{solver},{snapshot}"','"{step},{time},{epoch},{solver},{snapshot},{publication}"')
edit('src/application/worker.rs','                self.shared.update(|o| {\n                    o.status = self.status;','                let publication_start=Instant::now();\n                self.shared.update(|o| {\n                    o.status = self.status;')
edit('src/application/worker.rs','                if let Some((trace, at)) = self.acceptance_trace.as_mut().zip(accepted_at) {','                let publication_s=publication_start.elapsed().as_secs_f64();\n                if let Some((trace, at)) = self.acceptance_trace.as_mut().zip(accepted_at) {')
edit('src/application/worker.rs','trace.record(outcome.completed_steps, at, published_mono_ns, solver_s, snapshot_s);','trace.record(outcome.completed_steps, at, published_mono_ns, solver_s, snapshot_s, publication_s);')
p=r/'src/path_profile.rs';p.write_text(p.read_text()+'''
thread_local! {static SKIPPED:std::cell::Cell<u64>=const{std::cell::Cell::new(0)};}
pub(crate) fn skip_surface(){SKIPPED.with(|v|v.set(v.get()+1));}
pub(crate) fn skipped_surfaces()->u64{SKIPPED.with(std::cell::Cell::get)}
''')
edit('src/viewer/mod.rs','wgpu::CurrentSurfaceTexture::Timeout | wgpu::CurrentSurfaceTexture::Occluded => {\n                return Ok(());','wgpu::CurrentSurfaceTexture::Timeout | wgpu::CurrentSurfaceTexture::Occluded => {\n                crate::path_profile::skip_surface();\n                return Ok(());')
edit('src/viewer/mod.rs','wgpu::CurrentSurfaceTexture::Outdated => {','wgpu::CurrentSurfaceTexture::Outdated => {\n                crate::path_profile::skip_surface();')
edit('src/viewer/profile.rs','        self.rows.push(format!','        let skipped=crate::path_profile::skipped_surfaces();\n        self.rows.push(format!')
edit('src/viewer/profile.rs','{buffers},{capacity}"','{buffers},{capacity},{skipped}"')
edit('src/viewer/profile.rs','vertex_buffer_capacity_bytes"','vertex_buffer_capacity_bytes,skipped_surfaces"')
