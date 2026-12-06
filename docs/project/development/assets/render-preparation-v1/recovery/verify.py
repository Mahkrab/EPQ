"""Run checks serially and retain each exact command, environment and exit status."""
from pathlib import Path
import subprocess,os,json,sys
r=Path(__file__).resolve().parent;w=r.parent;logs=r/'logs';logs.mkdir(exist_ok=True)
env=os.environ.copy();env.update(CUDA_HOME='/usr/local/cuda',CARGO_BUILD_JOBS='1',CARGO_TARGET_DIR=str(w/'candidate-target'))
env['PATH']='/home/oliver/.local/share/maelstrom-experiments/cached-playback-v1/bin:'+env['PATH']
checks=[
 ('format',['cargo','fmt','--check'],{}),
 ('clippy',['cargo','clippy','--locked','--offline','--features','cuda,viewer','--all-targets','--','-D','warnings'],{}),
 ('cuda-grid',['cargo','test','--locked','--offline','--features','cuda','--lib','cuda::','--','--include-ignored','--test-threads=1'],{}),
 ('cuda-sort',['cargo','test','--locked','--offline','--features','cuda','--lib','cuda::','--','--include-ignored','--test-threads=1'],{'MAELSTROM_CUDA_SPATIAL_INDEX':'sort'}),
 ('public-grid',['cargo','test','--locked','--offline','--features','cuda','--test','cuda_boundary','--test','cuda_execution','--','--include-ignored','--test-threads=1'],{}),
 ('public-sort',['cargo','test','--locked','--offline','--features','cuda','--test','cuda_boundary','--test','cuda_execution','--','--include-ignored','--test-threads=1'],{'MAELSTROM_CUDA_SPATIAL_INDEX':'sort'}),
 ('full',['cargo','test','--locked','--offline','--features','cuda,viewer'],{}),
 ('graphics',['cargo','test','--locked','--offline','--features','cuda,viewer','--test','render_device','--','--include-ignored','--test-threads=1'],{}),
 ('particle-analytic',['cargo','test','--locked','--offline','--features','cuda,viewer','--test','particle_rendering','analytic','--','--include-ignored','--test-threads=1'],{}),
 ('export',['cargo','test','--locked','--offline','--features','cuda,viewer','--test','export_device','--','--include-ignored','--test-threads=1'],{}),
 ('cache-consumers',['cargo','test','--locked','--offline','--features','cuda,viewer','--test','cache_workflow','--','--include-ignored','--test-threads=1'],{}),
 ('native',['c++','-std=c++17','-O2','-Wall','-Wextra','-Werror','-I/usr/local/cuda/include','tests/native/tests.cpp','-ldl','-o',str(w/'native-tests')],{}),
 ('native-run',[str(w/'native-tests')],{}),
 ('native-sanitizer-build',['c++','-std=c++17','-O1','-g','-fno-omit-frame-pointer','-fsanitize=address,undefined','-I/usr/local/cuda/include','tests/native/tests.cpp','-ldl','-o',str(w/'native-tests-sanitized')],{}),
 ('native-sanitizer-run',[str(w/'native-tests-sanitized')],{'ASAN_OPTIONS':'detect_leaks=1'})]
for name,cmd,overrides in checks:
 p=logs/(name+'.log');assert not p.exists(),p
 with p.open('w') as out:result=subprocess.run(cmd,cwd=w/'candidate',env=env|overrides,stdout=out,stderr=subprocess.STDOUT)
 (logs/(name+'.command.json')).write_text(json.dumps({'command':cmd,'cwd':str(w/'candidate'),'environment_overrides':{k:v for k,v in (env|overrides).items() if k.startswith(('CARGO_','CUDA_','MAELSTROM_','ASAN_'))},'exit':result.returncode},indent=2)+'\n')
 print(name,result.returncode,flush=True)
 if result.returncode:sys.exit(result.returncode)
