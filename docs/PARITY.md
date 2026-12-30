# Spotifast ↔ Spotiblood parity matrix

Audit basis: Spotiblood started at `c387c99603410217930f476cc27124a59b846cb4`; upstream Spotifast is pinned at `2463f0208de7d80ff35203d95e1f795bebedb42a` (`main`, 2026-12-25) under the MIT License. BloodKit is pinned for reference at `b63ff8e7536f5fb9e09ff30ab15d6a7a7e81bab9`; see `REVISIONS.md`.

Status vocabulary:

- **OFFLINE/fixture** — personally exercised in the native Linux X11 fixture app with deterministic synthetic metadata. This is not Spotify live evidence.
- **implemented/untested-live** — code path exists, but no real Spotify account, client ID, Premium playback or protected media was used.
- **partial** — a narrower but real implementation exists.
- **missing** — no implementation exists.
- **BLOCKED** — cannot be truthfully implemented or validated in this session; the concrete dependency is named.
- **not applicable** — upstream platform-specific surface does not exist on the audited Linux host.

The manual action inventory is preserved in `manual-actions.tsv`. At this writing it contains more than 150 named actions, including repeats used to isolate bugs; every distinct reachable control found in the fixture app is represented at least once. Screenshots in `screenshots/` are genuine native captures. No screenshot is a browser mockup, an inverted image, a live Spotify account or protected media evidence.

## Platform and architecture boundary

| Area | Upstream Spotifast | Spotiblood status | Evidence / dependency |
|---|---|---|---|
| Portable product core | Rust models/workers/services across Linux, macOS and Windows | **partial** — portable Blood models, Spotify API types, PKCE, queue/playlist mutation helpers, cache and worker logic | `model.blood`, `api.blood`, `auth.blood`, `worker.blood`, 50 passing tests |
| Linux native UI | Rust/egui/fastframe native Linux UI | **OFFLINE/fixture** — Blood `ui` retained GPU toolkit on Linux X11 | `app.blood`; genuine captures `home-dark-320.png`, `home-dark-768.png`, `home-dark-1280.png`, `home-dark-1440.png` |
| macOS BloodKit/Metal frontend | Upstream macOS native app is Rust, not BloodKit | **BLOCKED/missing** — no BloodKit frontend is shipped or claimed | BloodKit requires Apple Silicon macOS 15+, Xcode CLT and a Metal device. This session is Linux; no authorized macOS runner/user Mac may be used, and subagents are forbidden. Linux X11 is not BloodKit evidence. |
| Windows frontend | Upstream Windows native support | **missing/not applicable** | No Windows host or cross validation in this Linux session |
| GUI technology rule | no browser engine upstream | **implemented** — no Electron/WebView/Rust GUI fallback | Blood `ui` only on Linux; no webview dependency exists in `package.blood` |

## Accounts, authorization and security

| Flow | Upstream behavior | Spotiblood status | Evidence / limitation |
|---|---|---|---|
| Spotify app/client ID setup | User creates a Spotify developer app with loopback redirect | **implemented/untested-live** | Settings validates the 32-hex client ID and documents exact redirect `http://127.0.0.1:8989/login`; no real client ID used in audit |
| Authorization Code + PKCE | Browser consent, loopback callback, token exchange | **implemented/untested-live** | PKCE S256 vector, state parsing and form body unit tests; deterministic in-memory HTTP stub tests token exchange |
| OAuth state/CSRF | Callback must match generated state | **implemented** | `parse_redirect_line` exact-state regression coverage; mismatched/malformed state rejected |
| Token persistence | Protected OS storage upstream | **partial** — owner-only atomic file, not OS keyring | Fixed from `0644`-capable atomic staging to explicit `0600` `AtomicFile`; regression verifies mode, malformed JSON and removal. Keyring integration is missing. |
| Token refresh/revocation/expiry | Refresh expired tokens and fail closed on revocation | **partial** | deterministic mock tests cover refresh request shape, malformed response and `400 invalid_grant`; live revocation untested. Refresh token is preserved when Spotify omits rotation. |
| Secret logging/redaction | upstream redacts credentials/proxy data | **partial** | Spotiblood does not print token values in normal paths; formal log-redaction audit is limited because the app has minimal logging |
| Playback authorization | separate local playback approval upstream | **partial** | one Spotify session is used; librespot token handoff exists but real Premium playback is untested |

## Navigation and application shell

