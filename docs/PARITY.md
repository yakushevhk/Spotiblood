# Spotifast ↔ Spotiblood parity matrix

Audit/implementation basis: Spotiblood parity-close round started at `f1ad9ac38e6ba80be9c46a3274ce0e27b1a5a54e`; upstream Spotifast is pinned at `2463f0208de7d80ff35203d95e1f795bebedb42a` under the MIT License. BloodKit is pinned for reference at `b63ff8e7536f5fb9e09ff30ab15d6a7a7e81bab9`. The detailed machine-readable anchor table is [`source-anchor-matrix.tsv`](source-anchor-matrix.tsv): 110 rows mapping upstream source files, views, functions, controls, shortcuts and state machines to Spotiblood candidates, regression evidence, exact upstream SHA and exact candidate SHA.

This document is intentionally not a claim of 100% parity. It separates what is genuinely implemented, what is fixture-only, what is partial, and what remains blocked.

## Status vocabulary

- **implemented** — wired in the native Blood app and covered by a unit/manual path. It does not imply live Spotify validation.
- **OFFLINE/fixture** — personally exercised in the native Linux X11 fixture app using deterministic synthetic metadata. This is not live Spotify parity.
- **implemented/untested-live** — the code path exists, but no real Spotify account, client ID, Premium playback or protected media was used.
- **partial** — a narrower but real implementation exists.
- **missing** — no implementation exists.
- **BLOCKED** — cannot truthfully be implemented or validated in this session; the concrete dependency is named.

## Closed in this parity-close round

| Area | Before | Now | Evidence |
|---|---|---|---|
| App runner/timers | chained one-second commands | declarative `ui.app.Runner` + focus-aware repeating timers | `app.blood`; `a75e5ee`, `cb14628` |
| Theme | dark-only custom panels | wired dark/light custom panels and kit controls | light/native manual capture; palette tests |
| Accent | fixed green | Spotify green, blue, purple, orange custom accents | accent test; Settings control |
| Localization | scattered partial English/Russian pairs | central keyed EN/RU catalog covering the wired static UI strings | `i18n.blood`; catalog tests |
| Font zoom | mostly absent | shared typography scaling through `UiLook` | zoom regression; Settings controls |
| Shortcut help | absent | in-app overlay with actual bindings | manually reachable `?`/`Ctrl+/` |
| Command palette | absent | Ctrl/Cmd+K filtered command overlay | manual navigation/actions |
| Sidebar | fixed visible flat list | Ctrl/Cmd+B hide/show, pinned/sorted entries, collapsible slash-named folder tree | ordering/folder/persistence tests |
| Library | saved categories only | tabs, sorting modes, pinning, persistent local playlist state | unit tests/manual fixture |
| Playlist persistence | memory-only local edits | atomic `library.json` for local playlists, offline rows, pins and folder collapse | JSON round-trip tests |
| Context menu | centered modal only | right-click row menu anchored at viewport coordinates with clamping | manual right-click capture |
| Multiselect/batch | absent | row selection plus batch queue/like/clear | batch provenance tests |
| Queue | append/remove/reorder/clear only | play-next, source provenance, local history, autoplay completion, current device state | unit tests/manual autoplay observation |
| Fullscreen player/lyrics | absent | fullscreen player layout with explicitly synthetic placeholder lyrics only | manual capture planned/recorded in evidence set |
| Keyboard | small subset | upstream-style playback/navigation keys added: F/search, L/library, H/home, comma/settings, Q queue, M/S/R/L/F/B actions | `4753098` |
| Synthetic media | triangle visualizer only | deterministic sine test tones, normalization, band gain, crossfade gapless join, Settings probe | `media_tests.blood` |
| Default geometry | 1440×900 | upstream-equivalent 1240×800 default | `perf_measure.py`; quick active CPU sample |
| Performance evidence | inconsistent/manual | raw JSON harness for n=15 startup/input and 1000-key stress plus 30-minute active/idle soak harness | `tools/`, `docs/raw/` |

## Architecture/platform boundary

| Area | Upstream Spotifast | Spotiblood status | Exact boundary |
|---|---|---|---|
| Portable product core | Rust models/workers/services | **partial** | Blood models/API/auth/worker/media/i18n are real portable code, but upstream has a much larger session/cache/audio/device matrix. |
| Linux native UI | Rust/egui/fastframe | **OFFLINE/fixture** | Blood `ui` retained GPU toolkit on Linux X11/lavapipe. It is not BloodKit. |
| macOS BloodKit/Metal frontend | upstream macOS app is Rust, not BloodKit | **BLOCKED/missing** | BloodKit requires Apple Silicon macOS 15+, Xcode CLT and a real Metal device. This session is Linux, subagents are forbidden, no user Mac may be used, and X11 must never be labeled BloodKit. See `platform/macos/BLOCKED.md`. |
| Windows frontend | upstream Windows support | **missing/not applicable** | no Windows host or validation. |
| GUI technology | native, no browser engine | **implemented** | no Electron/WebView/Rust GUI fallback in Spotiblood. |

