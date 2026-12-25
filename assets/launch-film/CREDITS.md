# Orbix Launch Film — Production Notes & Credits

- **Deliverable**: `assets/orbix-launch.mp4` (`1920x1080`, `60 fps`, progressive H.264 `yuv420p`, limited Rec.709 `bt709`, 48 kHz stereo AAC mastered to `-14.5 LUFS` integrated / `< -1.0 dBTP`).
- **Duration**: `22.0 seconds` (`1320 frames` at `120 BPM`).
- **Source**: `assets/launch-film/build_film.py` and `assets/launch-film/edit.json`.

## Rebuild Commands

From the repository root, using Python 3.12+ with `numpy`, `scipy`, `skia-python`, `uharfbuzz`, `opencv-python-headless`, `pillow`, and `ffmpeg` (`libx264` + `aac`):

```bash
uv venv .local/cinetic-venv
uv pip install --python .local/cinetic-venv/bin/python numpy scipy skia-python uharfbuzz opencv-python-headless pillow
.local/cinetic-venv/bin/python assets/launch-film/build_film.py
```

## Typography & Assets

- **Editorial Sans**: `Geist` (`orbix-app/assets/fonts/Geist.ttf`, SIL Open Font License 1.1) — Orbix's bundled UI typeface.
- **Terminal Monospace**: `JetBrains Mono` (`orbix-app/assets/fonts/JetBrainsMono-Variable.ttf`, SIL Open Font License 1.1) — Orbix's bundled terminal typeface.
- **Brand Mark**: Orbix Bloodhound Red emblem (`assets/logo.svg`, Apache-2.0).

## Score & Sound Design

- **Music & Foley**: 100% original procedural 48 kHz stereo synthesis generated deterministically inside `assets/launch-film/build_film.py` (dark D-minor heartbeat sub-bass, filtered analog pads, rhythmic pulse, and physical liquid-droplet / relay foley cues). No third-party copyrighted audio samples are used.

## Reconstruction & Visualization Notice

- The liquid-blood opening strike, animated droplets, and arterial ink-transfer effects are stylized motion-design visualizations of Orbix's Bloodhound Red brand identity.
- The workspace frames are measured reconstructions of Orbix's Bloodhound Red multi-agent interface (`orbix` TUI and `orbix-app`) populated with synthetic example coding-agent output (`claude-code`, `codex`, `opencode`, `cursor`) so no private accounts, tokens, or personal files appear on screen.
