# Changelog

## Render/parity continuation — 2026-12-31 final artifact pass

This series began from owner-pinned `8eb9f592a5444d925c7ae4515beb61096ed986db` and continued implementation rather than stopping at another audit. It closes practical interaction gaps, rejects a measured RSS-costly memoization attempt, narrows real raster clipping overhead and regenerates every exact-artifact measurement for binary SHA256 `0abf05a908e574c0abcc9a8b3190af36cabed143a9bd7d7ed87a1e6ec53ca300`.

### Added

- Product-level cyclic keyboard focus trapping for wired modal surfaces: the track menu and lateral playlist submenu, command palette and shortcut-help dialog. Tab and Shift+Tab wrap inside the admitted overlay, visible pressed/focus styling makes the target inspectable in native captures, and base navigation keys remain inert while a modal is open. A late native review caught that the track-menu overlay had not admitted those bindings and that palette Enter was swallowed by typeahead fallback; both are fixed, with focus-owned row activation proven by opening Keyboard shortcuts from the wrapped final palette row.
- Keyboard activation and filtering evidence for the lateral playlist submenu cascade, including deterministic native screenshots for open/filter/Enter activation.
- Upstream-matching track-menu playlist semantics: the lateral submenu is the add path, while the conditional editable-playlist row is Remove from this playlist only when the active route is that playlist and the picked track actually belongs to it; the duplicate identically labeled add row is gone, and album/search/Home rows no longer expose an out-of-context playlist mutation.
- Large virtualized-queue current-row following: when a 1000+ row queue changes playback, the virtual list centers the current row; small rich rotating queues retain their existing toolkit-owned scroll behavior.
- Exact-artifact `capture-manifest.json` tying the regenerated native screenshots/actions to the release binary SHA256, plus continuous interaction video evidence for palette focus traversal/activation, shelf scrolling/dragging and queue resizing.
- Binary-SHA metadata in strict, hidden-window, large-queue, soak, renderer-thread and memory-map raw artifacts where the harness owns artifact generation.

### Fixed

- Home shelf raster clipping now applies only to the fixed-width partial edge card that actually needs clipping, rather than nesting the entire 229pt shelf in a clip container. Native inspection confirmed unchanged partial-overflow visuals and working motion/drag behavior. A warmed directional 60-second active sample improved from about 0.261 CPU/s to 0.228 CPU/s; final exact soak evidence is reported in `docs/PERFORMANCE.md`.
- One lavapipe raster worker remains the product default via `LP_NUM_THREADS=1` with overwrite disabled, because exact same-artifact LP2/LP1 strict measurements favored LP1 for this workload while still respecting explicit user/distribution environment configuration.
- Queue virtualization now sizes Fenwick row/head storage to the actual queue row count instead of always reserving 50,000 slots; small queues avoid roughly a megabyte of unused large-queue metadata while 10k/50k queues still receive proportional storage.
- The Home-content memoization experiment was measured and then removed in a forward commit: memoized binary SHA256 `88cc865c53741c34872db22a273b8af72e676ab252f0909b1ceb5081c313bdf0` regressed strict warm RSS to 162812 KiB and 1000-key CPU to 33.70 CPU-s versus direct binary SHA256 `528af8ba0f11f99b2ff1800e9ad5f4644bf1e880428a595235707f1071eb3f2d` at 162564 KiB and 30.14 CPU-s. Memoization did not reduce the dominant llvmpipe raster cost and retained extra content.
- Manual capture evidence was regenerated after every product change instead of reusing stale screenshots; the final capture contains exactly 224 native X11 actions with semantic clipboard checks and zero capture failures.
- Responsive capture reproducibility was tightened after visual inspection exposed transient unpainted trailing regions during rapid 1440/1920 resizes: the harness now waits long enough for a real post-resize playback redraw, and the evidence validator rejects pure-black unpainted trailing bands instead of accepting them as valid wide-screen captures.
- Focus evidence reproducibility was tightened after a byte-identical capture pair exposed an XTest harness fault rather than an application freeze: Shift+Tab now uses real global modifier transitions, key activation has a longer settle, and the validator rejects byte-identical forward/reverse focus captures as ambiguous.
- Manual capture now regenerates `upstream-comparison.json` itself, so deleting/recreating `docs/manual-close` cannot silently drop the lawful upstream-boundary evidence file.

