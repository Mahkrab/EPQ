"""Separate ordinary direct-export costs, outside all interactive comparisons."""
from pathlib import Path
import subprocess,json,signal,os
r=Path(__file__).resolve().parent
cmd=['/usr/bin/time','-v',str(r/'control/target/release/maelstrom'),'compile',str(r/'viewer-wayland/normal-65536.toml'),'--backend','cuda','--device','0','--block-size','128','--numerical-mode','scene','--steps','1','--frame-stride','1','--runs-dir',str(r/'private-runs'),'--output',str(r/'offscreen-control'),'--render-config',str(r/'viewer-render-v3.toml'),'--width','960','--height','540','--fit-camera','--format','json']
p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
try:stdout,stderr=p.communicate(timeout=180);code=p.returncode
except subprocess.TimeoutExpired:
 os.killpg(p.pid,signal.SIGTERM)
 try:stdout,stderr=p.communicate(timeout=5)
 except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate()
 code=124
(r/'offscreen.stdout').write_text(stdout);(r/'offscreen.stderr').write_text(stderr)
(r/'offscreen-command.json').write_text(json.dumps({'command':cmd,'exit':code},indent=2)+'\n')
print('offscreen export exit',code)
