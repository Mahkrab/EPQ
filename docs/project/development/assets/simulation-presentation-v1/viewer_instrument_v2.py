"""Add publication/frame epoch correlation to the diagnostic-only viewer export."""
from pathlib import Path
import sys,runpy
r=Path(sys.argv[1])
runpy.run_path(str(Path(__file__).with_name('viewer_instrument.py')),run_name='__main__')
def edit(file,old,new):
 p=r/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
edit('src/application/worker.rs','rows: Vec<(u64, u128)>,','rows: Vec<(u64, u128, u128, f64, f64)>,')
edit('src/application/worker.rs','rows: vec![(0, 0)],','rows: Vec::new(),')
edit('src/application/worker.rs','fn record(&mut self, step: u64, at: Instant) {','fn record(&mut self, step: u64, at: Instant, solver_s: f64, snapshot_s: f64) {')
edit('src/application/worker.rs','.push((step, at.duration_since(self.origin).as_nanos()));','.push((step, at.duration_since(self.origin).as_nanos(), std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_nanos(), solver_s, snapshot_s));')
edit('src/application/worker.rs','writeln!(writer, "step,wall_ns")?;','writeln!(writer, "step,accepted_wall_ns,published_epoch_ns,solver_s,snapshot_s")?;')
edit('src/application/worker.rs','for (step, time) in &self.rows {\n                writeln!(writer, "{step},{time}")?;','for (step, time, epoch, solver, snapshot) in &self.rows {\n                writeln!(writer, "{step},{time},{epoch},{solver},{snapshot}")?;')
edit('src/application/worker.rs','trace.record(outcome.completed_steps, at);','trace.record(outcome.completed_steps, at, solver_s, snapshot_s);')
edit('src/viewer/profile.rs','        self.rows.push(format!','''        let epoch=std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_nanos();
        let particles=observation.and_then(|o|o.snapshot.as_ref()).map_or(0,|s|s.particles().len());
        self.rows.push(format!''')
edit('src/viewer/profile.rs','{present_s:.9},{frame_s:.9}"','{present_s:.9},{frame_s:.9},{epoch},{particles}"')
edit('src/viewer/profile.rs','present_s,redraw_s"','present_s,redraw_s,frame_epoch_ns,particles"')

edit('src/viewer/mod.rs','present_mode: wgpu::PresentMode::Fifo,','present_mode: if std::env::var_os("MAELSTROM_PROFILE_UNCAPPED").is_some() { wgpu::PresentMode::AutoNoVsync } else { wgpu::PresentMode::Fifo },')
edit('src/viewer/mod.rs','self.next_redraw = now + Duration::from_millis(16);','self.next_redraw = now + if std::env::var_os("MAELSTROM_PROFILE_UNCAPPED").is_some() { Duration::ZERO } else { Duration::from_millis(16) };')
edit('src/viewer/mod.rs','let caps = surface.get_capabilities(&adapter);','let caps = surface.get_capabilities(&adapter); eprintln!("PROFILE adapter_features={:?} surface_modes={:?}", adapter.features(), caps.present_modes);')
