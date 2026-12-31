# Spotifast ↔ Spotiblood parity matrix

Audit/implementation basis: Spotiblood parity/render round started at owner-pinned `98be8f16eb0977f689b8bbad723973c7247c6602` (implementation `7881827cae4cd662bad5496383cfa147410c154c`); upstream Spotifast is pinned at `2463f0208de7d80ff35203d95e1f795bebedb42a` under the MIT License (exact text in `UPSTREAM-SPOTIFAST-LICENSE`). BloodKit is pinned for reference at `b63ff8e7536f5fb9e09ff30ab15d6a7a7e81bab9`. The detailed machine-readable anchor table is [`source-anchor-matrix.tsv`](source-anchor-matrix.tsv): 127 rows mapping upstream source files, views, functions, controls, shortcuts and state machines to Spotiblood candidates, regression evidence, exact upstream SHA and exact candidate SHA.

The candidate SHA column names the latest app implementation commit (`7116dcda5bdcfb1715ff0c8383ea7e95d2be7af6`). A commit cannot contain the hash of the later evidence commit that records it, so this column is implementation provenance rather than a self-referential final-evidence SHA.

This document is intentionally not a claim of 100% parity. It separates what is genuinely implemented, what is fixture-only, what is partial, and what remains blocked.


### Exact status counts in the 127-row matrix

| Status | Rows |
|---|---:|
| BLOCKED | 3 |
| BLOCKED/missing | 1 |
| BLOCKED/not applicable | 1 |
| implemented | 22 |
| implemented OFFLINE/fixture | 11 |
| implemented platform-shell | 1 |
| implemented/untested-live | 1 |
| missing | 8 |
| missing/BLOCKED | 13 |
| missing/not applicable | 1 |
| partial | 27 |
| partial OFFLINE/fixture | 18 |
| partial implemented | 3 |
| partial implemented/untested-live | 1 |
| partial mismatch | 1 |
| partial missing | 5 |
| partial platform-shell | 1 |
| partial synthetic | 3 |
| partial synthetic OFFLINE/fixture | 2 |
| partial/BLOCKED | 1 |
| partial/BLOCKED validation | 1 |
| partial/untested-live | 2 |
| **total** | 127 |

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
| Sidebar | fixed visible flat list | Ctrl/Cmd+B hide/show, persistent six-destination ordering controls, pinned/sorted entries, collapsible slash-named folder tree | ordering/folder/persistence tests |
| Library | saved categories only | tabs, sorting modes, pinning, persistent local playlist state | unit tests/manual fixture |
| Playlist/library persistence | memory-only local edits | atomic `library.json` for local playlists, offline rows, pins, folder collapse and fixture album/artist/show save exclusions | JSON round-trip and toggle regressions |
| Context menu | centered modal only | right-click row menu anchored at viewport coordinates with clamping, including untruncated queue move/remove actions | manual right-click capture |
| Multiselect/batch | absent | row selection plus visible batch queue/like/playlist/clear operations | batch provenance/manual action-bar tests |
| Queue | append/remove/reorder/clear only | Queue/Recent tabs, play-next, source provenance, restart-persistent local queue/history, deterministic offline shuffle succession, virtualized >=1000-row large queues with scoped PageUp/PageDown/Home/End, autoplay completion, current device state | unit tests/manual autoplay observation |
| Fullscreen player/lyrics | absent | fullscreen player layout with explicitly synthetic placeholder lyrics only | native manual captures in `docs/manual-close/` |
| Keyboard/focus | small subset | upstream-style playback/navigation keys added: Ctrl/Cmd+F search, Ctrl/Cmd+L Liked Songs, Ctrl/Cmd+Shift+L library, Ctrl/Cmd+H home, Ctrl/Cmd+comma settings, Q queue, M/S/R/L/F/B actions; visible native Tab/Shift+Tab focus states and Enter activation manually captured | `4753098`; `3fb9a69`; `7881827` |
| Synthetic media | triangle visualizer only | deterministic sine test tones, normalization, band gain, crossfade gapless join, Settings probe | `media_tests.blood` |
| Default geometry | 1440×900 | upstream-equivalent 1240×800 default | `perf_measure.py`; quick active CPU sample |
| Performance evidence | inconsistent/manual | raw JSON harness for n=15 startup/input and 1000-key stress plus 30-minute active/idle soak harness | `tools/`, `docs/raw/` |

