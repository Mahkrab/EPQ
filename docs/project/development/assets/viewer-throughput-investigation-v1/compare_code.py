"""Compare decoded solver/worker instructions with relocation addresses normalised."""
from pathlib import Path
import subprocess,re,json,difflib,hashlib
r=Path(__file__).resolve().parent;w=Path('/home/mahkrab/.local/share/maelstrom-experiments/viewer-throughput-investigation-v1')
all_variants={}
for v in ['control','candidate']:
 binary=w/(v+'-maelstrom');symbols=[]
 for line in subprocess.check_output(['nm','-CS',str(binary)]).decode().splitlines():
  parts=line.split(maxsplit=3)
  if len(parts)!=4:continue
  address,size,kind,name=parts
  if any(name.startswith(q) for q in ['maelstrom::cuda::solver::CudaSolver::step','maelstrom::simulation::Simulation::step_inner','maelstrom::application::worker::ActiveRun::step']):symbols.append((int(address,16),int(size,16),name))
 records=[]
 for i,(address,size,name) in enumerate(symbols):
  raw=subprocess.check_output(['objdump','-d','-C','--no-show-raw-insn',f'--start-address={address}',f'--stop-address={address+size}',str(binary)]).decode();(r/f'{v}-solver-code-{i}.txt').write_text(raw)
  decoded=[]
  for line in raw.splitlines():
   m=re.match(r'\s*[0-9a-f]+:\s+(.*)',line)
   if not m:continue
   text=m[1]
   # PC-relative data/GOT references differ as the linked image moves; preserve all other operands.
   text=re.sub(r'(-?0x[0-9a-f]+)\(%rip\)',r'<rip-relative>(%rip)',text)
   text=text.split('#')[0].strip()
   branch=re.match(r'(\S+)\s+([0-9a-f]+)\s+<(.*)>$',text)
   if branch:
    op,target,label=branch.groups();target=int(target,16)
    text=op+' '+(f'<internal+{target-address:x}>' if address<=target<address+size else '<'+re.sub(r'::h[0-9a-f]+','',label)+'>')
   decoded.append(text)
  records.append({'name':name,'address':address,'bytes':size,'instructions':decoded})
 all_variants[v]=records
comparisons=[]
for c,t in zip(all_variants['control'],all_variants['candidate']):
 assert c['name']==t['name']
 same=c['instructions']==t['instructions'];comparisons.append({'function':c['name'],'bytes':c['bytes'],'control_address':hex(c['address']),'candidate_address':hex(t['address']),'decoded_relocation_normalised_instructions_equal':same,'instruction_count':len(c['instructions'])})
 if not same:print(''.join(difflib.unified_diff(c['instructions'],t['instructions']))[:3000])
(r/'solver-code-comparison.json').write_text(json.dumps({'comparisons':comparisons,'limits':'Normalises RIP-relative addresses/GOT slots and external direct-call target addresses. This is structural disassembly evidence, not proof of identical relocations, runtime data or instruction-cache behaviour.'},indent=2)+'\n');print([(x['function'],x['decoded_relocation_normalised_instructions_equal']) for x in comparisons])
