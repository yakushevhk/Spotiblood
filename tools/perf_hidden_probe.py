#!/usr/bin/env python3
"""Short hidden-window CPU probe for the deterministic Linux fixture.

This is profiling evidence, not the required long soak: it separately measures an
active-playing window while visible/focused and after X11 minimization.
"""
import hashlib, json, os, shutil, subprocess, time, signal
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BIN=ROOT/'build'/'spotiblood-release'
OUT=ROOT/'docs'/'raw'/f'perf-hidden-{int(time.time())}.json'
def sh(cmd):return subprocess.run(cmd,shell=True,text=True,capture_output=True)
def stat(pid):
 try:
  parts=open(f'/proc/{pid}/stat').read().split();status=open(f'/proc/{pid}/status').read()
  rss=int(next(x.split()[1] for x in status.splitlines() if x.startswith('VmRSS:')))
  threads=int(next(x.split()[1] for x in status.splitlines() if x.startswith('Threads:')))
  pss=0
  try:
   roll=open(f'/proc/{pid}/smaps_rollup').read().splitlines();vals=[int(x.split()[1]) for x in roll if x.startswith('Pss:')]
   if vals:pss=vals[0]
  except Exception:pass
  return {'cpu_ticks':int(parts[13])+int(parts[14]),'rss_kib':rss,'pss_kib':pss,'threads':threads}
 except Exception:return None
def stop(p):
 if p.poll() is None:
  try:os.killpg(p.pid,signal.SIGTERM)
  except ProcessLookupError:pass
  try:p.wait(timeout=2)
  except subprocess.TimeoutExpired:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   p.wait(timeout=2)
def sample(p,seconds):
 a=stat(p.pid);time.sleep(seconds);b=stat(p.pid)
 return {'seconds':seconds,'start':a,'end':b,'cpu_ticks_delta':None if not a or not b else b['cpu_ticks']-a['cpu_ticks'],'rss_delta_kib':None if not a or not b else b['rss_kib']-a['rss_kib']}
def main():
 env=dict(os.environ);env['XDG_CONFIG_HOME']='/tmp/spotiblood-hidden-probe-config'
 shutil.rmtree(env['XDG_CONFIG_HOME'],ignore_errors=True)
 p=subprocess.Popen([str(BIN)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
 try:
  time.sleep(1.2)
  wid=''
  for _ in range(100):
   r=sh('wmctrl -l -p 2>/dev/null')
   for line in r.stdout.splitlines():
    parts=line.split()
    if len(parts)>=3 and parts[2]==str(p.pid):wid=parts[0]
   if wid:break
   time.sleep(.03)
  if not wid:raise RuntimeError('window not found')
  sh(f'xdotool windowactivate {wid}')
  visible=sample(p,10)
  sh(f'xdotool windowminimize {wid}')
  time.sleep(.5)
  hidden=sample(p,10)
  rc=p.poll()
  result={'binary':str(BIN),'binary_bytes':BIN.stat().st_size,'binary_sha256':hashlib.sha256(BIN.read_bytes()).hexdigest(),'started_unix':time.time(),'clock_ticks_per_second':int(os.sysconf('SC_CLK_TCK')),'visible_active':visible,'minimized_active':hidden,'exit_before_stop':rc,'note':'short focused-vs-minimized profiling probe; not a substitute for the 30-minute active/idle soak'}
  OUT.write_text(json.dumps(result,indent=2)+'\n');print(OUT)
 finally:stop(p)
if __name__=='__main__':main()