### Exact pre-soak artifact measurements

- Strict n=15 exact-artifact run `perf-1798751180.json`: startup median 21.35 ms, input-capture proxy median 114.55 ms, 1000-key CPU 30.39 CPU-s in 30.41s wall, key RSS delta +160 KiB, warm RSS median 161652 KiB.
- Hidden-window exact-artifact probe `perf-hidden-1798751245.json`: active visible CPU 2.84 CPU-s over 10s versus minimized active CPU 0.46 CPU-s over 10s. This is a short diagnostic probe, not the required 30-minute soak.
- Exact-artifact virtualized large queues `perf-large-queue-1798751266.json`: 10k launch 30.08 ms, 65.38 CPU-s across the five measured 120-event batches, RSS +8 KiB with per-batch deltas [+4, 0, 0, +4, 0]; 50k launch 57.11 ms, 64.45 CPU-s, RSS +8 KiB with per-batch deltas [0, +4, 0, 0, +4]. Both processes survived. The remaining 4 KiB page-sized deltas are intermittent allocator noise in isolated batches rather than sustained growth; they are reported exactly rather than relabeled as literal zero.

### Exact final thirty-minute soak and target verdicts

- True concurrent active/idle exact-artifact soak `perf-soak-1798751479.json` sampled both processes for 60/60 samples over 1804.17 seconds and both were alive at the end. Active visible playback consumed 401.26 CPU-s and paused idle consumed 0.75 CPU-s. Active RSS rose 840 KiB across setup/early samples, then plateaued at 162748 KiB for the final 21 samples; idle RSS remained flat at 161620 KiB.
- Owner target verdicts for SHA256 `0abf05a908e574c0abcc9a8b3190af36cabed143a9bd7d7ed87a1e6ec53ca300`: active CPU PASS (401.26 <= 449.31), idle CPU PASS (0.75 <= 1.03), 1000-key CPU PASS (30.39 <= 60.57), warm RSS PASS (161652 <= 162604 KiB). None of those numbers is projected or relaxed; all come from exact raw artifacts.
- Compared with owner-pinned starting artifact SHA256 `098fb936b5cd5b9245acd8acd144e397882e430ec93516a1ce4ef860224107a1`, active CPU fell 528.60→401.26 CPU-s (24.1% lower), 1000-key CPU fell 60.57→30.39 CPU-s (49.8% lower), warm RSS fell 163388→161652 KiB, and paused idle CPU fell 1.03→0.75 CPU-s. Renderer thread count stayed at the intentional one-lavapipe-worker ten-thread process shape. The comparison uses the same host/fixture/injection harness but is not feature-invariant because this round intentionally added upstream interaction parity.

### Still bounded or missing

- Full locale coverage beyond English/Russian, upstream kinetic physics exactness, drag-edge autoscroll, cross-view object-payload drag/drop, upstream dialog inventory, real AT-SPI/screenreader validation, MPRIS/tray/keyring/Cast/Sonos/MilkDrop/Winamp/Soloist and macOS BloodKit remain partial, missing or BLOCKED with exact rows in `docs/PARITY.md`.
- Linux AT-SPI remains blocked by pinned Blood's incomplete/disabled org.a11y.Bus object registration and signal payload wiring; changing upstream Blood globally is outside this repository task.
- macOS/Metal/true upstream runtime pairing remains BLOCKED without an existing authorized environment; Linux X11 is not represented as BloodKit.
- Blood still exposes no damage/dirty-region submission API on the pinned Linux renderer, so each active one-second progress/visualizer update pays a full-window software raster. `render_probe.blood` remains the minimal public-Blood reproduction; no global Blood library or system package was altered.

