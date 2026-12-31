#!/usr/bin/env python3
"""Render docs/PERFORMANCE.md from exact committed raw JSON evidence."""
import hashlib, json, statistics, glob, os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'docs/raw'
BASE=RAW/'perf-1798679151.json'
BASE_SOAK=RAW/'perf-soak-1798676778.json'
PREV=RAW/'perf-1798697951.json'
PREV_SOAK=RAW/'perf-soak-1798698084.json'
FEATURE_BASE=RAW/'perf-1798709170.json'
FEATURE_SOAK=RAW/'perf-soak-1798709332.json'
OWNER_BASE=RAW/'perf-1798711611.json'
OWNER_SOAK=RAW/'perf-soak-1798711674.json'
DIRECT_SOAK=RAW/'perf-soak-1798743543.json'
LP_TWO=RAW/'perf-1798739025.json'
LP_ONE=RAW/'perf-1798739095.json'
def load(p):return json.load(open(p))
def latest(pattern):
 xs=sorted(glob.glob(str(RAW/pattern)))
 if not xs:raise SystemExit(f'missing {pattern}')
 return Path(xs[-1])
def med(xs):return statistics.median(xs)
def p95(xs):
 xs=sorted(xs);return xs[max(0,min(len(xs)-1,(len(xs)*95+99)//100-1))]
def perf_summary(d):
 starts=[r['startup_ms'] for r in d['startup_runs']]
 at=[r['at_window']['rss_kib'] for r in d['startup_runs']]
 warm=[r['warm_after_1s']['rss_kib'] for r in d['startup_runs']]
 pss=[r['warm_after_1s']['pss_kib'] for r in d['startup_runs']]
 th=[r['warm_after_1s']['threads'] for r in d['startup_runs']]
 k=d['keyboard_1000'];cores=(k['cpu_ticks_delta']/d['clock_ticks_per_second'])/k['wall_s']
 return {'n':len(starts),'startup_med':med(starts),'startup_p95':p95(starts),'startup_min':min(starts),'startup_max':max(starts),'at_rss_med':med(at),'warm_rss_med':med(warm),'warm_pss_med':med(pss),'threads_med':med(th),'input_med':d['input_capture_proxy_ms']['median'],'input_p95':d['input_capture_proxy_ms']['p95'],'wall':k['wall_s'],'cpu_s':k['cpu_ticks_delta']/d['clock_ticks_per_second'],'cores':cores,'rss_delta':k['rss_delta_kib'],'pss_delta':k['end']['pss_kib']-k['start']['pss_kib'],'threads_end':k['end']['threads'],'alive':k['exit_before_stop'] is None,'binary':d['binary_bytes']}
def pct(a,b):return (a-b)/a*100 if a else 0
def f(x,n=2):return f'{x:.{n}f}'
def soak_summary(d,hz=100):
 out={}
 for kind in ['active','idle']:
  a=d['start'][kind];b=d['end'][kind]
  cpu=(b['cpu_ticks']-a['cpu_ticks'])/hz
  out[kind]={'cpu_s':cpu,'cpu_per_min':cpu/(d['seconds']/60),'rss_delta':b['rss_kib']-a['rss_kib'],'pss_delta':b['pss_kib']-a['pss_kib'],'threads_end':b['threads'],'alive':d.get(f'{kind}_rc_before_stop') is None}
 return out
def main():
 base=load(BASE);prev=load(PREV);feature_base=load(FEATURE_BASE);owner_base=load(OWNER_BASE);lp_two=load(LP_TWO);lp_one=load(LP_ONE);final=load(latest('perf-*.json'))
 # Exclude baseline and large-queue files from the latest strict perf candidate glob.
 strict=[]
 for p in glob.glob(str(RAW/'perf-*.json')):
  q=Path(p)
  if q.name.startswith(('perf-large-','perf-hidden-','perf-soak-','perf-legacy-')):continue
  if q==BASE:continue
  strict.append(p)
 if not strict:raise SystemExit('no final strict perf file')
 current_sha=hashlib.sha256((ROOT/'build'/'spotiblood-release').read_bytes()).hexdigest() if (ROOT/'build'/'spotiblood-release').exists() else ''
 matching=[p for p in strict if load(p).get('binary_sha256')==current_sha]
 final_path=Path(sorted(matching or strict)[-1])
 final=load(final_path)
 bs=perf_summary(base);ps=perf_summary(prev);cs=perf_summary(feature_base);obs=perf_summary(owner_base);l2s=perf_summary(lp_two);l1s=perf_summary(lp_one);fs=perf_summary(final)
 large_path=latest('perf-large-queue-*.json');large=load(large_path)
 hidden_path=latest('perf-hidden-*.json');hidden=load(hidden_path)
 soak_candidates=sorted(glob.glob(str(RAW/'perf-soak-*.json')))
 matching_soaks=[p for p in soak_candidates if load(p).get('binary_sha256')==current_sha]
 final_soak_path=Path(matching_soaks[-1]) if matching_soaks else latest('perf-soak-*.json')
 final_soak=load(final_soak_path)
 base_soak=load(BASE_SOAK)
 prev_soak=load(PREV_SOAK)
 feature_soak=load(FEATURE_SOAK)
 owner_soak=load(OWNER_SOAK);direct_soak=load(DIRECT_SOAK) if DIRECT_SOAK.exists() else None
 bso=soak_summary(base_soak);pso=soak_summary(prev_soak,prev_soak.get('clock_ticks_per_second',100));cso=soak_summary(feature_soak,feature_soak.get('clock_ticks_per_second',100));obso=soak_summary(owner_soak,owner_soak.get('clock_ticks_per_second',100));dso=soak_summary(direct_soak,direct_soak.get('clock_ticks_per_second',100)) if direct_soak else None;fso=soak_summary(final_soak,final_soak.get('clock_ticks_per_second',100))
 thread=load(RAW/'renderer-thread-profile-final.json')
 memory=load(RAW/'memory-map-profile-final.json') if (RAW/'memory-map-profile-final.json').exists() else None
 lp=load(RAW/'renderer-thread-count-probe.json') if (RAW/'renderer-thread-count-probe.json').exists() else None
 probe_matches=sorted(glob.glob(str(RAW/'render-probe-*.json')))
 probe=load(probe_matches[-1]) if probe_matches else None
 lines=[]
 A=lines.append
 A('# Performance evidence')
 A('')
 A('This document is generated from exact raw JSON in `docs/raw/` by `tools/render_performance_doc.py`. It does not claim production performance, live Spotify playback performance or upstream runtime parity.')
 A('')
 A('## Environment and workload')
 A('')
 A('- Host: Linux `devin-box`, kernel `6.8.0-1060-aws`, x86_64, 8 logical CPUs, 32 GiB RAM')
 A('- Display/rendering path: native Linux X11, Vulkan through Mesa lavapipe software rasterization; no hardware GPU acceleration was available')
 A('- Toolchain/build: Blood 0.0.28, release binary `build/spotiblood-release`')
 A('- Workload: deterministic synthetic offline fixture only; no Spotify account, client ID, protected music, recordings, lyrics, external media playback or network scraping')
 A('- Input injection: real X11 events through `xdotool`; the capture latency metric is explicitly an upper-bound proxy because it includes xdotool and ImageMagick `import` process cost')
 A('- `LP_NUM_THREADS=1` is set once at process startup when the user has not already chosen a value, bounding Mesa lavapipe worker creation to the measured lower-overhead default without affecting hardware Vulkan drivers')
 A(f'- Final measured binary SHA256: `{final.get("binary_sha256","not recorded")}`')
 A(f'- Canonical raw inputs for this render: strict baseline `{BASE.name}`, strict final `{final_path.name}`, hidden `{hidden_path.name}`, large-queue `{large_path.name}`, final soak `{final_soak_path.name}`')
 A('')
 A('## Baseline-to-final strict fixture comparison')
 A('')
 A('Both rows use n=15 cold startup/input samples and a separate 1000-key stress on the same host class. The baseline is `perf-1798679151.json` before the timer/power work; final is the newest same-schema strict run after the final UI implementation. Startup is machine/page-cache sensitive and is not part of the reduction target. The host, fixture data and injection mode are paired, but the baseline binary predates later parity UI work; therefore the comparison is a real optimization-round measurement, not a perfectly feature-invariant scientific A/B build.')
 A('')
 A('| Metric | Baseline | Final | Change |')
 A('|---|---:|---:|---:|')
 A(f'| binary size bytes | {bs["binary"]} | {fs["binary"]} | {fs["binary"]-bs["binary"]:+} |')
 A(f'| startup median ms | {f(bs["startup_med"])} | {f(fs["startup_med"])} | {f(fs["startup_med"]-bs["startup_med"])} |')
 A(f'| startup p95 ms | {f(bs["startup_p95"])} | {f(fs["startup_p95"])} | {f(fs["startup_p95"]-bs["startup_p95"])} |')
 A(f'| at-window RSS median KiB | {f(bs["at_rss_med"],0)} | {f(fs["at_rss_med"],0)} | {f(fs["at_rss_med"]-bs["at_rss_med"],0)} |')
 A(f'| warm RSS median KiB | {f(bs["warm_rss_med"],0)} | {f(fs["warm_rss_med"],0)} | {f(fs["warm_rss_med"]-bs["warm_rss_med"],0)} ({pct(bs["warm_rss_med"],fs["warm_rss_med"]):.1f}% lower) |')
 A(f'| warm PSS median KiB | {f(bs["warm_pss_med"],0)} | {f(fs["warm_pss_med"],0)} | {f(fs["warm_pss_med"]-bs["warm_pss_med"],0)} |')
 A(f'| warm thread count median | {f(bs["threads_med"],0)} | {f(fs["threads_med"],0)} | {f(fs["threads_med"]-bs["threads_med"],0)} |')
 A(f'| input capture proxy median ms | {f(bs["input_med"])} | {f(fs["input_med"])} | {f(fs["input_med"]-bs["input_med"])} |')
 A(f'| input capture proxy p95 ms | {f(bs["input_p95"])} | {f(fs["input_p95"])} | {f(fs["input_p95"]-bs["input_p95"])} |')
 A(f'| 1000-key wall s | {f(bs["wall"])} | {f(fs["wall"])} | {f(fs["wall"]-bs["wall"])} |')
 A(f'| 1000-key process CPU-s | {f(bs["cpu_s"])} | {f(fs["cpu_s"])} | {f(fs["cpu_s"]-bs["cpu_s"])} ({pct(bs["cpu_s"],fs["cpu_s"]):.1f}% lower) |')
 A(f'| 1000-key average CPU cores | {f(bs["cores"])} | {f(fs["cores"])} | {f(fs["cores"]-bs["cores"])} ({pct(bs["cores"],fs["cores"]):.1f}% lower) |')
 A(f'| 1000-key RSS delta KiB | {bs["rss_delta"]:+} | {fs["rss_delta"]:+} | sustained-growth evidence, not a total footprint metric |')
 A(f'| process alive after 1000 keys | {bs["alive"]} | {fs["alive"]} | no crash in either run |')
 A('')
 A('Historical 25%-reduction comparison: CPU time and average CPU-core use are reduced by far more than 25%. Warm RSS reduction remains only about '
   + f'{pct(bs["warm_rss_med"],fs["warm_rss_med"]):.1f}% because the fixed lavapipe/libLLVM/wgpu/surface/font footprint dominates; that older relative aspiration is not relabeled as met. The current owner requirement is the exact absolute <=162604 KiB threshold evaluated in the verdict table below. PSS is shared-page/environment dependent on this host and is exact raw data, not a stable cross-machine footprint guarantee.')
 A('')
 A('## Strict fixture comparison before and after the hidden-overdraw fix')
 A('')
 A('This controlled comparison isolates the earlier hidden-overdraw fix: `perf-1798709170.json` is the n=15 strict run for commit `065a5ae` immediately before the fix, and owner-pinned `perf-1798711611.json` is the same feature set immediately after it. The separate final row in the next section intentionally includes later interaction features and the renderer worker-bound change, so it is not claimed as a feature-invariant continuation of this pair.')
 A('')
 A('| Metric | Before hidden-overdraw fix | Owner-pinned 8eb9f592 | Delta |')
 A('|---|---:|---:|---:|')
 A(f'| binary size bytes | {cs["binary"]} | {obs["binary"]} | {obs["binary"]-cs["binary"]:+} |')
 A(f'| startup median ms | {f(cs["startup_med"])} | {f(obs["startup_med"])} | {f(obs["startup_med"]-cs["startup_med"])} |')
 A(f'| input capture proxy median ms | {f(cs["input_med"])} | {f(obs["input_med"])} | {f(obs["input_med"]-cs["input_med"])} |')
 A(f'| warm RSS median KiB | {f(cs["warm_rss_med"],0)} | {f(obs["warm_rss_med"],0)} | {f(obs["warm_rss_med"]-cs["warm_rss_med"],0)} |')
 A(f'| 1000-key wall s | {f(cs["wall"])} | {f(obs["wall"])} | {f(obs["wall"]-cs["wall"])} |')
 A(f'| 1000-key process CPU-s | {f(cs["cpu_s"])} | {f(obs["cpu_s"])} | {f(obs["cpu_s"]-cs["cpu_s"])} ({pct(cs["cpu_s"],obs["cpu_s"]):+.1f}% lower) |')
 A(f'| 1000-key average CPU cores | {f(cs["cores"])} | {f(obs["cores"])} | {f(obs["cores"]-cs["cores"])} |')
 A(f'| warm thread count median | {f(cs["threads_med"],0)} | {f(obs["threads_med"],0)} | {f(obs["threads_med"]-cs["threads_med"],0)} |')
 A('')
 A('## Exact same-artifact renderer worker comparison')
 A('')
 A('This is the strictest feature-equivalent n=15 pair available: both runs use the exact same binary SHA256 `622ab1dfcf698df6de25463de3f70a56f0a865aa25dbe1ce66358b5b2c316689` on the same host, fixture and input harness. The first uses the prior two-worker lavapipe default; the second sets `LP_NUM_THREADS=1` externally before process start. This pairing motivated making one worker the product default with user environment override preserved. It does not by itself prove the final artifact because the final artifact has a different SHA.')
 A('')
 A('| Metric | Same artifact, LP default 2 workers | Same artifact, LP_NUM_THREADS=1 | Delta |')
 A('|---|---:|---:|---:|')
 A(f'| startup median ms | {f(l2s["startup_med"])} | {f(l1s["startup_med"])} | {f(l1s["startup_med"]-l2s["startup_med"])} |')
 A(f'| input capture proxy median ms | {f(l2s["input_med"])} | {f(l1s["input_med"])} | {f(l1s["input_med"]-l2s["input_med"])} |')
 A(f'| warm RSS median KiB | {f(l2s["warm_rss_med"],0)} | {f(l1s["warm_rss_med"],0)} | {f(l1s["warm_rss_med"]-l2s["warm_rss_med"],0)} |')
 A(f'| warm thread count median | {f(l2s["threads_med"],0)} | {f(l1s["threads_med"],0)} | {f(l1s["threads_med"]-l2s["threads_med"],0)} |')
 A(f'| 1000-key wall s | {f(l2s["wall"])} | {f(l1s["wall"])} | {f(l1s["wall"]-l2s["wall"])} |')
 A(f'| 1000-key process CPU-s | {f(l2s["cpu_s"])} | {f(l1s["cpu_s"])} | {f(l1s["cpu_s"]-l2s["cpu_s"])} ({pct(l2s["cpu_s"],l1s["cpu_s"]):+.1f}% lower) |')
 A(f'| 1000-key average CPU cores | {f(l2s["cores"])} | {f(l1s["cores"])} | {f(l1s["cores"]-l2s["cores"])} |')
 A('')

 A('## Owner-pinned exact artifact comparison')
 A('')
 A('The owner-pinned starting artifact is `perf-1798711611.json` / `perf-soak-1798711674.json` for SHA256 `098fb936b5cd5b9245acd8acd144e397882e430ec93516a1ce4ef860224107a1` at commit `8eb9f592`. The current row is the newest strict n=15 run and true 30-minute soak for the final artifact on the same host, fixture and injection harness. The comparison is exactly paired in workload and host, but not feature-invariant because this round intentionally added upstream interaction parity; no unsupported claim of a feature-identical scientific control is made.')
 A('')
 A('| Metric | Owner-pinned 8eb9f592 | Current | Delta |')
 A('|---|---:|---:|---:|')
 A(f'| startup median ms | {f(obs["startup_med"])} | {f(fs["startup_med"])} | {f(fs["startup_med"]-obs["startup_med"])} |')
 A(f'| input capture proxy median ms | {f(obs["input_med"])} | {f(fs["input_med"])} | {f(fs["input_med"]-obs["input_med"])} |')
 A(f'| warm RSS median KiB | {f(obs["warm_rss_med"],0)} | {f(fs["warm_rss_med"],0)} | {f(fs["warm_rss_med"]-obs["warm_rss_med"],0)} |')
 A(f'| warm thread count median | {f(obs["threads_med"],0)} | {f(fs["threads_med"],0)} | {f(fs["threads_med"]-obs["threads_med"],0)} |')
 A(f'| 1000-key process CPU-s | {f(obs["cpu_s"])} | {f(fs["cpu_s"])} | {f(fs["cpu_s"]-obs["cpu_s"])} ({pct(obs["cpu_s"],fs["cpu_s"]):+.1f}% lower) |')
 A(f'| 30min active CPU-s | {f(obso["active"]["cpu_s"])} | {f(fso["active"]["cpu_s"])} | {f(fso["active"]["cpu_s"]-obso["active"]["cpu_s"])} ({pct(obso["active"]["cpu_s"],fso["active"]["cpu_s"]):+.1f}% lower) |')
 A(f'| 30min idle CPU-s | {f(obso["idle"]["cpu_s"])} | {f(fso["idle"]["cpu_s"])} | {f(fso["idle"]["cpu_s"]-obso["idle"]["cpu_s"])} |')
 A('')
 A('## Thirty-minute active/idle soak')
 A('')
 A('| Metric | Baseline active | Baseline idle | Final active | Final idle |')
 A('|---|---:|---:|---:|---:|')
 for key,label in [('cpu_s','CPU consumed CPU-s'),('cpu_per_min','CPU-s per minute'),('rss_delta','RSS delta KiB'),('pss_delta','PSS delta KiB'),('threads_end','end threads')]:
  A(f'| {label} | {f(bso[key=="cpu_s" and "cpu_s" or key]) if False else ""} | | | |')
 # replace the placeholder rows explicitly for clarity
 del lines[-5:]
 for key,label in [('cpu_s','CPU consumed CPU-s'),('cpu_per_min','CPU-s per minute'),('rss_delta','RSS delta KiB'),('pss_delta','PSS delta KiB'),('threads_end','end threads')]:
  A(f'| {label} | {f(bso["active"][key]) if key not in ("rss_delta","pss_delta","threads_end") else bso["active"][key]} | {f(bso["idle"][key]) if key not in ("rss_delta","pss_delta","threads_end") else bso["idle"][key]} | {f(fso["active"][key]) if key not in ("rss_delta","pss_delta","threads_end") else fso["active"][key]} | {f(fso["idle"][key]) if key not in ("rss_delta","pss_delta","threads_end") else fso["idle"][key]} |')
 A(f'| samples / duration | 60 / {f(base_soak["seconds"],1)} s | same | {len(final_soak["samples"])} / {f(final_soak["seconds"],1)} s | same |')
 A(f'| process alive at end | {bso["active"]["alive"]} | {bso["idle"]["alive"]} | {fso["active"]["alive"]} | {fso["idle"]["alive"]} |')
 A('')
 A(f'Exact prior-final soak reference (`{PREV_SOAK.name}`, the 686.57/1.12 CPU-s evidence named in the owner request): active {pso["active"]["cpu_s"]:.2f} CPU-s, paused idle {pso["idle"]["cpu_s"]:.2f} CPU-s. Current compared with that reference: active {fso["active"]["cpu_s"]:.2f} CPU-s ({pct(pso["active"]["cpu_s"],fso["active"]["cpu_s"]):+.1f}% lower; positive is improvement), paused idle {fso["idle"]["cpu_s"]:.2f} CPU-s. Exact feature-equivalent pre-overdraw-fix soak reference (`{FEATURE_SOAK.name}`, commit `065a5ae` before `df6b18a`): active {cso["active"]["cpu_s"]:.2f} CPU-s, idle {cso["idle"]["cpu_s"]:.2f} CPU-s; current is {pct(cso["active"]["cpu_s"],fso["active"]["cpu_s"]):+.1f}% lower active CPU versus that feature-equivalent baseline. The earliest optimization baseline remains in the table for historical attribution.')
 if dso:
  A(f'Intermediate direct-artifact soak reference (`{DIRECT_SOAK.name}`, binary SHA256 `{direct_soak.get("binary_sha256","not recorded")}` before the partial-card clip/menu/queue-capacity commits): active {dso["active"]["cpu_s"]:.2f} CPU-s, idle {dso["idle"]["cpu_s"]:.2f} CPU-s. Current compared with that nearer reference: active {pct(dso["active"]["cpu_s"],fso["active"]["cpu_s"]):+.1f}% lower, idle {fso["idle"]["cpu_s"]-dso["idle"]["cpu_s"]:+.2f} CPU-s. This is same-host exact raw evidence but still not a feature-invariant scientific control because later commits intentionally changed behavior.')
 A('')
 A('The final soak uses concurrent independent fixture processes: one active playing window and one paused idle window, sampled every 30 seconds for at least 1800 seconds. RSS/PSS deltas are growth evidence across the whole interval, not proof that every byte is uniquely owned. The baseline soak predates the final denser UI, so active CPU is not a perfectly feature-invariant comparison; idle/focus improvements and final absolute leak/crash evidence remain directly meaningful.')
 A('')
 A(f'Soak interpretation: active visible playback CPU changed by {pct(bso["active"]["cpu_s"],fso["active"]["cpu_s"]):+.1f}% versus the earliest optimization baseline and by {pct(pso["active"]["cpu_s"],fso["active"]["cpu_s"]):+.1f}% versus the exact prior-final 686.57 CPU-s reference and by {pct(cso["active"]["cpu_s"],fso["active"]["cpu_s"]):+.1f}% versus the feature-equivalent pre-overdraw-fix 646.17 CPU-s reference (positive means lower), while paused idle CPU changed by {pct(bso["idle"]["cpu_s"],fso["idle"]["cpu_s"]):+.1f}% versus the earliest unoptimized idle baseline. The idle improvement comes from stopping unnecessary paused/unfocused ticks; active playback still pays one full software-rasterized frame for each one-second progress/visualizer update. That is a measured continuous-redraw limitation, not a hidden success.')
 A('')
 A('## Owner Phase B target verdicts')
 A('')
 active_target=449.31;idle_target=1.03;key_target=60.57;rss_target=162604
 active_pass=fso['active']['cpu_s']<=active_target
 idle_pass=fso["idle"]["cpu_s"]<=idle_target
 key_pass=fs['cpu_s']<=key_target
 rss_pass=fs['warm_rss_med']<=rss_target
 A('| Requirement | Exact target | Measured | Verdict |')
 A('|---|---:|---:|---|')
 A(f'| active visible 30min CPU | <= {active_target:.2f} CPU-s (>=15% below 528.60) | {fso["active"]["cpu_s"]:.2f} CPU-s | {"PASS" if active_pass else "FAIL"} |')
 A(f'| paused idle 30min CPU | <= {idle_target:.2f} CPU-s | {fso["idle"]["cpu_s"]:.2f} CPU-s | {"PASS" if idle_pass else "FAIL"} |')
 A(f'| 1000-key process CPU | <= {key_target:.2f} CPU-s | {fs["cpu_s"]:.2f} CPU-s | {"PASS" if key_pass else "FAIL"} |')
 A(f'| warm RSS median | <= {rss_target} KiB | {fs["warm_rss_med"]:.0f} KiB | {"PASS" if rss_pass else "FAIL with memory-map attribution below"} |')
 A('')
 A('No threshold is relaxed. If a target fails, the raw number remains visible here and in JSON.')
 final_active_rss=[x['active']['rss_kib'] for x in final_soak['samples']]
 final_idle_rss=[x['idle']['rss_kib'] for x in final_soak['samples']]
 plateau=0
 for value in reversed(final_active_rss):
  if value==final_active_rss[-1]:plateau+=1
  else:break
 A('')
 A(f'Leak/crash evidence: the processes were sampled for {len(final_soak["samples"])} samples and their end-of-run alive states are listed above. Final active RSS rose {fso["active"]["rss_delta"]} KiB over the full soak but then plateaued at {final_active_rss[-1]} KiB for the final {plateau} samples; final idle RSS changed by {fso["idle"]["rss_delta"]} KiB and ended at {final_idle_rss[-1]} KiB. This is evidence about sustained growth, while not a formal allocator proof.')
 A('')
 A('## Renderer/hidden-window profiling')
 A('')
 va=hidden['visible_active'];ma=hidden['minimized_active'];hz=hidden['clock_ticks_per_second']
 A(f'- Visible/focused active 10 s probe: {va["cpu_ticks_delta"]/hz:.2f} CPU-s; minimized active 10 s probe: {ma["cpu_ticks_delta"]/hz:.2f} CPU-s ({pct(va["cpu_ticks_delta"]/hz,ma["cpu_ticks_delta"]/hz):.1f}% lower while minimized). RSS delta visible {va["rss_delta_kib"]:+} KiB, minimized {ma["rss_delta_kib"]:+} KiB.')
 grouped={}
 for r in thread['rows']:
  key=(r['process'],r['comm'])
  grouped[key]=grouped.get(key,0.0)+r['cpu_seconds_in_10s']
 rows=[(proc,comm,val) for (proc,comm),val in sorted(grouped.items(),key=lambda x:-x[1]) if val>=0.01]
 if rows:
  desc=', '.join(f'{proc} `{comm}` {val:.2f} CPU-s/10s' for proc,comm,val in rows)
  A(f'- Thread attribution in the final soak, aggregated by thread name: {desc}. CPU is concentrated in Mesa `llvmpipe` raster workers.')
 if lp:
  A(f'- `LP_NUM_THREADS` comparison from the same renderer architecture before the final cosmetic UI commits: two workers used {lp["results"]["2"]["cpu_delta_seconds"]:.2f} CPU-s/10s at {lp["results"]["2"]["after_10s"]["threads"]} threads; one worker used {lp["results"]["1"]["cpu_delta_seconds"]:.2f} CPU-s/10s at {lp["results"]["1"]["after_10s"]["threads"]} threads, with one-worker RSS about {lp["results"]["2"]["after_10s"]["rss_kib"]-lp["results"]["1"]["after_10s"]["rss_kib"]} KiB lower. This quick probe is superseded by the exact same-artifact n=15 strict pair above, which is the canonical evidence for the one-worker default.')
 if memory:
  for proc in memory['processes']:
   top=', '.join(f"`{x['region']}` {x['rss_kib']} KiB" for x in proc['top_regions_by_rss'][:4])
   A(f"- Memory-map attribution for the {proc['process']} soak process: RSS {proc['totals']['rss_kib']} KiB, PSS {proc['totals']['pss_kib']} KiB; largest RSS regions {top}. Shared library/font RSS is not uniquely owned memory, so PSS remains the fairer footprint signal on this host.")
 A('- No damage/dirty-region submission API exists in the pinned Linux Blood renderer, so the app cannot redraw only the small progress/visualizer region. Renderer-level damage tracking would be upstream Blood work, not a truthful Spotiblood app-level fix.')
 if probe:
  A('')
  A('## Minimal public-Blood redraw-floor probe')
  A('')
  A('`render_probe.blood` is a separate 1240×800 public-Blood fixture that uses no protected content and no library patch. Each mode except `static` receives the same one timer-driven model update per second. These numbers isolate the renderer floor and content sensitivity; they are not application benchmark results and are not used to mask the full-window redraw constraint.')
  A('')
  A('| Probe mode | CPU-s in measured window | CPU/s | end RSS KiB | end threads | alive |')
  A('|---|---:|---:|---:|---:|---|')
  for row in probe['results']:
   A(f'| {row["mode"]} | {row["cpu_s"]:.2f} | {row["cpu_per_wall"]:.4f} | {row["end_rss_kib"]} | {row["end_threads"]} | {row["alive_before_stop"]} |')
  by={row['mode']:row for row in probe['results']}
  if 'tick' in by and 'static' in by:
   A('')
   A(f'Interpretation: a one-second timer window with a small text/visualizer model change consumes {by["tick"]["cpu_s"]:.2f} CPU-s over {by["tick"]["wall_s"]:.1f}s while a static window consumes {by["static"]["cpu_s"]:.2f}; comparing scroll/clip/card modes shows the additional raster cost of offscreen or clipped content. This makes Mesa llvmpipe full-frame rasterization the dominant reproducible active-playback cost, while the Spotiblood main thread remains a small fraction in the thread profile.')
 A('')
 A('## Large synthetic queues')
 A('')
 A('| Rows | launch ms | measured wall s | process CPU-s | avg cores | end RSS KiB | end PSS KiB | threads | total RSS delta KiB | batch RSS deltas KiB | alive |')
 A('|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|')
 for r in large['results']:
  cores=r['cpu_seconds']/r['wall_s']
  batch_deltas='/'.join(f'{b["rss_delta_kib"]:+}' for b in r.get('batches',[])) or 'not recorded'
  A(f'| {r["rows"]} | {f(r["launch_ms"])} | {f(r["wall_s"])} | {f(r["cpu_seconds"])} | {f(cores)} | {r["end"]["rss_kib"]} | {r["end"]["pss_kib"]} | {r["end"]["threads"]} | {r["end"]["rss_kib"]-r["start"]["rss_kib"]:+} | {batch_deltas} | {r["process_alive"]} |')
 A('')
 A('Queues at or above 1000 rows use the Fenwick-backed `ui.VList` path. Each row first performs 240 cache-warming wheel events and then measures five consecutive identical 120-event batches; CPU/RSS columns aggregate those measured batches, while per-batch RSS deltas expose whether an isolated allocator page is sustained growth. The 10k/50k data is synthetic generated metadata only and exercises layout/scrolling, not Spotify pagination or protected media.')
 A('')
 A('## Upstream pairing status')
 A('')
 A('Exact upstream runtime pairing remains **BLOCKED**. In pinned Spotifast, Linux `pipewire = "0.10.1"` is an unconditional target dependency for its Soloist/PipeWire audio path, so even `cargo build --release --no-default-features --features demo` requires system `libpipewire-0.3` development files. Those files are absent and owner approval is required before installing system packages. There is no documented feature combination in the pinned tree that removes this dependency while remaining an equivalent upstream build; therefore no upstream startup/CPU/RSS pairing is faked.')
 A('')
 A('The obsolete initial-audit top-level `docs/performance-latest.json` was renamed to `docs/raw/perf-legacy-initial-audit.json` so stale binary/schema measurements cannot masquerade as latest evidence. Canonical current measurements are the raw strict `perf-*.json`, hidden, large-queue and soak files referenced above.')
 A('')
 A('## Reproduce')
 A('')
 A('```sh')
 A('export PATH="$HOME/.local/blood:$PATH"  # or the exact Blood bin directory')
 A('export BLOOD_CC=clang-19')
 A('blood build --release -o build/spotiblood-release')
 A('python3 tools/perf_measure.py')
 A('python3 tools/perf_large_queue.py')
 A('python3 tools/perf_hidden_probe.py')
 A('python3 tools/perf_soak.py')
 A('blood build spotiblood.render_probe.main -o build/render-probe-release')
 A('python3 tools/render_probe_measure.py')
 A('python3 tools/profile_memory_map.py <binary-sha256>  # while the two soak processes are running')
 A('python3 tools/render_performance_doc.py')
 A('```')
 A('')
 A('Run on the same unlocked visible X11 desktop for comparable results. `perf_soak.py` takes at least 30 minutes and must not overlap manual captures or other X11 interaction.')
 (ROOT/'docs/PERFORMANCE.md').write_text('\n'.join(lines)+'\n')
 print('wrote docs/PERFORMANCE.md')
if __name__=='__main__':main()
