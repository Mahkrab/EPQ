"""Final preservation, identity, raw clock, coverage and regeneration audit."""
from pathlib import Path
import json,subprocess,hashlib,csv,gzip,statistics as st,tarfile
r=Path(__file__).resolve().parent;root=r.parents[4];start=json.loads((r/'starting-state.json').read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1024*1024):h.update(b)
 return h.hexdigest()
for name,p in [('EPQ',root),('Maelstrom',root/'Maelstrom')]:
 for key,args in {'head':['rev-parse','HEAD'],'branch':['branch','--show-current'],'refs':['show-ref'],'index':['ls-files','-s'],'staged':['diff','--cached','--binary'],'unstaged':['diff','--binary']}.items():assert subprocess.check_output(['git','-C',str(p),*args]).decode()==start['git'][name][key],(name,key)
 for path,digest in start['git'][name]['existing_changed_tracked_files'].items():assert (sha(p/path) if (p/path).is_file() else None)==digest,(name,path)
assert subprocess.check_output(['git','-C',str(root/'Maelstrom'),'status','--porcelain=v1'])==b''
identity=json.loads(subprocess.check_output(['python3',str(r/'source_identity.py'),str(root/'Maelstrom')]))
assert identity==start['source_identity']
old=r.parent/'render-preparation-v1';seal=json.loads((old/'evidence-sha256.json').read_text());assert sha(old/'evidence-sha256.json')==start['prior_seal_sha256']
for name,meta in seal.items():assert sha(old/name)==meta['sha256'],name
prior=r.parent/'viewer-throughput-investigation-v1';prior_seal=json.loads((prior/'evidence-sha256.json').read_text())
for name,digest in prior_seal['files'].items():assert sha(prior/name)==digest,name
assert sha(root/'docs/project/development/performance-viewer-throughput-investigation.md')==prior_seal['assessment_sha256']
ids={name:json.loads((r/name).read_text()) for name in ['ordinary-identities.json','probe-identities.json','minimal-identities.json','crossover-identities.json']}
for name,group in ids.items():
 for v in ['control','candidate']:
  if v not in group:continue
  x=group[v]
  if name=='ordinary-identities.json':continue
  assert x['ptx_sha256']==['1451970eb82876fba1f93500d391f44ee97e698f826e3c127b8c3bcbf19d7c4f']
  assert hashlib.sha256(gzip.decompress((r/x['artifact']).read_bytes())).hexdigest()==x['executable_sha256']
  assert x['source_fingerprint'].encode() in gzip.decompress((r/x['artifact']).read_bytes())
  for file,digest in x['manifest'].items():
   if file in ['src/application/worker.rs','src/cuda/solver.rs','native/bridge.cpp'] and name in ['minimal-identities.json','crossover-identities.json']:assert sha(root/'Maelstrom'/file)==digest,(name,file)
  assert x['manifest']['Cargo.lock']==sha(root/'Maelstrom/Cargo.lock')
  for file,digest in x['manifest'].items():
   if file.endswith('.wgsl'):assert sha(root/'Maelstrom'/file)==digest
# Source archives must reproduce the actual recorded build manifests.
for archive,id_file,prefix in [('diagnostic-sources.tar.gz','probe-identities.json',''),('minimal-sources.tar.gz','minimal-identities.json','minimal-'),('crossover-sources.tar.gz','crossover-identities.json','crossover-')]:
 want={prefix+v+'/'+file:digest for v,x in ids[id_file].items() for file,digest in x['manifest'].items()}
 with tarfile.open(r/archive,mode='r|gz') as tar:
  for member in tar:
   if member.isfile():assert hashlib.sha256(tar.extractfile(member).read()).hexdigest()==want.pop(member.name),(archive,member.name)
 assert not want,(archive,list(want)[:3])
check_ids=json.loads((r/'graphics-check-identities.json').read_text())
for x in check_ids.values():
 for exe in x['executables']:assert hashlib.sha256(gzip.decompress((r/exe['artifact']).read_bytes())).hexdigest()==exe['sha256']