| Flow | Upstream behavior | Spotiblood status | Evidence |
|---|---|---|---|
| Home | shelves, recommendations, Made for you, playlist cards | **partial OFFLINE/fixture** | home fixture cards and Heavy rotation verified visually; no personalized recommendations or Made-for-you source |
| Search page | full catalogue search and result categories | **partial OFFLINE/fixture** | fixture filtering across tracks/albums/artists/shows; online typed Spotify search implemented but untested-live |
| Library | playlists/liked/songs/albums/artists/podcasts with sorting/filtering | **partial OFFLINE/fixture** | saved fixture categories exist; no shelf tabs, library sort menu, pinned ordering or folder tree |
| Album page | tracks, save, artist/release metadata | **OFFLINE/fixture partial** | opened album, inspected rows, save control; live album endpoint implemented but untested |
| Artist page | top tracks, liked songs by artist, releases, follow, prerelease countdown | **partial OFFLINE/fixture** | artist opened and follow toggled; prerelease countdown/radio missing |
| Playlist page | owned/unowned playlist detail and playback | **partial OFFLINE/fixture** | fixture create/edit/add/reorder/remove verified; live API methods exist but untested |
| Podcast show/episodes | saved shows and episode lists | **OFFLINE/fixture partial** | synthetic fixture show/episodes verified after audit fix; live endpoint implemented but untested |
| Lyrics page | fullscreen/docked lyrics, Spotify lyrics with LRCLIB fallback | **partial OFFLINE/fixture** | synthetic fixture lyrics render and highlight; LRCLIB exact/search/cache implemented for signed-in use, but Spotify-provided lyrics are absent |
| Devices page | device list and transfer | **OFFLINE/fixture partial** | device selection manually verified in fixture; live Connect implemented but untested |
| Settings | broad upstream preferences | **partial OFFLINE/fixture** | client ID, redirect copy, autostart, cache, local playback/index controls verified; many settings missing |
| Back/forward | Alt+Left/Right object-aware navigation | **implemented OFFLINE/fixture** | audit found missing behavior; implemented history with playlist/album/artist/show identity and verified visually |
| Sidebar collapse/responsive navigation | adaptive shell upstream | **partial** | compact rail below 700px implemented during audit; no user-pinned sidebar ordering or hide/show toggle |
| Empty/error/loading/retry/offline states | mature upstream error surfaces | **partial** | fixture empty states exist for search/show/lyrics/settings; comprehensive network retry/offline state machine is missing |
| Command palette / Go to | Ctrl+K palette upstream | **missing** | no implementation |
| Keyboard shortcut dialog | upstream shortcuts dialog | **missing** | shortcuts are documented in README only |

## Track lists, menus and selection

| Flow | Upstream behavior | Spotiblood status | Evidence |
|---|---|---|---|
| Track row play | row play action | **OFFLINE/fixture** | manually exercised; playback state changed in fixture |
| Track row queue append | add one row | **OFFLINE/fixture** | plus/menu actions exercised; queue count/order inspected |
| Track row like | save/remove liked | **OFFLINE/fixture** | exercised in fixture; live endpoint untested |
| Track context menu | anchored menu with many actions | **partial** | right-click and ellipsis open a centered modal action sheet; it is not an anchored native context menu |
| Copy title/artists/link | clipboard actions | **implemented OFFLINE/fixture** | verified with `xclip`: title `Rosewood`, artists `Bonobo`, link `https://open.spotify.com/track/rosewood` |
| Multi-select rows | upstream selections and batch operations | **missing** | no row selection model |
| Drag and drop rows/cards | drag tracks to queue/playlists, horizontal card dragging | **missing** | no drag model in Blood UI implementation |
| Radio from song | upstream song radio | **missing** | no radio endpoint/page |
| Hide songs in Spotify editorial playlists | upstream streaming-session capability | **missing/BLOCKED** | requires Spotify private/session interfaces beyond public Web API; not implemented |
| Pre-save/upcoming albums | upstream prerelease countdown | **missing** | no prerelease model/page |

## Playlist mutation

| Flow | Upstream behavior | Spotiblood status | Evidence |
|---|---|---|---|
| Create playlist | create in account | **partial** | deterministic offline fixture creation verified; live create API implemented but untested |
| Edit name/description | owned playlist editing | **partial** | offline fixture edit form initially missing, fixed and manually verified; live update implemented but untested |
| Add track | add owned playlist item | **partial** | offline fixture add verified; live add implemented but untested |
| Duplicate detection | skip duplicates when adding selection | **partial** | duplicate rejection logic exists; upstream selection batch flow absent |
| Remove track | remove row | **partial** | offline fixture remove verified (including accidental genuine coordinate probe); live remove implemented but untested |
| Reorder track | move rows | **partial** | offline fixture up/down verified; live move implemented but untested; drag reorder absent |
| Playlist cover upload/choose | upstream custom/generated covers | **missing** | only downloaded/static cover rendering exists |
| Folder tree/playlist organization | upstream playlist tree/folders | **missing** | flat sidebar list only |
| Local playlist persistence across restarts | upstream caches account playlists | **partial** | offline-created fixture playlists are memory-only; live data comes from Spotify/cache paths |