## Parity/render continuation — 2026-12-31

This series began from owner-pinned `98be8f16eb0977f689b8bbad723973c7247c6602` and prioritized physically closing high-value offline interaction gaps plus isolating active redraw cost, rather than writing another inventory.

### Added

- Continuous upstream-style horizontal Home shelf scrolling with a clamped pixel offset, partial right-edge overflow, visible-range realization, Shift+vertical-wheel horizontal scrolling and hover-driven circular paging arrows.
- Native pointer-drag scrolling for the Home shelf, including drags started on card surfaces without accidentally opening the card.
- Upstream-source card geometry closer to the pinned implementation: fixed 172px card width, 148px square artwork, 7px horizontal spacing, transparent card shells painted only on hover, 6px non-artist cover radius and circular artist artwork.
- A custom track-row pointer state machine distinguishing plain selection, exact Ctrl/Cmd toggles, Shift range extension, double-click playback, right-click menu anchoring and editable row drag reorder.
- Native workflow capture coverage for shelf Shift+wheel/drag, queue row drag, editable playlist row drag in both directions, plain/Ctrl/Shift/double-click row selection and playback.
- A standalone `render_probe.blood` public-Blood renderer-floor fixture with blank/static/timer/text/card/scroll/clip/radius modes and a three-repetition median measurement harness; it uses no protected content and does not patch the global Blood library.
- Exact status counts for all 127 rows in the source-anchor matrix.

### Fixed

- Moved the opaque application background from the full-window root row to the main column so the pinned Linux software renderer no longer rasterizes the center background beneath the already opaque 254px sidebar. Native capture inspection showed the same visible structure while removing hidden overdraw.
- Large-queue measurements now warm text/layout caches with 120 wheel events before measuring a second identical 120-event batch; post-warmup RSS growth is measured separately instead of one-time cache allocation masquerading as a leak.
- The upstream comparison generator no longer opens, copies, montages or pixel-diffs upstream screenshot assets because those assets can contain real musical artwork/lyrics imagery outside the stricter synthetic-content boundary. Existing upstream screenshot-derived artifacts were withdrawn; source-level MIT constants and native Spotiblood fixture evidence remain.
- Responsive queue/topbar behavior was corrected earlier in this round: the queue panel is limited to windows at least 1200px wide, the effective centered content width is used for row density, and bounded upstream-style navigation/search geometry remains visible at narrow widths.
- Native evidence capture was hardened after personal inspection exposed harness mistakes rather than app behavior: modifier clicks now settle XTest state before dispatch, row coordinates account for the batch action bar appearing/disappearing, direct ellipsis/checkbox coordinates match the actual trailing controls, and clipboard evidence is semantically validated instead of merely checking that a file exists.

### Measured performance result

- Exact same-feature pre/post hidden-overdraw strict comparison (`perf-1798709170.json` to `perf-1798711611.json`): 1000-key process CPU fell from 63.61 to 60.57 CPU-s; startup median stayed 23.14→22.95 ms; input-capture proxy stayed 127.18→126.36 ms; warm RSS fell only 163584→163388 KiB.
- Exact feature-equivalent 30-minute pre/post hidden-overdraw soak (`perf-soak-1798709332.json` to `perf-soak-1798711674.json`): active visible playback CPU fell from 646.17 to 528.60 CPU-s (18.2% lower), while paused idle fell from 1.20 to 1.03 CPU-s. Versus the owner-referenced prior-final 686.57 CPU-s soak, active CPU is 23.0% lower. Both final processes survived all 60 samples; active RSS rose 972 KiB then plateaued at 164480 KiB for the final 21 samples, and idle RSS was flat.
- Owner Phase B verdicts: active 30-minute CPU PASS (528.60 <= 583.6), paused idle PASS (1.03 <= 1.12), 1000-key CPU PASS (60.57 <= 60.92), warm RSS FAIL/attributed (163388 > 162604 KiB). The dominating RSS regions are shared Mesa/libLLVM/font/runtime mappings rather than demonstrated per-action growth; exact memory maps are in `docs/PERFORMANCE.md`.
- Minimal probe medians show the renderer floor directly: static window 0.00 CPU-s/10s versus one-second timer redraw modes about 1.75–1.90 CPU-s/10s even for blank/text/card content, rising to about 2.9–3.4 CPU-s/10s for scroll/clip/radius-heavy scenes. This supports full-frame Mesa llvmpipe rasterization, not app model work, as the residual active cost.

