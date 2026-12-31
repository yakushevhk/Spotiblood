#!/usr/bin/env python3
"""Measure the standalone public-Blood redraw-floor probe.

This diagnostic intentionally measures renderer cost in a minimal native Blood
window. It is not a substitute for the app benchmark and does not patch Blood.
"""
import json, os, statistics, subprocess, sys, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BIN=ROOT/'build'/'render-probe-release'
OUT=ROOT/'docs'/'raw'/f'render-probe-{int(time.time())}.json'
HZ=os.sysconf(os.sysconf_names['SC_CLK_TCK'])
ENV=dict(os.environ,DISPLAY=os.environ.get('DISPLAY',':0'),LP_NUM_THREADS=os.environ.get('LP_NUM_THREADS','2'))

def sh(args,check=True):
    return subprocess.run(args,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,check=check)

def stat(pid):
    parts=open(f'/proc/{pid}/stat').read().rsplit(')',1)[1].split()
    st=open(f'/proc/{pid}/status').read().splitlines()
    def field(name):
        for line in st:
            if line.startswith(name):return int(line.split()[1])
        return 0
    return {'cpu_ticks':int(parts[11])+int(parts[12]),'rss_kib':field('VmRSS:'),'threads':field('Threads:')}

def window_id(pid):
    for _ in range(100):
        p=sh(['wmctrl','-l','-p'],check=False)
        for line in p.stdout.splitlines():
            cols=line.split()
            if len(cols)>2 and cols[2]==str(pid):return cols[0]
        time.sleep(.03)
    return None

def measure(mode,seconds=10):
    proc=subprocess.Popen([str(BIN),mode],env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    wid=window_id(proc.pid)
    if wid:
        sh(['xdotool','windowactivate',wid],check=False)
    time.sleep(1.0)
    start=stat(proc.pid);t0=time.time()
    time.sleep(seconds)
    end=stat(proc.pid);wall=time.time()-t0
    rc=proc.poll()
    proc.terminate()
    try:proc.wait(2)
    except subprocess.TimeoutExpired:proc.kill();proc.wait(2)
    cpu=(end['cpu_ticks']-start['cpu_ticks'])/HZ
    return {'mode':mode,'wall_s':wall,'cpu_s':cpu,'cpu_per_wall':cpu/wall,'rss_delta_kib':end['rss_kib']-start['rss_kib'],'end_rss_kib':end['rss_kib'],'end_threads':end['threads'],'alive_before_stop':rc is None}

def measure_repeated(mode,repetitions=3):
    runs=[measure(mode) for _ in range(repetitions)]
    return {
        'mode':mode,
        'wall_s':statistics.median(r['wall_s'] for r in runs),
        'cpu_s':statistics.median(r['cpu_s'] for r in runs),
        'cpu_per_wall':statistics.median(r['cpu_per_wall'] for r in runs),
        'rss_delta_kib':statistics.median(r['rss_delta_kib'] for r in runs),
        'end_rss_kib':statistics.median(r['end_rss_kib'] for r in runs),
        'end_threads':statistics.median(r['end_threads'] for r in runs),
        'alive_before_stop':all(r['alive_before_stop'] for r in runs),
        'repetitions':repetitions,
        'runs':runs,
    }

def main():
    if not BIN.exists():
        raise SystemExit('build the probe first: blood build spotiblood.render_probe.main -o build/render-probe-release')
    modes=sys.argv[1:] or ['blank','static','tick','text','cards','scroll','scrollfew','scrollempty','clipfew','roundfew','squarefew']
    results=[measure_repeated(m) for m in modes]
    payload={
        'started_unix':time.time(),
        'binary_sha256':sh(['sha256sum',str(BIN)]).stdout.split()[0],
        'binary_bytes':BIN.stat().st_size,
        'clock_ticks_per_second':HZ,
        'window':'1240x800 native X11 window, Mesa lavapipe software rendering on this host',
        'note':'three fresh-process repetitions per mode, median reported; each mode except static receives one timer-driven model update per second; CPU includes full-window software rasterization when frames are presented',
        'results':results,
    }
    OUT.write_text(json.dumps(payload,indent=2)+'\n')
    print(OUT)
    for row in results:print(row['mode'],round(row['cpu_s'],2),'CPU-s',round(row['cpu_per_wall'],4),'CPU/s')
if __name__=='__main__':main()
