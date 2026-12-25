# Blood (`anomalyco/blood`) Integration for Orbix

This directory houses Orbix's [Blood](https://github.com/anomalyco/blood) (`v0.0.23`) companion packages and documents every use case for pairing Blood with Orbix's Rust terminal runtime and desktop app.

## Use-Case Matrix

### Active & Shipped Use Cases (#1–#7)

| # | Use Case | Location | What It Ships |
|---|---|---|---|
| 1 | **Formal State-Machine Verification & Shrinking Property Tests** | `blood/orbix-verify/` | Exhaustive BFS state-space proofs for Orbix's Agent State Authority (72 states, 546 transitions) and Workspace/Tab/Pane/Popup focus invariants (714 states, 4,998 transitions), fail-first mutation gates, and shrinking `std.Tape` property tests for Bloodhound palette contrast and OSC/scanner parity. |
| 2 | **Native Zero-GC Orbix Workflow Plugin (`orbix.blood`)** | `plugins/orbix-blood/` | Manifest-driven Orbix plugin (`orbix-plugin.toml`) with `@derive(std.Json)` agent triage, Bloodhound-Red ANSI popup dashboard (`pulse`), blocked-agent focus jump (`focus-blocked`), fast log scanner (`scan-logs`), `worktree.created` event journaling, and `provide { std.sys.MemFs }` tests. |
| 3 | **First-Class Blood Language & Tooling UX in `orbix-app`** | `orbix-app/defaults/icons/blood.svg`, `orbix-app/defaults/programs.json`, `orbix-app/defaults/mods/files/main.js` | Native Bloodhound crimson droplet icon and tile recognition for `blood`, `blood-dev`, `blood-lsp`, `bgrep`, `bfd`, and `bjq`, plus `.blood` source syntax highlighting in the Files preview panel. |
| 4 | **High-Speed SIMD Companion CLI Suite (`orbix-tools`)** | `blood/orbix-tools/` | Standalone zero-GC Blood CLI providing SIMD-accelerated `grep` (`std.simd.u8x32`), Orbix JSON query/projection (`jq`), and deterministic workspace file finder (`find`) with Bloodhound-Red truecolor ANSI and JSON outputs plus `blood bench` benchmarks. |
| 5 | **C-ABI Hot-Path Kernels (`@export` / `--emit cdylib` / `--emit staticlib`)** | `blood/orbix-kernels/` | Zero-allocation C-ABI leaf kernels (`orbix_vt_prescan` SIMD VT escape pre-scanner, `orbix_fuzzy_score` palette matcher, `orbix_snapshot_changed_lines` diff counter, `orbix_wcag_contrast_milli`), auto-generated C11 header (`build/orbix_kernels.h`), `blood bench`, `@budget(max_heap_allocs: 0)` proofs, and live Python `ctypes` FFI verification (`verify_ffi.py`). |
| 6 | **Ultra-Compact WebAssembly Module (`--target wasm32-unknown-unknown`)** | `blood/orbix-wasm/` | Compact Blood-compiled WebAssembly module (`dist/orbix_bloodhound.wasm`) exporting Bloodhound meniscus drip shaders, packed ABGR orbital ring rendering, Agent State Authority evaluation, and WCAG contrast checking — complete with interactive HTML5 Canvas playground (`demo.html`) and Bun `WebAssembly.instantiate` test suite (`wasm.test.ts`). |
| 7 | **Standalone Blood Terminal Companion Client (`orbix-client`)** | `blood/orbix-client/` | Standalone native Blood terminal client speaking Orbix's CLI JSON contract (`$ORBIX_BIN_PATH` or `--snapshot FILE`) with a Bloodhound-Red ANSI session HUD (`dashboard`), Markdown incident/handoff reports (`report`), and direct blocker focusing (`next-blocked`). |

### Explicit Safety Boundary (#8)

| # | Surface | Policy |
|---|---|---|
| 8 | **`orbix-core` SSH/TLS Transport, Auth, & Core Daemon Persistence** | Kept in Rust. Blood's pre-alpha notice explicitly states its cryptography and TLS implementations are unaudited and pre-1.0 has breaking changes. |

## Running Verification, Lints, Benchmarks, FFI, & WASM Tests

Install Blood `v0.0.23` (`https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh`), then run:

```bash
export PATH="$HOME/.blood/bin:$HOME/.bun/bin:$PATH"

# 1. Formal state-machine verification & property tests
(cd blood/orbix-verify && blood test && blood check && blood lint && blood run)

# 2. Native Blood Orbix workflow plugin
(cd plugins/orbix-blood && blood test && blood check && blood lint && sh run.sh --build-only)

# 4. High-speed SIMD companion CLI suite (grep, jq, find)
(cd blood/orbix-tools && blood test && blood check && blood lint && blood bench && mkdir -p build && blood build --release -o build/orbix-tools)

# 5. C-ABI hot-path kernels + live Python ctypes FFI check
(cd blood/orbix-kernels && blood test && blood check && blood lint && blood bench && sh build.sh && python3 verify_ffi.py)

# 6. Compact WebAssembly module + Bun WebAssembly test suite
(cd blood/orbix-wasm && blood test && blood check && blood lint && sh build.sh && bun test wasm.test.ts)

# 7. Standalone Blood terminal companion client
(cd blood/orbix-client && blood test && blood check && blood lint && mkdir -p build && blood build --release -o build/orbix-client)
```
