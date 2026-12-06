//! Diagnostic-only coarse worker/driver clocks and explicit counterfactual controls.
use std::{cell::RefCell, io::Write, sync::OnceLock};
unsafe extern "C" { fn maelstrom_diag_take(out:*mut f64); fn clock_gettime(clock:i32,out:*mut Timespec)->i32; }
#[repr(C)] struct Timespec { seconds:i64,nanos:i64 }
pub(crate) fn cpu()->f64 { let mut t=Timespec{seconds:0,nanos:0}; assert_eq!(unsafe{clock_gettime(3,&mut t)},0);t.seconds as f64+t.nanos as f64*1e-9 }
pub(crate) fn native_take()->[f64;8] {let mut a=[0.0;8];unsafe{maelstrom_diag_take(a.as_mut_ptr())};a}
struct Trace { rows:Vec<[f64;25]>, owner:usize, wait:f64,body:f64 }
impl Drop for Trace {fn drop(&mut self){if let Some(path)=std::env::var_os("MAELSTROM_DIAG_WORKER") {let mut f=std::io::BufWriter::new(std::fs::File::create_new(path).unwrap());writeln!(f,"step,solver_wall,solver_cpu,clone_wall,clone_cpu,publication_wall,lock_wait,publication_body,old_arc_count,validation,prediction,neighbours,jacobi,projection,acceptance,sync_wall,download_wall,launch_wall,reserve_wall,sync_calls,download_calls,launch_calls,reserve_calls,reserved0,reserved1").unwrap();for row in &self.rows {for (i,x) in row.iter().enumerate(){if i>0{write!(f,",").unwrap()}write!(f,"{x:.12}").unwrap()}writeln!(f).unwrap()}f.flush().unwrap();}}}
thread_local!{static TRACE:RefCell<Trace>=RefCell::new(Trace{rows:Vec::with_capacity(4096),owner:0,wait:0.0,body:0.0});}
pub(crate) fn begin(){let _=native_take();}
pub(crate) fn old_owner(n:usize){TRACE.with_borrow_mut(|t|t.owner=n)}
pub(crate) fn publication(wait:f64,body:f64){TRACE.with_borrow_mut(|t|{t.wait=wait;t.body=body;})}
pub(crate) fn record(step:u64,solver:f64,cpu:f64,clone:f64,clone_cpu:f64,publication:f64,s:crate::simulation::StageTimes,n:[f64;8]){TRACE.with_borrow_mut(|t|{if t.rows.len()<4096 {let row=[step as f64,solver,cpu,clone,clone_cpu,publication,t.wait,t.body,t.owner as f64,s.validation_and_acceleration_s,s.prediction_s,s.neighbour_search_s,s.jacobi_s,s.projection_s,s.acceptance_s,n[0],n[1],n[2],n[3],n[4],n[5],n[6],n[7],0.0,0.0];t.rows.push(row)}})}
fn number(name:&str,default:u64)->u64{std::env::var(name).map(|s|s.parse().expect("diagnostic integer")).unwrap_or(default)}
pub(crate) fn cap_us()->u64 {static V:OnceLock<u64>=OnceLock::new();*V.get_or_init(||number("MAELSTROM_DIAG_CAP_US",0))}
pub(crate) fn scene_repeats()->u64 {static V:OnceLock<u64>=OnceLock::new();*V.get_or_init(||number("MAELSTROM_DIAG_SCENE_REPEATS",1).clamp(1,4))}
pub(crate) fn omit_particles()->bool {static V:OnceLock<bool>=OnceLock::new();*V.get_or_init(||std::env::var_os("MAELSTROM_DIAG_OMIT_PARTICLES").is_some())}
