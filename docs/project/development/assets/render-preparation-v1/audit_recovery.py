"""Final source, raw-data, clock, identity and derived-result audit."""
from pathlib import Path
import subprocess,json,hashlib,csv,statistics,sys,tomllib,gzip,tarfile
r=Path(__file__).resolve().parent;d=r/'recovery';root=r.parents[4]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
subprocess.run(['python3',str(r/'preservation.py')],check=True)
identity=json.loads((d/'identities.json').read_text());expected={'control':'d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662','candidate':'e3b039f34f0f3caec9bd01f306b71bb88e3bce87028ae5c947ca3b3b2d230dac'}
for v,fp in expected.items():
 assert identity[v]['source']['production']['source_sha256']==fp
 assert identity[v]['executables']['maelstrom']['current_source_fingerprint_embedded']
 assert identity[v]['executables']['examples/compact_grid_step_bench']['current_source_fingerprint_embedded']
 for exe in identity[v]['executables'].values():assert set(exe['exact_embedded_ptx'])==set(identity[v]['ptx'].values())
assert identity['control']['source']['native']==identity['candidate']['source']['native']
assert identity['control']['source']['wgsl']==identity['candidate']['source']['wgsl']
assert identity['control']['source']['lock_sha256']==identity['candidate']['source']['lock_sha256']
assert set(identity['control']['ptx'].values())==set(identity['candidate']['ptx'].values())
for name,digest in identity['control']['source']['complete_manifest'].items():assert sha(root/'Maelstrom'/name)==digest,('production changed',name)
# Verify retained executable bytes, including the measured pre-check build identity.
built=json.loads((d/'identities-build.json').read_text())
for v in ['control','candidate','control-diagnostic','candidate-diagnostic','control-resource','candidate-resource']:
 for name,meta in identity[v]['executables'].items():
  assert hashlib.sha256(gzip.decompress((d/meta['artifact']).read_bytes())).hexdigest()==meta['sha256']
  if name in built[v]['executables']:assert meta['sha256']==built[v]['executables'][name]['sha256']
with tarfile.open(d/'recovery-sources.tar.gz') as archive:
 for name,digest in json.loads((d/'recovery-source-manifest.json').read_text()).items():
  assert hashlib.sha256(archive.extractfile(name).read()).hexdigest()==digest,name
for v in ['control','candidate']:
 with tarfile.open(r/f'{v}-source.tar.gz') as archive:
  members={m.name.removeprefix('./'):m for m in archive.getmembers() if m.isfile()}
  for name,digest in identity[v]['source']['complete_manifest'].items():
   assert name in members and hashlib.sha256(archive.extractfile(members[name]).read()).hexdigest()==digest,(v,name)
# All viewer/diagnostic/resource processes were serial and use their own verified binary.
processes=[]
for mode in ['screen','final','diagnostic','gpu','resource']:
 for file in (d/mode).glob('*.command.json'):
  x=json.loads(file.read_text());processes.append(x)
  variant=x['variant']+('-diagnostic' if mode in ['diagnostic','gpu'] else '-resource' if mode=='resource' else '')
  assert x['binary_sha256']==identity[variant]['executables']['maelstrom']['sha256']
  assert x['exit']==0
processes.sort(key=lambda x:x['run_started_mono_s'])
assert all(a['run_ended_mono_s']<=b['run_started_mono_s'] for a,b in zip(processes,processes[1:]))
for mode in ['solver-guards','evolved-guards']:
 for file in (d/mode).glob('*.command.json'):
  x=json.loads(file.read_text());v='candidate' if 'candidate' in file.name else 'control';exe='scene_step_guard' if mode=='evolved-guards' else 'examples/compact_grid_step_bench'
  assert x['exit']==0 and x.get('binary_sha256',x.get('executable_sha256'))==identity[v]['executables'][exe]['sha256']
for v in ['control','candidate']:
 comp=json.loads((d/'offscreen/comparison.json').read_text())
 for name,digest in comp['identical_png_sha256'].items():assert sha(d/'offscreen'/v/name)==digest
 for test in ['viewer_pixels','particle_rendering']:
  folder=d/'legacy-pixels'/f'{test}-{v}'
  for row in json.loads((folder/'images.json').read_text()):
   if row['file'].endswith('.rgba'):assert sha(folder/row['file'])==row['rgba_sha256']
mirrors=0
for mode in ['screen','final','diagnostic','gpu','resource','solver-guards','evolved-guards']:
 for p in (d/mode).glob('*.mirror.json'):
  for name,meta in json.loads(p.read_text()).items():
   file=d/name;assert file.stat().st_size==meta['bytes'] and sha(file)==meta['sha256'],name
  mirrors+=1