## Visual comparison method and unavoidable platform differences

The final manual harness captures the same deterministic Spotiblood fixture at 320/768/1280/1440/1920 in dark and light themes and builds `docs/manual-close/responsive-theme-montage.png`. `tools/build_upstream_comparison.py` now records why upstream screenshot assets are not redistributed or ingested in this round: their fixed-size public captures include real musical artwork/lyrics imagery that falls outside the owner-approved synthetic-content boundary. The comparison artifact is `upstream-comparison.json`, while genuine native Spotiblood captures remain available at every requested width/theme in `responsive-theme-montage.png`.

This is deliberately not represented as exact runtime pairing. Upstream cannot be built in this environment because its unconditional Linux PipeWire development dependency is absent, and upstream publishes fixed 1280x800/1440x900 captures rather than deterministic captures at every requested width. Therefore upstream runtime comparison at every width is unavailable, not hidden. Previous coarse whole-image RMSE use of fixed public upstream screenshot assets is retired because those assets contain real musical artwork/lyrics imagery outside the stricter synthetic-content boundary; no upstream protected pixels are embedded in the current evidence artifact.

Structurally closed items visible in the final captures include leading circular history controls, bounded centered search, horizontal quick-access tiles with hover playback, a paged upstream-style fixed-width card shelf with hover playback, dark/light panel inversion, responsive compact rail and object routes. Remaining unavoidable or still-partial differences include real cover art versus deterministic placeholders, upstream personalized ordering/context, real signed-in/device indicators, exact typeface and font rasterization, native window controls, hover/transition animation timing, circular artist artwork, upstream hover-only pin chrome and exact sidebar iconography, cross-view object payload drag/drop, and platform-specific shell behavior. Linux X11/lavapipe evidence is never labeled BloodKit/Metal.

### Dimension-by-dimension visual/interaction comparison

