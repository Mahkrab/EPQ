from pathlib import Path
import sys
p=Path(sys.argv[1])/'native/bridge.cpp';s=p.read_text();old='            code=d.cuMemAlloc_fn(&replacement,bytes);';new='''            std::size_t prior=diagnostic_allocation_bytes;
            for (auto capacity : r.capacities) prior+=capacity;
            std::fprintf(stderr,"DEVICE_ALLOC slot=%u requested=%zu previous=%zu live_before=%zu transient_requested=%zu\\n",slot,bytes,r.capacities[slot],prior,prior+bytes);
            code=d.cuMemAlloc_fn(&replacement,bytes);''';assert old in s;s=s.replace(old,new,1);p.write_text(s)
