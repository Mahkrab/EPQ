from pathlib import Path
import shutil,sys
r=Path(__file__).resolve().parent;w=Path(sys.argv[1])
for v in ['control','candidate']:
 dst=w/(v+'-check');shutil.copytree(w/v,dst)
 shutil.copy(r/'render_preparation.rs',dst/'tests/render_preparation.rs')
 p=dst/'src/render/gpu.rs';s=p.read_text();marker='            Ok(self\n                .device\n                .create_buffer_init';assert s.count(marker)==1
 check='''            use sha2::Digest as _;
            let hash: String = sha2::Sha256::digest(&encoded[..]).iter().map(|b|format!("{b:02x}")).collect();
            eprintln!("VERTEX {label} {size} {hash}");
'''
 if v=='candidate':check+='''            let reference:Vec<_>=data.iter().flat_map(|v|v.to_ne_bytes()).collect();
            assert_eq!(encoded,reference,"exact original vertex encoder bytes: {label}");
'''
 p.write_text(s.replace(marker,check+marker))