| Dimension | Closest current match | Remaining difference |
|---|---|---|
| hierarchy | three-pane shell, quick access, one-row card shelf, dense library rows, bottom player | upstream integrates Library filters directly into the left panel and has more personalized shelves; Spotiblood keeps additional sidebar destinations |
| geometry | 1240x800 default, quick tiles 60pt, cards 172px wide/148px art/7px gap, shelf arrows 32px | upstream horizontal shelf behavior is closely matched offline: continuous direct pointer drag, non-drag motion-gliding Shift-wheel/arrow changes, partial overflow at both edges, exact 172/148/7 geometry and hover arrows; pinned Linux Blood drops horizontal wheel buttons 6/7 before app dispatch, and exact upstream physics constants/touchpad animation remain host-dependent |
| typography | bold section titles, semibold card titles, smaller dim metadata, shared zoom scaling | different font shaping/fallback, ellipsis behavior, emoji/bidi coverage and rasterization |
| spacing | quick grid 10px gaps, card rows 7px gaps, shelf/card padding modeled from upstream constants | row heights and sidebar spacing are approximate where Blood box layout differs from egui painters |
| icons | circular playback controls and navigation controls are wired | upstream vector icon set, device/settings/topbar icons and exact glyph geometry are incomplete |
| app chrome | leading back/forward, centered bounded search, command/help controls, native Linux window | upstream signed-in device/status pill, user avatar/menu and richer top-right action chrome are absent in demo mode |
| scrolling | vertical page scroll, large-queue virtualization and continuous horizontal shelf scrolling work through direct drag, motion-gliding arrow/Shift-wheel targets and horizontal-dx handling when delivered; PageUp/Home outside virtualized queue is toolkit-limited | exact upstream physics constants and pixel-perfect touchpad animation are not reproduced; continuous drag plus motion-gliding Shift-wheel/arrow scrolling works in pinned Blood UI, while horizontal X11 wheel buttons 6/7 are dropped by the host before app dispatch; PageUp/Home outside virtualized queue is toolkit-limited |
| focus | Tab/Shift+Tab traversal and Enter activation are wired and visibly captured through explicit focus paint states | upstream-equivalent focus-ring shape, AT-SPI/screenreader validation remains absent |
| tooltips/accessibility | many controls expose `describe_label` names | visual tooltip timing/positioning and platform accessibility-tree parity remain partial |
| keyboard | upstream-style playback/navigation/action shortcuts listed below are wired | MilkDrop/Winamp/OS media keys, mouse extra buttons and some close-window semantics remain absent |
| menu anchoring | right-click track menu anchors at pointer with viewport clamping | a wired lateral playlist submenu cascade with filtering/keyboard activation exists, but exact upstream cascade animation/icons, upstream action breadth and ellipses-menu anchoring remain incomplete |
| overlays | shortcut help/palette are centered/modal and fullscreen uses split artwork/lyrics/transport layout | wired modals now use product-level cyclic Tab/Shift+Tab trapping with initial focus and base-shortcut suppression; upstream dialog inventory, transitions and richer object dialogs remain partial |
| transitions | Blood motion preference adapts when unfocused | shelf non-drag target changes now use Blood motion springs, but exact upstream physics constants, hover easing and full transition choreography are not replicated |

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
| Home quick access/shelves/cards | **partial OFFLINE/fixture** | horizontal quick-access tiles mirror upstream geometry, populate the upstream eight-tile fixture invariant and open their target; Home cards now form a one-row paged shelf using upstream fixed-card dimensions/spacing and available-width capacity math; card bodies open objects and hover reveals playback. Continuous horizontal direct drag, motion-gliding Shift-wheel/arrow target changes, app-level horizontal-dx handling, partial overflow, exact fixed-card geometry and hover paging arrows are implemented offline; the pinned Linux X11 host currently emits vertical wheel buttons 4/5 only, so native sideways wheel buttons 6/7 cannot reach app code there. Exact upstream physics constants, trackpad pixel-perfect animation, recent-context tile selection, pause-state-aware playback, personalized recommendations and Made-for-you backend remain absent. |
| Search categories | **partial OFFLINE/fixture** | fixture/live typed search exist, but upstream richer result ranking/actions absent. |
| Library tabs/sorting/pinning/folders | **partial implemented** | tabs/sorting/pins/collapsible slash-name folders are wired; upstream full drag-created nested folder graph and sync are absent. |
| Album/artist/playlist/show routes | **partial OFFLINE/fixture** | routes exist; live endpoint coverage and upstream detail density are incomplete. |
| Lyrics page/fullscreen | **partial OFFLINE/fixture** | LRCLIB fallback exists for signed-in use; fullscreen now uses a split artwork/context plus scrolling synthetic-lyrics layout. Spotify-provided lyrics, exact synced animation and persistent-player-bar chrome are absent. |
| Devices | **partial OFFLINE/fixture** | fixture device switching works; live Connect untested. |
| Back/forward | **implemented OFFLINE/fixture** | object-aware Alt+Left/Right plus visible circular topbar buttons; mouse extra buttons not implemented. |
| Empty/loading/offline/error/retry | **partial implemented** | state banner and retry are wired; not every endpoint has a distinct upstream-quality error surface. |
| Command palette | **partial implemented** | filtered actions exist; upstream library-aware go-to palette is richer. |
| Shortcut dialog | **implemented** | documents actual wired bindings. |
| Focus traversal | **partial implemented** | Blood native Tab/Shift+Tab/Enter/Space path with visible application focus paint manually captured; no real screenreader validation; modal cycling is now wired for track menus/playlist cascade/palette/help. |
| Tooltips/accessibility | **partial** | many `describe_label` labels exist; visual tooltip parity and AT-SPI validation incomplete. |

## Track rows, menus and batch operations

| Flow | Status | Evidence/limit |
|---|---|---|
| play/like/queue/copy title/artists/link | **implemented OFFLINE/fixture** | clipboard verified with xclip in prior audit. |
| anchored context menu | **implemented OFFLINE/fixture** | right-click row coordinates clamp inside viewport; ellipsis fallback remains centered. |
| multiselect | **implemented OFFLINE/fixture** | plain anchor, Ctrl/Cmd toggle and Shift range selection are wired and natively captured; macOS physical Cmd validation remains unavailable on Linux X11. |
| batch queue/like/clear | **implemented OFFLINE/fixture** | selection exposes a visible collection action bar; queue insertion remains in the queue panel; provenance and state regressions. |
| batch playlist add/remove | **implemented OFFLINE/fixture** | visible when the selected playlist is editable; duplicate rejection, per-playlist mutation, persistence and regression tests. |
| drag/drop | **partial implemented OFFLINE/fixture** | playlist/queue row drag reorder and horizontal shelf card drag are implemented and captured; cross-view object payload drag/drop remains absent. |
| song radio/hide editorial songs/presave | **missing/BLOCKED** | no public API equivalent or no implementation. |

