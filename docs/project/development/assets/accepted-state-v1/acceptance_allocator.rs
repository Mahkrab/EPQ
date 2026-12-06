use std::alloc::{GlobalAlloc, Layout, System};
use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};
struct TraceAllocator;
static LIVE: AtomicUsize = AtomicUsize::new(0);
static PEAK: AtomicUsize = AtomicUsize::new(0);
static EVENTS: AtomicUsize = AtomicUsize::new(0);
static SIZES: [AtomicUsize; 4096] = [const { AtomicUsize::new(0) }; 4096];
static ACTIVE: AtomicUsize = AtomicUsize::new(0);
fn allocation_event(size: usize, free: bool) {
    if free { LIVE.fetch_sub(size, Relaxed); }
    else { let live = LIVE.fetch_add(size, Relaxed)+size; PEAK.fetch_max(live, Relaxed); }
    if ACTIVE.load(Relaxed) != 0 {
        let i=EVENTS.fetch_add(1,Relaxed);
        if i < SIZES.len() { SIZES[i].store(size*2+usize::from(free),Relaxed); }
    }
}
unsafe impl GlobalAlloc for TraceAllocator {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        let p=unsafe { System.alloc(layout) };
        if !p.is_null() { allocation_event(layout.size(),false); } p
    }
    unsafe fn alloc_zeroed(&self, layout: Layout) -> *mut u8 {
        let p=unsafe { System.alloc_zeroed(layout) };
        if !p.is_null() { allocation_event(layout.size(),false); } p
    }
    unsafe fn dealloc(&self,p:*mut u8,layout:Layout) {
        allocation_event(layout.size(),true); unsafe { System.dealloc(p,layout) };
    }
}
#[global_allocator]
static ALLOCATOR: TraceAllocator = TraceAllocator;