## Accounts, authorization and security

| Flow | Status | Evidence/limit |
|---|---|---|
| Spotify client ID validation/setup | **implemented/untested-live** | Settings validates 32-hex IDs; no real client ID used. |
| Authorization Code + PKCE | **implemented/untested-live** | S256 vector, redirect parser, form body and in-memory HTTP stub tests. |
| OAuth state/CSRF | **implemented** | exact-state acceptance/rejection tests. |
| Token persistence | **partial** | explicit owner-only `0600` atomic file with malformed/expiry tests; OS keyring is still missing. |
| Token refresh/revocation | **partial** | deterministic mock refresh, malformed response and `400 invalid_grant` tests; live refresh/revoke untested. |
| Secret redaction | **partial** | normal paths do not print token values; no complete upstream-equivalent logging/redaction subsystem. |

## Navigation, views and interaction parity

| Upstream surface | Status | Remaining gap |
|---|---|---|
| Home shelves/cards | **partial OFFLINE/fixture** | no real personalized recommendations or Made-for-you backend. |
| Search categories | **partial OFFLINE/fixture** | fixture/live typed search exist, but upstream richer result ranking/actions absent. |
| Library tabs/sorting/pinning/folders | **partial implemented** | tabs/sorting/pins/collapsible slash-name folders are wired; upstream full drag-created nested folder graph and sync are absent. |
| Album/artist/playlist/show routes | **partial OFFLINE/fixture** | routes exist; live endpoint coverage and upstream detail density are incomplete. |
| Lyrics page/fullscreen | **partial OFFLINE/fixture** | LRCLIB fallback exists for signed-in use; fullscreen uses synthetic placeholder text only. Spotify-provided lyrics are absent. |
| Devices | **partial OFFLINE/fixture** | fixture device switching works; live Connect untested. |
| Back/forward | **implemented OFFLINE/fixture** | object-aware Alt+Left/Right; mouse extra buttons not implemented. |
| Empty/loading/offline/error/retry | **partial implemented** | state banner and retry are wired; not every endpoint has a distinct upstream-quality error surface. |
| Command palette | **partial implemented** | filtered actions exist; upstream library-aware go-to palette is richer. |
| Shortcut dialog | **implemented** | documents actual wired bindings. |
| Focus traversal | **partial implemented** | Blood native Tab/Shift+Tab/Enter/Space path; no real screenreader validation. |
| Tooltips/accessibility | **partial** | many `describe_label` labels exist; visual tooltip parity and AT-SPI validation incomplete. |

## Track rows, menus and batch operations

| Flow | Status | Evidence/limit |
|---|---|---|
| play/like/queue/copy title/artists/link | **implemented OFFLINE/fixture** | clipboard verified with xclip in prior audit. |
| anchored context menu | **implemented OFFLINE/fixture** | right-click row coordinates clamp inside viewport; ellipsis fallback remains centered. |
| multiselect | **partial implemented** | row selection state and visual selection exist; exact upstream modifier-click semantics are incomplete. |
| batch queue/like/clear | **implemented OFFLINE/fixture** | provenance and state regressions. |
| batch playlist add/remove | **missing** | not yet wired. |
| drag/drop | **partial/missing** | keyboard-accessible arrow reorder is the exact safe equivalent currently implemented; mouse drag and cross-panel drop are absent. |
| song radio/hide editorial songs/presave | **missing/BLOCKED** | no public API equivalent or no implementation. |

## Playlist mutation

| Flow | Status | Limit |
|---|---|---|
| create/edit/add/remove/reorder offline | **implemented OFFLINE/fixture** | deterministic local implementation; live API methods untested. |
| persistence | **implemented for local fixture state** | `library.json` persists local playlists, tracks, pins and collapsed folders; it is not a Spotify offline cache. |
| duplicate detection | **partial** | local add rejects duplicates; upstream batch duplicate UX incomplete. |
| playlist covers/upload/generated art | **missing/partial** | deterministic placeholder colors only. |
| folder tree | **partial implemented** | `Folder/Name` convention, clickable collapse and persistence; no drag-created arbitrary folder graph. |

## Queue and playback