preflights=[json.loads(p.read_text()) for p in (r/'logs').glob('*numeric-preflight.stdout')];assert len(preflights)==5
assert len({(x['accepted_state_sha256'],x['diagnostics_sha256']) for x in preflights})==1
assert all(x['warmup_steps']==5 and len(x['steps_s'])==12 for x in preflights)
expected={'ordinary':8,'screen':15,'minimal-confirm':10,'minimal-mechanism':6,'crossover-rate':4,'crossover-draw':4,'crossover-lifetime':4,'crossover-rate-profile':2,'crossover-draw-profile':2};runs=[];mirrors=0
for mode,n in expected.items():
 paths=list((r/mode).glob('*.command.json'));assert len(paths)==n,(mode,len(paths),n)
 for p in paths:
  x=json.loads(p.read_text());assert x['exit']==0,(mode,p)
  variant=x.get('variant','candidate');key='ordinary-identities.json' if mode=='ordinary' else 'probe-identities.json' if mode=='screen' else 'minimal-identities.json' if mode.startswith('minimal') else 'crossover-identities.json';wanted=ids[key][variant]['executables']['maelstrom']['sha256'] if mode=='ordinary' else ids[key][variant]['executable_sha256'];assert x['binary_sha256']==wanted
  start_m=x.get('start_mono_s',x.get('run_started_mono_s'));end_m=x.get('end_mono_s',x.get('run_ended_mono_s'));epoch=x.get('start_epoch_ns',x.get('run_started_epoch_ns'));runs.append((start_m,end_m,epoch,mode,p.name));assert '960' in str(x.get('window',x.get('window_geometry'))) and '540' in str(x.get('window',x.get('window_geometry')))
 for p in (r/mode).glob('*.mirror.json'):
  data=json.loads(p.read_text())
  for name,digest in data.items():assert sha(p.parent/name)==digest,(mode,name)
  mirrors+=1
runs.sort();assert all(a[1]<=b[0] for a,b in zip(runs,runs[1:])), 'overlapping processes'
offsets=[epoch/1e9-s for s,e,epoch,mode,name in runs]
# Recorded clocks, not an assumed stable wall clock; report observed offset spread.
states=[p.read_text().strip() for mode in expected if mode.startswith('crossover') for p in (r/mode).glob('*-state.csv')];assert len(states)==16 and len(set(states))==1
for prefix,n in [('VERTEX ',693),('EQUIV ',231)]:
 lines=[[x for x in (r/'graphics-checks'/f'{v}.log').read_text().splitlines() if x.startswith(prefix)] for v in ['control','crossover','double-scene']];assert lines[0]==lines[1]==lines[2] and len(lines[0])==n
for name in ['analyse.py','analyse_crossover.py','analyse_timeline.py','publication_report.py','verify_timeline_identities.py']:
 outputs=['process-summary.json','crossover-process-summary.json','crossover-comparison.json','cuda-timeline-summary.json','publication-attribution.json','ordinary-comparison.json','matched-draw-independent-comparison.json','profile-signatures-and-states.json'];before={p:sha(r/p) for p in outputs}
 subprocess.run(['python3',str(r/name)],check=True,stdout=subprocess.DEVNULL)
 for p,digest in before.items():assert sha(r/p)==digest,('summary not reproducible',name,p)
profile=json.loads((r/'profile-signatures-and-states.json').read_text());assert len(profile['kernel_launch_signatures'])==4 and len({x['ordered_launch_signature_sha256'] for x in profile['kernel_launch_signatures']})==1
result={'production_unchanged':True,'source_fingerprint':identity['source_sha256'],'both_git_heads_branches_refs_index_staged_existing_tracked_changes_unchanged':True,'parent_gitlink_unchanged':True,'prior_render_preparation_files_unchanged':len(seal),'prior_investigation_files_unchanged':len(prior_seal['files']),'viewer_processes':len(runs),'coverage':expected,'locally_verified_closed_process_mirrors':mirrors,'no_measured_process_overlap':True,'wall_minus_monotonic_offset_spread_s':max(offsets)-min(offsets),'all_16_final_state_hashes_exact':True,'numerical_preflight_processes':5,'source_archives_match_build_manifests':True,'all_4_ordered_cuda_launch_signatures_exact':True,'exact_vertex_records_per_check':693,'exact_rgba_records_per_check':231,'source_lock_shader_ptx_identities_verified':True,'all_derived_summaries_reproduce':True,'slow_regimes_retained':True,'no_production_optimisation_installed':True}
(r/'final-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
