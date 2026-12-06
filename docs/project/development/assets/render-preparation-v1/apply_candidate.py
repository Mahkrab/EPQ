"""The single native-byte-view strategy; supports ordinary and diagnostic copies."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/render/gpu.rs';s=p.read_text()
a=s.index('            let mut encoded = crate::storage::vector(size)')
b=s.index('            let encoding_s=',a) if '            let encoding_s=' in s[a:] else s.index('            Ok(self',a)
s=s[:a]+'            let encoded = vertex_bytes(data);\n'+s[b:]
marker='fn bytes(values: &[f32]) -> Vec<u8> {'
assert s.count(marker)==1
s=s.replace(marker,'''/// Borrows the exact native-endian representation previously emitted by to_ne_bytes.
fn vertex_bytes(values: &[f32]) -> &[u8] {
    // SAFETY: f32 has no padding, all its bytes are initialised, and u8 has no
    // invalid bit patterns or additional alignment requirement. size_of_val is
    // the byte extent of this valid slice. The immutable view borrows that same
    // storage, which remains alive through create_buffer_init's contents copy.
    unsafe { std::slice::from_raw_parts(values.as_ptr().cast(), size_of_val(values)) }
}

'''+marker)
s=s.replace('                    contents: &encoded,','                    contents: encoded,')
p.write_text(s)
