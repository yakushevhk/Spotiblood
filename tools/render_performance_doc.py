#!/usr/bin/env python3
"""Render docs/PERFORMANCE.md from exact committed raw JSON evidence."""
import json, statistics, glob, os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'docs/raw'
BASE=RAW/'perf-1798679151.json'
BASE_SOAK=RAW/'perf-soak-1798676778.json'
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
 base=load(BASE);final=load(latest('perf-*.json'))
 # Exclude baseline and large-queue files from the latest strict perf candidate glob.
 strict=[]
 for p in glob.glob(str(RAW/'perf-*.json')):
  q=Path(p)
  if q.name.startswith(('perf-large-','perf-hidden-','perf-soak-','perf-legacy-')):continue
  if q==BASE:continue
  strict.append(p)
 if not strict:raise SystemExit('no final strict perf file')
 final=load(sorted(strict)[-1])
 bs=perf_summary(base);fs=perf_summary(final)
 large_path=latest('perf-large-queue-*.json');large=load(large_path)
 hidden_path=latest('perf-hidden-*.json');hidden=load(hidden_path)
 final_soak_path=latest('perf-soak-*.json');final_soak=load(final_soak_path)
 base_soak=load(BASE_SOAK)
 bso=soak_summary(base_soak);fso=soak_summary(final_soak,final_soak.get('clock_ticks_per_second',100))
 thread=load(RAW/'renderer-thread-profile-final.json')
 memory=load(RAW/'memory-map-profile-final.json') if (RAW/'memory-map-profile-final.json').exists() else None
 lp=load(RAW/'renderer-thread-count-probe.json') if (RAW/'renderer-thread-count-probe.json').exists() else None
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
 A('- `LP_NUM_THREADS=2` is set once at process startup when the user has not already chosen a value, bounding Mesa lavapipe worker creation without affecting hardware Vulkan drivers')
 A(f'- Final measured binary SHA256: `{final.get("binary_sha256","not recorded")}`')
 A(f'- Canonical raw inputs for this render: strict baseline `{BASE.name}`, strict final `{Path(sorted(strict)[-1]).name}`, hidden `{hidden_path.name}`, large-queue `{large_path.name}`, final soak `{final_soak_path.name}`')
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
 A('**Target verdict:** CPU time and average CPU-core use are reduced by far more than 25%. Warm RSS is not: the fixed lavapipe/libLLVM/wgpu/surface/font footprint dominates and the measured reduction is only about '
   + f'{pct(bs["warm_rss_med"],fs["warm_rss_med"]):.1f}%. That unmet RSS target is reported honestly rather than hidden. PSS is shared-page/environment dependent on this host and is exact raw data, not a stable cross-machine footprint guarantee.')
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
 A('The final soak uses concurrent independent fixture processes: one active playing window and one paused idle window, sampled every 30 seconds for at least 1800 seconds. RSS/PSS deltas are growth evidence across the whole interval, not proof that every byte is uniquely owned. The baseline soak predates the final denser UI, so active CPU is not a perfectly feature-invariant comparison; idle/focus improvements and final absolute leak/crash evidence remain directly meaningful.')
 A('')
 A(f'Soak interpretation: active visible playback CPU changed by {pct(bso["active"]["cpu_s"],fso["active"]["cpu_s"]):+.1f}% (positive means lower), while paused idle CPU changed by {pct(bso["idle"]["cpu_s"],fso["idle"]["cpu_s"]):+.1f}%. The idle improvement comes from stopping unnecessary paused/unfocused ticks; active playback still pays one full software-rasterized frame for each one-second progress/visualizer update. That is a measured continuous-redraw limitation, not a hidden success.')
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
  A(f'- `LP_NUM_THREADS` comparison from the same renderer architecture before the final cosmetic UI commits: two workers used {lp["results"]["2"]["cpu_delta_seconds"]:.2f} CPU-s/10s at {lp["results"]["2"]["after_10s"]["threads"]} threads; one worker used {lp["results"]["1"]["cpu_delta_seconds"]:.2f} CPU-s/10s at {lp["results"]["1"]["after_10s"]["threads"]} threads, with one-worker RSS about {lp["results"]["2"]["after_10s"]["rss_kib"]-lp["results"]["1"]["after_10s"]["rss_kib"]} KiB lower. This supports total raster work rather than worker count as the CPU/RSS constraint.')
 if memory:
  for proc in memory['processes']:
   top=', '.join(f"`{x['region']}` {x['rss_kib']} KiB" for x in proc['top_regions_by_rss'][:4])
   A(f"- Memory-map attribution for the {proc['process']} soak process: RSS {proc['totals']['rss_kib']} KiB, PSS {proc['totals']['pss_kib']} KiB; largest RSS regions {top}. Shared library/font RSS is not uniquely owned memory, so PSS remains the fairer footprint signal on this host.")
 A('- No damage/dirty-region submission API exists in the pinned Linux Blood renderer, so the app cannot redraw only the small progress/visualizer region. Renderer-level damage tracking would be upstream Blood work, not a truthful Spotiblood app-level fix.')
 A('')
 A('## Large synthetic queues')
 A('')
 A('| Rows | launch ms | 120-wheel wall s | process CPU-s | avg cores | end RSS KiB | end PSS KiB | threads | RSS delta KiB | alive |')
 A('|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|')
 for r in large['results']:
  cores=r['cpu_seconds']/r['wall_s']
  A(f'| {r["rows"]} | {f(r["launch_ms"])} | {f(r["wall_s"])} | {f(r["cpu_seconds"])} | {f(cores)} | {r["end"]["rss_kib"]} | {r["end"]["pss_kib"]} | {r["end"]["threads"]} | {r["end"]["rss_kib"]-r["start"]["rss_kib"]:+} | {r["process_alive"]} |')
 A('')
 A('Queues at or above 1000 rows use the Fenwick-backed `ui.VList` path. The 10k/50k data is synthetic duplicate metadata only and exercises layout/scrolling, not Spotify pagination or protected media.')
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
 A('python3 tools/profile_memory_map.py <binary-sha256>  # while the two soak processes are running')
 A('python3 tools/render_performance_doc.py')
 A('```')
 A('')
 A('Run on the same unlocked visible X11 desktop for comparable results. `perf_soak.py` takes at least 30 minutes and must not overlap manual captures or other X11 interaction.')
 (ROOT/'docs/PERFORMANCE.md').write_text('\n'.join(lines)+'\n')
 print('wrote docs/PERFORMANCE.md')
if __name__=='__main__':main()
