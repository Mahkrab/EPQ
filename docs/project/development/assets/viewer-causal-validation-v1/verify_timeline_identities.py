from pathlib import Path
import sqlite3,json,hashlib
r=Path(__file__).resolve().parent;records=[]
for mode in ['rate','draw']:
 for p in sorted((r/('crossover-'+mode+'-profile')).glob('*.sqlite')):
  c=sqlite3.connect(p);h=hashlib.sha256();n=0
  for row in c.execute('select s.value,k.gridX,k.gridY,k.gridZ,k.blockX,k.blockY,k.blockZ,k.registersPerThread,k.staticSharedMemory,k.dynamicSharedMemory from CUPTI_ACTIVITY_KIND_KERNEL k join StringIds s on s.id=k.demangledName order by k.start'):
   h.update(json.dumps(row).encode()+b'\n');n+=1
  assert n==41600
  assert c.execute('select count(distinct contextId),count(distinct streamId) from CUPTI_ACTIVITY_KIND_KERNEL').fetchone()==(1,1)
  assert not any(any(t in str(row[1]).split('=')[0].lower() for t in ['token','password','secret','api_key']) for row in c.execute("select * from META_DATA_CAPTURE where name like '%ENVIRONMENT_VARIABLE%'"))
  records.append({'file':str(p.relative_to(r)),'kernels':n,'ordered_launch_signature_sha256':h.hexdigest()})
assert len(records)==4 and len({x['ordered_launch_signature_sha256'] for x in records})==1
states={str(p.relative_to(r)):p.read_text().strip() for folder in ['crossover-rate','crossover-draw','crossover-lifetime','crossover-rate-profile','crossover-draw-profile'] for p in (r/folder).glob('*-state.csv')};assert len(states)==16 and len(set(states.values()))==1
(r/'profile-signatures-and-states.json').write_text(json.dumps({'kernel_launch_signatures':records,'state_650':next(iter(states.values())),'exact_state_processes':len(states),'all_exact':True},indent=2)+'\n')
