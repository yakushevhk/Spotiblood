# Spotiblood

Spotiblood is an independent native Spotify desktop client written in [Blood](https://blood-lang.org/). It reimplements a substantial subset of the [Spotifast](https://github.com/crmne/spotifast) product without Electron, a WebView or a Rust GUI fallback: library browsing, search, playback control, Spotify Connect, optional librespot local playback, playlist editing, albums, artists, podcasts, lyrics, cover caching, a compact player, local audio indexing and queue management in one GPU-rendered desktop application.

**This is pre-alpha software.** Blood itself is pre-alpha, Spotiblood is not production ready, and live Spotify sign-in/Premium playback has not been validated in the audit environment. Do not interpret the demo fixture as live account evidence.

## Platform status

| Platform | Status |
|---|---|
| Linux X11, Blood `ui` | Developed and manually audited; this is the only currently runnable frontend |
| Linux Wayland | Expected through Blood `ui` where the toolkit supports it, but not personally validated in this audit |
| macOS BloodKit/Metal | **BLOCKED / not shipped**. BloodKit requires Apple Silicon macOS 15+, Xcode Command Line Tools, Metal and an authorized macOS runner. This Linux session cannot truthfully build or validate it, and Linux X11 evidence is not BloodKit evidence. |
| Windows | Not implemented or validated |

The audit pin, upstream pin, license pin and platform reasoning are in [docs/REVISIONS.md](docs/REVISIONS.md). The complete feature-by-feature status is in [docs/PARITY.md](docs/PARITY.md).

## Features currently implemented

- Spotify Authorization Code + PKCE sign-in with loopback redirect `http://127.0.0.1:8989/login`
- Owner-only atomic session-file writes (`0600` staging before rename), malformed-session rejection, refresh failure handling and deterministic in-memory token-endpoint tests
- Home, Search, Library, playlist, album, artist, podcast, lyrics, devices and settings pages
- Saved tracks, albums, artists, shows, playlists, top tracks and recently played tracks through the Spotify Web API
- Catalogue search across tracks, albums, artists, podcast shows and episodes
- Playback, pause, previous/next, shuffle, repeat, seek, volume, mute and device transfer through Spotify Connect
- Optional local playback endpoint through `librespot`
- Recursive local audio indexing for MP3, MP4, M4P and FLAC files, using ffprobe metadata and librespot-compatible local URIs
- Owned playlist creation, detail editing, item addition with duplicate detection, removal and reordering
- Deterministic offline fixture playlist mutation, manually audited without a Spotify account
- Local queue append, remove, move up/down and clear. Spotify's public Web API exposes queue append but no public remote queue remove/reorder/clear endpoints, so these mutations are local rather than fake remote parity.
- Right-click anchored track action menus plus row/ellipsis actions, including copy title, artists and Spotify link
- Multiselect with a visible collection batch action bar for like, playlist-add, playlist-remove and clear-selection operations, plus queue insertion in the queue panel
- Queue/Recent tabs, play-next insertion, source provenance, restart-persistent local queue/history, deterministic offline shuffle succession, autoplay completion, current-device context and a Fenwick-backed virtualized presentation for queues of at least 1000 rows
- LRCLIB lyrics with exact lookup, search fallback, synced-line highlighting and persistent cache fallback for signed-in use
- Explicit synthetic fixture lyrics in demo mode, so demo mode does not fetch or reconstruct copyrighted words
- Downloaded, decoded and GPU-uploaded cover art when live metadata is available; audit fixtures use placeholders
- Compact mini-player and split fullscreen player/lyrics mode with transport, seek, volume and queue actions
- Light/dark themes, four custom accent colors, central English/Russian interface catalog and font zoom
- Upstream-style Home quick-access tiles before square shelves, Ctrl/Cmd+K command palette, in-app shortcut help, persistent sidebar hide/show and ordering controls, library tabs, sorting, pinning and persistent collapsible slash-named playlist folders
- Atomic persistence for local playlist edits/pins/folders and interface preferences
- Keyboard shortcuts for playback, search focus, object-aware history navigation, library/home/settings routes, seeking, volume, queue panel, fullscreen, font zoom, mute/shuffle/repeat, current-track like and quit; PageUp/PageDown/Home/End are scoped to the virtualized large-queue surface
- XDG autostart integration, image/lyrics cache storage controls and local Linux desktop-file packaging
- Dense sidebar collection rows, responsive compact rail, continuous motion-gliding partial-overflow Home shelf behavior, resizable queue panel and playback layout at narrow, medium and wide window sizes
- Deterministic synthetic playback visualizer derived from nonmusical sine test-signal amplitudes, plus a Settings-visible synthetic normalization/gapless signal probe. It is not represented as music-reactive analysis of protected audio.

## Requirements

For Linux development:

- Linux with X11 for the audited path; Wayland is unvalidated here
- Blood 0.0.28 exactly (`blood toolchain install 0.0.28`)
- a C compiler compatible with the installed Blood toolchain; this audit used `clang-19` through `BLOOD_CC`
- a Vulkan-capable graphics stack (the audit used Mesa)
- `ffprobe` for local-file metadata, normally installed with FFmpeg
- `librespot` only if you want playback on this computer
- Spotify Premium for actual playback

No Spotify account, client ID or protected media is needed for the deterministic demo fixture or test suite.

## Build and run on Linux

Install the exact toolchain, then put Blood's bin directory on `PATH`. Depending on how Blood was installed this is commonly `~/.blood/bin` or `~/.local/blood`:

```sh
blood toolchain install 0.0.28
export PATH="$HOME/.blood/bin:$PATH"      # or: export PATH="$HOME/.local/blood:$PATH"
export BLOOD_CC=clang-19                  # omit if your toolchain uses another documented compiler

blood check
blood test
blood build -o build/spotiblood
./build/spotiblood
```

### Optional local Linux install

```sh
sh packaging/linux/install.sh
```

This installs the already-built binary, desktop entry and icon under `${PREFIX:-$HOME/.local}`. It does not create a system package, signed repository or updater.

## macOS build/run/packaging status

There is currently **no macOS Spotiblood frontend** and therefore no truthful macOS build, run, bundle, notarization or packaging command to document as working. BloodKit is a separate direct-to-Metal foundation and requires:

- Apple Silicon Mac
- macOS 15 or newer
- Xcode Command Line Tools
- Blood 0.0.28
- network access for Blood's `objc` package on first build

Those requirements are necessary but not sufficient: Spotiblood still needs a real macOS frontend mapping its portable core onto BloodKit windows, input, text, images, packaging metadata and platform integrations. Creating that frontend on Linux would be untested pretend parity, so it is intentionally absent rather than fake. The exact blocker, reusable portable-core boundary and acceptance evidence are isolated in [platform/macos/BLOCKED.md](platform/macos/BLOCKED.md). No user Mac was contacted and no macOS child/subagent was used.

## Spotify setup and permissions

1. Open the [Spotify developer dashboard](https://developer.spotify.com/dashboard) and create an app.
2. Add exactly `http://127.0.0.1:8989/login` as a redirect URI and enable Web API.
3. Copy the 32-character hexadecimal client ID.
4. Open Spotiblood → Settings, paste the client ID and choose **Connect Spotify**.
5. Approve access in the browser and return to the app.
6. To play on this computer, install `librespot`, open Settings → Local playback and choose **Start local player**. The computer should appear as a Spotify Connect device named **Spotiblood** when the live path works.

Requested OAuth scopes are currently:

```text
ugc-image-upload
playlist-modify-private playlist-modify-public
playlist-read-collaborative playlist-read-private
user-follow-modify user-follow-read
user-library-modify user-library-read
user-modify-playback-state user-read-playback-position
streaming user-read-playback-state user-read-private
user-read-recently-played user-top-read
```

These permissions are broader than anonymous browsing because the implementation includes library mutation, playlist mutation, playback control and local streaming setup. They do not permit downloading protected music, bypassing DRM, reading Spotify's private lyrics feed or mutating the remote queue beyond Spotify's public endpoints. Session files are written atomically with owner-only creation permissions under the XDG config directory, but they are **not yet stored in an OS keyring**.

## Controls

| Shortcut | Action |
|---|---|
| Space | Play or pause |
| Ctrl/Cmd+Left / Ctrl/Cmd+Right | Previous or next |
| Shift+Left / Shift+Right | Seek backward or forward (Ctrl/Cmd+Shift variants also accepted) |
| Ctrl/Cmd+Up / Ctrl/Cmd+Down | Volume up or down |
| Ctrl/Cmd+F or / | Focus search |
| Ctrl/Cmd+L | Open Liked Songs |
| Ctrl/Cmd+Shift+L | Open Library |
| Ctrl/Cmd+H | Open Home |
| Ctrl/Cmd+, | Open Settings |
| Ctrl/Cmd+B | Hide/show sidebar |
| Ctrl/Cmd+K | Command palette |
| Ctrl/Cmd+/ or ? | Shortcut help |
| Q | Hide/show queue panel |
| PageUp/PageDown/Home/End | Scroll the virtualized large-queue surface |
| M / S / R | Mute, shuffle, repeat |
| L / F / B | Lyrics, fullscreen player, like current track |
| Ctrl/Cmd+Shift+A / Ctrl/Cmd+Shift+B | Open current artist or album/show |
| Ctrl/Cmd+M | Toggle the compact mini player (upstream reserves this chord for Winamp on non-macOS; Winamp remains blocked) |
| Ctrl/Cmd+Q or Ctrl/Cmd+W | Quit the single-window app |
| Alt+Left / Alt+Right | Back or forward in object-aware navigation history |

Linux Blood's host reports physical Ctrl through different modifier bits on some paths; transport/search bindings are registered for both representations.

## Architecture

```text
main.blood
  └─ wires Blood services, creates the worker hot-box bridge and starts ui

app.blood (frame thread)
  ├─ draws retained native Linux UI
  ├─ applies small optimistic interaction state
  └─ sends copyable commands through the bridge

worker.blood (background worker)
  ├─ owns OAuth loopback/token lifecycle
  ├─ calls Spotify Web API and LRCLIB through api.blood
  ├─ controls librespot/local indexing
  ├─ updates cache and bridge snapshots
  └─ keeps network/filesystem work out of frame drawing

portable core
  ├─ model.blood: library/playback/lyrics/device models and fixture data
  ├─ auth.blood: PKCE, state validation, token persistence and settings
  ├─ api.blood: typed Spotify/LRCLIB wire conversion
  ├─ covers.blood: cache locations, downloads, size and clearing
  ├─ media.blood: deterministic synthetic test-tone/normalization/band/crossfade primitives
  └─ i18n.blood: central English/Russian interface catalog
```

The interface and worker communicate through a copyable hot-box handle rather than sharing linear state directly. The UI does not perform network requests while drawing frames.

## Verification commands

```sh
export PATH="$HOME/.blood/bin:$PATH"      # or the Blood bin directory used on your machine
export BLOOD_CC=clang-19

blood check
blood lint .
blood test
blood build -o build/spotiblood
blood build --release -o build/spotiblood-release
python3 tools/perf_measure.py
python3 tools/perf_large_queue.py
python3 tools/perf_hidden_probe.py
python3 tools/perf_soak.py
python3 tools/manual_capture.py build/spotiblood-release docs/manual-close
python3 tools/record_interaction_evidence.py build/spotiblood-release docs/manual-close
python3 tools/validate_evidence.py
```

Current parity-close gate: `blood check` passes, `blood lint .` reports zero findings and 116/116 tests pass with zero refusals. No pre-existing `.github` CI workflow exists in this repository, so these local gates are the exact available CI-equivalent checks. Test coverage includes OAuth/PKCE/state/form security paths, owner-only token persistence, malformed/rejected mock token responses, Spotify JSON and request conversion, playlist editing bodies, podcasts, LRCLIB parsing/cache invariants, local URI encoding, queue mutation, offline playlist behavior, navigation identity, responsive card columns, lateral playlist cascade/filter behavior, shelf motion/drag state, queue resize/save state, modal focus cycling/keyboard activation and large-queue current-row following, queue virtualization capacity and playlist-removal membership semantics, plus synthetic fixture boundaries.

## Audit evidence

- [docs/PARITY.md](docs/PARITY.md) — feature-by-feature upstream matrix and honest missing/partial/BLOCKED status
- [docs/source-anchor-matrix.tsv](docs/source-anchor-matrix.tsv) — 127 exact upstream-source anchors mapped to candidate implementation/tests/evidence/SHAs
- [docs/manual-actions.tsv](docs/manual-actions.tsv) — 166 personally executed named native-app action rows from the prior audit round
- [docs/manual-close/actions.tsv](docs/manual-close/actions.tsv) — 224 newly captured parity-close native X11 workflow actions, supplemented by exact-artifact `capture-manifest.json` plus real `interaction-evidence.mp4`/`interaction-evidence.json` for continuous palette focus traversal/activation, shelf scrolling/dragging and queue resizing; [docs/manual-close/responsive-theme-montage.png](docs/manual-close/responsive-theme-montage.png) is the labeled same-fixture dark/light width montage; upstream runtime/screenshot pairing remains blocked and protected upstream artwork/lyrics screenshot pixels are intentionally not redistributed
- [docs/PERFORMANCE.md](docs/PERFORMANCE.md) — raw performance evidence and caveats
- [docs/screenshots/](docs/screenshots/) — genuine native screenshots at multiple sizes, using synthetic fixture artwork only

## Troubleshooting

| Symptom | Check |
|---|---|
| `blood` is not found | Add the actual Blood bin directory to `PATH`; installation layouts differ |
| compiler/link errors | Use the exact Blood 0.0.28 toolchain and the compiler documented for it; this audit used `clang-19` |
| blank/failed window | Verify Vulkan/Mesa drivers and whether the session is X11 or Wayland; only X11 was personally audited |
| Spotify sign-in does not return | Redirect URI must be exactly `http://127.0.0.1:8989/login` in the developer dashboard |
| playback does not start | Spotify Premium is required; verify librespot is installed and selected as a Connect device |
| no remote queue remove/reorder | Spotify's public Web API does not expose those operations; Spotiblood only mutates its local queue model |
| demo lyrics look artificial | That is intentional: demo mode uses explicit synthetic text and must not fetch copyrighted lyrics |

## Current boundaries

Spotiblood is not a feature-complete clone of every mature Spotifast subsystem. Missing or partial areas include Soloist, real-time audio EQ/analysis of real music, MilkDrop/projectM, Winamp skins, tray, MPRIS/media keys, OS keyring, cross-view object payload drag/drop, full upstream gettext locale coverage, system accent/theme integration, Cast/Sonos validation, pre-save countdowns, package repositories/updater, Windows and macOS BloodKit. Theme switching, EN/RU localization, command palette, sidebar ordering, multiselect/batch operations, persistent local queue state and large-queue virtualization now exist in bounded form. DRM is not bypassed; playback depends on Spotify-supported librespot behavior and a Premium account.

## License

MIT. See [LICENSE](LICENSE). Upstream Spotifast is also MIT-licensed; its exact audited revision and copyright are recorded in [docs/REVISIONS.md](docs/REVISIONS.md), and the pinned upstream license text is retained at [docs/UPSTREAM-SPOTIFAST-LICENSE](docs/UPSTREAM-SPOTIFAST-LICENSE) for the audited upstream source material.