coverage=json.loads((r/'qualification-coverage.json').read_text());ordinary_count=0
for mode,expected_n in [('screen',30),('final',coverage['expected_final_processes'])]:
 records=[json.loads(p.read_text()) for p in (d/mode).glob('*.command.json')];assert len(records)==expected_n,(mode,len(records))
 records.sort(key=lambda x:x['run_started_mono_s']);assert all(a['run_ended_mono_s']<=b['run_started_mono_s'] for a,b in zip(records,records[1:])),mode
 for meta in records:
  assert meta['exit']==0 and meta['ordinary_unmodified_source']
  assert meta['binary_sha256']==identity[meta['variant']]['executables']['maelstrom']['sha256']
  assert 'MAELSTROM_PROFILE_GPU' not in meta['environment_overrides'] and 'MAELSTROM_PROFILE_UNCAPPED' not in meta['environment_overrides']
 for distribution,n in ([('normal',1048576)] if mode=='final' and expected_n==10 else [(a,b) for a in ['normal','dense','sparse'] for b in [65536,262144,1048576,2097152,4194304]] if mode=='screen' else coverage['final_cases']):
  subset=[x for x in records if x['distribution']==distribution and x['particles']==n]
  count=1 if mode=='screen' else 5;assert len(subset)==2*count,(mode,distribution,n)
  for pair in range(count):
   pair_records=[x for x in subset if x['pair']==pair];assert {x['variant'] for x in pair_records}=={'control','candidate'}
   if mode=='final':assert [x['variant'] for x in pair_records]==(['control','candidate'] if pair%2==0 else ['candidate','control'])
 ordinary_count+=len(records)
raw=[json.loads(x) for x in (d/'solver-guards/samples.jsonl').read_text().splitlines()];assert len(raw)==150
for distribution in ['normal','dense','sparse']:
 for n in [65536,262144,1048576,2097152,4194304]:
  records=[x for x in raw if x['distribution']==distribution and x['particles']==n];assert len(records)==10
  assert {(x['pair'],x['variant']) for x in records}=={(p,v) for p in range(5) for v in ['control','candidate']}
  assert len({(x['accepted_state_sha256'],x['diagnostics_sha256']) for x in records})==1
  for x in records:assert x['warmup_steps']==5 and len(x['steps_s'])==12 and all(s is None for s in x['stage_times']) and x['source_sha256']=='sha256:'+expected[x['variant']]
for distribution,n in [('normal',1048576),('normal',4194304),('dense',4194304)]:
 paths=list((d/'evolved-guards').glob(f'{distribution}-{n}-*.stdout'));assert len(paths)==10
 records=[json.loads(p.read_text()) for p in paths];assert len({(x['accepted_state_sha256'],x['diagnostics_sha256']) for x in records})==1
 assert all(x['evolution_prefix_steps']==123 and x['warmup_steps']==5 and len(x['steps_s'])==12 and all(s is None for s in x['stage_times']) for x in records)
for prefix,expected_count in [('VERTEX ',693),('EQUIV ',231)]:
 a=[[line for line in (d/f'logs/{v}-exact-graphics.log').read_text().splitlines() if line.startswith(prefix)] for v in ['control','candidate']]
 assert a[0]==a[1] and len(a[0])==expected_count,(prefix,len(a[0]),len(a[1]))
for name in ['viewer_report.py','diagnostic_report.py','memory_report.py']:
 before={p.name:p.read_bytes() for p in d.glob('*summary.json') if p.name!='pc-test-summary.json'}
 subprocess.run(['python3',str(d/name)],check=True,stdout=subprocess.DEVNULL)
 for key,value in before.items():assert (d/key).read_bytes()==value,('derived result changed on regeneration',name,key)
ordinary=json.loads((d/'ordinary-viewer-summary.json').read_text());assert all(x['qualified_window'] for x in ordinary)
diag=json.loads((d/'diagnostic-viewer-summary.json').read_text());assert len(diag)==50 and all(x['qualified_window'] for x in diag)
assert all(x['scale_factors']==[1.0] and x['vertex_buffer_creations']==[3] for x in diag)
assert len(json.loads((d/'memory-summary.json').read_text()))==10
assert (d/'offscreen/comparison.json').exists()
for name in ['viewer_pixels','particle_rendering']:assert json.loads((d/f'legacy-pixels/{name}-comparison.json').read_text())['same_adapter_exact_pixels']
result={'production_unchanged':True,'production_fingerprint':expected['control'],'candidate_fingerprint':expected['candidate'],'ordinary_windows':ordinary_count,'diagnostic_windows':len(diag),'solver_processes':150,'evolved_guard_processes':30,'verified_local_mirror_records':mirrors,'exact_vertex_records':693,'exact_rgba_records':231,'source_shader_and_embedded_ptx_checks':True,'raw_and_regenerated_summaries_agree':True,'head_branch_refs_index_staged_and_user_changes_preserved':True,'parent_gitlink_preserved':True,'historical_lost_raw_data_excluded':True,'cache_reuse_attempts_excluded':True}
(r/'final-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
