#!/usr/bin/env python3
import hashlib, importlib.util, json, os, shutil, time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('pm',root/'tools'/'perf_measure.py')
pm=importlib.util.module_from_spec(spec); spec.loader.exec_module(pm)
out=root/'docs'/'raw'/f'perf-soak-{int(time.time())}.json'
res={'started_unix':time.time(),'binary_sha256':hashlib.sha256((root/'build'/'spotiblood-release').read_bytes()).hexdigest(),'external_lp_num_threads':os.environ.get('LP_NUM_THREADS'),'note':'active and idle fixtures with separate clean config roots run concurrently on the same X11/lavapipe host; per-process CPU/RSS/PSS are measured independently'}
# Start idle first, then active, so active keeps final focus. Separate clean config roots
# prevent persistence from one fixture process changing the other's input state.
idle_cfg='/tmp/spotiblood-soak-idle-config';active_cfg='/tmp/spotiblood-soak-active-config'
shutil.rmtree(idle_cfg,ignore_errors=True);shutil.rmtree(active_cfg,ignore_errors=True)
os.environ['SPOTIBLOOD_PERF_CONFIG_HOME']=idle_cfg
idle=pm.launch(); time.sleep(1); iwid=pm.window_id(idle.pid)
if iwid: pm.sh(f'xdotool key --window {iwid} space')
os.environ['SPOTIBLOOD_PERF_CONFIG_HOME']=active_cfg
active=pm.launch(); time.sleep(1); awid=pm.window_id(active.pid)
if awid: pm.sh(f'xdotool windowactivate {awid}')
start={'active':pm.stat(active.pid),'idle':pm.stat(idle.pid)}
samples=[]; t0=time.time()
while time.time()-t0 < 1800:
    time.sleep(30)
    samples.append({'elapsed_s':round(time.time()-t0,3),'active':pm.stat(active.pid),'idle':pm.stat(idle.pid),'active_rc':active.poll(),'idle_rc':idle.poll()})
res.update({'start':start,'end':{'active':pm.stat(active.pid),'idle':pm.stat(idle.pid)},'samples':samples,'active_rc_before_stop':active.poll(),'idle_rc_before_stop':idle.poll(),'seconds':time.time()-t0})
pm.stop(active); pm.stop(idle)
out.write_text(json.dumps(res,indent=2))
print(out)
