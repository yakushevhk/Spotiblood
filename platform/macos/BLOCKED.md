# macOS BloodKit frontend — honestly blocked

No macOS Spotiblood frontend is shipped in this revision.

## Exact blocker

BloodKit is a direct-to-Metal macOS/iOS foundation requiring an Apple Silicon Mac with macOS 15 or later, Xcode Command Line Tools, Blood 0.0.28 and a real Metal/OpenGL-free rendering environment. The audit machine is Linux and runs the Blood `ui` X11 host. The session owner explicitly prohibited subagents and prohibited using the user's Mac without permission. No authorized standalone macOS runner is available to this session.

Therefore there is no truthful way here to compile, run, inspect, screenshot, measure, sign, notarize or package a macOS BloodKit frontend. Linux X11 output is not evidence of macOS Metal behavior and is never presented as such in this repository.

## Isolation contract

The portable code that a future macOS frontend may reuse is deliberately outside the Linux view layer:

- `model.blood` — platform-neutral domain models and synthetic fixture data
- `auth.blood` — PKCE/state/token persistence logic, subject to replacing XDG paths/keyring behavior with macOS-appropriate storage
- `api.blood` — typed Spotify/LRCLIB request and response conversion
- `worker.blood` — background command/API orchestration, subject to macOS process and audio integration review
- `covers.blood` — cache/download logic, subject to macOS cache-location review
- `media.blood` — deterministic synthetic test-tone/normalization/band/crossfade primitives
- `i18n.blood` — central interface catalog, subject to gettext/plural-engine expansion

The Linux-only frontend is `app.blood`; macOS code must not imitate it through X11, Electron, WebView or a Rust GUI fallback. A real implementation should create a separate BloodKit/Metal view layer, then be built and validated on an authorized Mac before any packaging claim is made.

## Required acceptance evidence before unblocking

1. `blood check`, lint and tests on macOS with the exact pinned toolchain.
2. A native Metal window drawn through BloodKit, not Blood Linux `ui`.
3. Genuine screenshots of Home, Search, Library, player, settings, light/dark appearance and multiple window sizes on the Mac.
4. Input, resize, occlusion, minimize/restore and quit behavior validated on the Mac.
5. A signed local `.app` bundle smoke-tested from `Contents/MacOS/...`.
6. No protected media, real Spotify credentials or copyrighted lyrics in fixture validation.