## Playlist mutation

| Flow | Status | Limit |
|---|---|---|
| create/edit/add/remove/reorder offline | **implemented OFFLINE/fixture** | deterministic local implementation; live API methods untested. |
| persistence | **implemented for local fixture state** | `library.json` persists local playlists, tracks, pins, collapsed folders and deterministic album/artist/show save exclusions; it is not a Spotify offline cache. |
| duplicate detection | **partial** | local add rejects duplicates; upstream batch duplicate UX incomplete. |
| playlist covers/upload/generated art | **missing/partial** | deterministic placeholder colors only. |
| folder tree | **partial implemented** | `Folder/Name` convention, clickable collapse and persistence; no drag-created arbitrary folder graph. |

## Queue and playback

| Flow | Status | Limit |
|---|---|---|
| append/remove/reorder/clear | **partial OFFLINE/fixture** | local queue mutation is real; public Spotify Web API does not expose remote remove/reorder/clear, so no false remote claim. |
| play-next | **implemented OFFLINE/fixture** | insertion and provenance test. |
| Recent/history/source | **partial implemented** | local history/source vectors plus Queue/Recent tabs exist and local queue/history persist across restart; this is still not a synced Spotify listening-history surface. |
| current-device state | **partial** | device name/selection reflected locally; upstream device-follow robustness absent. |
| autoplay | **implemented OFFLINE/fixture** | automatic fixture completion observed; real playback untested. |
| shuffle | **partial implemented** | live mode delegates to Spotify Connect; offline fixture uses deterministic hash-based non-current succession. Upstream shuffle-stack semantics are incomplete. |
| repeat one/all/off | **partial** | repeat-one completion regression; upstream remote semantics untested. |
| EQ/normalization/gapless | **partial synthetic** | genuine portable signal functions exist and are wired to a Settings probe; no real protected audio pipeline. |
| visualizer | **partial synthetic** | sine-amplitude visualizer, not MilkDrop/projectM or real music analysis. |

## Keyboard shortcut matrix

Implemented in Spotiblood: Space, Ctrl/Cmd+Left/Right previous/next, Ctrl/Cmd+Up/Down volume, Shift+Left/Right seek (Ctrl/Cmd+Shift variants also accepted), Alt+Left/Right navigation, Ctrl/Cmd+F and `/` search, Ctrl/Cmd+L Liked Songs, Ctrl/Cmd+Shift+L library, Ctrl/Cmd+H home, Ctrl/Cmd+comma settings, Ctrl/Cmd+B sidebar, Ctrl/Cmd+K palette, Ctrl/Cmd+slash or `?` help, Ctrl/Cmd+=/-/0 font zoom, Q queue visibility, M mute, S shuffle, R repeat, L lyrics, F fullscreen, B like-current, Ctrl/Cmd+Shift+A current artist, Ctrl/Cmd+Shift+B current album/show, Ctrl/Cmd+Q/W quit, Tab/Shift+Tab traversal, Enter/Space activation and Escape overlay close. PageUp/PageDown/Home/End are registered only when the visible queue uses the virtualized large-list surface.

Still missing or partial: PageUp/PageDown/Home/End semantics outside the virtualized queue surface, exact single-window close semantics on platforms where Ctrl+W differs from app quit, MilkDrop/Winamp shortcuts, OS media keys and mouse Extra1/Extra2 navigation. Upstream's non-macOS Ctrl+Shift+Q queue chord is unreachable in the pinned Blood Linux shell because the shell owns primary-modifier+Q as application quit before app dispatch; bare Q remains the wired queue toggle rather than a dead registration.

## Appearance and localization

