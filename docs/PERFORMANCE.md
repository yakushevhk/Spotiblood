# Performance evidence

This document records only what was actually measured. It does not claim production performance, live Spotify playback performance or parity with upstream Spotifast.

## Environment and workload

- Host: Linux `devin-box`, kernel `6.8.0-1060-aws`, x86_64, 8 logical CPUs, 32 GiB RAM
- Display path: native Linux X11 fixture window
- Spotiblood binary: `build/spotiblood`, 7,511,856 bytes (7.2 MiB)
- Build: Blood 0.0.28 release binary at the audited revision
- Workload: built-in deterministic demo fixture only; no Spotify account, client ID, protected media, real audio stream, copyrighted lyrics or network API playback
- Harness: [`bench/performance.py`](../bench/performance.py)
- Raw machine-readable output: [`performance-latest.json`](performance-latest.json)

The input measurement is an **upper bound**: the only available screen-capture tool cost roughly 100 ms per capture, so capture overhead is included in every input-to-visible number. It must not be read as exact compositor scanout latency.

## Fifteen startup/input/RSS runs

Summary:

| Metric | Median | Min | Max |
|---|---:|---:|---:|
| startup to X11 window presence | 24.11 ms | 21.69 ms | 28.23 ms |
| input-to-capture upper bound | 156.57 ms | 152.69 ms | 301.39 ms |
| resident set after startup | 160,364 KiB | 159,940 KiB | 160,912 KiB |

Raw runs:

| run | startup ms | RSS KiB | input-to-capture upper bound ms |
|---:|---:|---:|---:|
| 1 | 55.94 | 140628 | 405.49 |
| 2 | 47.29 | 133208 | 230.17 |
| 3 | 48.47 | 139916 | 461.32 |
| 4 | 48.90 | 159592 | 353.32 |
| 5 | 28.08 | 124756 | 399.82 |
| 6 | 30.16 | 136464 | 402.10 |
| 7 | 34.59 | 159312 | 410.50 |
| 8 | 32.10 | 124656 | 555.18 |
| 9 | 39.69 | 137644 | 339.12 |
| 10 | 85.53 | 124636 | 561.61 |
| 11 | 80.31 | 124584 | 529.35 |
| 12 | 54.69 | 124648 | 314.44 |
| 13 | 65.88 | 159748 | 483.59 |
| 14 | 33.14 | 159520 | 460.24 |
| 15 | 36.87 | 129984 | 468.26 |

## 1000-action stress

The stress phase injected 1000 alternating Ctrl+Down/Ctrl+Up volume keyboard actions into the live fixture window. Every action is a real X11 key injection and a real application state mutation/repaint opportunity.

| Metric | Result |
|---|---:|
| actions | 1000 |
| injection time | 35.95 s |
| total measured interval | 36.96 s |
| process alive afterward | yes |
| window still present/responsive afterward | yes |
| RSS before | 160476 KiB |
| RSS after | 160688 KiB |
| RSS delta | +212 KiB |
| process CPU consumed in interval | 257.54 CPU-seconds |
| average CPU use | 6.97 CPU cores ||| Metric | Result |
|---|---:|
| actions | 1000 |
| injection time | 35.95 s |
| total measured interval | 36.96 s |
| process alive afterward | yes |
| window still present/responsive afterward | yes |
| RSS before | 160476 KiB |
| RSS after | 160688 KiB |
| RSS delta | +212 KiB |
| process CPU consumed in interval | 257.54 CPU-seconds |
| average CPU use | 6.97 CPU cores |

The very high CPU number is a real finding, not hidden: continuous fixture playback/visualizer repainting plus repeated key-induced state changes keeps the software-rendered audit VM busy. This is not evidence of a production regression or improvement because no exact upstream binary could be run. It is a clear optimization target for future frame pacing/redraw reduction work.

## Upstream pairing status

An exact paired upstream comparison is **BLOCKED** in this environment. The pinned upstream Spotifast checkout was built with:

```sh
cargo build --release --no-default-features --features demo
```

The build failed before producing `target/release/spotifast` because the system `libpipewire-0.3` development package is absent:

```text
No package 'libpipewire-0.3' found
The system library `libpipewire-0.3` required by crate `libspa-sys` was not found
```

The audit instructions prohibit installing external/system packages without owner approval. Therefore there is no honest upstream startup, input, CPU, RSS, GPU, file-size or binary-size comparison and no honest measurement of the requested “at least 25% lower CPU/RSS” target. Spotiblood's own binary size above is measured, but it is not paired.

## Unmeasured requirements

No claim is made for:

- a 30-minute soak;
- 10k or 50k library rows;
- GPU/renderer utilization;
- frame drops under live playback;
- long-term leak growth beyond the measured 1000-action interval;
- clean behavior under real Spotify network latency or rate limiting;
- protected-media playback CPU/GPU cost.

These require a larger deterministic workload harness and, for upstream comparison, the missing system dependency plus owner approval to install it or an already-provisioned runner.

## Reproduce

```sh
export PATH="$HOME/.blood/bin:$PATH"      # or the Blood bin directory used on your machine
export BLOOD_CC=clang-19
blood build -o build/spotiblood
python3 bench/performance.py build/spotiblood build/performance.json
```

`xdotool` and ImageMagick `import` must be available. Run on an unlocked visible X11 desktop. Results are machine- and compositor-specific.
