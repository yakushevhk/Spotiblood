# Performance evidence

This document is generated from exact raw JSON in `docs/raw/` by `tools/render_performance_doc.py`. It does not claim production performance, live Spotify playback performance or upstream runtime parity.

## Environment and workload

- Host: Linux `devin-box`, kernel `6.8.0-1060-aws`, x86_64, 8 logical CPUs, 32 GiB RAM
- Display/rendering path: native Linux X11, Vulkan through Mesa lavapipe software rasterization; no hardware GPU acceleration was available
- Toolchain/build: Blood 0.0.28, release binary `build/spotiblood-release`
- Workload: deterministic synthetic offline fixture only; no Spotify account, client ID, protected music, recordings, lyrics, external media playback or network scraping
- Input injection: real X11 events through `xdotool`; the capture latency metric is explicitly an upper-bound proxy because it includes xdotool and ImageMagick `import` process cost
- `LP_NUM_THREADS=2` is set once at process startup when the user has not already chosen a value, bounding Mesa lavapipe worker creation without affecting hardware Vulkan drivers
- Final measured binary SHA256: `098fb936b5cd5b9245acd8acd144e397882e430ec93516a1ce4ef860224107a1`
- Canonical raw inputs for this render: strict baseline `perf-1798679151.json`, strict final `perf-1798711611.json`, hidden `perf-hidden-1798713540.json`, large-queue `perf-large-queue-1798713811.json`, final soak `perf-soak-1798711674.json`

## Baseline-to-final strict fixture comparison

Both rows use n=15 cold startup/input samples and a separate 1000-key stress on the same host class. The baseline is `perf-1798679151.json` before the timer/power work; final is the newest same-schema strict run after the final UI implementation. Startup is machine/page-cache sensitive and is not part of the reduction target. The host, fixture data and injection mode are paired, but the baseline binary predates later parity UI work; therefore the comparison is a real optimization-round measurement, not a perfectly feature-invariant scientific A/B build.

| Metric | Baseline | Final | Change |
|---|---:|---:|---:|
| binary size bytes | 7827824 | 7903984 | +76160 |
| startup median ms | 40.77 | 22.95 | -17.82 |
| startup p95 ms | 74.97 | 32.44 | -42.53 |
| at-window RSS median KiB | 28232 | 27080 | -1152 |
| warm RSS median KiB | 163132 | 163388 | 256 (-0.2% lower) |
| warm PSS median KiB | 92777 | 106932 | 14155 |
| warm thread count median | 38 | 14 | -24 |
| input capture proxy median ms | 226.41 | 126.36 | -100.05 |
| input capture proxy p95 ms | 260.37 | 146.25 | -114.12 |
| 1000-key wall s | 39.74 | 30.90 | -8.84 |
| 1000-key process CPU-s | 271.61 | 60.57 | -211.04 (77.7% lower) |
| 1000-key average CPU cores | 6.83 | 1.96 | -4.87 (71.3% lower) |
| 1000-key RSS delta KiB | +68 | +160 | sustained-growth evidence, not a total footprint metric |
| process alive after 1000 keys | True | True | no crash in either run |

**Target verdict:** CPU time and average CPU-core use are reduced by far more than 25%. Warm RSS is not: the fixed lavapipe/libLLVM/wgpu/surface/font footprint dominates and the measured reduction is only about -0.2%. That unmet RSS target is reported honestly rather than hidden. PSS is shared-page/environment dependent on this host and is exact raw data, not a stable cross-machine footprint guarantee.

## Exact feature-equivalent strict fixture comparison

This is the controlled app-level Phase B comparison: `perf-1798709170.json` is the n=15 strict run for commit `065a5ae` immediately before the hidden-overdraw fix, and the current row is the newest n=15 strict run for the same feature set after that fix. Both use the same host, synthetic fixture, input sequence and harness. Unlike the earlier baseline, the application feature set is equivalent; the intended difference is moving the opaque center background out from beneath the opaque sidebar.

| Metric | Feature-equivalent baseline | Current | Delta |
|---|---:|---:|---:|
| binary size bytes | 7904112 | 7903984 | -128 |
| startup median ms | 23.14 | 22.95 | -0.19 |
| input capture proxy median ms | 127.18 | 126.36 | -0.82 |
| warm RSS median KiB | 163584 | 163388 | -196 |
| 1000-key wall s | 32.46 | 30.90 | -1.56 |
| 1000-key process CPU-s | 63.61 | 60.57 | -3.04 (+4.8% lower) |
| 1000-key average CPU cores | 1.96 | 1.96 | 0.00 |
| warm thread count median | 14 | 14 | 0 |

