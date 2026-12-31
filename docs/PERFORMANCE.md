# Performance evidence

This document is generated from exact raw JSON in `docs/raw/` by `tools/render_performance_doc.py`. It does not claim production performance, live Spotify playback performance or upstream runtime parity.

## Environment and workload

- Host: Linux `devin-box`, kernel `6.8.0-1060-aws`, x86_64, 8 logical CPUs, 32 GiB RAM
- Display/rendering path: native Linux X11, Vulkan through Mesa lavapipe software rasterization; no hardware GPU acceleration was available
- Toolchain/build: Blood 0.0.28, release binary `build/spotiblood-release`
- Workload: deterministic synthetic offline fixture only; no Spotify account, client ID, protected music, recordings, lyrics, external media playback or network scraping
- Input injection: real X11 events through `xdotool`; the capture latency metric is explicitly an upper-bound proxy because it includes xdotool and ImageMagick `import` process cost
- `LP_NUM_THREADS=1` is set once at process startup when the user has not already chosen a value, bounding Mesa lavapipe worker creation to the measured lower-overhead default without affecting hardware Vulkan drivers
- Final measured binary SHA256: `0abf05a908e574c0abcc9a8b3190af36cabed143a9bd7d7ed87a1e6ec53ca300`
- Canonical raw inputs for this render: strict baseline `perf-1798679151.json`, strict final `perf-1798751180.json`, hidden `perf-hidden-1798751245.json`, large-queue `perf-large-queue-1798751266.json`, final soak `perf-soak-1798751479.json`

## Baseline-to-final strict fixture comparison

Both rows use n=15 cold startup/input samples and a separate 1000-key stress on the same host class. The baseline is `perf-1798679151.json` before the timer/power work; final is the newest same-schema strict run after the final UI implementation. Startup is machine/page-cache sensitive and is not part of the reduction target. The host, fixture data and injection mode are paired, but the baseline binary predates later parity UI work; therefore the comparison is a real optimization-round measurement, not a perfectly feature-invariant scientific A/B build.

| Metric | Baseline | Final | Change |
|---|---:|---:|---:|
| binary size bytes | 7827824 | 7942256 | +114432 |
| startup median ms | 40.77 | 21.35 | -19.42 |
| startup p95 ms | 74.97 | 35.06 | -39.90 |
| at-window RSS median KiB | 28232 | 30052 | 1820 |
| warm RSS median KiB | 163132 | 161652 | -1480 (0.9% lower) |
| warm PSS median KiB | 92777 | 105858 | 13081 |
| warm thread count median | 38 | 10 | -28 |
| input capture proxy median ms | 226.41 | 114.55 | -111.87 |
| input capture proxy p95 ms | 260.37 | 143.88 | -116.49 |
| 1000-key wall s | 39.74 | 30.41 | -9.33 |
| 1000-key process CPU-s | 271.61 | 30.39 | -241.22 (88.8% lower) |
| 1000-key average CPU cores | 6.83 | 1.00 | -5.84 (85.4% lower) |
| 1000-key RSS delta KiB | +68 | +160 | sustained-growth evidence, not a total footprint metric |
| process alive after 1000 keys | True | True | no crash in either run |

Historical 25%-reduction comparison: CPU time and average CPU-core use are reduced by far more than 25%. Warm RSS reduction remains only about 0.9% because the fixed lavapipe/libLLVM/wgpu/surface/font footprint dominates; that older relative aspiration is not relabeled as met. The current owner requirement is the exact absolute <=162604 KiB threshold evaluated in the verdict table below. PSS is shared-page/environment dependent on this host and is exact raw data, not a stable cross-machine footprint guarantee.

## Strict fixture comparison before and after the hidden-overdraw fix