| Flow | Status | Limit |
|---|---|---|
| append/remove/reorder/clear | **partial OFFLINE/fixture** | local queue mutation is real; public Spotify Web API does not expose remote remove/reorder/clear, so no false remote claim. |
| play-next | **implemented OFFLINE/fixture** | insertion and provenance test. |
| Recent/history/source | **partial** | local history/source vectors exist; full Queue/Recent tab UI and persistent history are incomplete. |
| current-device state | **partial** | device name/selection reflected locally; upstream device-follow robustness absent. |
| autoplay | **implemented OFFLINE/fixture** | automatic fixture completion observed; real playback untested. |
| repeat one/all/off | **partial** | repeat-one completion regression; upstream remote semantics untested. |
| EQ/normalization/gapless | **partial synthetic** | genuine portable signal functions exist and are wired to a Settings probe; no real protected audio pipeline. |
| visualizer | **partial synthetic** | sine-amplitude visualizer, not MilkDrop/projectM or real music analysis. |

## Keyboard shortcut matrix

Implemented in Spotiblood: Space, Ctrl/Cmd+Left/Right previous/next, Ctrl/Cmd+Up/Down volume, Shift+Ctrl/Cmd+Left/Right seek, Alt+Left/Right navigation, Ctrl/Cmd+F and `/` search, Ctrl/Cmd+L library, Ctrl/Cmd+H home, Ctrl/Cmd+comma settings, Ctrl/Cmd+B sidebar, Ctrl/Cmd+K palette, Ctrl/Cmd+slash or `?` help, Q/Ctrl+Shift+Q queue visibility, M mute, S shuffle, R repeat, L lyrics, F fullscreen, B like-current, Tab/Shift+Tab traversal, Enter/Space activation and Escape overlay close.

Still missing or partial: Ctrl/Cmd+Q quit, Ctrl/Cmd+W close-window semantics, Ctrl/Cmd+Shift+A current artist, Ctrl/Cmd+Shift+B current album/show, full PageUp/PageDown/Home/End list semantics, MilkDrop/Winamp shortcuts, OS media keys and mouse Extra1/Extra2 navigation.

## Appearance and localization

| Surface | Status | Limit |
|---|---|---|
| dark theme | **implemented** | default. |
| light theme | **implemented** | custom panels + kit controls manually verified. |
| system accent/theme | **missing/partial** | Blood pinned Linux UI does not expose a desktop-wide system accent API; four custom accents are implemented instead. |
| localization | **partial** | central EN/RU catalog covers wired static UI strings. Upstream ships many more gettext locales/plural forms; full import requires a larger gettext-compatible pipeline. |
| font zoom | **partial implemented** | shared typography scaling; some fixed-height clipping may remain at extreme zoom. |
| icons/typography/spacing/transitions | **partial** | hierarchy and native geometry are close in fixture captures, but not 1:1 upstream. Blood X11 uses different fonts/rendering/scrolling and cannot be represented as pixel-identical. |

## Visual comparison honesty

Genuine Spotiblood native captures exist in `screenshots/` at 320/768/1280/1440/1920 widths from the prior audit, plus feature captures added in this round where listed in the changelog/evidence index. `upstream-spotifast-home.png` is a public upstream screenshot used only as a reference; it is **not** a same-fixture live paired capture.

A true paired upstream-native montage is **BLOCKED** on this host: the pinned upstream crate requires system `libpipewire-0.3` development files even for a local build, no upstream binary is provisioned, and installing system packages requires explicit owner approval. No fake pairing is substituted. Unavoidable differences even after a build becomes possible include font shaping/fallback, GPU/API rasterization, native window chrome, scroll physics, emoji support, platform key modifier mapping and accessibility bridges.

## Platform/media integration matrix

| Integration | Status | Exact dependency/approval needed |
|---|---|---|
| macOS BloodKit/Metal | **BLOCKED/missing** | real Apple Silicon macOS 15+, Xcode CLT, Metal, user approval/runner; subagents currently forbidden. |
| MPRIS/tray/media keys | **missing/BLOCKED** | Blood pinned Linux shell has no tray/MPRIS service; implementing requires a D-Bus service layer and host validation. |
| OS keyring | **missing** | Secret Service/libsecret or zbus implementation and validation; owner-only file fallback remains. |
| packaging/self-update | **missing/BLOCKED** | release packaging, signing, update channel and owner-approved distribution design. |
| Windows | **missing/not applicable** | Windows host/runner. |
| Cast/Sonos | **missing/BLOCKED** | multicast discovery plus real or high-fidelity devices; external network playback is forbidden in this audit. |
| MilkDrop/projectM/Winamp/Soloist | **missing/BLOCKED** | large independent visual/skin/playback subsystems; Soloist touches proprietary Spotify playback infrastructure and cannot be recreated lawfully from public APIs here. |

## Test/verification boundary

Current automated gate in this round: `blood check` clean, `blood lint .` zero findings, 67/67 tests passing, release binary builds. Fixture UI actions are genuine native X11 actions, but no real Spotify account/OAuth/Premium playback/protected media was used. This is the maximum truthful parity claim; it is not production-ready live-client parity.
