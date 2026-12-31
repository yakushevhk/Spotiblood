# Changelog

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
- Fullscreen player layout using explicitly synthetic placeholder lyrics only.
- Portable synthetic media module: deterministic sine test tones, normalization, simple frequency-band gain, crossfade gapless joining and Settings-visible signal probe.
- Batch playlist mutation with duplicate rejection and atomic persistence.
- Bare-Q queue visibility toggle and extended shortcut coverage: search/library/home/settings routes, mute/shuffle/repeat, lyrics, fullscreen, like-current, current artist/album and quit.
- Exact upstream-source anchor matrix with 110 rows in `docs/source-anchor-matrix.tsv`.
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
- Paused offline timer repainting stopped; the queue panel again defaults hidden like upstream; Mesa lavapipe worker creation is bounded to two threads when the user has not configured `LP_NUM_THREADS`.
- In final same-host n=15/1000-action measurements, 1000-key CPU fell from 271.61 CPU-s/6.83 cores to 59.32 CPU-s/1.97 cores (about 78.2% less CPU time) and threads fell from 38 to 14. Warm RSS fell only from 163132 to 158612 KiB (about 2.8%), so the requested memory reduction target remains unmet and is documented honestly in `docs/PERFORMANCE.md`.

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