| Surface | Status | Limit |
|---|---|---|
| dark theme | **implemented** | default. |
| light theme | **implemented** | custom panels + kit controls manually verified. |
| system accent/theme | **missing/partial** | Blood pinned Linux UI does not expose a desktop-wide system accent API; four custom accents are implemented instead. |
| localization | **partial** | central EN/RU catalog covers wired static UI strings. The pinned upstream repo supports 19 locales: English source/fallback plus 18 non-English gettext catalogs under MIT `assets/i18n`; they are not fully ported because Spotiblood currently has a keyed static catalog rather than a gettext/plural-format engine and many Spotiblood keys do not exist upstream. This remains a concrete partial gap, not missing source data. |
| font zoom | **implemented/partial** | shared typography scaling now scales reserved text-box heights and has Ctrl/Cmd+=/-/0 shortcuts; platform text-scaling integration and real screenreader validation remain absent. |
| icons/typography/spacing/transitions | **partial** | hierarchy and native geometry are close in fixture captures, but not 1:1 upstream. Blood X11 uses different fonts/rendering/scrolling and cannot be represented as pixel-identical. |

## Visual comparison honesty

Genuine Spotiblood native captures exist in `screenshots/` at 320/768/1280/1440/1920 widths from the prior audit. The current parity-close rerun provides 224 native X11 workflow actions/captures in `manual-close/shots/`, a labeled same-fixture dark/light montage at `manual-close/responsive-theme-montage.png`, per-width same-app dark/light RMSE files and `manual-close/visual-diff-metrics.json`. These are real native Spotiblood fixture comparisons, not upstream-native comparisons. Previously retained upstream screenshot/montage files have been withdrawn from the current tree because they redistribute real musical artwork/lyrics imagery outside the stricter synthetic-content boundary; `manual-close/upstream-comparison.json` now records source-level geometry anchors and the exact runtime blocker without embedding protected pixels.

A true paired upstream-native runtime montage is **BLOCKED** on this host: the pinned upstream crate requires system `libpipewire-0.3` development files even for a local build. The dependency is an unconditional Linux target dependency for upstream's owned Soloist EQ/visualizer PipeWire bridge, not a Cargo feature that can be disabled while keeping an equivalent upstream build, no upstream binary is provisioned, and installing system packages requires explicit owner approval. No fake pairing is substituted. Unavoidable differences even after a build becomes possible include font shaping/fallback, GPU/API rasterization, native window chrome, scroll physics, emoji support, platform key modifier mapping and accessibility bridges.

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

## Large-list scalability

Very large queues use Blood's Fenwick-backed `ui.VList` once they reach 1000 rows. The 10k/50k regression proves a bounded realized window, and `tools/perf_large_queue.py` measures the real native wheel-input path with synthetic duplicate metadata. This is not full upstream large-library parity: the virtualized presentation is simplified but now follows the current playback row, ordinary small queues keep the richer provenance/rotation layout, drag-edge autoscroll/scrollbar fidelity remains incomplete, and app-owned PageUp/PageDown/Home/End is intentionally scoped only to the virtualized queue because small queues use the toolkit scroll surface.

## Test/verification boundary

Current automated gate in this round: `blood check` clean, `blood lint .` zero findings, 116/116 tests passing, release binary builds. `python3 tools/validate_evidence.py` reports zero missing matrix evidence paths, exactly 224 manual action rows, zero capture failures and exact clipboard contents for the copy-title/copy-artists/copy-link workflows. The final capture pass was personally inspected for continuous shelf overflow/drag/gliding, lateral playlist cascade filtering/Enter activation, queue resize/save-as-playlist, queue row reorder, editable playlist row restore, Ctrl/Shift/double-click row behavior, direct row menu opening, multiselect batch state and responsive dark/light widths plus semantic activation of the wrapped final palette action. Fixture UI actions are genuine native X11 actions, but no real Spotify account/OAuth/Premium playback/protected media was used. This is the maximum truthful parity claim; it is not production-ready live-client parity.

Current performance verdicts are exact rather than aspirational for binary SHA256 `0abf05a908e574c0abcc9a8b3190af36cabed143a9bd7d7ed87a1e6ec53ca300`: active visible 30-minute playback CPU is 401.26 CPU-s (PASS against the exact 449.31 CPU-s target; 24.1% below owner-pinned 528.60 CPU-s and 41.6% below the owner-referenced 686.57 CPU-s run), paused idle CPU is 0.75 CPU-s (PASS against 1.03), 1000-key CPU is 30.39 CPU-s (PASS against 60.57), and warm RSS median is 161652 KiB (PASS against 162604 KiB). 10k/50k synthetic queues survived five measured 120-event batches each without process exit; only intermittent 4 KiB allocator-page deltas appeared, with no sustained growth. Full raw evidence and memory-map attribution are in `PERFORMANCE.md`.
