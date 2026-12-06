from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(file,old,new):
 p=root/file;s=p.read_text();assert old in s,(file,old);p.write_text(s.replace(old,new,1))
edit('src/cuda/native.rs','        prepare_download(values, count)?;','''        let prepare_start=std::time::Instant::now();
        prepare_download(values, count)?;
        eprintln!("ACCEPT prepare slot={slot} bytes={bytes} capacity={} ns={}",values.capacity()*size_of::<T>(),prepare_start.elapsed().as_nanos());''')
edit('src/cuda/solver.rs','        self.context\n            .inner\n            .download_into(2, particles.len(), &mut self.host_positions)?;','''        let read_start=std::time::Instant::now();
        self.context.inner.download_into(2, particles.len(), &mut self.host_positions)?;
        eprintln!("ACCEPT position_total ns={}",read_start.elapsed().as_nanos());
        let velocity_start=std::time::Instant::now();''')
edit('src/cuda/solver.rs','        let velocities = &self.host_velocities;','''        eprintln!("ACCEPT velocity_total ns={}",velocity_start.elapsed().as_nanos());
        let pack_start=std::time::Instant::now();
        let velocities = &self.host_velocities;''')
edit('src/cuda/solver.rs','        Ok(CudaStepOutput {','''        eprintln!("ACCEPT pack bytes={} capacity={} ns={}",particles.len()*size_of::<Particle>(),self.host_particles.capacity()*size_of::<Particle>(),pack_start.elapsed().as_nanos());
        Ok(CudaStepOutput {''')
edit('src/simulation/mod.rs','            validate_particles(&particles)?;','''            let validation_start=Instant::now();
            validate_particles(&particles)?;
            eprintln!("ACCEPT host_validation ns={}",validation_start.elapsed().as_nanos());
            let promotion_start=Instant::now();''')
edit('src/simulation/mod.rs','            let previous = std::mem::replace(','            eprintln!("ACCEPT checks_and_device_promote ns={}",promotion_start.elapsed().as_nanos());\n            let swap_start=Instant::now();\n            let previous = std::mem::replace(')
edit('src/simulation/mod.rs','            cuda.recycle_host_particles(previous.particles);','''            cuda.recycle_host_particles(previous.particles);
            eprintln!("ACCEPT swap_and_recycle ns={}",swap_start.elapsed().as_nanos());''')
edit('native/bridge.cpp','#include <','#include <chrono>\n#include <cstdio>\n#include <')
edit('native/bridge.cpp','    Status status=boundary==Boundary::HostAccess ? complete(r) : Status{0,0};','''    const auto start=std::chrono::steady_clock::now();
    Status status=boundary==Boundary::HostAccess ? complete(r) : Status{0,0};
    if (boundary==Boundary::HostAccess) std::fprintf(stderr,"ACCEPT native_wait ns=%lld\\n",(long long)std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now()-start).count());''')
edit('native/bridge.cpp','        else if (action==2 && bytes) code=d.cuMemcpyDtoH_fn(host,r.slots[slot]+offset,bytes);','''        else if (action==2 && bytes) {
            const auto start=std::chrono::steady_clock::now();
            code=d.cuMemcpyDtoH_fn(host,r.slots[slot]+offset,bytes);
            std::fprintf(stderr,"ACCEPT d2h slot=%u bytes=%zu ns=%lld\\n",slot,bytes,(long long)std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now()-start).count());
        }''')
