"""Diagnostic-only common monotonic publication clock and bounded viewer lifetime."""
from pathlib import Path
import sys,runpy
r=Path(sys.argv[1])
runpy.run_path(str(Path(__file__).with_name('viewer_instrument_v2_initial.py')),run_name='__main__')
def edit(file,old,new):
 p=r/file;s=p.read_text();assert s.count(old)==1,(file,old,s.count(old));p.write_text(s.replace(old,new))
p=r/'src/lib.rs';p.write_text(p.read_text()+'\npub(crate) mod path_profile;\n')
(r/'src/path_profile.rs').write_text('''use std::{sync::OnceLock,time::Instant};
static ORIGIN: OnceLock<Instant> = OnceLock::new();
pub(crate) fn stamp() -> u128 { ORIGIN.get_or_init(Instant::now).elapsed().as_nanos() }
thread_local! { static GPU: std::cell::Cell<Option<(f64,f64)>> = const { std::cell::Cell::new(None) }; }
pub(crate) fn gpu_times() -> Option<(f64,f64)> { GPU.with(std::cell::Cell::get) }
pub(crate) fn record_gpu(scene:f64,overlay:f64) { GPU.with(|v|v.set(Some((scene,overlay)))); }
''')
edit('src/application/worker.rs','fn record(&mut self, step: u64, at: Instant, solver_s: f64, snapshot_s: f64) {','fn record(&mut self, step: u64, at: Instant, published_mono_ns: u128, solver_s: f64, snapshot_s: f64) {')
edit('src/application/worker.rs','std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_nanos()','published_mono_ns')
edit('src/application/worker.rs','                if outcome.completed_steps == self.target {','                let mut published_mono_ns=0;\n                if outcome.completed_steps == self.target {')
edit('src/application/worker.rs','                    o.timings.snapshot_s += snapshot_s;','                    o.timings.snapshot_s += snapshot_s;\n                    published_mono_ns=crate::path_profile::stamp();')
edit('src/application/worker.rs','trace.record(outcome.completed_steps, at, solver_s, snapshot_s);','trace.record(outcome.completed_steps, at, published_mono_ns, solver_s, snapshot_s);')
edit('src/application/worker.rs','published_epoch_ns','published_mono_ns')
edit('src/viewer/profile.rs','std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_nanos()','crate::path_profile::stamp()')
edit('src/viewer/profile.rs','frame_epoch_ns','frame_mono_ns')
edit('src/viewer/profile.rs','self.start.elapsed().as_secs() >= 45','self.start.elapsed().as_secs() >= std::env::var("MAELSTROM_PROFILE_SECONDS").ok().and_then(|s|s.parse().ok()).unwrap_or(45)')
edit('src/viewer/profile.rs','        self.rows.push(format!','''        let gpu=crate::path_profile::gpu_times();
        let gpu_scene=gpu.map(|v|v.0.to_string()).unwrap_or_default();
        let gpu_overlay=gpu.map(|v|v.1.to_string()).unwrap_or_default();
        self.rows.push(format!''')
edit('src/viewer/profile.rs','{epoch},{particles}"','{epoch},{particles},{gpu_scene},{gpu_overlay}"')
edit('src/viewer/profile.rs','frame_mono_ns,particles"','frame_mono_ns,particles,gpu_scene_s,gpu_overlay_s"')
# Bytes are recorded separately after applying this transform.