This controlled comparison isolates the earlier hidden-overdraw fix: `perf-1798709170.json` is the n=15 strict run for commit `065a5ae` immediately before the fix, and owner-pinned `perf-1798711611.json` is the same feature set immediately after it. The separate final row in the next section intentionally includes later interaction features and the renderer worker-bound change, so it is not claimed as a feature-invariant continuation of this pair.

| Metric | Before hidden-overdraw fix | Owner-pinned 8eb9f592 | Delta |
|---|---:|---:|---:|
| binary size bytes | 7904112 | 7903984 | -128 |
| startup median ms | 23.14 | 22.95 | -0.19 |
| input capture proxy median ms | 127.18 | 126.36 | -0.82 |
| warm RSS median KiB | 163584 | 163388 | -196 |
| 1000-key wall s | 32.46 | 30.90 | -1.56 |
| 1000-key process CPU-s | 63.61 | 60.57 | -3.04 (+4.8% lower) |
| 1000-key average CPU cores | 1.96 | 1.96 | 0.00 |
| warm thread count median | 14 | 14 | 0 |

## Exact same-artifact renderer worker comparison

This is the strictest feature-equivalent n=15 pair available: both runs use the exact same binary SHA256 `622ab1dfcf698df6de25463de3f70a56f0a865aa25dbe1ce66358b5b2c316689` on the same host, fixture and input harness. The first uses the prior two-worker lavapipe default; the second sets `LP_NUM_THREADS=1` externally before process start. This pairing motivated making one worker the product default with user environment override preserved. It does not by itself prove the final artifact because the final artifact has a different SHA.

| Metric | Same artifact, LP default 2 workers | Same artifact, LP_NUM_THREADS=1 | Delta |
|---|---:|---:|---:|
| startup median ms | 19.33 | 19.99 | 0.67 |
| input capture proxy median ms | 115.84 | 110.99 | -4.85 |
| warm RSS median KiB | 162680 | 162592 | -88 |
| warm thread count median | 14 | 10 | -4 |
| 1000-key wall s | 30.86 | 30.05 | -0.81 |
| 1000-key process CPU-s | 60.60 | 29.99 | -30.61 (+50.5% lower) |
| 1000-key average CPU cores | 1.96 | 1.00 | -0.97 |

## Owner-pinned exact artifact comparison

The owner-pinned starting artifact is `perf-1798711611.json` / `perf-soak-1798711674.json` for SHA256 `098fb936b5cd5b9245acd8acd144e397882e430ec93516a1ce4ef860224107a1` at commit `8eb9f592`. The current row is the newest strict n=15 run and true 30-minute soak for the final artifact on the same host, fixture and injection harness. The comparison is exactly paired in workload and host, but not feature-invariant because this round intentionally added upstream interaction parity; no unsupported claim of a feature-identical scientific control is made.

| Metric | Owner-pinned 8eb9f592 | Current | Delta |
|---|---:|---:|---:|
| startup median ms | 22.95 | 21.35 | -1.60 |
| input capture proxy median ms | 126.36 | 114.55 | -11.82 |
| warm RSS median KiB | 163388 | 161652 | -1736 |
| warm thread count median | 14 | 10 | -4 |
| 1000-key process CPU-s | 60.57 | 30.39 | -30.18 (+49.8% lower) |
| 30min active CPU-s | 528.60 | 401.26 | -127.34 (+24.1% lower) |
| 30min idle CPU-s | 1.03 | 0.75 | -0.28 |

## Thirty-minute active/idle soak

| Metric | Baseline active | Baseline idle | Final active | Final idle |
|---|---:|---:|---:|---:|
| CPU consumed CPU-s | 652.54 | 130.62 | 401.26 | 0.75 |
| CPU-s per minute | 21.69 | 4.34 | 13.34 | 0.02 |
| RSS delta KiB | 136 | 112 | 840 | 0 |
| PSS delta KiB | 136 | 112 | 840 | 0 |
| end threads | 38 | 38 | 10 | 10 |
| samples / duration | 60 / 1805.1 s | same | 60 / 1804.2 s | same |
| process alive at end | True | True | True | True |

