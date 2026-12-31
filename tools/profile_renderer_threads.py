#!/usr/bin/env python3
"""Attribute process CPU to threads during the concurrent final soak without X11 input."""
import hashlib,json,os,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/raw'/'renderer-thread-profile-final.json'
def procs():
 rows=[]
 for line in os.popen("ps -eo pid=,cmd= | grep '/home/ubuntu/repos/Spotiblood/build/spotiblood-release' | grep -v grep").read().splitlines():
  parts=line.strip().split(None,1)
  if len(parts)==2:rows.append(int(parts[0]))
 return sorted(rows)
def ticks(pid,tid):
 try:
  parts=open(f'/proc/{pid}/task/{tid}/stat').read().split()
  return int(parts[13])+int(parts[14])
 except Exception:return None
def threads(pid):
 out=[]
 try:tids=sorted(int(x) for x in os.listdir(f'/proc/{pid}/task') if x.isdigit())
 except Exception:return out
 for tid in tids:
  try:comm=open(f'/proc/{pid}/task/{tid}/comm').read().strip()
  except Exception:comm='?'
  out.append({'tid':tid,'comm':comm,'start_ticks':ticks(pid,tid)})
 return out
def main():
 pids=procs()
 if len(pids)<2:raise SystemExit('need the two concurrent soak processes')
 idle,active=pids[0],pids[-1]
 before={'active':threads(active),'idle':threads(idle)}
 time.sleep(10)
 hz=int(os.sysconf('SC_CLK_TCK'));rows=[]
 for label,pid in [('active',active),('idle',idle)]:
  for row in before[label]:
   end=ticks(pid,row['tid'])
   if end is not None and row['start_ticks'] is not None:
    rows.append({'process':label,'pid':pid,'tid':row['tid'],'comm':row['comm'],'cpu_seconds_in_10s':(end-row['start_ticks'])/hz})
 data={'started_unix':time.time(),'binary_sha256':hashlib.sha256((ROOT/'build'/'spotiblood-release').read_bytes()).hexdigest(),'sample_seconds':10,'clock_ticks_per_second':hz,'active_pid':active,'idle_pid':idle,'rows':rows,'note':'recorded during the final concurrent active/idle soak without sending X11 input'}
 OUT.write_text(json.dumps(data,indent=2)+'\n')
 print(OUT)
if __name__=='__main__':main()