## Queue

| Flow | Upstream behavior | Spotiblood status | Evidence |
|---|---|---|---|
| Queue panel | Queue/Recent tabs and detailed rows | **partial** | queue panel exists; no Recent tab and no source/context annotations |
| Add to queue | append songs | **implemented OFFLINE/fixture** | row/menu/queue actions exercised |
| Remove from queue | remove user-queued local rows when possible | **partial OFFLINE/fixture** | implemented locally during audit; Spotify Web API has no public queue-remove endpoint, so live remote mutation is honestly not claimed |
| Reorder queue | local queue reorder | **partial OFFLINE/fixture** | move up/down implemented and manually verified; no drag reorder; no public Spotify remote reorder endpoint |
| Clear queue | clear local queue | **partial OFFLINE/fixture** | implemented and visible in queue header; no public Spotify remote clear endpoint |
| Play next | insert after current | **missing** | only append exists |
| Current selection persistence | current row stays highlighted/follows device | **partial** | current fixture row highlighted; robust device-follow semantics upstream are absent |
| Queue history/previous awareness | upstream history-aware Previous highlight | **missing** | no playback history model |

## Playback and player chrome

| Flow | Upstream behavior | Spotiblood status | Evidence |
|---|---|---|---|
| Play/pause/next/previous | transport controls | **OFFLINE/fixture** | manually exercised; live Connect endpoints implemented but untested |
| Shuffle/repeat | toggle/cycle | **OFFLINE/fixture** | manually exercised fixture state |
| Seek | slider and keyboard seek | **OFFLINE/fixture** | slider exists; keyboard bindings added for both Linux Ctrl modifier representations |
| Volume/mute | slider, buttons, keyboard | **OFFLINE/fixture** | mute and volume actions exercised; upstream remote-volume reconciliation absent |
| Device transfer | choose Spotify Connect device | **implemented/untested-live** | fixture device switching manually verified; live transfer untested |
| Local playback | librespot endpoint | **implemented/untested-live/BLOCKED-live** | start/stop/sign-in gate verified; no real Premium account or protected stream used |
| Gapless/normalization/bitrate/EQ | upstream audio pipeline controls | **missing** | no decoded audio pipeline in Spotiblood; cannot be truthfully implemented from protected Connect audio |
| Autoplay | upstream playback preference | **missing** | no setting |
| Mini player | Winamp-style skinned mini player | **partial** | Spotiblood compact mini player manually exercised at multiple widths; it is not a Winamp skin renderer |
| Fullscreen/visual player | upstream fullscreen lyrics/MilkDrop surfaces | **missing/partial** | compact mini only; no fullscreen visual window |
| Player-bar visualizer | spectrum/waveform driven by audio | **partial synthetic** | deterministic local synthetic bars added during audit; no protected audio analysis and no claim of music-reactive parity |
| Synthetic/nonmusical test media | required audit boundary | **implemented** | no copyrighted music, lyrics or covers are downloaded or reconstructed; fixture uses metadata/placeholders only |

## Operating-system integration

| Flow | Upstream behavior | Spotiblood status | Evidence / dependency |
|---|---|---|---|
| Autostart | start with computer/window/tray | **partial OFFLINE** | XDG desktop entry enable/disable manually verified; no tray-start mode |
| Tray | keep playing, tray menu/icon | **missing/BLOCKED** | Blood Linux UI does not currently expose a tray/StatusNotifier API in the audited toolkit |
| Media keys / MPRIS | Linux media keys and desktop control | **missing/BLOCKED** | no MPRIS binding exists in Blood `ui`; needs a Linux D-Bus/MPRIS service integration |
| macOS menu bar/Touch Bar/notch | upstream mac integrations | **missing/not applicable** | requires real macOS frontend/host APIs |
| Windows thumbbar/media integration | upstream Windows integration | **missing/not applicable** | no Windows host validation |
| Clipboard | system clipboard integration | **implemented OFFLINE** | copy actions verified with `xclip` |
| OS keyring/credential store | protected account storage upstream | **missing** | owner-only file implemented, keyring integration absent |
| Packaging/repositories | installers, packages, updates | **partial** | local Linux desktop/install script exists; no signed repository, updater or macOS package |