Exact prior-final soak reference (`perf-soak-1798698084.json`, the 686.57/1.12 CPU-s evidence named in the owner request): active 686.57 CPU-s, paused idle 1.12 CPU-s. Current compared with that reference: active 401.26 CPU-s (+41.6% lower; positive is improvement), paused idle 0.75 CPU-s. Exact feature-equivalent pre-overdraw-fix soak reference (`perf-soak-1798709332.json`, commit `065a5ae` before `df6b18a`): active 646.17 CPU-s, idle 1.20 CPU-s; current is +37.9% lower active CPU versus that feature-equivalent baseline. The earliest optimization baseline remains in the table for historical attribution.
Intermediate direct-artifact soak reference (`perf-soak-1798743543.json`, binary SHA256 `528af8ba0f11f99b2ff1800e9ad5f4644bf1e880428a595235707f1071eb3f2d` before the partial-card clip/menu/queue-capacity commits): active 496.53 CPU-s, idle 1.08 CPU-s. Current compared with that nearer reference: active +19.2% lower, idle -0.33 CPU-s. This is same-host exact raw evidence but still not a feature-invariant scientific control because later commits intentionally changed behavior.

The final soak uses concurrent independent fixture processes: one active playing window and one paused idle window, sampled every 30 seconds for at least 1800 seconds. RSS/PSS deltas are growth evidence across the whole interval, not proof that every byte is uniquely owned. The baseline soak predates the final denser UI, so active CPU is not a perfectly feature-invariant comparison; idle/focus improvements and final absolute leak/crash evidence remain directly meaningful.

Soak interpretation: active visible playback CPU changed by +38.5% versus the earliest optimization baseline and by +41.6% versus the exact prior-final 686.57 CPU-s reference and by +37.9% versus the feature-equivalent pre-overdraw-fix 646.17 CPU-s reference (positive means lower), while paused idle CPU changed by +99.4% versus the earliest unoptimized idle baseline. The idle improvement comes from stopping unnecessary paused/unfocused ticks; active playback still pays one full software-rasterized frame for each one-second progress/visualizer update. That is a measured continuous-redraw limitation, not a hidden success.

## Owner Phase B target verdicts

| Requirement | Exact target | Measured | Verdict |
|---|---:|---:|---|
| active visible 30min CPU | <= 449.31 CPU-s (>=15% below 528.60) | 401.26 CPU-s | PASS |
| paused idle 30min CPU | <= 1.03 CPU-s | 0.75 CPU-s | PASS |
| 1000-key process CPU | <= 60.57 CPU-s | 30.39 CPU-s | PASS |
| warm RSS median | <= 162604 KiB | 161652 KiB | PASS |

No threshold is relaxed. If a target fails, the raw number remains visible here and in JSON.

Leak/crash evidence: the processes were sampled for 60 samples and their end-of-run alive states are listed above. Final active RSS rose 840 KiB over the full soak but then plateaued at 162748 KiB for the final 21 samples; final idle RSS changed by 0 KiB and ended at 161620 KiB. This is evidence about sustained growth, while not a formal allocator proof.

## Renderer/hidden-window profiling

