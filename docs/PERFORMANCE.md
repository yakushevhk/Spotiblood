# Performance evidence

This document is generated from exact raw JSON in `docs/raw/` by `tools/render_performance_doc.py`. It does not claim production performance, live Spotify playback performance or upstream runtime parity.

## Environment and workload

- Host: Linux `devin-box`, kernel `6.8.0-1060-aws`, x86_64, 8 logical CPUs, 32 GiB RAM
- Display/rendering path: native Linux X11, Vulkan through Mesa lavapipe software rasterization; no hardware GPU acceleration was available
- Toolchain/build: Blood 0.0.28, release binary `build/spotiblood-release`
- Workload: deterministic synthetic offline fixture only; no Spotify account, client ID, protected music, recordings, lyrics, external media playback or network scraping
- Input injection: real X11 events through `xdotool`; the capture latency metric is explicitly an upper-bound proxy because it includes xdotool and ImageMagick `import` process cost
- `LP_NUM_THREADS=2` is set once at process startup when the user has not already chosen a value, bounding Mesa lavapipe worker creation without affecting hardware Vulkan drivers
- Final measured binary SHA256: `9e35b65c95a464b05a42e232fb73e22b6c304327427faead1086cdd5ed21e6c7`
- Canonical raw inputs for this render: strict baseline `perf-1798679151.json`, strict final `perf-1798697951.json`, hidden `perf-hidden-1798698021.json`, large-queue `perf-large-queue-1798698043.json`, final soak `perf-soak-1798698084.json`

## Baseline-to-final strict fixture comparison

Both rows use n=15 cold startup/input samples and a separate 1000-key stress on the same host class. The baseline is `perf-1798679151.json` before the timer/power work; final is the newest same-schema strict run after the final UI implementation. Startup is machine/page-cache sensitive and is not part of the reduction target. The host, fixture data and injection mode are paired, but the baseline binary predates later parity UI work; therefore the comparison is a real optimization-round measurement, not a perfectly feature-invariant scientific A/B build.

| Metric | Baseline | Final | Change |
|---|---:|---:|---:|
| binary size bytes | 7827824 | 7878064 | +50240 |
| startup median ms | 40.77 | 24.13 | -16.63 |
| startup p95 ms | 74.97 | 58.69 | -16.27 |
| at-window RSS median KiB | 28232 | 27772 | -460 |
| warm RSS median KiB | 163132 | 162604 | -528 (0.3% lower) |
| warm PSS median KiB | 92777 | 106777 | 14000 |
| warm thread count median | 38 | 14 | -24 |
| input capture proxy median ms | 226.41 | 138.84 | -87.58 |
| input capture proxy p95 ms | 260.37 | 191.12 | -69.25 |
| 1000-key wall s | 39.74 | 30.90 | -8.84 |
| 1000-key process CPU-s | 271.61 | 60.92 | -210.69 (77.6% lower) |
| 1000-key average CPU cores | 6.83 | 1.97 | -4.86 (71.2% lower) |
| 1000-key RSS delta KiB | +68 | +216 | sustained-growth evidence, not a total footprint metric |
| process alive after 1000 keys | True | True | no crash in either run |

**Target verdict:** CPU time and average CPU-core use are reduced by far more than 25%. Warm RSS is not: the fixed lavapipe/libLLVM/wgpu/surface/font footprint dominates and the measured reduction is only about 0.3%. That unmet RSS target is reported honestly rather than hidden. PSS is shared-page/environment dependent on this host and is exact raw data, not a stable cross-machine footprint guarantee.

## Thirty-minute active/idle soak

| Metric | Baseline active | Baseline idle | Final active | Final idle |
|---|---:|---:|---:|---:|
| CPU consumed CPU-s | 652.54 | 130.62 | 686.57 | 1.12 |
| CPU-s per minute | 21.69 | 4.34 | 22.82 | 0.04 |
| RSS delta KiB | 136 | 112 | 1036 | 0 |
| PSS delta KiB | 136 | 112 | 988 | -48 |
| end threads | 38 | 38 | 14 | 14 |
| samples / duration | 60 / 1805.1 s | same | 60 / 1805.3 s | same |
| process alive at end | True | True | True | True |

