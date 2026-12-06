"""Common-clock step start, acceptance, publication, acquisition and presentation marks."""
from pathlib import Path
import sys
r=Path(sys.argv[1])
def edit(file,old,new):
 p=r/file;s=p.read_text();assert s.count(old)==1,(file,old,s.count(old));p.write_text(s.replace(old,new))
p=r/'src/path_profile.rs';p.write_text(p.read_text()+'''
pub(crate) fn stamp_at(at:Instant)->u128 { at.checked_duration_since(*ORIGIN.get_or_init(Instant::now)).map_or(0,|v|v.as_nanos()) }
''')
edit('src/application/worker.rs','rows: Vec<(u64, u128, u128, f64, f64, f64)>,','rows: Vec<(u64, u128, u128, u128, f64, f64, f64)>,')
edit('src/application/worker.rs','    origin: Instant,\n','')
edit('src/application/worker.rs','                origin: Instant::now(),\n','')
edit('src/application/worker.rs','step: u64, at: Instant, published_mono_ns','step: u64, step_start: Instant, at: Instant, published_mono_ns')
edit('src/application/worker.rs','(step, at.duration_since(self.origin).as_nanos(), published_mono_ns','(step, crate::path_profile::stamp_at(step_start), crate::path_profile::stamp_at(at), published_mono_ns')
edit('src/application/worker.rs','step,accepted_wall_ns,published_mono_ns','step,step_start_mono_ns,accepted_mono_ns,published_mono_ns')
edit('src/application/worker.rs','for (step, time, epoch, solver, snapshot, publication) in &self.rows {','for (step, started, time, epoch, solver, snapshot, publication) in &self.rows {')
edit('src/application/worker.rs','{step},{time},{epoch},{solver},{snapshot},{publication}','{step},{started},{time},{epoch},{solver},{snapshot},{publication}')
edit('src/application/worker.rs','trace.record(outcome.completed_steps, at, published_mono_ns','trace.record(outcome.completed_steps, start, at, published_mono_ns')
edit('src/viewer/mod.rs','        let mut observe_s=0.0;','        let mut observe_s=0.0;\n        let mut acquired_mono_ns=0;')
edit('src/viewer/mod.rs','            observe_s=observe_start.elapsed().as_secs_f64();','            observe_s=observe_start.elapsed().as_secs_f64();\n            acquired_mono_ns=crate::path_profile::stamp();')
edit('src/viewer/mod.rs','observe_s,overlay_s,window.scale_factor(),','observe_s,overlay_s,window.scale_factor(),acquired_mono_ns,')
edit('src/viewer/profile.rs','overlay_s:f64,scale_factor:f64,','overlay_s:f64,scale_factor:f64,acquired_mono_ns:u128,')
edit('src/viewer/profile.rs','{used_impostor},{scale_factor}"','{used_impostor},{scale_factor},{acquired_mono_ns}"')
edit('src/viewer/profile.rs','used_impostor,scale_factor"','used_impostor,scale_factor,acquired_mono_ns"')
