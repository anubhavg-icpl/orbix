# `orbix-wasm` — Ultra-Compact Blood WebAssembly Module

Pure scalar `wasm32-unknown-unknown` `cdylib` compiled directly from [Blood](https://github.com/anomalyco/blood) `std` (zero external dependencies, zero heap allocations, zero WASI/host imports).

## Exported WebAssembly ABI

Every `@export` takes and returns plain `u32` values (mask with `>>> 0` in JS/TS for unsigned values):

| Export | Signature | Description |
|---|---|---|
| `orbix_wasm_drip_offset` | `(col, tick, width, height) -> u32` | Deterministic Bloodhound meniscus + 5-stream viscous drip vertical extent (`<= height`, safe for `0` dimensions). |
| `orbix_wasm_pixel_abgr` | `(x, y, tick, width, height) -> u32` | Little-endian `0xAABBGGRR` opaque pixel for Canvas `Uint32Array`: `#100407` obsidian backdrop, fractured arterial-crimson orbital ring (`#d90429` / `#ff1a2d`), animated viscous drips, and wet specular meniscus highlights. |
| `orbix_wasm_resolve_agent_state` | `(hook_state, screen_state, blocked_children) -> u32` | Orbix Agent State Authority contract (`hook`: `0=none, 1=idle, 2=working, 3=blocked`; `screen`: `0=none, 1=idle, 2=working`; returns `0=idle, 1=working, 2=blocked`). |
| `orbix_wasm_contrast_milli` | `(fg_rgb, bg_rgb) -> u32` | Exact WCAG 2.1 relative luminance integer LUT + contrast ratio × 1000 (e.g. `0xf7e8eb` vs `0x100407` -> `16976`). |

## Build & Verify

```sh
export PATH="$HOME/.blood/bin:$HOME/.bun/bin:$PATH"

# Native Blood tests, type/ownership check, and lints
blood test
blood check
blood lint

# Build release wasm32-unknown-unknown cdylib into dist/orbix_bloodhound.wasm
sh build.sh

# Run Bun WebAssembly integration tests against dist/orbix_bloodhound.wasm
bun test wasm.test.ts
```

## Interactive Playground

Serve this directory over HTTP and open `demo.html`:

```sh
python3 -m http.server 8080
# then open http://localhost:8080/demo.html
```