### Still bounded or missing

- macOS BloodKit/Metal remains BLOCKED; Linux X11 evidence is never BloodKit evidence.
- Exact upstream runtime comparison remains BLOCKED by absent system `libpipewire-0.3` development files plus the owner approval gate for system packages; no fake pairing is claimed.
- Native horizontal wheel buttons 6/7 are dropped by the pinned Blood X11 backend before application dispatch, so physical sideways-wheel scrolling remains a host limitation. Shift+wheel and pointer drag are implemented and captured.
- Blood still exposes no damage/dirty-region submission API on the pinned Linux renderer, so every one-second active progress/visualizer update pays a full-window software raster even though redundant hidden overdraw was removed. Renderer-level damage tracking remains upstream Blood work, isolated by `render_probe.blood` rather than patched globally from this repository.
- Real Spotify OAuth/account/Premium playback/protected media, MPRIS/tray/keyring, true macOS runtime validation, lateral submenu cascades and rigorous dialog focus trapping remain absent or partial with exact status rows in `docs/PARITY.md`.

## Parity-close implementation round — 2026-12-31

This series began from owner-requested baseline `f1ad9ac38e6ba80be9c46a3274ce0e27b1a5a54e` and prioritized closing portable interaction gaps rather than only expanding the audit.

### Added

- Declarative multi-window-capable `ui.app.Runner` integration with focus-aware repeating timers.
- Light/dark themes across custom panels and kit controls, four custom accent colors, shared font zoom and a central keyed English/Russian catalog.
- Ctrl/Cmd+K command palette, in-app shortcut help, sidebar hide/show plus persistent ordering controls, standard Ctrl/Cmd+=/-/0 font-zoom shortcuts and upstream-style playback/navigation shortcuts.
- Library tabs, sorting modes, playlist pinning, persistent collapsible `Folder/Playlist` groups and atomic local-library persistence.
- Interface preference persistence for theme, language, zoom, accent, panel visibility, Queue/Recent tab and playback feature gates.
- Right-click viewport-anchored track context menus with clamping.
- Multiselect plus a visible collection batch action bar for like, playlist-add, playlist-remove and clear-selection actions, with queue insertion in the queue panel.
- Queue/Recent tabs, play-next insertion, provenance groups, local history, restart persistence for local queue/history/state, deterministic offline shuffle succession, virtualized very large queues, scoped PageUp/PageDown/Home/End queue navigation, autoplay progression, repeat-one completion and current-device context.
- Split fullscreen player layout with large left artwork/context actions, right scrolling explicitly synthetic placeholder lyrics and bottom centered transport/seek/volume controls.
- Portable synthetic media module: deterministic sine test tones, normalization, simple frequency-band gain, crossfade gapless joining and Settings-visible signal probe.
- Batch playlist mutation with duplicate rejection and atomic persistence.
- Bare-Q queue visibility toggle and extended shortcut coverage: search/library/home/settings routes, mute/shuffle/repeat, lyrics, fullscreen, like-current, current artist/album and quit.
- Exact upstream-source anchor matrix with 127 rows in `docs/source-anchor-matrix.tsv`.
- Dense upstream-style sidebar playlist rows with square cover placeholders, playlist/owner metadata, indentation, click-to-open and pin controls, replacing the previous flat text-only collection list.
- Upstream-style Home quick-access tiles with source-anchored 60-point horizontal geometry and width-derived columns and an eight-entry deterministic fixture before the square “Made for you” shelf, plus upstream fixed-card dimensions/spacing in a paged one-row Home shelf. Hovering quick tiles and shelf cards reveals wired circular playback controls, while card bodies open their playlist.
- Visible upstream-style circular back/forward controls and bounded centered topbar search geometry backed by the existing object-aware navigation history.
- Strict raw performance harnesses in `tools/perf_measure.py`, `tools/perf_soak.py` and `tools/perf_large_queue.py`, plus hidden-window profiling, upstream public-screenshot comparison tooling, generated performance documentation and native workflow capture/montage tooling.

