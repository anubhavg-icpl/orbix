# Orbix v1.0.0 — Nakkash Motion Video

- **Deliverable**: [`assets/orbix-motion.mp4`](../orbix-motion.mp4) (`1920x1080`, `30 fps`, `24.0s` / `720 frames`, H.264 + 48 kHz stereo AAC `+faststart`).
- **Engine**: [`lefinehq/nakkash`](https://github.com/lefinehq/nakkash) `v1.1.0` (32-bit float compositing, ordered dithering, true shutter motion blur, numeric `nakkash check` verification).
- **Editable Scene**: [`assets/motion-film/orbix-motion.json`](orbix-motion.json) (8 named beat compositions covering the full Orbix v1.0.0 monorepo).
- **Parametric Generator**: [`assets/motion-film/build_scene.ts`](build_scene.ts) (authored with `@nakkash/sdk` for Bun).
- **Original Soundtrack**: [`assets/motion-film/score.ogg`](score.ogg), generated deterministically by [`assets/motion-film/synth_score.py`](synth_score.py) (48 kHz stereo dark D-minor procedural synthesis, zero third-party copyrighted audio) and mixed natively by `nakkash`.

## Beat Sheet (`720f @ 30 fps`)

| Beat Label | Frames | Time | Subject |
|---|---|---|---|
| `b1_open` | `0f–90f` | `0.0s–3.0s` | Bloodhound Red ignition, vector orbital ring, dripping mark (`assets/logo.png`), `ORBIX v1.0.0` |
| `b2_tui` | `90f–186f` | `3.0s–6.2s` | `orbix` persistent multiplexer (`libghostty-vt`), BSP splits, Agent State Authority & instant blocker jump |
| `b3_app` | `186f–282f` | `6.2s–9.4s` | `orbix-app` + `orbix-shell` native Linux GPUI desktop, QuickJS JIT mods, `.blood` syntax, Bloodhound Win98 |
| `b4_core` | `282f–372f` | `9.4s–12.4s` | `orbix-core` (`oc 1.0.0`) SSH & Iroh TLS relay mesh across static `linux-x86_64` & `linux-aarch64` |
| `b5_verify` | `372f–474f` | `12.4s–15.8s` | `blood/orbix-verify` exhaustive BFS proofs (`72`/`714` states PROVED, `16.98:1` WCAG) & `plugins/orbix-blood` |
| `b6_blood` | `474f–576f` | `15.8s–19.2s` | Blood SIMD suite (`orbix-kernels` `19.8 GB/s`, `orbix-tools` `655 MB/s`, `orbix-client`, `9,676 B` WASM) |
| `b7_release` | `576f–648f` | `19.2s–21.6s` | All 15 verified Linux (`x86_64` + `aarch64`) & WebAssembly `v1.0.0` release artifacts |
| `b8_end` | `648f–720f` | `21.6s–24.0s` | End card (`ORBIX v1.0.0`, `github.com/anubhavg-icpl/orbix`, `sh install.sh`, `anubhavg-icpl`) |

## Edit One Line & Re-Render

Install [`nakkash`](https://github.com/lefinehq/nakkash) (`v1.1.0+`), fetch the H.264 codec on Linux (`nakkash codecs fetch`), then edit [`orbix-motion.json`](orbix-motion.json) directly (or regenerate it with [`build_scene.ts`](build_scene.ts)) and render:

```bash
# 1. Verify all 552 numeric layout, timing, contrast, easing, and hold checks
nakkash check assets/motion-film/orbix-motion.json

# 2. Preview a contact sheet across all 8 beats
nakkash render assets/motion-film/orbix-motion.json --sheet .local/sheet.png --columns 3 --tile-width 640

# 3. Render float-precision master video + 48 kHz audio
# On macOS (native AudioToolbox AAC):
nakkash render assets/motion-film/orbix-motion.json --quality precise --dither --video-quality web --out assets/orbix-motion.mp4

# On Linux (nakkash renders H.264 + 48 kHz PCM .mov; faststart-mux AAC without re-encoding video):
nakkash render assets/motion-film/orbix-motion.json --quality precise --dither --video-quality web --out .local/orbix-motion.mov
ffmpeg -y -i .local/orbix-motion.mov -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart assets/orbix-motion.mp4
```

To rebuild the procedural soundtrack:

```bash
python3 assets/motion-film/synth_score.py
```
