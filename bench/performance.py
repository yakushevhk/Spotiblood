#!/usr/bin/env python3
"""Deterministic local performance smoke harness for the native Linux fixture build.

It intentionally uses only the built-in demo fixture. It does not sign in, use a
Spotify account, download media or measure protected playback. Timings are upper
bounds because X11 capture/injection itself costs time; they are evidence for
this build, not a production benchmark certification.
"""
import json, os, subprocess, time, hashlib, statistics, sys
from pathlib import Path

BIN = Path(sys.argv[1] if len(sys.argv) > 1 else "build/spotiblood").resolve()
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "build/performance.json")
RUNS = 15
ENV = dict(os.environ, DISPLAY=os.environ.get("DISPLAY", ":0"))

def sh(args, **kw):
    return subprocess.run(args, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **kw)

def out(args):
    return subprocess.check_output(args, env=ENV)

def find_window():
    p = sh(["xdotool", "search", "--name", "^Spotiblood$"])
    ids = p.stdout.decode().strip().splitlines()
    return int(ids[-1]) if ids else 0

def rss_kb(pid):
    try:
        for line in open(f"/proc/{pid}/status"):
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    except FileNotFoundError:
        pass
    return 0

def proc_cpu(pid):
    try:
        parts = open(f"/proc/{pid}/stat").read().split()
        return int(parts[13]) + int(parts[14])
    except FileNotFoundError:
        return 0

def clock_ticks():
    return os.sysconf(os.sysconf_names["SC_CLK_TCK"])

def xwd_hash(wid):
    # xwd is not part of the minimal audit image. ImageMagick import is already
    # used by the manual audit; write one temporary PNG and hash the pixels it
    # captured. This makes the latency an upper bound rather than a precise scanout time.
    path = "/tmp/spotiblood-perf-capture.png"
    try:
        subprocess.run(["import", "-window", str(wid), path], env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1)
        with open(path, "rb") as f:
            data = f.read()
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return ""
    return hashlib.sha256(data).hexdigest()

def kill_all():
    sh(["pkill", "-x", "spotiblood"])

def launch():
    return subprocess.Popen([str(BIN)], env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

results = {"binary": str(BIN), "binary_bytes": BIN.stat().st_size, "runs": [], "stress": {}, "caveats": [
    "Timings are X11 fixture upper bounds, not Spotify live-account measurements.",
    "The fixture advances playback and visualizer state; paused screens are used for input probes where possible.",
]}
kill_all()
time.sleep(0.2)
try:
    for i in range(RUNS):
        start = time.perf_counter()
        proc = launch()
        wid = 0
        while time.perf_counter() - start < 5:
            wid = find_window()
            if wid:
                break
            time.sleep(0.01)
        startup_ms = (time.perf_counter() - start) * 1000 if wid else 5000
        if not wid:
            proc.kill(); proc.wait()
            raise RuntimeError("Spotiblood window did not appear")
        time.sleep(0.25)
        rss = rss_kb(proc.pid)
        sh(["xdotool", "windowactivate", str(wid)])
        # Pause once so the visualizer/progress stop changing, then measure ctrl+m as the first changed frame visible to X11 capture.
        sh(["xdotool", "key", "--window", str(wid), "space"])
        time.sleep(0.25)
        before = xwd_hash(wid)
        input_start = time.perf_counter()
        sh(["xdotool", "key", "--window", str(wid), "ctrl+m"])
        after = xwd_hash(wid)
        if after == before:
            time.sleep(0.03)
            after = xwd_hash(wid)
        # The capture itself is included, so this is strictly an upper bound on
        # input-to-visible time. No claim is made when the mini-player frame did not change.
        latency_ms = (time.perf_counter() - input_start) * 1000 if after and after != before else 5000.0
        results["runs"].append({"run": i+1, "startup_ms": startup_ms, "rss_kb": rss, "input_to_capture_ms": latency_ms})
        proc.kill()
        try: proc.wait(timeout=2)
        except subprocess.TimeoutExpired: pass
    startups = [r["startup_ms"] for r in results["runs"]]
    latencies = [r["input_to_capture_ms"] for r in results["runs"]]
    rsss = [r["rss_kb"] for r in results["runs"]]
    results["summary"] = {
        "startup_median_ms": statistics.median(startups), "startup_min_ms": min(startups), "startup_max_ms": max(startups),
        "input_capture_median_ms": statistics.median(latencies), "input_capture_min_ms": min(latencies), "input_capture_max_ms": max(latencies),
        "rss_median_kb": statistics.median(rsss), "rss_min_kb": min(rsss), "rss_max_kb": max(rsss),
    }
    # 1000 keyboard actions: alternate volume down/up, a local deterministic state mutation that repaints the native UI.
    proc = launch()
    for _ in range(100):
        wid = find_window()
        if wid: break
        time.sleep(0.01)
    time.sleep(0.4)
    sh(["xdotool", "windowactivate", str(wid)])
    rss0 = rss_kb(proc.pid); cpu0 = proc_cpu(proc.pid); t0 = time.perf_counter()
    for i in range(1000):
        sh(["xdotool", "key", "--window", str(wid), "ctrl+Down" if i % 2 == 0 else "ctrl+Up"])
    inject_s = time.perf_counter() - t0
    time.sleep(1.0)
    rss1 = rss_kb(proc.pid); cpu1 = proc_cpu(proc.pid); t1 = time.perf_counter()
    alive = proc.poll() is None
    responsive = bool(find_window())
    cpu_seconds = (cpu1 - cpu0) / clock_ticks()
    results["stress"] = {"actions": 1000, "inject_seconds": inject_s, "elapsed_seconds": t1-t0, "process_alive": alive, "window_responsive": responsive, "rss_before_kb": rss0, "rss_after_kb": rss1, "rss_delta_kb": rss1-rss0, "process_cpu_seconds": cpu_seconds, "average_cpu_cores": cpu_seconds / max(t1-t0, 0.001)}
    proc.kill()
    try: proc.wait(timeout=2)
    except subprocess.TimeoutExpired: pass
finally:
    kill_all()
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(results, indent=2) + "\n")
print(json.dumps(results["summary"], indent=2))
print(json.dumps(results["stress"], indent=2))