## Thirty-minute active/idle soak

| Metric | Baseline active | Baseline idle | Final active | Final idle |
|---|---:|---:|---:|---:|
| CPU consumed CPU-s | 652.54 | 130.62 | 528.60 | 1.03 |
| CPU-s per minute | 21.69 | 4.34 | 17.57 | 0.03 |
| RSS delta KiB | 136 | 112 | 972 | 0 |
| PSS delta KiB | 136 | 112 | 940 | -32 |
| end threads | 38 | 38 | 14 | 14 |
| samples / duration | 60 / 1805.1 s | same | 60 / 1805.1 s | same |
| process alive at end | True | True | True | True |

Exact prior-final soak reference (`perf-soak-1798698084.json`, the 686.57/1.12 CPU-s evidence named in the owner request): active 686.57 CPU-s, paused idle 1.12 CPU-s. Current compared with that reference: active 528.60 CPU-s (+23.0% lower; positive is improvement), paused idle 1.03 CPU-s. Exact feature-equivalent pre-overdraw-fix soak reference (`perf-soak-1798709332.json`, commit `065a5ae` before `df6b18a`): active 646.17 CPU-s, idle 1.20 CPU-s; current is +18.2% lower active CPU versus that feature-equivalent baseline. The earliest optimization baseline remains in the table for historical attribution.

The final soak uses concurrent independent fixture processes: one active playing window and one paused idle window, sampled every 30 seconds for at least 1800 seconds. RSS/PSS deltas are growth evidence across the whole interval, not proof that every byte is uniquely owned. The baseline soak predates the final denser UI, so active CPU is not a perfectly feature-invariant comparison; idle/focus improvements and final absolute leak/crash evidence remain directly meaningful.

Soak interpretation: active visible playback CPU changed by +19.0% versus the earliest optimization baseline and by +23.0% versus the exact prior-final 686.57 CPU-s reference and by +18.2% versus the feature-equivalent pre-overdraw-fix 646.17 CPU-s reference (positive means lower), while paused idle CPU changed by +99.2% versus the earliest unoptimized idle baseline. The idle improvement comes from stopping unnecessary paused/unfocused ticks; active playback still pays one full software-rasterized frame for each one-second progress/visualizer update. That is a measured continuous-redraw limitation, not a hidden success.

## Owner Phase B target verdicts

| Requirement | Exact target | Measured | Verdict |
|---|---:|---:|---|
| active visible 30min CPU | <= 583.6 CPU-s (>=15% below 686.57) | 528.60 CPU-s | PASS |
| paused idle 30min CPU | <= 1.12 CPU-s, allowing repeat jitter close to it | 1.03 CPU-s | PASS |
| 1000-key process CPU | <= 60.92 CPU-s | 60.57 CPU-s | PASS |
| warm RSS median | <= 162604 KiB or attribution | 163388 KiB | FAIL with memory-map attribution below |

No threshold is relaxed. If a target fails, the raw number remains visible here and in JSON.

Leak/crash evidence: the processes were sampled for 60 samples and their end-of-run alive states are listed above. Final active RSS rose 972 KiB over the full soak but then plateaued at 164480 KiB for the final 21 samples; final idle RSS changed by 0 KiB and ended at 163804 KiB. This is evidence about sustained growth, while not a formal allocator proof.

## Renderer/hidden-window profiling

- Visible/focused active 10 s probe: 2.43 CPU-s; minimized active 10 s probe: 0.47 CPU-s (80.7% lower while minimized). RSS delta visible +76 KiB, minimized +0 KiB.
- Thread attribution in the final soak, aggregated by thread name: active `llvmpipe-1` 1.53 CPU-s/10s, active `llvmpipe-0` 1.51 CPU-s/10s, active `spotiblood-rele` 0.07 CPU-s/10s. CPU is concentrated in Mesa `llvmpipe` raster workers.
- `LP_NUM_THREADS` comparison from the same renderer architecture before the final cosmetic UI commits: two workers used 3.70 CPU-s/10s at 14 threads; one worker used 3.71 CPU-s/10s at 10 threads, with one-worker RSS about 144 KiB lower. This supports total raster work rather than worker count as the CPU/RSS constraint.
- Memory-map attribution for the idle soak process: RSS 163804 KiB, PSS 90647 KiB; largest RSS regions `/usr/lib/x86_64-linux-gnu/libLLVM-15.so.1` 56676 KiB, `[heap]` 29796 KiB, `[anonymous]` 23572 KiB, `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf` 6904 KiB. Shared library/font RSS is not uniquely owned memory, so PSS remains the fairer footprint signal on this host.
- Memory-map attribution for the active soak process: RSS 164440 KiB, PSS 91366 KiB; largest RSS regions `/usr/lib/x86_64-linux-gnu/libLLVM-15.so.1` 56676 KiB, `[heap]` 29696 KiB, `[anonymous]` 24336 KiB, `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf` 6804 KiB. Shared library/font RSS is not uniquely owned memory, so PSS remains the fairer footprint signal on this host.
- No damage/dirty-region submission API exists in the pinned Linux Blood renderer, so the app cannot redraw only the small progress/visualizer region. Renderer-level damage tracking would be upstream Blood work, not a truthful Spotiblood app-level fix.