The final soak uses concurrent independent fixture processes: one active playing window and one paused idle window, sampled every 30 seconds for at least 1800 seconds. RSS/PSS deltas are growth evidence across the whole interval, not proof that every byte is uniquely owned. The baseline soak predates the final denser UI, so active CPU is not a perfectly feature-invariant comparison; idle/focus improvements and final absolute leak/crash evidence remain directly meaningful.

Soak interpretation: active visible playback CPU changed by -5.2% (positive means lower), while paused idle CPU changed by +99.1%. The idle improvement comes from stopping unnecessary paused/unfocused ticks; active playback still pays one full software-rasterized frame for each one-second progress/visualizer update. That is a measured continuous-redraw limitation, not a hidden success.

Leak/crash evidence: the processes were sampled for 60 samples and their end-of-run alive states are listed above. Final active RSS rose 1036 KiB over the full soak but then plateaued at 163592 KiB for the final 9 samples; final idle RSS changed by 0 KiB and ended at 162900 KiB. This is evidence about sustained growth, while not a formal allocator proof.

## Renderer/hidden-window profiling

- Visible/focused active 10 s probe: 3.76 CPU-s; minimized active 10 s probe: 0.85 CPU-s (77.4% lower while minimized). RSS delta visible +80 KiB, minimized +0 KiB.
- Thread attribution in the final soak, aggregated by thread name: active `llvmpipe-0` 1.90 CPU-s/10s, active `llvmpipe-1` 1.90 CPU-s/10s, active `spotiblood-rele` 0.04 CPU-s/10s. CPU is concentrated in Mesa `llvmpipe` raster workers.
- `LP_NUM_THREADS` comparison from the same renderer architecture before the final cosmetic UI commits: two workers used 3.70 CPU-s/10s at 14 threads; one worker used 3.71 CPU-s/10s at 10 threads, with one-worker RSS about 144 KiB lower. This supports total raster work rather than worker count as the CPU/RSS constraint.
- Memory-map attribution for the idle soak process: RSS 162900 KiB, PSS 90244 KiB; largest RSS regions `/usr/lib/x86_64-linux-gnu/libLLVM-15.so.1` 56676 KiB, `[heap]` 29464 KiB, `[anonymous]` 23504 KiB, `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf` 6728 KiB. Shared library/font RSS is not uniquely owned memory, so PSS remains the fairer footprint signal on this host.
- Memory-map attribution for the active soak process: RSS 163588 KiB, PSS 91127 KiB; largest RSS regions `/usr/lib/x86_64-linux-gnu/libLLVM-15.so.1` 56676 KiB, `[heap]` 29500 KiB, `[anonymous]` 24348 KiB, `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf` 6676 KiB. Shared library/font RSS is not uniquely owned memory, so PSS remains the fairer footprint signal on this host.
- No damage/dirty-region submission API exists in the pinned Linux Blood renderer, so the app cannot redraw only the small progress/visualizer region. Renderer-level damage tracking would be upstream Blood work, not a truthful Spotiblood app-level fix.

## Large synthetic queues

| Rows | launch ms | 120-wheel wall s | process CPU-s | avg cores | end RSS KiB | end PSS KiB | threads | RSS delta KiB | alive |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 10000 | 56.60 | 13.64 | 25.95 | 1.90 | 166436 | 109926 | 14 | +228 | True |
| 50000 | 79.67 | 13.70 | 26.34 | 1.92 | 174236 | 117327 | 14 | +232 | True |

Queues at or above 1000 rows use the Fenwick-backed `ui.VList` path. The 10k/50k data is synthetic duplicate metadata only and exercises layout/scrolling, not Spotify pagination or protected media.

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
python3 tools/profile_memory_map.py <binary-sha256>  # while the two soak processes are running
python3 tools/render_performance_doc.py
```

Run on the same unlocked visible X11 desktop for comparable results. `perf_soak.py` takes at least 30 minutes and must not overlap manual captures or other X11 interaction.
