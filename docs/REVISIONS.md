# Revision and platform audit basis

Audit baseline requested by the owner:

| Item | Exact pin |
|---|---|
| Spotiblood parity/render baseline | `98be8f16eb0977f689b8bbad723973c7247c6602` (implementation `7881827cae4cd662bad5496383cfa147410c154c`; earlier baselines `f1ad9ac38e6ba80be9c46a3274ce0e27b1a5a54e` and `c387c99603410217930f476cc27124a59b846cb4`) |
| Upstream Spotifast | `2463f0208de7d80ff35203d95e1f795bebedb42a` (`main`, 2026-12-25, verified against `github.com/crmne/spotifast.git`) |
| Upstream license | MIT License, copyright Carmine Paolino, as recorded in `LICENSE` at the pinned upstream revision; exact text retained in `docs/UPSTREAM-SPOTIFAST-LICENSE` |
| BloodKit reference | `b63ff8e7536f5fb9e09ff30ab15d6a7a7e81bab9` (`Migrate to Blood 0.0.28`) |
| Blood toolchain used here | `blood 0.0.28 (#de7e0ab5, store vintage #b6a0044a)` |

## Platform boundary

Spotiblood's audited Linux application uses Blood's portable/native `ui` package through the Linux X11 host. It is not BloodKit. BloodKit is a separate direct-to-Metal macOS/iOS foundation and cannot be truthfully executed or validated by an X11 Linux run.

This audit machine is Linux (`x86_64` Ubuntu). No macOS runner, Xcode installation, Metal device, or authorized user-controlled Mac is available inside this session. Because the owner explicitly prohibited running the user's Mac without permission and prohibited subagents, no macOS child machine was started. Therefore a macOS BloodKit/Metal frontend is treated as a separate isolated platform work item and marked BLOCKED for execution/packaging validation rather than falsely marked implemented. Portable Blood code that does not depend on Linux UI remains in the core modules and is identified in the architecture documentation.

No Electron, WebView, Rust GUI fallback, real Spotify account, protected media, copyrighted lyrics, protected upstream artwork/screenshot pixels, or DRM bypass is used in this audit. Upstream source/constants/license are used, but upstream public screenshot assets containing real musical imagery are intentionally not copied into current evidence.