### Fixed

- Corrected the prior audit action count: `docs/manual-actions.tsv` has 166 data rows plus one header row; the earlier “167 actions” phrasing counted the header.
- Unsupported pin emoji rendered as empty boxes on the audited X11 font stack; pin markers are now legible ASCII/text.
- Retry status language ordering and nested translation-call bugs.
- Command-palette non-navigation actions now close the palette where state transitions require it.
- Fullscreen mode no longer labels itself as the compact mini player.
- Shortcut-help and command-palette overlay cards are explicitly centered inside the viewport instead of appearing flush-left or clipped in native captures.
- Default window geometry now matches upstream's documented 1240×800 default instead of a larger 1440×900 window.
- Correct command-palette focus/query lifecycle, Enter activation and viewport-clamped anchored context menus.
- Offline bridge synchronization no longer overwrites restored or locally mutated offline queues with the seeded demo queue; Queue/Recent tab selection now round-trips through preferences.
- Offline shuffle is no longer decorative: it changes deterministic fixture queue succession.
- Offline album save, artist follow and podcast-show save controls are no longer dead demo UI: they mutate deterministic local fixture state and persist those exclusions atomically.
- Queued-track context menus now lay move-up/move-down/remove actions on separate full-width rows instead of clipping horizontal pill text, and editable queued menus reserve the correct height.
- Playlist ownership metadata uses singular/plural track-count grammar, so a one-track playlist reads `1 track`.
- Keyboard focus on native navigation and compact controls is visibly inspectable through explicit focus-state paint rather than being hidden by custom backgrounds; manual evidence shows Tab/Shift+Tab movement and Enter activation.
- Paused offline timer repainting stopped; the queue panel again defaults hidden like upstream; Mesa lavapipe worker creation is bounded to two threads when the user has not configured `LP_NUM_THREADS`.
- Playlist copy-link affordances now use a glyph present in the audited Linux font stack, plain Ctrl/Cmd+L follows upstream to Liked Songs, Ctrl/Cmd+Shift+L remains the additional Library route, and the shortcut overlay now documents those exact destinations.
- In final same-host n=15/1000-action measurements for binary SHA256 `9e35b65c95a464b05a42e232fb73e22b6c304327427faead1086cdd5ed21e6c7`, startup median fell from 40.77 to 24.13 ms, input-capture proxy median fell from 226.41 to 138.84 ms, 1000-key CPU fell from 271.61 CPU-s/6.83 cores to 60.92 CPU-s/1.97 cores (77.6% less CPU time) and threads fell from 38 to 14. Warm RSS fell only from 163132 to 162604 KiB (0.3%), so the requested memory reduction target remains unmet and is documented honestly in `docs/PERFORMANCE.md`. The true 30-minute final soak kept both processes alive for 60/60 samples: active playback used 686.57 CPU-s (5.2% above the earlier leaner baseline because every progress tick still rasterizes the full software-rendered window and the final UI is denser), while paused idle CPU fell 99.1% to 1.12 CPU-s; active RSS rose 1036 KiB then plateaued for the final 9 samples and idle RSS stayed flat.

### Still bounded or missing

