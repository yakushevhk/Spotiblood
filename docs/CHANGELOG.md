# Changelog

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
- Light theme, locale switching, tray/MPRIS, Soloist, MilkDrop/projectM, Winamp skins, Cast/Sonos validation, command palette, drag-and-drop/multi-select and OS keyring remain missing or blocked as detailed in `docs/PARITY.md`.
- Exact paired upstream performance comparison is blocked by missing system `libpipewire-0.3` development files; no fake comparison is claimed.
