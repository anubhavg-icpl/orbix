# Blood (`anomalyco/blood`) Integration for Orbix

This directory houses Orbix's [Blood](https://github.com/anomalyco/blood) (`v0.0.23`) companion packages and documents every concrete use case for pairing Blood with Orbix's Rust terminal runtime and desktop app.

## Use-Case Matrix

### Tier 1 — Active, Production-Safe Use Cases (Implemented Today)

| # | Use Case | Location | Why Blood Fits |
|---|---|---|---|
| 1 | **Formal State-Machine Verification & Shrinking Property Tests** | `blood/orbix-verify/` | Exhaustively explores Orbix's Agent State Authority (hook vs. screen detection precedence, sub-agent blocker retention, detach/reattach preservation) and Workspace/Tab/Pane/Popup focus invariants, plus fail-first mutation gates and randomized palette contrast/OSC parsing tests — compiled cleanly with `blood test`, `blood check`, and `blood lint`. |
| 2 | **Native Zero-GC Orbix Workflow Plugin** | `plugins/orbix-blood/` | Orbix plugins are language-agnostic executables driven via `orbix-plugin.toml` and `$ORBIX_BIN_PATH`. `orbix.blood` compiles to a native binary with `@derive(std.Json)` agent triage, Bloodhound-Red ANSI popup dashboard (`pulse`), blocked-agent focus jump, fast byte log scanning, and deterministic `provide { std.sys.MemFs }` tests. |
| 3 | **First-Class Blood Language & Tooling UX in `orbix-app`** | `orbix-app/defaults/icons/blood.svg`, `orbix-app/defaults/programs.json`, `orbix-app/defaults/mods/files/main.js` | Native crimson droplet icon and tile recognition for `blood`, `blood-dev`, `blood-lsp`, `bgrep`, `bfd`, and `bjq`, plus `.blood` source syntax highlighting in the Files preview panel. |
| 4 | **High-Speed Companion CLI Tools (`bgrep`, `bfd`, `bjq`)** | `plugins/orbix-blood/` & dev workflows | Leverages Blood's fast log regex search (`bgrep`, 2.37x faster than ripgrep on 50 MB logs) and structured JSON processing (`bjq`) when installed, with native Blood fallback. |

### Tier 2 — Experimental / Future Use Cases (Gated on Blood 1.0 & Audited Crypto)

| # | Use Case | Target Surface | Precondition Before Adoption |
|---|---|---|---|
| 5 | **C-ABI Leaf Hot-Path Kernels (`@repr(C)` FFI)** | `std.simd.u8x32` VT pre-scanner, `pkg/fuzzy` palette ranking, `pkg/diff` | Stable Blood cross-compilation across all 5 Orbix release targets (`linux-x86_64`, `linux-aarch64`, `macos-x86_64`, `macos-aarch64`, `windows-x86_64`). |
| 6 | **Compact WebAssembly Docs & Previews (`--target wasm32`)** | Interactive terminal replay & Bloodhound shader demos on Orbix docs | Stable `wasm32` toolchain & docs site build integration (25-27% smaller gzipped WASM than Rust). |
| 7 | **Standalone Blood GPU / TUI Companion Clients** | `pkg/ui`, `pkg/tui`, `pkg/vt`, `pkg/motion` over Orbix JSON socket API | Post-1.0 Blood UI API stability. |
| 8 | **Explicit Non-Use-Case Today (Safety Boundary)** | `orbix-core` SSH/TLS transport, auth, and daemon persistence | Blood's own pre-alpha notice states crypto/TLS are unaudited and pre-1.0 has breaking changes and ownership-checker gaps. Keep security-critical daemon & release paths in Rust. |

## Running Verification & Lints

Install Blood `v0.0.23` (`https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh`), then run:

```bash
export PATH="$HOME/.blood/bin:$PATH"

# Formal state-machine verification & property tests
(cd blood/orbix-verify && blood test && blood check && blood lint)

# Native Blood Orbix plugin
(cd plugins/orbix-blood && blood test && blood check && blood lint && blood build)
```
