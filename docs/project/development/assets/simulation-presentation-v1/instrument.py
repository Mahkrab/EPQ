"""Apply diagnostic-only device clocks and timed viewer shutdown to a fresh export."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(name, old, new):
 p=root/name;s=p.read_text();assert s.count(old)==1,(name,old,s.count(old));p.write_text(s.replace(old,new))
edit('native/bridge.cpp','#include <cuda.h>','#include <cuda.h>\n#include <chrono>\n#include <cstdio>\n#include <cstdlib>')
edit('native/bridge.cpp','    X(cuLaunchKernel, "cuLaunchKernel")','''    X(cuLaunchKernel, "cuLaunchKernel") \\
    X(cuEventCreate, "cuEventCreate") X(cuEventRecord, "cuEventRecord") \\
    X(cuEventElapsedTime, "cuEventElapsedTime") X(cuEventDestroy, "cuEventDestroy_v2")''')
edit('native/bridge.cpp','    bool pending = false;','''    bool pending = false;
    struct Sample { CUevent first,last; unsigned int op,grid,block; long long api_ns; };
    Sample samples[128]{};
    unsigned int sample_count=0;''')
edit('native/bridge.cpp','    r.pending=false;','''    for (unsigned int i=0;i<r.sample_count;++i) {
        auto &s=r.samples[i]; float ms=0;
        auto result=r.driver.cuEventElapsedTime_fn(&ms,s.first,s.last);
        std::fprintf(stderr,"DEVICE op=%u grid=%u block=%u ms=%.9g api_ns=%lld result=%d\\n",s.op,s.grid,s.block,ms,s.api_ns,int(result));
        r.driver.cuEventDestroy_fn(s.first);r.driver.cuEventDestroy_fn(s.last);
    }
    r.sample_count=0;
    r.pending=false;''')
edit('native/bridge.cpp','            auto code=r.driver.cuLaunchKernel_fn(function,static_cast<unsigned int>((count+threads-1)/threads),','''            if (r.sample_count==128) std::abort();
            auto &sample=r.samples[r.sample_count++];
            sample.op=kernel_operation;sample.grid=static_cast<unsigned int>((count+threads-1)/threads);sample.block=threads;
            if(r.driver.cuEventCreate_fn(&sample.first,0) || r.driver.cuEventCreate_fn(&sample.last,0)) std::abort();
            if(r.driver.cuEventRecord_fn(sample.first,r.stream)) std::abort();
            const auto before=std::chrono::steady_clock::now();
            auto code=r.driver.cuLaunchKernel_fn(function,static_cast<unsigned int>((count+threads-1)/threads),''')
edit('native/bridge.cpp','            return {code,code==CUDA_SUCCESS ? 0 : 9};','''            sample.api_ns=std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now()-before).count();
            if(r.driver.cuEventRecord_fn(sample.last,r.stream)) std::abort();
            return {code,code==CUDA_SUCCESS ? 0 : 9};''')
# Keep auto-close diagnostic-only; exercise the real event loop and cooperative join.
edit('src/viewer/mod.rs','        let now = Instant::now();','''        if self.profile.as_ref().is_some_and(|p| p.expired()) { self.close(None); return; }
        let now = Instant::now();''')
edit('src/viewer/profile.rs','    pub(super) fn record(','    pub(super) fn expired(&self) -> bool { self.start.elapsed().as_secs() >= 45 }\n    pub(super) fn record(')
