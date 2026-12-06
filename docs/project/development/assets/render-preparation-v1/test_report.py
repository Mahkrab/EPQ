"""Summarise executed suite counts without treating ignored tests as passes."""
from pathlib import Path
import re,json
r=Path(__file__).resolve().parent
names=['local-cpu-viewer-tests.log']+['logs/'+n+'.log' for n in ['full','cuda-grid','cuda-sort','public-grid','public-sort','graphics','particle-analytic','export','cache-consumers','control-exact-graphics','candidate-exact-graphics','fine-attribution']]+['recovery/logs/'+n+'.log' for n in ['control-exact-graphics','candidate-exact-graphics','vertex-byte-test']]+['recovery/legacy-pixels/'+n+'-'+v+'.log' for n in ['viewer_pixels','particle_rendering'] for v in ['control','candidate']]
rows=[]
for name in names:
 s=(r/name).read_text();matches=re.findall(r'test result: (\w+)\. (\d+) passed; (\d+) failed; (\d+) ignored; (\d+) measured; (\d+) filtered out',s)
 assert matches,name
 row={'log':name,'passed':sum(int(x[1]) for x in matches),'failed':sum(int(x[2]) for x in matches),'ignored':sum(int(x[3]) for x in matches),'filtered':sum(int(x[5]) for x in matches),'suites':len(matches),'all_ok':all(x[0]=='ok' for x in matches)};assert row['all_ok'] and not row['failed'];rows.append(row)
other=[]
for name in ['format','clippy','native','native-run','native-sanitizer-build','native-sanitizer-run']:
 x=json.loads((r/f'logs/{name}.command.json').read_text());assert x['exit']==0;other.append({'check':name,'exit':0})
result={'rust_executions':rows,'other_checks':other,'scope_note':'Counts are executed test instances, including repeated policies and repeated exactness checks, not unique tests. Filtered tests are not executed. Ignored suite entries are not passes even if separately selected elsewhere. No Compute Sanitizer, physical device-loss or cross-GPU campaign.'}
(r/'test-summary.json').write_text(json.dumps(result,indent=2)+'\n')
lines=['# Executed verification','','Generated from retained logs by test_report.py. Counts include repeat executions; they are not unique-test totals.','', '| Log | Passed | Failed | Ignored | Filtered | Suites |','| --- | --- | --- | --- | --- | --- |']
for x in rows:lines.append('| '+x['log']+' | '+' | '.join(str(x[k]) for k in ['passed','failed','ignored','filtered','suites'])+' |')
lines+=['','Format, strict Clippy (`cuda,viewer`, all targets, `-D warnings`), native Driver injected failure checks and native ASan/UBSan each completed with exit0. Native executables report lifecycle/injected checks passed without a numerical test count. The two ordinary export processes produced two exact matching PNG files. Legacy viewer pixels compare27 state/image records per variant; particle still/motion compares1200 per variant.','',result['scope_note'],'','Thirty additional retention-only final4M viewer processes were omitted after the prespecified repeated1M throughput rejection. Physical device loss was not induced. Same-device destroy/error propagation was tested. No graphics sanitiser or Rust Miri run is claimed.']
(r/'tests.md').write_text('\n'.join(lines)+'\n');print('Verified Rust instances',sum(x['passed'] for x in rows),'ignored entries',sum(x['ignored'] for x in rows))
