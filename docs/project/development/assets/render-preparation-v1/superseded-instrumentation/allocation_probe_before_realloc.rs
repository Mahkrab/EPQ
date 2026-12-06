//! Diagnostic only. No allocator hooks are linked into ordinary qualification.
use std::{alloc::{GlobalAlloc,Layout,System},cell::UnsafeCell,sync::atomic::{AtomicUsize,Ordering::Relaxed}};
struct Allocator;
#[global_allocator] static ALLOCATOR:Allocator=Allocator;
static LIVE:AtomicUsize=AtomicUsize::new(0);
static PEAK:AtomicUsize=AtomicUsize::new(0);
struct Events { active:bool, count:usize, particles:usize, sizes:[i64;16384] }
thread_local! {static TRACE:UnsafeCell<Events>=const{UnsafeCell::new(Events{active:false,count:0,particles:0,sizes:[0;16384]})};}
fn event(size:usize,free:bool){
    if free {LIVE.fetch_sub(size,Relaxed);}else{let live=LIVE.fetch_add(size,Relaxed)+size;PEAK.fetch_max(live,Relaxed);}
    let _=TRACE.try_with(|trace|{
        // SAFETY: thread-local, no callbacks or allocations during this access.
        let trace=unsafe{&mut *trace.get()};
        if trace.active {if trace.count<trace.sizes.len(){trace.sizes[trace.count]=if free{-(size as i64)}else{size as i64};}trace.count+=1;}
    });
}
unsafe impl GlobalAlloc for Allocator {
    unsafe fn alloc(&self,l:Layout)->*mut u8 {let p=unsafe{System.alloc(l)};if !p.is_null(){event(l.size(),false);}p}
    unsafe fn alloc_zeroed(&self,l:Layout)->*mut u8 {let p=unsafe{System.alloc_zeroed(l)};if !p.is_null(){event(l.size(),false);}p}
    unsafe fn dealloc(&self,p:*mut u8,l:Layout){event(l.size(),true);unsafe{System.dealloc(p,l)}}
}
pub(crate) struct Frame;
impl Frame {
 pub(crate) fn begin(particles:usize)->Self {TRACE.with(|v|{let v=unsafe{&mut*v.get()};v.count=0;v.particles=particles;v.active=true;});Self}
 pub(crate) fn particles(particles:usize){TRACE.with(|v|{let v=unsafe{&mut*v.get()};v.particles=particles;});}
}
impl Drop for Frame {
 fn drop(&mut self){TRACE.with(|v|{let v=unsafe{&mut*v.get()};v.active=false;let sizes=&v.sizes[..v.count.min(v.sizes.len())];eprintln!("ALLOC_FRAME {}",serde_json::json!({"particles":v.particles,"events":v.count,"sizes":sizes,"truncated":v.count>v.sizes.len(),"live_rust_requested_bytes":LIVE.load(Relaxed),"peak_rust_requested_bytes":PEAK.load(Relaxed),"stamp_ns":crate::path_profile::stamp()}));});}
}
