import json,os,pathlib,subprocess
root=pathlib.Path('/home/oliver/.local/share/maelstrom-experiments/accepted-state-v1')
source=root/'candidate'
env=os.environ.copy();env['CUDA_HOME']='/usr/local/cuda'
p=subprocess.run(['cargo','test','--locked','--offline','--features','cuda','--lib','--no-run','--message-format=json'],cwd=source,env=env,capture_output=True,text=True,check=True)
executables=[json.loads(line)['executable'] for line in p.stdout.splitlines() if line.startswith('{') and json.loads(line).get('executable')]
assert len(executables)==1
for tool in ['memcheck','synccheck']:
 command=['/usr/local/cuda/bin/compute-sanitizer','--tool',tool,'--error-exitcode','99',executables[0],'cuda::solver::residency_tests::','--ignored','--test-threads=1']
 with (root/'logs'/f'{tool}.log').open('w') as out:
  out.write('COMMAND '+json.dumps(command)+'\n');out.flush()
  code=subprocess.call(command,cwd=source,env=env,stdout=out,stderr=subprocess.STDOUT)
 if code:raise SystemExit(code)
 print(tool,'passed',flush=True)
