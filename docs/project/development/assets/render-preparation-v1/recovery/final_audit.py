"""Independent final audit. Run only after all collectors have stopped."""
from pathlib import Path
import json,subprocess,hashlib,sys,re,tomllib
r=Path(__file__).resolve().parent;root=r.parents[4]
# assets/render-preparation-v1 -> assets -> development -> project -> docs -> EPQ
assert (root/'Maelstrom').is_dir(),root
state=json.loads((r/'starting-git-state.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def git(p,*args):return subprocess.check_output(['git','-C',str(p),*args]).decode()
def without_gitlink(diff):return ''.join(x for x in re.split(r'(?=^diff --git )',diff,flags=re.M) if not x.startswith('diff --git a/Maelstrom b/Maelstrom'))
for key,p in [('EPQ',root),('Maelstrom',root/'Maelstrom')]:
 s=state[key]
 assert git(p,'rev-parse','HEAD')==s['head'],(key,'head')
 assert git(p,'branch','--show-current')==s['branch'],(key,'branch')
 assert git(p,'show-ref')==s['refs'],(key,'refs')
 assert git(p,'ls-files','-s')==s['index'],(key,'index/gitlink')
 assert git(p,'diff','--cached','--binary')==s['staged'],(key,'staged')
 if key=='EPQ':
  assert without_gitlink(git(p,'diff','--binary'))==without_gitlink(s['unstaged']),'unrelated parent diff'
 for name,digest in s['tracked_working_files'].items():assert (sha(p/name) if (p/name).is_file() else None)==digest,(key,'unrelated tracked',name)
identities=json.loads((r/'identities.json').read_text());control=identities['control']['source'];candidate=identities['candidate']['source']
assert control['native']==candidate['native'];assert control['wgsl']==candidate['wgsl'];assert control['lock_sha256']==candidate['lock_sha256']
assert set(identities['control']['ptx'].values())==set(identities['candidate']['ptx'].values())
current=json.loads(subprocess.check_output(['python3',str(r/'source_identity.py'),str(root/'Maelstrom')]))
decision=sys.argv[1];assert decision in ['Retain','Reject']
assert current['source_sha256']==(candidate if decision=='Retain' else control)['production']['source_sha256']
for name in ['source_identity.py','viewer_report.py','diagnostic_report.py','memory_report.py']:assert (r/name).is_file()
for script in ['viewer_report.py','diagnostic_report.py','memory_report.py']:subprocess.run(['python3',str(r/script)],check=True,stdout=subprocess.DEVNULL)
ordinary=json.loads((r/'ordinary-viewer-summary.json').read_text());assert len([x for x in ordinary if x['mode']=='screen'])==30
coverage=json.loads((r/'qualification-coverage.json').read_text());assert len([x for x in ordinary if x['mode']=='final'])==coverage['expected_final_processes']
if decision=='Retain':assert coverage['expected_final_processes']==40
for mode in ['screen','final']:
 records=[json.loads(p.read_text()) for p in (r/mode).glob('*.command.json')]
 records.sort(key=lambda x:x['run_started_mono_s'])
 assert all(a['run_ended_mono_s']<=b['run_started_mono_s'] for a,b in zip(records,records[1:])),('overlapping ordinary processes',mode)
 for rec in records:
  assert rec['ordinary_unmodified_source'];assert rec['mode']==mode
  assert rec['binary_sha256']==identities[rec['variant']]['executables']['maelstrom']['sha256']
  assert 'MAELSTROM_PROFILE_GPU' not in rec['environment_overrides']
  assert 'MAELSTROM_PROFILE_UNCAPPED' not in rec['environment_overrides']
 if mode=='final':
  for d,n in coverage['final_cases']:
   subset=[x for x in records if x['distribution']==d and x['particles']==n]
   assert [(x['pair'],x['variant']) for x in subset]==[(pair,v) for pair in range(5) for v in (['control','candidate'] if pair%2==0 else ['candidate','control'])]
raw=[json.loads(x) for x in (r/'solver-guards/samples.jsonl').read_text().splitlines()];assert len(raw)==150
for d in ['normal','dense','sparse']:
 for n in [65536,262144,1048576,2097152,4194304]:
  records=[x for x in raw if x['distribution']==d and x['particles']==n]
  assert len(records)==10 and all(x['warmup_steps']==5 and len(x['steps_s'])==12 and all(s is None for s in x['stage_times']) for x in records)
  assert len({(x['accepted_state_sha256'],x['diagnostics_sha256']) for x in records})==1
for d,n in [('normal',1048576),('normal',4194304),('dense',4194304)]:
 records=[json.loads(p.read_text()) for p in (r/'evolved-guards').glob(f'{d}-{n}-*.stdout')]
 assert len(records)==10
 assert all(x['evolution_prefix_steps']==123 and x['warmup_steps']==5 and len(x['steps_s'])==12 and all(s is None for s in x['stage_times']) for x in records)
 assert len({(x['accepted_state_sha256'],x['diagnostics_sha256']) for x in records})==1
for prefix in ['VERTEX ','EQUIV ']:
 records=[]
 for v in ['control','candidate']:
  records.append([line for line in (r/f'logs/{v}-exact-graphics.log').read_text().splitlines() if line.startswith(prefix)])
 assert records[0] and records[0]==records[1],prefix
assert len(json.loads((r/'memory-summary.json').read_text()))==8
# All original source/test/document files must be preserved except the exact approved path.
for name,digest in control['complete_manifest'].items():
 if decision=='Retain' and name=='src/render/gpu.rs':continue
 assert sha(root/'Maelstrom'/name)==digest,('original source changed',name)
if decision=='Retain':
 assert sha(root/'Maelstrom/tests/render_preparation.rs')==candidate['complete_manifest']['tests/render_preparation.rs']
result={'decision':decision,'production_fingerprint':current['source_sha256'],'head_branch_refs_index_staged_unchanged':True,'unrelated_tracked_changes_preserved':True,'parent_gitlink_unchanged':True,'ordinary_windows':len(ordinary),'solver_processes':150,'evolved_processes':30,'shader_and_ptx_match':True,'exact_vertex_and_pixel_records_match':True}
(r/'final-audit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
