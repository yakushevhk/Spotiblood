#!/usr/bin/env python3
"""Deterministic local performance evidence for the native Linux fixture build.

This is not a Spotify live-client comparison. It measures the same binary, host,
X11/lavapipe environment and synthetic fixture mode across repeated runs.
"""
import hashlib, json, os, shutil, subprocess, time, statistics, signal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / "build" / "spotiblood-release"
OUT = ROOT / "docs" / "raw" / f"perf-{int(time.time())}.json"

def sh(cmd, **kw):
    return subprocess.run(cmd, shell=True, text=True, capture_output=True, **kw)

def launch(extra_env=None):
    env = dict(os.environ)
    env["XDG_CONFIG_HOME"] = env.get("SPOTIBLOOD_PERF_CONFIG_HOME", "/tmp/spotiblood-perf-empty-config")
    if extra_env: env.update(extra_env)
    return subprocess.Popen([str(BIN)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

def stop(p):
    if p.poll() is None:
        try: os.killpg(p.pid, signal.SIGTERM)
        except ProcessLookupError: pass
        try: p.wait(timeout=2)
        except subprocess.TimeoutExpired:
            try: os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError: pass
            p.wait(timeout=2)

def window_id(pid):
    r = sh("wmctrl -l -p 2>/dev/null")
    for line in r.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[2] == str(pid):
            return parts[0]
    return ""

def wait_window(pid, timeout=5):
    t0 = time.perf_counter()
    while time.perf_counter() - t0 < timeout:
        wid = window_id(pid)
        if wid: return wid, (time.perf_counter() - t0) * 1000
        time.sleep(0.005)
    return "", timeout * 1000

def stat(pid):
    try:
        parts = open(f"/proc/{pid}/stat").read().split()
        status = open(f"/proc/{pid}/status").read()
        rss = int(next(x.split()[1] for x in status.splitlines() if x.startswith("VmRSS:")))
        threads = int(next(x.split()[1] for x in status.splitlines() if x.startswith("Threads:")))
        pss = 0
        try:
            roll = open(f"/proc/{pid}/smaps_rollup").read().splitlines()
            vals = [int(x.split()[1]) for x in roll if x.startswith("Pss:")]
            if vals: pss = vals[0]
        except Exception: pass
        return {"cpu_ticks": int(parts[13]) + int(parts[14]), "rss_kib": rss, "pss_kib": pss, "threads": threads}
    except Exception:
        return None

def measure_startup(n=15):
    rows=[]
    for _ in range(n):
        p=launch(); t0=time.perf_counter(); wid=""
        while time.perf_counter()-t0 < 5:
            wid=window_id(p.pid)
            if wid: break
            time.sleep(0.002)
        ms=(time.perf_counter()-t0)*1000
        st=stat(p.pid) or {}
        # Window creation is intentionally separated from warm steady state: renderer,
        # font atlas, swapchain and llvmpipe threads are not fully resident at first map.
        time.sleep(1.0)
        warm=stat(p.pid) or {}
        rows.append({"startup_ms":ms,"window":bool(wid),"at_window":st,"warm_after_1s":warm})
        stop(p)
    return rows

def input_probe(p, wid):
    sh(f"xdotool windowactivate {wid}")
    time.sleep(.08)
    t0=time.perf_counter()
    sh(f"xdotool key --window {wid} ctrl+Up")
    # Capture is an upper-bound proxy: it includes xdotool/import process work, not only app paint time.
    sh(f"import -window {wid} /tmp/spotiblood-probe.png")
    return (time.perf_counter()-t0)*1000

def measure_input(n=15):
    p=launch(); time.sleep(1); wid=window_id(p.pid)
    vals=[]
    for _ in range(n): vals.append(input_probe(p,wid))
    st=stat(p.pid); stop(p)
    return vals, st

def soak(kind, seconds=1800):
    p=launch(); time.sleep(1.0); wid=window_id(p.pid)
    if wid: sh(f"xdotool windowactivate {wid}")
    if kind == "idle" and wid:
        # Pause playback and leave the window unfocused by activating the root-adjacent active app later.
        sh(f"xdotool key --window {wid} space")
    if kind == "active" and wid:
        sh(f"xdotool windowactivate {wid}")
    start=stat(p.pid); samples=[]; t0=time.time()
    while time.time()-t0 < seconds:
        time.sleep(30)
        st=stat(p.pid)
        if st: st["elapsed_s"]=round(time.time()-t0,3); samples.append(st)
        if p.poll() is not None: break
    end=stat(p.pid); rc=p.poll(); stop(p)
    return {"kind":kind,"seconds":time.time()-t0,"start":start,"end":end,"samples":samples,"exit_before_stop":rc}

def keys_stress(count=1000):
    p=launch(); time.sleep(1); wid=window_id(p.pid)
    if wid: sh(f"xdotool windowactivate {wid}")
    s0=stat(p.pid); t0=time.perf_counter()
    keys=["ctrl+Up","ctrl+Down","ctrl+Right","ctrl+Left"]
    for i in range(count):
        sh(f"xdotool key --window {wid} {keys[i%len(keys)]}")
    wall=time.perf_counter()-t0; s1=stat(p.pid); rc=p.poll(); stop(p)
    return {"operations":count,"wall_s":wall,"cpu_ticks_delta":(s1 or {}).get("cpu_ticks",0)-(s0 or {}).get("cpu_ticks",0),"rss_delta_kib":(s1 or {}).get("rss_kib",0)-(s0 or {}).get("rss_kib",0),"start":s0,"end":s1,"exit_before_stop":rc}

def main():
    shutil.rmtree(os.environ.get("SPOTIBLOOD_PERF_CONFIG_HOME", "/tmp/spotiblood-perf-empty-config"), ignore_errors=True)
    hz=int(os.sysconf("SC_CLK_TCK"))
    result={"binary":str(BIN),"binary_bytes":BIN.stat().st_size,"binary_sha256":hashlib.sha256(BIN.read_bytes()).hexdigest(),"clock_ticks_per_second":hz,"host":{k:getattr(os.uname(),k) for k in ("sysname","nodename","release","version","machine")},"started_unix":time.time()}
    print("startup/input")
    result["startup_runs"]=measure_startup(15)
    vals,end=measure_input(15)
    result["input_capture_proxy_ms"]={"values":vals,"median":statistics.median(vals),"p95":sorted(vals)[max(0, min(len(vals)-1, int((len(vals)*95 + 99)//100)-1))],"note":"upper bound including xdotool key delivery and ImageMagick capture"}
    print("1000 operations")
    result["keyboard_1000"]=keys_stress(1000)
    print("writing",OUT)
    OUT.write_text(json.dumps(result,indent=2))
    print(OUT)

if __name__ == "__main__": main()
