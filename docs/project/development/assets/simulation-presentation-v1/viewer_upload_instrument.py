"""Record bytes supplied to graphics APIs on the draw thread, not inferred DMA."""
from pathlib import Path
import sys
r=Path(sys.argv[1])
def edit(file,old,new):
 p=r/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
edit('src/render/gpu.rs','use wgpu::util::DeviceExt;','''use wgpu::util::DeviceExt;
thread_local! { static PROFILE_UPLOAD_BYTES: std::cell::Cell<usize> = const { std::cell::Cell::new(0) }; }
pub(super) fn profile_upload_bytes() -> usize { PROFILE_UPLOAD_BYTES.with(std::cell::Cell::get) }''')
edit('src/render/gpu.rs','        let upload_s = upload_start.elapsed().as_secs_f64();','''        let upload_s = upload_start.elapsed().as_secs_f64();
        PROFILE_UPLOAD_BYTES.with(|v| v.set(uniform.len()*4 + centre_bytes.max(12) + (lines.len()*4).max(12) + (overlay.len()*4).max(12)));''')
p=r/'src/render/mod.rs';p.write_text(p.read_text()+'\npub(crate) fn profile_upload_bytes() -> usize { gpu::profile_upload_bytes() }\n')
edit('src/viewer/profile.rs','        self.rows.push(format!','        let uploaded_bytes=crate::render::profile_upload_bytes();\n        self.rows.push(format!')
edit('src/viewer/profile.rs','{epoch},{particles}','{epoch},{particles},{uploaded_bytes}')
clock='frame_mono_ns' if 'frame_mono_ns' in (r/'src/viewer/profile.rs').read_text() else 'frame_epoch_ns'
edit('src/viewer/profile.rs',clock+',particles',clock+',particles,uploaded_bytes')
