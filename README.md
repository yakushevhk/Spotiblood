# Spotiblood

Spotiblood is a native Spotify desktop client written in [Blood](https://blood-lang.org/). It reimplements the core Spotifast product idea without a browser engine: library browsing, search, playback control, Spotify Connect, local playback, playlist editing, podcasts, lyrics, cover art, a compact player and local audio files in one GPU-rendered desktop application.

Playback requires Spotify Premium. Browsing and search can work without playback, but Spotify does not allow third-party clients to stream music for free accounts.

## Features

- Spotify sign-in with Authorization Code + PKCE and the loopback redirect `http://127.0.0.1:8989/login`
- Persistent token restoration and refresh, with atomic owner-only session writes
- Home, Search, Library, playlist, album, artist, podcast, lyrics, devices and settings pages
- Saved tracks, albums, artists, shows, playlists, top tracks and recently played tracks
- Catalogue search across tracks, albums, artists, podcast shows and episodes
- Playback, pause, previous/next, shuffle, repeat, seek, volume, mute and device transfer through Spotify Connect
- Optional local playback endpoint through `librespot`, including Spotify-controlled playback on this computer
- Recursive local audio indexing for MP3, MP4, M4P and FLAC files, using ffprobe metadata and librespot-compatible local URIs
- Owned playlist creation, detail editing, item addition with duplicate detection, removal and reordering
- Album saving, artist following and show saving
- Queue display and add-to-queue actions
- Track action menus from rows or right-click, including copy title, artists and Spotify link
- LRCLIB lyrics with exact lookup, search fallback, synced-line highlighting and persistent cache fallback
- Downloaded, decoded and GPU-uploaded cover art
- Compact mini-player mode with transport, seek, volume and queue actions
- Keyboard shortcuts for playback, search focus, seeking and volume
- XDG autostart integration and image/lyrics cache storage controls

## Requirements

Linux development currently needs:

- Blood 0.0.28 (`blood toolchain install 0.0.28`)
- a Vulkan-capable graphics stack (tested with Mesa)
- `clang` compatible with the installed Blood toolchain
- `librespot` for playback on this computer
- `ffprobe` (normally installed with FFmpeg) for local-file metadata
- Spotify Premium for playback

The application uses Blood's native `ui` package, not BloodKit. BloodKit is currently a direct-to-Metal macOS/iOS foundation, while this repository is being developed and verified on Linux.

## Build and run

```sh
export PATH="$HOME/.blood/bin:$PATH"
export BLOOD_CC=clang-19
blood build -o build/spotiblood
./build/spotiblood
```

If `clang-19` is not the compiler your Blood installation uses, omit `BLOOD_CC` or set it to the documented compiler for that toolchain.

## Spotify setup

1. Open the [Spotify developer dashboard](https://developer.spotify.com/dashboard) and create an app.
2. Add exactly `http://127.0.0.1:8989/login` as a redirect URI and enable Web API.
3. Copy the 32-character client ID.
4. Open Spotiblood → Settings, paste the client ID and choose **Connect Spotify**.
5. Approve access in the browser and return to the app.
6. To play on this computer, install `librespot`, open Settings → Local playback and choose **Start local player**. The computer appears as a Spotify Connect device named **Spotiblood**.

Library access and playback use the same authenticated Spotify session in this implementation. Session files are written atomically with owner-only creation permissions under the XDG config directory. They are not yet stored in the operating-system keyring.

## Controls

| Shortcut | Action |
|---|---|
| Space | Play or pause |
| Ctrl+Left / Ctrl+Right | Previous or next |
| Ctrl+Shift+Left / Ctrl+Shift+Right | Seek backward or forward |
| Ctrl+Up / Ctrl+Down | Volume up or down |
| Ctrl+L | Open Search and focus the field |
| Ctrl+M | Toggle the compact mini player |

## Development verification

```sh
export PATH="$HOME/.blood/bin:$PATH"
export BLOOD_CC=clang-19
blood check
blood lint .
blood test
blood build -o build/spotiblood
```

The test suite covers Spotify JSON conversion, request wire shapes, playlist editing bodies, podcast conversion, lyrics parsing and caching invariants, local URI encoding, queue behavior and artist liked-song matching.

## Architecture

- `model.blood` — portable library, playback, lyrics and device models
- `auth.blood` — PKCE, token persistence, loopback OAuth and settings
- `api.blood` — typed Spotify Web API and LRCLIB requests
- `covers.blood` — cover-art and lyrics cache paths and downloads
- `worker.blood` — background OAuth, API, playback, local-index and command worker
- `app.blood` — retained native interface and interaction state
- `main.blood` — service wiring, worker lifetime and window startup

The interface and network worker communicate through a copyable hot-box handle rather than sharing linear state directly. Network and filesystem work stays outside frame drawing, while the UI applies optimistic playback updates and reconciles them with worker snapshots.

## Current boundaries

Spotiblood is an independent rewrite, not a feature-complete clone of every mature Spotifast subsystem. The following upstream areas are absent or partial: Soloist integration, MilkDrop/projectM visualizers, Winamp skin rendering, true operating-system tray integration, media-key/MPRIS integration, full themes and translations, Cast/Sonos discovery, Spotify-provided lyrics, pre-save countdowns, complete local queue mutation and native package repositories. DRM is not bypassed; playback depends on Spotify-supported librespot behavior and a Premium account.

The implementation is pre-alpha like Blood itself. Expect upstream language and UI breaking changes before Blood 1.0.

## License

MIT. See [LICENSE](LICENSE).
