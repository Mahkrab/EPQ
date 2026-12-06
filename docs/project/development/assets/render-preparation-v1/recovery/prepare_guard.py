from pathlib import Path
import sys,shutil
r=Path(__file__).resolve().parent;w=Path(sys.argv[1])
for v in ['control','candidate']:
 p=w/(v+'-guard');p.mkdir(exist_ok=True)
 (p/'Cargo.toml').write_text(f'''[package]\nname="render-scene-guard-{v}"\nversion="0.1.0"\nedition="2024"\n[dependencies]\nmaelstrom={{path="../{v}",features=["cuda","viewer"]}}\nsha2={{version="0.11.1",default-features=false}}\nserde_json={{version="1.0.154",features=["float_roundtrip"]}}\n[[bin]]\nname="scene_step_guard"\npath="main.rs"\n''')
 # This harness has its own package: report the library identity from audited manifests.
 s=(r/'scene_step_bench.rs').read_text().replace('env!("MAELSTROM_EXPORT_SOURCE")',f'"{v}-see-source-manifest"')
 (p/'main.rs').write_text(s)

for v in ['control','candidate']:
 p=w/(v+'-guard'); lock=(w/v/'Cargo.lock').read_text(); lock+=f'\n[[package]]\nname = "render-scene-guard-{v}"\nversion = "0.1.0"\ndependencies = ["maelstrom", "serde_json", "sha2"]\n';(p/'Cargo.lock').write_text(lock)