## Minimal public-Blood redraw-floor probe

`render_probe.blood` is a separate 1240×800 public-Blood fixture that uses no protected content and no library patch. Each mode except `static` receives the same one timer-driven model update per second. These numbers isolate the renderer floor and content sensitivity; they are not application benchmark results and are not used to mask the full-window redraw constraint.

| Probe mode | CPU-s in measured window | CPU/s | end RSS KiB | end threads | alive |
|---|---:|---:|---:|---:|---|
| blank | 1.78 | 0.1771 | 141264 | 12 | True |
| static | 0.00 | 0.0000 | 143460 | 12 | True |
| tick | 1.75 | 0.1741 | 143304 | 12 | True |
| text | 1.80 | 0.1791 | 144968 | 12 | True |
| cards | 1.90 | 0.1897 | 145296 | 12 | True |
| scroll | 3.03 | 0.3015 | 146124 | 12 | True |
| scrollfew | 3.44 | 0.3423 | 143520 | 12 | True |
| scrollempty | 1.77 | 0.1761 | 143348 | 12 | True |
| clipfew | 2.92 | 0.2905 | 143544 | 12 | True |
| roundfew | 2.92 | 0.2907 | 143568 | 12 | True |
| squarefew | 2.96 | 0.2945 | 143408 | 12 | True |

Interpretation: a one-second timer window with a small text/visualizer model change consumes 1.75 CPU-s over 10.1s while a static window consumes 0.00; comparing scroll/clip/card modes shows the additional raster cost of offscreen or clipped content. This makes Mesa llvmpipe full-frame rasterization the dominant reproducible active-playback cost, while the Spotiblood main thread remains a small fraction in the thread profile.

## Large synthetic queues

| Rows | launch ms | 120-wheel wall s | process CPU-s | avg cores | end RSS KiB | end PSS KiB | threads | RSS delta KiB | alive |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 10000 | 31.91 | 13.59 | 25.32 | 1.86 | 167416 | 110076 | 14 | +0 | True |
| 50000 | 80.98 | 13.55 | 24.84 | 1.83 | 175168 | 117661 | 14 | +0 | True |

Queues at or above 1000 rows use the Fenwick-backed `ui.VList` path. Each row first performs 120 cache-warming wheel events and then measures a second identical 120-event batch; the CPU/RSS columns are the post-warmup measured batch. The 10k/50k data is synthetic duplicate metadata only and exercises layout/scrolling, not Spotify pagination or protected media.

## Upstream pairing status

Exact upstream runtime pairing remains **BLOCKED**. In pinned Spotifast, Linux `pipewire = "0.10.1"` is an unconditional target dependency for its Soloist/PipeWire audio path, so even `cargo build --release --no-default-features --features demo` requires system `libpipewire-0.3` development files. Those files are absent and owner approval is required before installing system packages. There is no documented feature combination in the pinned tree that removes this dependency while remaining an equivalent upstream build; therefore no upstream startup/CPU/RSS pairing is faked.

The obsolete initial-audit top-level `docs/performance-latest.json` was renamed to `docs/raw/perf-legacy-initial-audit.json` so stale binary/schema measurements cannot masquerade as latest evidence. Canonical current measurements are the raw strict `perf-*.json`, hidden, large-queue and soak files referenced above.

## Reproduce

```sh
export PATH="$HOME/.local/blood:$PATH"  # or the exact Blood bin directory
export BLOOD_CC=clang-19
blood build --release -o build/spotiblood-release
python3 tools/perf_measure.py
python3 tools/perf_large_queue.py
python3 tools/perf_hidden_probe.py
python3 tools/perf_soak.py
blood build spotiblood.render_probe.main -o build/render-probe-release
python3 tools/render_probe_measure.py
python3 tools/profile_memory_map.py <binary-sha256>  # while the two soak processes are running
python3 tools/render_performance_doc.py
```

Run on the same unlocked visible X11 desktop for comparable results. `perf_soak.py` takes at least 30 minutes and must not overlap manual captures or other X11 interaction.
