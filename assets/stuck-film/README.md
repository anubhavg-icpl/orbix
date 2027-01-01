# The stuck one

![Eight moments of the film](sheet.jpg)

- **Film**: [`assets/orbix-stuck.mp4`](../orbix-stuck.mp4), 1920x1080, 60 fps, 17.95 s (1077 frames), H.264, silent.
- **Engine**: [`lefinehq/nakkash`](https://github.com/lefinehq/nakkash) 1.3.0.
- **Scene**: [`orbix-stuck.json`](orbix-stuck.json), one layer a line, editable by hand.
- **Generator**: [`build_scene.ts`](build_scene.ts), written with `@nakkash/sdk` 1.3.0 for Bun.

## The story

One of your agents went quiet. 40 minutes ago. Which one? Orbix knows. Say yes. Back to work.

| Time | What happens | In the code |
|---|---|---|
| 0.0–2.1 s | An agent works, then stops at a question: `save this change? (y/n)` | `T.quiet` |
| 2.1–3.7 s | Nobody answers. The room goes dark around it, twice | `T.near` |
| 3.7–6.1 s | From afar it looks like all the others | `T.far`, `T.which` |
| 6.1–8.9 s | The lights go out and a drop of the mark finds it | `T.drop`, `T.hit`, `T.lit` |
| 8.9–11.1 s | The approvals inbox, with the one that is blocked | `T.ask` |
| 11.1–12.7 s | `y` | `T.key`, `T.press` |
| 12.7–14.7 s | The light spreads back from it | `T.free`, `T.work` |
| 14.7–17.95 s | The mark, the name, the promise | `T.end` |

## Change it

The times of the whole film are in `T`, the camera's path is in `moves`, and the captions are the `say(...)` lines.

```bash
cd assets/stuck-film
bun run build_scene.ts                   # writes orbix-stuck.json; bun fetches the SDK by itself
nakkash fonts fetch orbix-stuck.json     # locks and downloads Geist and JetBrains Mono

# a few frames first
nakkash render orbix-stuck.json --sheet /tmp/sheet.png --frames 172,300,443,620,735,1060 --columns 3

# the film
nakkash render orbix-stuck.json --dither --video-quality master -o /tmp/orbix-stuck.mp4
ffmpeg -i /tmp/orbix-stuck.mp4 -an -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -movflags +faststart ../orbix-stuck.mp4
```

The full render takes about ten minutes on a laptop: the crowd is motion blurred while the camera flies. On Linux, write a `.mov` in the first step.

For small edits, change `orbix-stuck.json` itself and render. If a caption gets new words, run [`measure.py`](measure.py) first: it writes where each letter stands to `metrics.json`.

## What is real and what is not

- The inbox follows `src/client/shell/approvals_render.rs`: the title, the selected row opened over its dialog, and the start of the key legend. It is narrower than the real one.
- The logs, the session names and the 40 minutes are made up for the film.

## Credits

- **Mark**: the outlines of [`assets/logo.svg`](../logo.svg).
- **Type**: Geist and JetBrains Mono, both SIL OFL 1.1, from Google Fonts.
- **Images**: the terminal, the key and the splash in `images/` were generated for this film with FLUX.2 [pro], then cut out with a script. All text on them is drawn by nakkash.
