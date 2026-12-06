"""Audit the retained experiment without hardware or modifying production source."""
from pathlib import Path
import subprocess,sys,json,hashlib,gzip,tarfile,tempfile,re
r=Path(__file__).resolve().parent;root=r.parents[4]
def sha(b):return hashlib.sha256(b).hexdigest()
def fingerprint(p):
 return json.loads(subprocess.check_output([sys.executable,str(r/'source_identity.py'),str(p)],text=True))
def run(*a):subprocess.run([sys.executable,*map(str,a)],check=True,cwd=r)
# Check file inventory first, before regenerating any derived evidence.
if (r/'SHA256SUMS').exists():
 for line in (r/'SHA256SUMS').read_text().splitlines():
  digest,name=line.split('  ',1);assert sha((r/name).read_bytes())==digest,('manifest',name)
 print('Package SHA256SUMS verified',flush=True)
expected=(r/'control-archive.sha256').read_text().split()[0]
assert sha((r/'control-source.tar.gz').read_bytes())==expected
art=json.loads((r/'artifacts/identities.json').read_text())
with tempfile.TemporaryDirectory(prefix='maelstrom-evidence-audit-') as temp:
 p=Path(temp)
 with tarfile.open(r/'control-source.tar.gz') as t:t.extractall(p,filter='data')
 control=fingerprint(p);assert control['source_sha256']==art['control']['source_identity']['source_sha256']
 assert control['files']==art['control']['source_identity']['files']
 subprocess.run(['patch','--batch','-p1','-i',str(r/'implementation.patch')],cwd=p,check=True,stdout=subprocess.PIPE)
 trial=fingerprint(p);assert trial['source_sha256']==art['candidate']['source_identity']['source_sha256']
 assert trial['files']==art['candidate']['source_identity']['files']
 changed=[k for k in control['files'] if control['files'][k]!=trial['files'][k]];assert changed==['native/solver.cu']
 assert (p/'tests/unit/cuda/compact_grid_tests.rs').read_bytes()==(r/'final_compact_grid_tests.rs').read_bytes()
 assert sha((r/'final_compact_grid_tests.rs').read_bytes())==art['candidate']['source_identity']['tools_and_binaries']['tests/unit/cuda/compact_grid_tests.rs']
print('Independent control archive and complete rejected patch/source/test identity verified',flush=True)
for label,x in art.items():
 b=gzip.decompress((r/f'artifacts/{label}.exe.gz').read_bytes());assert sha(b)==x['executable_sha256'],label
 for digest,size in x['embedded_ptx_sha256'].items():
  ptx=gzip.decompress((r/f'artifacts/{digest}.ptx.gz').read_bytes());assert len(ptx)==size and sha(ptx)==digest and ptx in b,label
 assert x['shader_sha256']==art['control']['shader_sha256'],label
print('Six ordinary/profiling binaries, embedded PTX and unchanged shader sources verified',flush=True)
for name,args in [('audit.py',['--solver-only']),('pair_audit.py',[]),('scene_audit.py',[]),('timeline_audit.py',['--candidate']),('api_audit.py',[]),('ceiling_audit.py',[]),('resource_audit.py',[]),('memory_audit.py',[]),('viewer_v3_audit.py',[]),('report_tables.py',[])]:
 result=subprocess.run([sys.executable,str(r/name),*args],check=True,capture_output=True,text=True)
 print(result.stdout[:1600].rstrip(),flush=True)
# Tie primary process/command records to the archived executables/source maps.
for name in ['qualified-steps','delivered-steps','small-confirmation']:
 meta=json.loads((r/name/'metadata.json').read_text())
 for v in ['control','candidate']:assert meta['sha256'][v]==art[v]['executable_sha256']
 for line in (r/name/'samples.jsonl').read_text().splitlines():
  a=json.loads(line);assert a['source_sha256'].removeprefix('sha256:')==art[a['variant']]['source_identity']['source_sha256']