- Visible/focused active 10 s probe: 2.84 CPU-s; minimized active 10 s probe: 0.46 CPU-s (83.8% lower while minimized). RSS delta visible +84 KiB, minimized +0 KiB.
- Thread attribution in the final soak, aggregated by thread name: active `llvmpipe-0` 2.35 CPU-s/10s, active `spotiblood-rele` 0.02 CPU-s/10s. CPU is concentrated in Mesa `llvmpipe` raster workers.
- `LP_NUM_THREADS` comparison from the same renderer architecture before the final cosmetic UI commits: two workers used 3.70 CPU-s/10s at 14 threads; one worker used 3.71 CPU-s/10s at 10 threads, with one-worker RSS about 144 KiB lower. This quick probe is superseded by the exact same-artifact n=15 strict pair above, which is the canonical evidence for the one-worker default.
- Memory-map attribution for the idle soak process: RSS 161620 KiB, PSS 89130 KiB; largest RSS regions `/usr/lib/x86_64-linux-gnu/libLLVM-15.so.1` 56676 KiB, `[heap]` 29204 KiB, `[anonymous]` 22760 KiB, `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf` 6600 KiB. Shared library/font RSS is not uniquely owned memory, so PSS remains the fairer footprint signal on this host.
- Memory-map attribution for the active soak process: RSS 161996 KiB, PSS 89601 KiB; largest RSS regions `/usr/lib/x86_64-linux-gnu/libLLVM-15.so.1` 56676 KiB, `[heap]` 29444 KiB, `[anonymous]` 22764 KiB, `/usr/lib/x86_64-linux-gnu/dri/swrast_dri.so` 6588 KiB. Shared library/font RSS is not uniquely owned memory, so PSS remains the fairer footprint signal on this host.
- No damage/dirty-region submission API exists in the pinned Linux Blood renderer, so the app cannot redraw only the small progress/visualizer region. Renderer-level damage tracking would be upstream Blood work, not a truthful Spotiblood app-level fix.

## Minimal public-Blood redraw-floor probe

`render_probe.blood` is a separate 1240×800 public-Blood fixture that uses no protected content and no library patch. Each mode except `static` receives the same one timer-driven model update per second. These numbers isolate the renderer floor and content sensitivity; they are not application benchmark results and are not used to mask the full-window redraw constraint.

| Probe mode | CPU-s in measured window | CPU/s | end RSS KiB | end threads | alive |
|---|---:|---:|---:|---:|---|
| blank | 2.20 | 0.2189 | 141108 | 8 | True |
| static | 0.00 | 0.0000 | 143288 | 8 | True |
| tick | 2.12 | 0.2112 | 143404 | 8 | True |
| text | 1.96 | 0.1953 | 145068 | 8 | True |
| cards | 2.07 | 0.2061 | 145120 | 8 | True |
| scroll | 3.00 | 0.2985 | 145920 | 8 | True |
| scrollfew | 3.04 | 0.3026 | 143492 | 8 | True |
| scrollempty | 1.79 | 0.1781 | 143344 | 8 | True |
| clipfew | 3.47 | 0.3453 | 143396 | 8 | True |
| roundfew | 3.21 | 0.3194 | 143424 | 8 | True |
| squarefew | 3.18 | 0.3164 | 143556 | 8 | True |

Interpretation: a one-second timer window with a small text/visualizer model change consumes 2.12 CPU-s over 10.1s while a static window consumes 0.00; comparing scroll/clip/card modes shows the additional raster cost of offscreen or clipped content. This makes Mesa llvmpipe full-frame rasterization the dominant reproducible active-playback cost, while the Spotiblood main thread remains a small fraction in the thread profile.

## Large synthetic queues

| Rows | launch ms | measured wall s | process CPU-s | avg cores | end RSS KiB | end PSS KiB | threads | total RSS delta KiB | batch RSS deltas KiB | alive |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 10000 | 30.08 | 67.63 | 65.38 | 0.97 | 166524 | 109000 | 10 | +8 | +4/+0/+0/+4/+0 | True |
| 50000 | 57.11 | 67.58 | 64.45 | 0.95 | 174936 | 117686 | 10 | +8 | +0/+4/+0/+0/+4 | True |

Queues at or above 1000 rows use the Fenwick-backed `ui.VList` path. Each row first performs 240 cache-warming wheel events and then measures five consecutive identical 120-event batches; CPU/RSS columns aggregate those measured batches, while per-batch RSS deltas expose whether an isolated allocator page is sustained growth. The 10k/50k data is synthetic generated metadata only and exercises layout/scrolling, not Spotify pagination or protected media.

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
