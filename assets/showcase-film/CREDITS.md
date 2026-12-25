# Orbix v1.0.0 — Cinetic Studio v3 Desktop, Mesh & Blood Showcase Credits

- **Deliverable**: [`assets/orbix-blood-showcase.mp4`](../orbix-blood-showcase.mp4) (`1920x1080`, `60 fps`, progressive Rec.709 `bt709` H.264 `yuv420p`, 48 kHz stereo AAC mastered to `-14.5 LUFS` integrated / `< -1.0 dBTP`).
- **Duration**: `20.0 seconds` (`1200 frames` at `124 BPM`).
- **Source**: [`assets/showcase-film/build_showcase.py`](build_showcase.py) and [`assets/showcase-film/edit.json`](edit.json).
- **Engine**: [`Leonxlnx/cinetic`](https://github.com/Leonxlnx/cinetic) (`cinetic-studio` v3 — `fx.py`, `kinetic.py`, `lettering.py`, `stage.py`, `tempo.py`, `review.py`).

## Rebuild & Verify

```bash
.local/cinetic-venv/bin/python assets/showcase-film/build_showcase.py
.local/cinetic-venv/bin/python ~/.gemini/config/skills/cinetic-studio/scripts/tempo.py assets/orbix-blood-showcase.mp4 --tail 1.4 --out .local/cinetic-showcase-pace.json
.local/cinetic-venv/bin/python ~/.gemini/config/skills/cinetic-studio/scripts/review.py --web --strict-cadence --fps 60 --seconds 20 --size 1920x1080 --out .local/cinetic-showcase-review assets/orbix-blood-showcase.mp4
```

## Typography, Imagery & Sound

- **Editorial Sans**: `Geist` (`orbix-app/assets/fonts/Geist.ttf`, SIL OFL 1.1).
- **Terminal Mono**: `JetBrains Mono` (`orbix-app/assets/fonts/JetBrainsMono-Variable.ttf`, SIL OFL 1.1).
- **Score & Foley**: 100% original procedural 48 kHz stereo synthesis in `build_showcase.py` (124 BPM C-minor modular synth pulse + frame-aligned foley cues mastered via `stage.finish`, distinct timbre and tempo from the 132 BPM D-minor hero intro). Zero third-party copyrighted audio samples.
- **Data Accuracy**: Every showcased metric (`269/269` mod tests, `12/12` `oc` tests, `72` + `714` BFS states PROVED, `19.8 GB/s` `orbix-kernels`, `655 MB/s` `orbix-tools`, `9,676 B` `orbix_bloodhound.wasm`, 15 Linux/WASM release artifacts) reflects verified local builds and tests.