viewer=json.loads((r/'viewer-v3-summary.json').read_text());assert len(viewer)==38 and all(x['qualified_window'] and 0<=x['indexed_fallback_frames']<=x['frames'] and x['vertex_buffer_creations']==[3] for x in viewer)
for mode in ['comparison','gpu','resource']:
 for p in (r/f'viewer-v3-{mode}').glob('*.command.json'):
  meta=json.loads(p.read_text());v='candidate' if '-candidate' in p.name else 'control'
  assert meta['binary_sha256']==art['viewer-'+v]['executable_sha256']
  stderr=p.with_name(p.name.removesuffix('.command.json')+'.stderr').read_text()
  assert 'D3D12 (NVIDIA GeForce RTX 4070)' in stderr and 'surface_modes=[Fifo]' in stderr and 'width: 960, height: 540' in stderr
  expected_mode='AutoNoVsync' if '-unpaced' in p.name else 'Fifo'
  assert 'present_mode: '+expected_mode in stderr
print('Primary timing sources/executables and all 38 actual viewer backend/present configurations verified',flush=True)
# Verify final checks, never infer skipped/ignored scopes passed.
for name in ['qualified-format','qualified-clippy']:
 s=(r/f'logs/{name}.log').read_text();assert not re.search(r'(^error|error:|Diff in )',s,re.M),name
for name in ['qualified-cuda-grid','qualified-cuda-sort']:
 assert re.search(r'test result: ok\. 52 passed; 0 failed; 0 ignored;', (r/f'logs/{name}.log').read_text()),name
for name in ['qualified-integration-grid','qualified-integration-sort']:
 s=(r/f'logs/{name}.log').read_text();assert re.findall(r'test result: ok\. (\d+) passed; 0 failed; 0 ignored;',s)==['2','8'],name
s=(r/'logs/full-tests.log').read_text();tests=re.findall(r'test result: ok\. (\d+) passed; (\d+) failed; (\d+) ignored;',s)
assert len(tests)==40 and tuple(sum(int(t[i]) for t in tests) for i in range(3))==(397,0,84)
for name in ['qualified-native','qualified-native-sanitizers']:
 assert (r/f'logs/{name}.log').read_text().strip()=='native lifecycle and injected failure checks passed'
for tool in ['memcheck','synccheck','racecheck']:
 for suffix in ['','-large-fill','-large-retry','-grid-fill']:
  s=(r/f'logs/{tool}{suffix}.log').read_text();assert 'test result: ok. 1 passed; 0 failed;' in s
  assert ('RACECHECK SUMMARY: 0 hazards displayed (0 errors, 0 warnings)' if tool=='racecheck' else 'ERROR SUMMARY: 0 errors') in s
print('Final qualified Rust/native/sanitizer log summaries verified; ignored scopes remain labelled',flush=True)
# Compare actual tracked/staged diffs, not just a list of dirty files.
start=json.loads((r/'starting-git-state.json').read_text());now={}
for name,p in [('epq',root),('maelstrom',root/'Maelstrom')]:
 cmd=lambda *a:subprocess.check_output(['git','-C',str(p),*a],text=True)
 now[name]={'head':cmd('rev-parse','HEAD'),'status':cmd('status','--short'),'diff':cmd('diff','--binary'),'staged':cmd('diff','--cached','--binary')}
 for key in ['head','diff','staged']:assert now[name][key]==start[name][key],('production/history preservation',name,key)
 if name=='maelstrom':assert now[name]['status']==start[name]['status']==''
assert fingerprint(root/'Maelstrom')['files']==art['control']['source_identity']['files']
print('Both Git HEAD/index/tracked diffs unchanged; Maelstrom clean; delivered production source byte-identical',flush=True)
# New report links use existing repo-root targets. External references are not invented.
for path in [root/'docs/project/development/performance-simulation-presentation.md',r/'README.md']:
 for target in re.findall(r'\]\((/[^)]+)\)',path.read_text()):assert (root/target.lstrip('/')).exists(),target
digest,name=(r/'assessment.sha256').read_text().strip().split('  ',1)
assert sha((root/name).read_bytes())==digest
if (r/'SHA256SUMS').exists():
 for line in (r/'SHA256SUMS').read_text().splitlines():
  digest,name=line.split('  ',1);assert sha((r/name).read_bytes())==digest,('regenerated evidence changed',name)
 print('Regenerated summaries reproduce the sealed package checksums',flush=True)
print('Assessment hash/links verified. Final decision: Reject.',flush=True)