- macOS BloodKit/Metal remains BLOCKED; Linux X11 evidence is never BloodKit evidence.
- Real Spotify OAuth/account/Premium playback/protected media remain unused and untested.
- MPRIS/tray/media keys, OS keyring, Windows, signed packaging/update, Cast/Sonos, Soloist, real MilkDrop/projectM/Winamp skins and real-time protected-audio DSP remain missing/BLOCKED with exact dependencies in `docs/PARITY.md`.
- Upstream native paired performance/visual comparison remains blocked by missing system `libpipewire-0.3` development files and the owner approval required to install system packages.
- 10k/50k large-queue virtualization is implemented in a simplified queue presentation; full upstream large-library parity, dynamic measured row heights, scrollbar fidelity and page-key semantics outside the virtualized queue remain incomplete.

## Unreleased audit hardening — 2026-12-30/31

This series began from owner-requested baseline `c387c99603410217930f476cc27124a59b846cb4` and kept the existing public history intact.

### Added

- Exact revision/platform audit basis in `docs/REVISIONS.md`, including upstream Spotifast `2463f0208de7d80ff35203d95e1f795bebedb42a`, its MIT license pin and the Linux-vs-BloodKit boundary.
- Responsive compact sidebar, dynamic card columns, narrow playback layout and compact mini-player labels for 320px and medium widths.
- Explicit accessible names for compact/icon-only controls using Blood UI accessibility metadata.
- Object-aware Alt+Left/Alt+Right navigation history for page and playlist/album/artist/show identity.
- Complete local queue mutation controls: remove, move up/down and clear, with regression coverage.
- Deterministic offline fixture playlist create/edit/add/duplicate rejection/remove/reorder, with regression coverage.
- Deterministic mock token endpoint tests using Blood's synchronized in-memory HTTP stub.
- Owner-only atomic OAuth session persistence through explicit `0600` staging before atomic rename.
- Fixture podcast cards and synthetic episode rows that survive worker publication.
- Explicit synthetic fixture lyrics in demo mode; demo mode no longer queries LRCLIB for realistic fixture track names.
- Deterministic synthetic playback visualizer driven only by fixture playback progress, with no protected audio analysis.
- `bench/performance.py` local fixture performance harness and raw JSON output.
- `docs/PARITY.md`, `docs/PERFORMANCE.md`, `docs/manual-actions.tsv` and genuine native screenshots at multiple window sizes.

### Fixed

- 320px layout collapse caused by a fixed 254px sidebar.
- 768px card and playback-control clipping.
- 1280px playback volume clipping by widening the compact-layout threshold.
- Mini-player transport truncation at 320px.
- Ctrl+L failing to focus search because it targeted a bare rather than nested UI id.
- Linux physical Ctrl shortcuts potentially being dropped because the host reports Ctrl through the Mac-style Cmd bit; bindings now cover both representations.
- Missing back/forward navigation.
- Track-menu queue actions clipping; movement and removal are split across rows.
- New offline playlist editor fields starting empty.
- Newly created offline playlist edit form hidden by signed-in-only editability logic.
- Demo podcast cards disappearing after the first worker snapshot.
- Demo podcast episodes being suppressed offline.
- Demo mode potentially querying LRCLIB for real lyrics matching realistic fixture metadata.
- OAuth token staging files potentially being readable under permissive umasks.

### Honest limitations retained

- No live Spotify account, real client ID, protected media, real playback or real playlist mutation was used.
- No macOS BloodKit/Metal frontend is shipped or claimed.
- At that audit checkpoint, light theme, locale switching, command palette and multi-select were still missing; several are now implemented in bounded form in the newer parity-close section above. Tray/MPRIS, Soloist, MilkDrop/projectM, Winamp skins, Cast/Sonos validation, mouse drag-and-drop and OS keyring remain missing or blocked as detailed in `docs/PARITY.md`.
- Exact paired upstream performance comparison is blocked by missing system `libpipewire-0.3` development files; no fake comparison is claimed.
