"""Collect the prespecified five normal-1M pairs after the complete screening matrix."""
from pathlib import Path
import time,json,subprocess
r=Path(__file__).resolve().parent
while len(list((r/'screen').glob('*.command.json')))<30:time.sleep(2)
for p in (r/'screen').glob('*.command.json'):assert json.loads(p.read_text())['exit']==0,p
subprocess.run(['python3',str(r/'collect.py'),'final','--case','normal:1048576'],check=True)
print('Five normal-1M pairs complete; inspect throughput criterion before further retention qualification.',flush=True)
