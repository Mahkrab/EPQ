"""Record the build.rs production fingerprint and individual source/binary identities."""
import hashlib,json,subprocess,sys
from pathlib import Path
root=Path(sys.argv[1]).resolve()
paths=[root/x for x in ['Cargo.toml','Cargo.lock','build.rs']]
for directory in ['src','native','build_support','scenes','config']:
 paths.extend(p for p in (root/directory).rglob('*') if p.is_file())
h=hashlib.sha256();files={}
for p in sorted(paths,key=lambda p:p.relative_to(root).parts):
 name=p.relative_to(root).as_posix();b=p.read_bytes();h.update(name.encode()+b'\0'+len(b).to_bytes(8,'little')+b);files[name]=hashlib.sha256(b).hexdigest()
extras={}
for pattern in ['examples/*.rs','tests/**/*.rs','tests/**/*.cpp','target/release/examples/compact_grid_step_bench','target/release/build/maelstrom-*/out/roundtrip.ptx']:
 for p in root.glob(pattern):
  if p.is_file():extras[p.relative_to(root).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
print(json.dumps({'source_sha256':h.hexdigest(),'files':files,'tools_and_binaries':extras},indent=2))