## Appearance, localization and accessibility

| Flow | Upstream behavior | Spotiblood status | Evidence / dependency |
|---|---|---|---|
| Dark theme | complete dark appearance | **implemented OFFLINE** | genuine dark screenshots at 320/768/1280/1440 widths |
| Light theme/system theme/custom colors/Omarchy | full theme system upstream | **missing** | colors are hard-coded through many custom drawing helpers; no honest light screenshot exists, so none is supplied |
| Locale/translations | complete translations for supported languages | **missing** | UI strings are English-only; no i18n catalog architecture |
| Font choice/zoom | upstream font and zoom preferences | **missing** | fixed font sizing; responsive layout adapts but semantic zoom is absent |
| Accessibility labels | AccessKit/AT-SPI upstream through egui/fastframe | **partial/BLOCKED-validation** | compact/icon controls received explicit `describe_label` metadata; Blood Linux notes keep AT-SPI off by default, so no screen-reader validation is claimed |
| Focus behavior | keyboard focus across dialogs/pages | **partial** | Ctrl+L nested search-field focus bug found, fixed and verified; full focus traversal not implemented/validated |
| Responsive 320/768/1280/1920 | adaptive upstream desktop layout | **partial OFFLINE** | 320 sidebar/playback/card clipping bugs found and fixed; 768/1280 verified; fixed 1920 capture is documented in screenshots |
| Text clipping/typography | polished upstream layout | **partial** | compact row actions hide nonessential controls, explicit heights and text boxes reduce clipping; not all long Unicode strings are manually covered |

## Network services and media-source integrations

| Flow | Upstream behavior | Spotiblood status | Evidence / dependency |
|---|---|---|---|
| Spotify Web API library/search/player endpoints | broad typed API coverage | **partial implemented/untested-live** | many endpoints typed and unit-tested for JSON/wire shape; no real account calls in audit |
| Spotify Connect push/session internals | upstream session-driven updates and private playback session behavior | **missing/BLOCKED** | public Web API polling/control only; private Spotify session internals are not implemented or bypassed |
| Soloist | guided key setup, native audio route, EQ/visualizer integration | **missing/BLOCKED** | external Spotify Soloist service/key and platform audio routing are unavailable; no external account/installation was created without owner approval |
| Cast discovery/control | Google Cast speakers/groups through Spotify Connect | **missing/BLOCKED** | requires network discovery plus live Spotify Connect devices; no real devices/account used |
| Sonos behavior | volume/selection reconciliation through Connect | **missing/BLOCKED** | requires Sonos hardware/network plus live Spotify Connect account |
| Local files | playlist local files at any sample rate, metadata/unicode correctness | **partial** | recursive MP3/MP4/M4P/FLAC index, ffprobe metadata, librespot-compatible form-encoded local URIs; no real playlist-linked local playback validated |
| Cover art | downloaded real artwork and mosaics | **partial/BLOCKED-live** | download/decode/cache pipeline exists; audit used placeholders and did not fetch protected media |
| Proxy support | system/manual HTTP/SOCKS proxy with protected password | **missing** | no proxy configuration in Blood HTTP layer integration |

## Performance and reliability requirements

| Requirement | Result |
|---|---|
| Paired exact upstream/client synthetic workload, ≥15 runs | **BLOCKED** for exact pairing: upstream pinned revision does not compile on this audit image because system `libpipewire-0.3` development files are absent, and installing system packages without owner approval is prohibited. No fake pairing is claimed. |
| Spotiblood ≥15-run startup/input/RSS evidence | measured by `bench/performance.py`; raw output in `PERFORMANCE.md` after the run completes |
| 30-minute/1000+ action stress | 1000 keyboard-action stress is implemented in the harness; a full 30-minute soak is not claimed unless raw evidence says otherwise |
| 10k/50k library stress | **missing** — fixture app currently loads a small deterministic library; no honest large-library evidence yet |
| ≥25% lower CPU/RSS than upstream | **not measurable** because exact upstream binary is blocked; no claim made |

## Bottom line

Spotiblood is a real native Blood Linux implementation with a substantial offline-exercised core, but it is not full Spotifast parity and is not a BloodKit macOS application. Live Spotify sign-in, Premium playback, real playlist mutation, protected media and device integrations remain untested by design. The largest missing upstream subsystems are Soloist, true audio analysis/EQ, MilkDrop/projectM, Winamp skin rendering, command palette, multi-select/drag-and-drop, themes/translations, MPRIS/tray, OS keyring, Cast/Sonos validation, package repositories/updater and the macOS BloodKit frontend.
