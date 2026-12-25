# Orbix v1.0.0 — Cinetic Studio v3 Hero Intro Credits & Rebuild Notes

- **Deliverable**: [`assets/orbix-intro.mp4`](../orbix-intro.mp4) (`1920x1080`, `60 fps`, progressive Rec.709 `bt709` H.264 `yuv420p`, 48 kHz stereo AAC mastered to `-14.5 LUFS` integrated / `< -1.0 dBTP`).
- **Duration**: `14.0 seconds` (`840 frames` at `132 BPM`).
- **Source**: [`assets/intro-film/build_intro.py`](build_intro.py) and [`assets/intro-film/edit.json`](edit.json).
- **Engine**: [`Leonxlnx/cinetic`](https://github.com/Leonxlnx/cinetic) (`cinetic-studio` v3 — `fx.py`, `kinetic.py`, `lettering.py`, `stage.py`, `tempo.py`, `review.py`).

## Rebuild & Verify

```bash
.local/cinetic-venv/bin/python assets/intro-film/build_intro.py
.local/cinetic-venv/bin/python ~/.gemini/config/skills/cinetic-studio/scripts/tempo.py assets/orbix-intro.mp4 --tail 1.5 --out .local/cinetic-intro-pace.json
.local/cinetic-venv/bin/python ~/.gemini/config/skills/cinetic-studio/scripts/review.py --web --strict-cadence --fps 60 --seconds 14 --size 1920x1080 --out .local/cinetic-intro-review assets/orbix-intro.mp4
```

## Typography, Imagery & Sound

- **Editorial Sans**: `Geist` (`orbix-app/assets/fonts/Geist.ttf`, SIL OFL 1.1).
- **Terminal Mono**: `JetBrains Mono` (`orbix-app/assets/fonts/JetBrainsMono-Variable.ttf`, SIL OFL 1.1).
- **Brand Mark**: Orbix Bloodhound Red orbital ring & dripping emblem (`assets/logo.svg`, Apache-2.0).
- **Score & Foley**: 100% original procedural 48 kHz stereo synthesis in `build_intro.py` (132 BPM dark D-minor pulse + frame-aligned physical droplet/seam/band/transfer cues mastered via `stage.finish`). Zero third-party copyrighted audio samples.
- **UI Reconstructions**: Product surface tiles and metrics reflect real Orbix v1.0.0 capabilities and verified benchmarks (`19.8 GB/s` SIMD `vt_prescan`, `72` + `714` BFS states PROVED, `9,676 B` WASM, `16.98:1` WCAG contrast) with safe synthetic example agent names.
