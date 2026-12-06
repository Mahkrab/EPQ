"""Create isolated diagnostic sources. No production or earlier evidence writes."""
from pathlib import Path
import sys,subprocess,shutil,json,hashlib
r=Path(__file__).resolve().parent;root=r.parents[4];old=r.parent/'render-preparation-v1';w=Path(sys.argv[1]).resolve();w.mkdir(parents=True,exist_ok=True)
for v in ['control','candidate']:
 dst=w/v;dst.mkdir(exist_ok=False)
 for name in subprocess.check_output(['git','-C',str(root/'Maelstrom'),'ls-files','-z']).decode().split('\0'):
  if name and (root/'Maelstrom'/name).is_file():
   p=dst/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/'Maelstrom'/name,p)
 subprocess.run([sys.executable,str(old/'instrument.py'),str(dst)],check=True)
 if v=='candidate':subprocess.run([sys.executable,str(old/'apply_candidate.py'),str(dst)],check=True)
 shutil.copy2(r/'regression_probe.rs',dst/'src/regression_probe.rs')
 p=dst/'src/lib.rs';p.write_text(p.read_text()+'\npub(crate) mod regression_probe;\n')
 def edit(name,a,b):
  p=dst/name;s=p.read_text();assert s.count(a)==1,(v,name,a,s.count(a));p.write_text(s.replace(a,b))
 edit('src/application/worker.rs','        let start = Instant::now();','        crate::regression_probe::begin();\n        let cpu_start=crate::regression_probe::cpu();\n        let start = Instant::now();')
 edit('src/application/worker.rs','match solver.step_with_cancellation(|| {','match solver.step_measured_with_cancellation(true, || {')
 edit('src/application/worker.rs','            Ok(outcome) => {','            Ok((outcome, measurement)) => {\n                let solver_cpu=crate::regression_probe::cpu()-cpu_start;\n                let native=crate::regression_probe::native_take();')
 edit('src/application/worker.rs','                let copy_start = Instant::now();','                let copy_cpu_start=crate::regression_probe::cpu();\n                let copy_start = Instant::now();')
 edit('src/application/worker.rs','                let snapshot_s = copy_start.elapsed().as_secs_f64();','                let snapshot_s = copy_start.elapsed().as_secs_f64();\n                let copy_cpu=crate::regression_probe::cpu()-copy_cpu_start;')
 edit('src/application/worker.rs','                    o.snapshot = Some(snapshot);','                    crate::regression_probe::old_owner(o.snapshot.as_ref().map_or(0,Arc::strong_count));\n                    o.snapshot = Some(snapshot);')
 edit('src/application/worker.rs','                if let Some((trace, at)) = self.acceptance_trace.as_mut().zip(accepted_at) {','                crate::regression_probe::record(outcome.completed_steps,solver_s,solver_cpu,snapshot_s,copy_cpu,publication_s,measurement.stages.unwrap(),native);\n                if let Some((trace, at)) = self.acceptance_trace.as_mut().zip(accepted_at) {')
 edit('src/application/mod.rs','        let mut observation = self.observation.lock().unwrap_or_else(|e| e.into_inner());\n        change(&mut observation);','        let wait=std::time::Instant::now();\n        let mut observation = self.observation.lock().unwrap_or_else(|e| e.into_inner());\n        let wait_s=wait.elapsed().as_secs_f64();\n        let body=std::time::Instant::now();\n        change(&mut observation);\n        crate::regression_probe::publication(wait_s,body.elapsed().as_secs_f64());')
 edit('src/viewer/mod.rs','        self.frames += 1;','        self.frames += 1;') if False else None
 # Sleep is outside observation ownership; only explicitly diagnostic capped runs use it.
 edit('src/viewer/mod.rs','        Ok(())\n    }\n}\nimpl ApplicationHandler for Viewer {','        if let Some(remaining)=std::time::Duration::from_micros(crate::regression_probe::cap_us()).checked_sub(frame_start.elapsed()) {\n            drop(observed);\n            std::thread::sleep(remaining);\n        }\n        Ok(())\n    }\n}\nimpl ApplicationHandler for Viewer {')
 edit('src/render/gpu.rs','        {\n            let mut pass = encoder.begin_render_pass','        for _ in 0..crate::regression_probe::scene_repeats() {\n            let mut pass = encoder.begin_render_pass')
 edit('src/render/gpu.rs','            pass.draw_indexed(0..particle_mesh.count, 0, 0..count);','            if !crate::regression_probe::omit_particles() {\n                pass.draw_indexed(0..particle_mesh.count, 0, 0..count);\n            }')
 # Native host-call clocks only: no changed launch order, operation, stream or PTX.
 p=dst/'native/bridge.cpp';s=p.read_text();s=s.replace('#include <algorithm>','#include <algorithm>\n#include <chrono>\nstatic thread_local double diag_values[8]{};\nextern "C" void maelstrom_diag_take(double *out) { for(unsigned i=0;i<8;++i){out[i]=diag_values[i];diag_values[i]=0;} }\ntemplate<class Call> static auto diag_call(unsigned k,Call call) {auto a=std::chrono::steady_clock::now();auto result=call();diag_values[k]+=std::chrono::duration<double>(std::chrono::steady_clock::now()-a).count();diag_values[k+4]+=1;return result;}')
 for a,b in [
  ('auto code=r.driver.cuStreamSynchronize_fn(r.stream);','auto code=diag_call(0,[&]{return r.driver.cuStreamSynchronize_fn(r.stream);});'),
  ('code=d.cuMemcpyDtoH_fn(host,r.slots[slot]+offset,bytes);','code=diag_call(1,[&]{return d.cuMemcpyDtoH_fn(host,r.slots[slot]+offset,bytes);});'),
  ('code=d.cuMemAlloc_fn(&replacement,bytes);','code=diag_call(3,[&]{return d.cuMemAlloc_fn(&replacement,bytes);});'),
  ('auto code=r.driver.cuLaunchKernel_fn(function,static_cast<unsigned int>((count+threads-1)/threads),\n                1,1,threads,1,1,0,r.stream,args,nullptr);','auto code=diag_call(2,[&]{return r.driver.cuLaunchKernel_fn(function,static_cast<unsigned int>((count+threads-1)/threads),\n                1,1,threads,1,1,0,r.stream,args,nullptr);});')]:
  assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
 p.write_text(s)
 subprocess.run(['cargo','fmt','--manifest-path',str(dst/'Cargo.toml')],check=True)
 manifest={str(p.relative_to(dst)):hashlib.sha256(p.read_bytes()).hexdigest() for p in dst.rglob('*') if p.is_file()};(r/(v+'-probe-manifest.json')).write_text(json.dumps(manifest,indent=2)+'\n')
print(w)
