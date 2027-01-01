"""Writes metrics.json: where each letter of the film's lines starts, in ems, kerning included.

Needed only when a caption changes. Measure the file the scene is drawn with, Google Fonts' `Geist[wght].ttf`
(ofl/geist, the one orbix-stuck.fonts.lock names), not another release of Geist:

    uv run --with uharfbuzz python assets/stuck-film/measure.py path/to/Geist[wght].ttf
"""

import json
import sys
from pathlib import Path

import uharfbuzz as hb

HERE = Path(__file__).parent
LINES = [
    "one of your agents", "went quiet.", "40 minutes ago.", "which one?", "orbix knows.",
    "say yes.", "back to work.", "orbix", "never hunt for the stuck one.",
]


def starts(face: hb.Face, weight: int, line: str) -> list[float]:
    font = hb.Font(face)
    font.set_variations({"wght": weight})
    buffer = hb.Buffer()
    buffer.add_str(line)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, {"liga": False})
    x, out = 0, []
    for glyph in buffer.glyph_positions:
        out.append(round(x / face.upem, 5))
        x += glyph.x_advance
    return [*out, round(x / face.upem, 5)]


if __name__ == "__main__":
    face = hb.Face(hb.Blob.from_file_path(sys.argv[1]))
    metrics = {name: {line: starts(face, weight, line) for line in LINES} for name, weight in (("SemiBold", 600), ("Medium", 500))}
    (HERE / "metrics.json").write_text(json.dumps(metrics, separators=(",", ":")) + "\n")
