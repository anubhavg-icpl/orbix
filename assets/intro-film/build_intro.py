#!/usr/bin/env python3
"""Orbix v1.0.0 Bloodhound Red Hero Intro (1920x1080 @ 60 fps, 14.0 s).

Directed and built with Cinetic Studio v3 (`fx`, `kinetic`, `lettering`, `stage`).
Exercises all eight Cinetic v3 compositing operations:
  - kinetic.alternates + kinetic.roll (shared-baseline 60fps verb exchange)
  - fx.spill (linear-light crimson contact illumination)
  - fx.split (optical-center seam tear)
  - fx.stamp (dual-depth passing product tiles with velocity shutter blur)
  - fx.Front.from_mask (advancing blood matte expanding from BLOCKED contour)
  - fx.rack (local focus pull on verdict badge)
  - fx.bands (staggered horizontal band cut into 3x3 moving release wall)
  - fx.coarse_cut (resolution collapse onto crimson core)
  - fx.Transfer (5,200 arterial ink droplets condensing into the dripping Orbix mark)
"""

from __future__ import annotations

import math
import os
import sys
import threading
import wave
from pathlib import Path

import cv2 as cv
import numpy as np
import skia as sk

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILL_SCRIPTS = Path("/home/anubhavg/.gemini/config/skills/cinetic-studio/scripts")
if not SKILL_SCRIPTS.exists():
    SKILL_SCRIPTS = Path.home() / ".agents/skills/cinetic-studio/scripts"
sys.path.insert(0, str(SKILL_SCRIPTS))

import fx  # noqa: E402
import kinetic as kn  # noqa: E402
import lettering as lt  # noqa: E402
import stage as st  # noqa: E402

W, H = 1920, 1080
FPS = 60
SECONDS = 14.0
TOTAL_FRAMES = int(round(SECONDS * FPS))  # 840
SAMPLE_RATE = 48000

FONT_SANS = str(REPO_ROOT / "orbix-app/assets/fonts/Geist.ttf")
FONT_MONO = str(REPO_ROOT / "orbix-app/assets/fonts/JetBrainsMono-Variable.ttf")

WORK_DIR = REPO_ROOT / ".local/cinetic-intro-work"
SFX_DIR = WORK_DIR / "sfx"
PICTURE_MP4 = WORK_DIR / "picture.mp4"
CUES_JSON = WORK_DIR / "cues.json"
FINAL_MP4 = REPO_ROOT / "assets/orbix-intro.mp4"

# Bloodhound Red Palette
C_VOID = sk.Color(7, 1, 3)
C_PANEL = sk.Color(16, 4, 7)
C_SURFACE = sk.Color(25, 6, 11)
C_RAISED = sk.Color(42, 9, 17)
C_BORDER = sk.Color(102, 16, 32)
C_CRIMSON = sk.Color(217, 4, 41)        # #d90429
C_ARTERIAL = sk.Color(255, 26, 45)      # #ff1a2d
C_SIGNAL = sk.Color(255, 92, 108)       # #ff5c6c
C_OXBLOOD = sk.Color(74, 2, 14)         # #4a020e
C_IVORY = sk.Color(247, 232, 235)       # #f7e8eb
C_ROSE = sk.Color(227, 194, 201)        # #e3c2c9
C_MUTED = sk.Color(178, 120, 132)       # #b27884
C_SPECULAR = sk.Color(255, 232, 236)

_TLS = threading.local()
PRE: dict = {}


def _tls():
    res = getattr(_TLS, "res", None)
    if res is None:
        res = {
            "surface": sk.Surface(W, H),
            "sans": sk.Typeface.MakeFromFile(FONT_SANS),
            "mono": sk.Typeface.MakeFromFile(FONT_MONO),
            "runs": {},
        }
        _TLS.res = res
    return res


def _rgb(surface: sk.Surface) -> np.ndarray:
    arr = surface.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)
    return np.ascontiguousarray(arr[:, :, :3])


def _premul_rgba(surface: sk.Surface) -> np.ndarray:
    arr = surface.makeImageSnapshot().toarray(
        colorType=sk.kRGBA_8888_ColorType, alphaType=sk.kPremul_AlphaType
    )
    return np.ascontiguousarray(arr)


def _ease_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def _ease_io(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def _ease_expo(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 if x >= 1.0 else 1.0 - 2.0 ** (-10.0 * x)


def draw_backdrop(canvas: sk.Canvas, pulse: float = 0.0, cx: float = W * 0.5, cy: float = H * 0.48):
    r = 960.0 + 110.0 * pulse
    shader = sk.GradientShader.MakeRadial(
        (cx, cy),
        r,
        [
            sk.Color(int(44 + 26 * pulse), 5, 12),
            sk.Color(17, 3, 7),
            sk.Color(7, 1, 3),
        ],
        [0.0, 0.52, 1.0],
        sk.TileMode.kClamp,
    )
    canvas.drawRect(sk.Rect.MakeWH(W, H), sk.Paint(Shader=shader))
    # Subtle micro-grid lines for precision telemetry feel
    grid_paint = sk.Paint(Color=sk.Color(96, 14, 28, int(22 + 12 * pulse)), StrokeWidth=1.0)
    for gx in range(160, W, 160):
        canvas.drawLine(gx, 0, gx, H, grid_paint)
    for gy in range(135, H, 135):
        canvas.drawLine(0, gy, W, gy, grid_paint)


def draw_liquid_drop(canvas: sk.Canvas, x: float, y: float, r: float, stretch: float = 1.0, alpha: float = 1.0):
    if alpha <= 0.01 or r <= 0.6:
        return
    h = r * 2.5 * stretch
    path = sk.Path()
    path.moveTo(x, y - h)
    path.cubicTo(x + r * 0.36, y - h * 0.42, x + r * 1.15, y - r * 0.12, x + r, y + r * 0.38)
    path.cubicTo(x + r * 0.85, y + r * 1.12, x - r * 0.85, y + r * 1.12, x - r, y + r * 0.38)
    path.cubicTo(x - r * 1.15, y - r * 0.12, x - r * 0.36, y - h * 0.42, x, y - h)
    path.close()
    a = int(max(0, min(255, round(255 * alpha))))
    shader = sk.GradientShader.MakeRadial(
        (x - r * 0.25, y - r * 0.10),
        r * 1.7,
        [sk.Color(255, 38, 56, a), sk.Color(217, 4, 41, a), sk.Color(92, 0, 14, a)],
        [0.0, 0.55, 1.0],
        sk.TileMode.kClamp,
    )
    canvas.drawPath(path, sk.Paint(Shader=shader, AntiAlias=True))
    # Wet specular highlight
    canvas.drawOval(
        sk.Rect.MakeXYWH(x - r * 0.46, y - r * 0.32, r * 0.36, r * 0.62),
        sk.Paint(Color=sk.Color(255, 232, 236, int(195 * alpha)), AntiAlias=True),
    )


def draw_orbix_emblem(canvas: sk.Canvas, cx: float, cy: float, radius: float, drip_p: float = 1.0, glow: float = 1.0):
    """Draw the Bloodhound Red Orbix fractured orbital ring, core terminal chevron, and drips."""
    # Soft linear-feel arterial bloom
    if glow > 0.01:
        bloom = sk.GradientShader.MakeRadial(
            (cx, cy),
            radius * 2.1,
            [
                sk.Color(255, 22, 42, int(92 * glow)),
                sk.Color(180, 4, 30, int(40 * glow)),
                sk.Color(16, 4, 7, 0),
            ],
            [0.0, 0.45, 1.0],
            sk.TileMode.kClamp,
        )
        canvas.drawCircle(cx, cy, radius * 2.1, sk.Paint(Shader=bloom))

    # 3 fractured 104-deg crimson arcs forming the orbital mark
    arc_rect = sk.Rect.MakeLTRB(cx - radius, cy - radius, cx + radius, cy + radius)
    ring_paint = sk.Paint(
        Style=sk.Paint.kStroke_Style,
        StrokeWidth=radius * 0.17,
        StrokeCap=sk.Paint.kRound_Cap,
        AntiAlias=True,
        Shader=sk.GradientShader.MakeLinear(
            [(cx - radius, cy - radius), (cx + radius, cy + radius)],
            [C_ARTERIAL, C_CRIMSON, sk.Color(138, 2, 20)],
            [0.0, 0.55, 1.0],
        ),
    )
    for start_deg in (-72, 48, 168):
        canvas.drawArc(arc_rect, start_deg, 96, False, ring_paint)

    # Inner dark obsidian disc + crimson rim
    inner_r = radius * 0.66
    canvas.drawCircle(cx, cy, inner_r, sk.Paint(Color=C_PANEL, AntiAlias=True))
    canvas.drawCircle(
        cx, cy, inner_r,
        sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=3.0, Color=C_BORDER, AntiAlias=True),
    )

    # Terminal prompt chevron `>_` inside the emblem
    chev = sk.Path()
    s = radius * 0.30
    chev.moveTo(cx - s * 0.85, cy - s * 0.52)
    chev.lineTo(cx - s * 0.06, cy)
    chev.lineTo(cx - s * 0.85, cy + s * 0.52)
    canvas.drawPath(
        chev,
        sk.Paint(
            Style=sk.Paint.kStroke_Style,
            StrokeWidth=radius * 0.11,
            StrokeCap=sk.Paint.kRound_Cap,
            StrokeJoin=sk.Paint.kRound_Join,
            Color=C_IVORY,
            AntiAlias=True,
        ),
    )
    canvas.drawLine(
        cx + s * 0.12, cy + s * 0.50, cx + s * 0.88, cy + s * 0.50,
        sk.Paint(
            Style=sk.Paint.kStroke_Style,
            StrokeWidth=radius * 0.11,
            StrokeCap=sk.Paint.kRound_Cap,
            Color=C_ARTERIAL,
            AntiAlias=True,
        ),
    )

    # Viscous blood drips hanging cleanly off the lower orbital rim
    if drip_p > 0.01:
        specs = [(-0.56, 0.36, 0.11), (-0.08, 0.58, 0.145), (0.46, 0.42, 0.115)]
        for rx, drop_len, dr in specs:
            dx = cx + rx * radius
            stem_top = cy + radius * 0.86
            cur_len = drop_len * radius * drip_p
            stem_bot = stem_top + cur_len
            canvas.drawLine(
                dx, stem_top, dx, stem_bot,
                sk.Paint(
                    Style=sk.Paint.kStroke_Style,
                    StrokeWidth=max(3.0, dr * radius * 0.72),
                    StrokeCap=sk.Paint.kRound_Cap,
                    Color=C_CRIMSON,
                    AntiAlias=True,
                ),
            )
            draw_liquid_drop(canvas, dx, stem_bot + dr * radius * 0.5, dr * radius, stretch=1.15, alpha=min(1.0, drip_p * 1.4))


def draw_centered_text(canvas: sk.Canvas, text: str, size: float, cx: float, cy: float, color, typeface, tracking: float = 0.0):
    font = sk.Font(typeface, size)
    bounds = font.measureText(text)
    x = cx - bounds * 0.5
    metrics = font.getMetrics()
    y = cy - (metrics.fAscent + metrics.fDescent) * 0.5
    canvas.drawString(text, x, y, font, sk.Paint(Color=color, AntiAlias=True))


def make_product_tile(title: str, tag: str, metric: str, detail: str, accent=C_CRIMSON, highlight: bool = False) -> np.ndarray:
    """Render a crisp premultiplied RGBA Bloodhound product tile (560x316) for fx.stamp."""
    tw, th = 560, 316
    surf = sk.Surface(tw, th)
    c = surf.getCanvas()
    c.clear(sk.Color(0, 0, 0, 0))
    sans = sk.Typeface.MakeFromFile(FONT_SANS)
    mono = sk.Typeface.MakeFromFile(FONT_MONO)

    pad = 14
    rrect = sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(pad, pad, tw - pad, th - pad), 20, 20)
    bg_col = sk.Color(36, 7, 14, 246) if highlight else sk.Color(20, 5, 9, 242)
    c.drawRRect(rrect, sk.Paint(Color=bg_col, AntiAlias=True))
    c.drawRRect(
        rrect,
        sk.Paint(
            Style=sk.Paint.kStroke_Style,
            StrokeWidth=3.5 if highlight else 2.0,
            Color=C_ARTERIAL if highlight else accent,
            AntiAlias=True,
        ),
    )

    # Top header strip
    c.drawRoundRect(
        sk.Rect.MakeLTRB(pad + 18, pad + 18, tw - pad - 18, pad + 56),
        10, 10,
        sk.Paint(Color=sk.Color(48, 9, 18, 230) if highlight else sk.Color(30, 7, 13, 210), AntiAlias=True),
    )
    c.drawCircle(pad + 38, pad + 37, 6.5, sk.Paint(Color=C_ARTERIAL if highlight else accent, AntiAlias=True))
    c.drawString(tag, pad + 56, pad + 44, sk.Font(mono, 18), sk.Paint(Color=C_SIGNAL, AntiAlias=True))

    # Main metric & title
    c.drawString(title, pad + 26, pad + 114, sk.Font(sans, 34), sk.Paint(Color=C_IVORY, AntiAlias=True))
    c.drawString(metric, pad + 26, pad + 188, sk.Font(sans, 56), sk.Paint(Color=C_ARTERIAL if highlight else C_IVORY, AntiAlias=True))
    c.drawString(detail, pad + 26, pad + 244, sk.Font(mono, 20), sk.Paint(Color=C_ROSE, AntiAlias=True))

    # Bottom signal bar
    c.drawRoundRect(
        sk.Rect.MakeLTRB(pad + 26, th - pad - 24, tw - pad - 26, th - pad - 16),
        4, 4,
        sk.Paint(Color=sk.Color(58, 10, 20, 220), AntiAlias=True),
    )
    c.drawRoundRect(
        sk.Rect.MakeLTRB(pad + 26, th - pad - 24, int(pad + 26 + (tw - 2 * pad - 52) * (0.94 if highlight else 0.72)), th - pad - 16),
        4, 4,
        sk.Paint(Color=C_ARTERIAL if highlight else C_CRIMSON, AntiAlias=True),
    )
    return _premul_rgba(surf)


def render_act1(frame: int) -> np.ndarray:
    """Act 1 (f 0..126): Opening droplet strike + linear-light spill + kinetic.alternates/roll."""
    res = _tls()
    surf = res["surface"]
    c = surf.getCanvas()
    t = frame / FPS

    impact = _ease_out(max(0.0, (frame - 8) / 22.0))
    pulse = 0.25 + 0.75 * math.exp(-max(0.0, (frame - 10) / 18.0)) if frame >= 10 else 0.18
    draw_backdrop(c, pulse=pulse)

    # Opening crimson laser horizon across optical center
    line_half = W * 0.44 * _ease_expo(min(1.0, (frame + 2) / 16.0))
    y_line = H * 0.59
    c.drawLine(
        W * 0.5 - line_half, y_line, W * 0.5 + line_half, y_line,
        sk.Paint(Color=C_ARTERIAL, StrokeWidth=3.5, AntiAlias=True),
    )

    # Physical wet blood droplet falling from top and impacting at frame 10
    if frame < 14:
        p = _ease_io(frame / 10.0)
        dy = -40 + (y_line + 40) * p
        draw_liquid_drop(c, W * 0.5, dy, 18.0, stretch=1.6 - 0.5 * p, alpha=1.0)
    else:
        # Shockwave ring expanding from strike point
        sp = min(1.0, (frame - 10) / 36.0)
        rad = 18.0 + 380.0 * _ease_out(sp)
        a = int(220 * (1.0 - sp) ** 1.6)
        if a > 2:
            c.drawOval(
                sk.Rect.MakeLTRB(W * 0.5 - rad, y_line - rad * 0.14, W * 0.5 + rad, y_line + rad * 0.14),
                sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=4.0 * (1.0 - sp) + 1.0, Color=sk.Color(255, 26, 45, a), AntiAlias=True),
            )

    # Small kicker above baseline
    if frame >= 12:
        ka = int(255 * _ease_out((frame - 12) / 14.0))
        draw_centered_text(c, "ORBIX v1.0.0  ·  BLOODHOUND RED", 24, W * 0.5, H * 0.36, sk.Color(255, 92, 108, ka), res["mono"])

    # Shared-baseline kinetic.alternates + kinetic.roll!
    runs = PRE["alt_runs"]
    prefixes = PRE["alt_prefixes"]
    suffixes = PRE["alt_suffixes"]
    if frame >= 10:
        fa = int(255 * _ease_out((frame - 10) / 10.0))
        p_ivory = sk.Paint(Color=sk.Color(247, 232, 235, fa), AntiAlias=True)
        p_art = sk.Paint(Color=sk.Color(255, 26, 45, fa), AntiAlias=True)

        # Draw rock-solid shared prefix "Agents "
        c.drawPath(prefixes[0].path, p_ivory)

        if frame < 52:
            c.drawPath(suffixes[0].path, p_ivory)
        elif frame < 66:
            prog = _ease_io((frame - 52) / 14.0)
            kn.roll(c, suffixes[0], suffixes[1], prog, p_ivory, next_paint=p_art, pad=6)
        elif frame < 88:
            c.drawPath(suffixes[1].path, p_art)
        elif frame < 102:
            prog = _ease_io((frame - 88) / 14.0)
            kn.roll(c, suffixes[1], suffixes[2], prog, p_art, next_paint=p_ivory, pad=6)
        else:
            c.drawPath(suffixes[2].path, p_ivory)

    # Active micro-telemetry ticker below line so every 200ms window moves crisply
    prog_bar = min(1.0, frame / 126.0)
    bx0, bx1 = W * 0.32, W * 0.68
    c.drawLine(bx0, H * 0.68, bx0 + (bx1 - bx0) * prog_bar, H * 0.68, sk.Paint(Color=C_CRIMSON, StrokeWidth=4.0, AntiAlias=True))
    sub = "LIBGHOSTTY-VT  ·  GPUI  ·  BLOOD v0.0.23"
    draw_centered_text(c, sub, 22, W * 0.5, H * 0.74, sk.Color(227, 194, 201, int(210 * impact)), res["mono"])

    rgb = _rgb(surf)
    # Apply Cinetic v3 linear-light fx.spill on contact strike and roll transitions!
    spill_gain = 0.0
    if 8 <= frame <= 38:
        spill_gain = 0.95 * math.exp(-abs(frame - 12) / 10.0)
    elif 50 <= frame <= 70:
        spill_gain = 0.65 * math.exp(-abs(frame - 58) / 6.0)
    elif 86 <= frame <= 106:
        spill_gain = 0.55 * math.exp(-abs(frame - 94) / 6.0)
    if spill_gain > 0.03:
        rgb = fx.spill(rgb, PRE["horizon_mask"], (255, 26, 45), radius=42, gain=spill_gain)
    return rgb


def render_act2_river(frame: int) -> np.ndarray:
    """Act 2 (f 126..294): Dual-depth passing Orbix tiles (fx.stamp) braking on BLOCKED."""
    res = _tls()
    surf = res["surface"]
    c = surf.getCanvas()
    lf = max(0, frame - 126)  # 0..168
    t = lf / 168.0
    draw_backdrop(c, pulse=0.35 + 0.35 * math.sin(lf * 0.09))

    # Central stationary optical title behind/between depth streams
    title_run = PRE["act2_title"]
    c.drawPath(title_run.path, sk.Paint(Color=sk.Color(247, 232, 235, 235), AntiAlias=True))
    draw_centered_text(c, "MULTI-AGENT MULTIPLEXER  ·  GPUI  ·  BLOOD", 22, W * 0.5, H * 0.60, C_SIGNAL, res["mono"])
    plate = _rgb(surf)

    tiles = PRE["tiles"]
    # Brake curve: smooth fast glide for lf 0..112, braking onto hero BLOCKED tile at lf 114..168
    def river_pos(idx: int, local_f: float):
        if idx % 2 == 0:
            # Top far stream traveling right-to-left
            base_x = 2350.0 - (local_f * 20.5 + idx * 340.0)
            y = 250.0 + 18.0 * math.sin(local_f * 0.05 + idx)
            return base_x, y, 0.78, -2.5, 1.5
        else:
            # Bottom near stream traveling left-to-right
            base_x = -460.0 + (local_f * 23.0 + (idx - 1) * 360.0)
            y = 835.0 + 16.0 * math.cos(local_f * 0.05 + idx)
            return base_x, y, 0.90, 2.2, 0.9

    # Stamp passing tiles far-to-near with exact 1-frame velocity vector for shutter blur
    for idx in (0, 2, 4, 1, 3, 5):
        x0, y0, sc, ang, sig = river_pos(idx, lf - 0.5)
        x1, y1, _, _, _ = river_pos(idx, lf + 0.5)
        xc, yc = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        if -420 <= xc <= W + 420:
            fade = 1.0 - _ease_io(max(0.0, (lf - 108) / 20.0))
            if fade > 0.02:
                plate = fx.stamp(
                    plate,
                    tiles[idx],
                    (xc, yc),
                    scale=sc,
                    angle=ang,
                    opacity=fade,
                    sigma=sig,
                    travel=(x1 - x0, y1 - y0),
                    shutter=0.44,
                )

    # Hero BLOCKED (+2 sub) tile brakes dramatically into exact optical center at lf 102..168!
    if lf >= 98:
        bp = _ease_expo((lf - 98) / 26.0)
        bp_prev = _ease_expo(max(0.0, lf - 99) / 26.0)
        hx = W + 380.0 + (W * 0.5 - (W + 380.0)) * bp
        hx_prev = W + 380.0 + (W * 0.5 - (W + 380.0)) * bp_prev
        hy = H * 0.50
        sc = 1.05 + 0.15 * bp
        ang = 6.0 * (1.0 - bp)
        plate = fx.stamp(
            plate,
            PRE["hero_blocked_tile"],
            (hx, hy),
            scale=sc,
            angle=ang,
            opacity=min(1.0, (lf - 98) / 6.0),
            sigma=0.0,
            travel=(hx - hx_prev, 0.0),
            shutter=0.42,
        )
        if lf >= 116:
            glow_g = 0.55 + 0.35 * math.sin((lf - 116) * 0.25)
            plate = fx.spill(plate, PRE["blocked_mask"], (255, 26, 45), radius=46, gain=glow_g)
    return plate


def render_act3_telemetry(frame: int) -> np.ndarray:
    """Act 3 (f 294..468): Blood x Orbix live 60fps proof & SIMD benchmark telemetry + fx.rack."""
    res = _tls()
    surf = res["surface"]
    c = surf.getCanvas()
    lf = max(0, frame - 294)  # 0..174
    draw_backdrop(c, pulse=0.30 + 0.22 * math.sin(lf * 0.12))

    # Top editorial headline
    draw_centered_text(c, "BLOOD v0.0.23  ×  ORBIX v1.0.0  ·  VERIFIED ENGINE", 24, W * 0.5, 108, C_SIGNAL, res["mono"])
    c.drawPath(PRE["act3_title"].path, sk.Paint(Color=C_IVORY, AntiAlias=True))

    # Left panel: Formal BFS Proof Graph (72 + 714 states PROVED)
    lx, ly, lw, lh = 130, 270, 780, 620
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(lx, ly, lw, lh), 24, 24), sk.Paint(Color=C_SURFACE, AntiAlias=True))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(lx, ly, lw, lh), 24, 24), sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=2.5, Color=C_CRIMSON, AntiAlias=True))
    c.drawString("BLOOD/ORBIX-VERIFY  ·  BFS STATE PROOF", lx + 34, ly + 52, sk.Font(res["mono"], 21), sk.Paint(Color=C_SIGNAL, AntiAlias=True))

    p_count = _ease_out(min(1.0, (lf - 14) / 68.0))
    states = int(round(714 * p_count))
    trans = int(round(4998 * p_count))
    c.drawString(f"{states:3d} states", lx + 34, ly + 150, sk.Font(res["sans"], 68), sk.Paint(Color=C_IVORY, AntiAlias=True))
    c.drawString(f"{trans:,} transitions PROVED  (+72 agent authority)", lx + 34, ly + 206, sk.Font(res["mono"], 22), sk.Paint(Color=C_ROSE, AntiAlias=True))

    # Animated BFS exploration rings inside left card
    gx, gy = lx + lw * 0.5, ly + 420
    for ring_i in range(1, 5):
        rr = ring_i * 44
        c.drawCircle(gx, gy, rr, sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=1.5, Color=sk.Color(110, 16, 32, 140), AntiAlias=True))
    n_nodes = 18
    for i in range(n_nodes):
        ang = (i / n_nodes) * 2.0 * math.pi + lf * 0.012
        rad = 70 + (i % 3) * 52
        nx = gx + math.cos(ang) * rad
        ny = gy + math.sin(ang) * rad * 0.62
        active = (i / n_nodes) <= p_count + 0.05
        col = C_ARTERIAL if active else C_OXBLOOD
        c.drawLine(gx, gy, nx, ny, sk.Paint(Color=sk.Color(217, 4, 41, 130 if active else 35), StrokeWidth=2.0, AntiAlias=True))
        c.drawCircle(nx, ny, 7.5 if active else 4.5, sk.Paint(Color=col, AntiAlias=True))
    c.drawCircle(gx, gy, 14, sk.Paint(Color=C_IVORY, AntiAlias=True))
    c.drawCircle(gx, gy, 8, sk.Paint(Color=C_ARTERIAL, AntiAlias=True))

    # Right panel: SIMD Kernels (19.8 GB/s) + Tools (655 MB/s) + WASM (9,676 B)
    rx, ry, rw, rh = 1010, 270, 780, 620
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx, ry, rw, rh), 24, 24), sk.Paint(Color=C_SURFACE, AntiAlias=True))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx, ry, rw, rh), 24, 24), sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=2.5, Color=C_BORDER, AntiAlias=True))
    c.drawString("C-ABI SIMD KERNELS  ·  CLI  ·  WASM32", rx + 34, ry + 52, sk.Font(res["mono"], 21), sk.Paint(Color=C_SIGNAL, AntiAlias=True))

    p_simd = _ease_expo(min(1.0, max(0.0, (lf - 20) / 56.0)))
    gbps = 19.8 * p_simd
    c.drawString(f"{gbps:4.1f} GB/s", rx + 34, ry + 150, sk.Font(res["sans"], 68), sk.Paint(Color=C_ARTERIAL, AntiAlias=True))
    c.drawString("orbix-kernels u8x32 VT prescan  ·  0 heap allocs", rx + 34, ry + 204, sk.Font(res["mono"], 21), sk.Paint(Color=C_ROSE, AntiAlias=True))

    # Live animated throughput bars
    bars = [
        ("orbix-kernels  (C-ABI .so/.a)", 0.96 * p_simd, "19.8 GB/s", C_ARTERIAL),
        ("orbix-tools    (SIMD grep/jq)", 0.74 * _ease_out(min(1.0, max(0.0, (lf - 30) / 50.0))), "655 MB/s", C_CRIMSON),
        ("orbix_bloodhound.wasm (0 imp)", 0.62 * _ease_out(min(1.0, max(0.0, (lf - 40) / 48.0))), "9,676 B", C_SIGNAL),
    ]
    for bi, (label, frac, val, col) in enumerate(bars):
        by = ry + 274 + bi * 102
        c.drawString(label, rx + 34, by, sk.Font(res["mono"], 20), sk.Paint(Color=C_IVORY, AntiAlias=True))
        c.drawString(val, rx + rw - 175, by, sk.Font(res["mono"], 22), sk.Paint(Color=C_SIGNAL, AntiAlias=True))
        c.drawRoundRect(sk.Rect.MakeXYWH(rx + 34, by + 16, rw - 68, 22), 11, 11, sk.Paint(Color=sk.Color(42, 8, 16), AntiAlias=True))
        fill_w = max(22.0, (rw - 68) * frac)
        c.drawRoundRect(sk.Rect.MakeXYWH(rx + 34, by + 16, fill_w, 22), 11, 11, sk.Paint(Color=col, AntiAlias=True))

    plate = _rgb(surf)

    # Cinetic v3 fx.rack focus pull on verdict badge at lf >= 68
    if lf >= 68:
        rack_t = min(1.0, (lf - 68) / 16.0)
        patch = fx.rack(PRE["verdict_badge"], rack_t, shift=(22, 0), sigma=6.5)
        plate = fx.over(plate, patch, (W // 2 - patch.shape[1] // 2, 922))
    return plate


def render_act4_wall(frame: int) -> np.ndarray:
    """Act 4 (f 468..594): 3x3 moving wall of all 15 Orbix v1.0.0 builds with live internal motion."""
    res = _tls()
    surf = res["surface"]
    c = surf.getCanvas()
    lf = max(0, frame - 468)
    draw_backdrop(c, pulse=0.35 + 0.20 * math.cos(lf * 0.14))

    draw_centered_text(c, "ORBIX v1.0.0  ·  15 VERIFIED LINUX & WEBASSEMBLY ARTIFACTS", 24, W * 0.5, 86, C_SIGNAL, res["mono"])

    items = [
        ("orbix", "linux-x86_64", "30 MB static"),
        ("orbix", "linux-aarch64", "22 MB static"),
        ("orbix-app", "GPUI desktop", "37 MB .tar.gz"),
        ("orbix-core", "oc x86_64", "8.9 MB .tar.gz"),
        ("orbix-core", "oc aarch64", "8.3 MB .tar.gz"),
        ("orbix-verify", "BFS proofs", "714 states OK"),
        ("orbix.blood", "workflow plugin", "348 KB bundle"),
        ("orbix-kernels", "C-ABI SIMD", "19.8 GB/s"),
        ("orbix-wasm", "wasm32", "9,676 B · 0 imp"),
    ]
    cw, ch = 530, 250
    gx0, gy0 = 130, 146
    gap_x, gap_y = 35, 34
    for idx, (name, sub, stat) in enumerate(items):
        col = idx % 3
        row = idx // 3
        # Subtle counter-travel per row so the wall stays kinetic
        drift = math.sin(lf * 0.08 + row * 1.1) * 14.0 * (1 if row % 2 == 0 else -1)
        x = gx0 + col * (cw + gap_x) + drift
        y = gy0 + row * (ch + gap_y)
        is_center = idx == 4
        rrect = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x, y, cw, ch), 20, 20)
        c.drawRRect(rrect, sk.Paint(Color=sk.Color(34, 7, 14) if is_center else C_SURFACE, AntiAlias=True))
        c.drawRRect(
            rrect,
            sk.Paint(
                Style=sk.Paint.kStroke_Style,
                StrokeWidth=3.0 if is_center else 1.8,
                Color=C_ARTERIAL if is_center else C_BORDER,
                AntiAlias=True,
            ),
        )
        c.drawString(sub.upper(), x + 28, y + 48, sk.Font(res["mono"], 19), sk.Paint(Color=C_SIGNAL, AntiAlias=True))
        c.drawString(name, x + 28, y + 114, sk.Font(res["sans"], 42), sk.Paint(Color=C_IVORY, AntiAlias=True))
        c.drawString(stat, x + 28, y + 170, sk.Font(res["mono"], 24), sk.Paint(Color=C_ROSE, AntiAlias=True))
        # Live animated waveform / pulse strip inside each tile
        wave_x0 = x + 28
        wave_w = cw - 56
        wave_y = y + 214
        c.drawLine(wave_x0, wave_y, wave_x0 + wave_w, wave_y, sk.Paint(Color=C_OXBLOOD, StrokeWidth=4.0))
        fill = 0.45 + 0.45 * abs(math.sin(lf * 0.09 + idx * 0.7))
        c.drawLine(wave_x0, wave_y, wave_x0 + wave_w * fill, wave_y, sk.Paint(Color=C_ARTERIAL if is_center else C_CRIMSON, StrokeWidth=4.5))

    return _rgb(surf)


def render_act5_brand(frame: int) -> np.ndarray:
    """Act 5 (f 594..840): 5,200 arterial droplets condense into the dripping Orbix v1.0.0 emblem."""
    res = _tls()
    surf = res["surface"]
    c = surf.getCanvas()
    lf = max(0, frame - 594)  # 0..246

    # Stationary final hold for last 1.50s (lf >= 156 -> frame >= 750)
    is_hold = frame >= 750
    pulse = 0.42 if is_hold else (0.30 + 0.35 * math.exp(-abs(lf - 56) / 22.0))
    draw_backdrop(c, pulse=pulse, cy=H * 0.40)

    if lf < 58:
        # Phase A: 5,200 arterial ink droplets flying into the Orbix emblem via fx.Transfer!
        bg_rgb = _rgb(surf)
        tr_t = _ease_io(lf / 54.0)
        cov = PRE["transfer"].at(tr_t, sigma=1.35)
        plate = fx.matte(bg_rgb, PRE["crimson_plate"], cov)
        if lf > 38:
            plate = fx.spill(plate, cov, (255, 26, 45), radius=34, gain=0.65 * ((lf - 38) / 20.0))
        return plate

    # Phase B: Crisp vector Bloodhound Red Orbix emblem + wet drips + clean stationary lockup
    drip_p = 1.0 if is_hold else _ease_out(min(1.0, (lf - 56) / 52.0))
    glow = 0.85 if is_hold else (0.85 + 0.35 * math.exp(-max(0.0, (lf - 58) / 18.0)))
    draw_orbix_emblem(c, W * 0.5, 390.0, 140.0, drip_p=drip_p, glow=glow)

    # Settle typography by frame 736 so f 750..840 (1.50s) is 100% crisp and stationary
    ta = 1.0 if is_hold else _ease_out(min(1.0, max(0.0, (lf - 64) / 22.0)))
    if ta > 0.01:
        a = int(255 * ta)
        dy = 0.0 if is_hold else 18.0 * (1.0 - ta)
        c.save()
        c.translate(0, dy)
        c.drawPath(PRE["end_title"].path, sk.Paint(Color=sk.Color(247, 232, 235, a), AntiAlias=True))
        c.restore()

    sa = 1.0 if is_hold else _ease_out(min(1.0, max(0.0, (lf - 82) / 22.0)))
    if sa > 0.01:
        a = int(255 * sa)
        draw_centered_text(c, "the runtime your coding agents live on.", 36, W * 0.5, 764, sk.Color(227, 194, 201, a), res["sans"])
        draw_centered_text(c, "github.com/anubhavg-icpl/orbix   ·   by anubhavg-icpl", 24, W * 0.5, 834, sk.Color(255, 92, 108, a), res["mono"])

    # Horizontal crimson underline
    lw = 460.0 * (1.0 if is_hold else _ease_expo(min(1.0, max(0.0, (lf - 72) / 28.0))))
    if lw > 2.0:
        c.drawLine(W * 0.5 - lw * 0.5, 712, W * 0.5 + lw * 0.5, 712, sk.Paint(Color=C_CRIMSON, StrokeWidth=3.5, AntiAlias=True))

    return _rgb(surf)


def scene(t_sec: float, frame: int) -> np.ndarray:
    """Master 60fps Cinetic v3 compositor stitching all 5 acts with native fx.py transitions."""
    # Act 1: 0..126
    if frame < 126:
        return render_act1(frame)

    # Seam split transition Act 1 -> Act 2: 126..146
    if frame < 146:
        t = _ease_io((frame - 126) / 20.0)
        return fx.split(render_act1(125), render_act2_river(frame), t, axis="x", pivot=0.5, bend=0.28, roll=0.34)

    # Act 2: 146..294
    if frame < 294:
        return render_act2_river(frame)

    # Advancing blood matte + linear-light spill Act 2 -> Act 3: 294..326
    if frame < 326:
        t = _ease_io((frame - 294) / 32.0)
        old = render_act2_river(293)
        new = render_act3_telemetry(frame)
        cov, rim = PRE["front"].at(t, width=0.065)
        plate = fx.matte(old, new, cov)
        return fx.spill(plate, rim, (255, 26, 45), radius=40, gain=0.85)

    # Act 3: 326..468
    if frame < 468:
        return render_act3_telemetry(frame)

    # Staggered moving bands Act 3 -> Act 4: 468..496
    if frame < 496:
        t = _ease_io((frame - 468) / 28.0)
        return fx.bands(
            render_act3_telemetry(467),
            render_act4_wall(frame),
            t,
            cuts=[270, 540, 810],
            order=[0.42, 0.0, 0.28, 0.90],
            lag=0.40,
            blur=24,
            direction=-1,
        )

    # Act 4: 496..574
    if frame < 574:
        return render_act4_wall(frame)

    # Coarse resolution cut collapse Act 4 -> Act 5 Transfer start: 574..594
    if frame < 594:
        t = (frame - 574) / 20.0
        return fx.coarse_cut(render_act4_wall(573), render_act5_brand(594), t, cell=46, origin=(W // 2, 400), peak=7.0 / 17.0)

    # Act 5: 594..840
    return render_act5_brand(frame)


def build_precomputed() -> dict:
    """Precompute shaped HarfBuzz runs, RGBA product tiles, fx.Front, and fx.Transfer once."""
    alt_runs = kn.alternates(
        FONT_SANS,
        ["Agents keep running.", "Agents flag blockers.", "Agents prove states."],
        prefix="Agents",
        size=88,
        frame=(W, H),
        center=(0.5, 0.49),
    )
    alt_prefixes = [r.select("Agents") for r in alt_runs]
    alt_suffixes = [
        alt_runs[0].select("keep running."),
        alt_runs[1].select("flag blockers."),
        alt_runs[2].select("prove states."),
    ]
    act2_title = kn.title(FONT_SANS, "One Bloodhound runtime.", size=86, frame=(W, H), center=(0.5, 0.48))
    act3_title = kn.title(FONT_SANS, "19.8 GB/s SIMD. 714 states PROVED.", size=62, frame=(W, H), center=(0.5, 0.17))
    end_title = kn.title(FONT_SANS, "orbix v1.0.0", size=88, frame=(W, H), center=(0.5, 0.595))

    # Horizon emitter mask for Act 1 fx.spill
    hm = np.zeros((H, W), dtype=np.float32)
    y0 = int(H * 0.59)
    hm[y0 - 4 : y0 + 5, int(W * 0.08) : int(W * 0.92)] = 1.0

    # Blocked center hero mask for Act 2 spill & Act 3 fx.Front
    bm = np.zeros((H, W), dtype=np.float32)
    bm[330:750, 620:1300] = 1.0
    front = fx.Front.from_mask(bm, cell=14, jitter=0.065, seed=7)

    # Premultiplied RGBA product tiles for Act 2 passing river
    tiles = [
        make_product_tile("orbix TUI", "LIBGHOSTTY-VT", "BSP Splits", "Detach & restore live sessions"),
        make_product_tile("orbix-app", "LINUX x86_64 GPUI", "Zero Electron", "QuickJS mods · .blood syntax"),
        make_product_tile("orbix-core", "SSH + IROH MESH", "x86_64 + ARM64", "Static musl · aws-lc-rs TLS"),
        make_product_tile("orbix-verify", "BLOOD FORMAL BFS", "714 States", "4,998 transitions PROVED"),
        make_product_tile("orbix-kernels", "C-ABI SIMD u8x32", "19.8 GB/s", "0 heap allocs · .so / .a / .h"),
        make_product_tile("orbix-wasm", "WASM32 MODULE", "9,676 Bytes", "5.2 KB gzip · 0 host imports"),
    ]
    hero_blocked_tile = make_product_tile(
        "codex · workspace",
        "AGENT STATE AUTHORITY",
        "BLOCKED (+2)",
        "Ctrl-A B  ->  instant blocker jump",
        accent=C_ARTERIAL,
        highlight=True,
    )

    # Verdict badge for Act 3 fx.rack focus pull
    bw, bh = 780, 76
    bsurf = sk.Surface(bw, bh)
    bc = bsurf.getCanvas()
    bc.clear(sk.Color(0, 0, 0, 0))
    bc.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(4, 4, bw - 4, bh - 4), 18, 18), sk.Paint(Color=sk.Color(42, 7, 15, 245), AntiAlias=True))
    bc.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(4, 4, bw - 4, bh - 4), 18, 18), sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=2.5, Color=C_ARTERIAL, AntiAlias=True))
    draw_centered_text(bc, "16.98 : 1 WCAG CONTRAST   ·   0 LINT FINDINGS", 24, bw * 0.5, bh * 0.5, C_IVORY, sk.Typeface.MakeFromFile(FONT_MONO))
    verdict_badge = _premul_rgba(bsurf)

    # Source & destination alpha masks for Act 5 fx.Transfer (5,200 arterial droplets)
    s_src = sk.Surface(W, H)
    sc = s_src.getCanvas()
    sc.clear(sk.Color(0, 0, 0, 0))
    p_w = sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=10.0, Color=sk.Color(255, 255, 255, 255), AntiAlias=True)
    for row in range(3):
        for col in range(3):
            sc.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(130 + col * 565, 146 + row * 284, 530, 250), 20, 20), p_w)
    alpha_src = np.ascontiguousarray(s_src.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, 3]).astype(np.float32) / 255.0

    s_dst = sk.Surface(W, H)
    dc = s_dst.getCanvas()
    dc.clear(sk.Color(0, 0, 0, 0))
    draw_orbix_emblem(dc, W * 0.5, 390.0, 140.0, drip_p=0.5, glow=0.0)
    alpha_dst = np.ascontiguousarray(s_dst.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, 3]).astype(np.float32) / 255.0

    transfer = fx.Transfer(alpha_src, alpha_dst, count=5200, bend=(36, -26), spread=6.5, stagger=0.24, seed=5)

    # Rich crimson ink plate for Act 5 transfer shading
    cp_surf = sk.Surface(W, H)
    cpc = cp_surf.getCanvas()
    cpc.drawRect(
        sk.Rect.MakeWH(W, H),
        sk.Paint(
            Shader=sk.GradientShader.MakeRadial(
                (W * 0.5, 390.0), 420.0, [C_ARTERIAL, C_CRIMSON, sk.Color(150, 4, 24)], [0.0, 0.55, 1.0], sk.TileMode.kClamp
            )
        ),
    )
    crimson_plate = _rgb(cp_surf)

    return {
        "alt_runs": alt_runs,
        "alt_prefixes": alt_prefixes,
        "alt_suffixes": alt_suffixes,
        "act2_title": act2_title,
        "act3_title": act3_title,
        "end_title": end_title,
        "horizon_mask": hm,
        "blocked_mask": bm,
        "front": front,
        "tiles": tiles,
        "hero_blocked_tile": hero_blocked_tile,
        "verdict_badge": verdict_badge,
        "transfer": transfer,
        "crimson_plate": crimson_plate,
    }


def _write_wav(path: Path, stereo: np.ndarray):
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(stereo))) if stereo.size else 1.0
    if peak > 0.96:
        stereo = stereo * (0.96 / peak)
    pcm = np.clip(np.rint(stereo * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def synthesize_audio():
    """Original 132 BPM dark D-minor intro score + physical blood/kinetic foley cues."""
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    n = int(round((SECONDS + 1.0) * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    rng = np.random.default_rng(132)

    # 132 BPM (0.4545s/beat) driving dark sub-bass + arterial pulse
    beat_s = 60.0 / 132.0
    b_phase = np.mod(t, beat_s)
    kick_env = np.exp(-b_phase * 22.0) * (1.0 - np.exp(-b_phase * 420.0))
    kick_f = 44.0 + 78.0 * np.exp(-b_phase * 38.0)
    kick = np.sin(2.0 * np.pi * kick_f * b_phase) * kick_env * 0.42

    # Harmonic progression: Dm (0..4.9s), Bb (4.9..7.8s), A7 (7.8..9.9s), D5 resolve (9.9..14s)
    root = np.where(t < 4.9, 73.42, np.where(t < 7.8, 58.27, np.where(t < 9.9, 55.00, 73.42)))
    phase_r = np.cumsum(2.0 * np.pi * root / SAMPLE_RATE)
    pad_l = (
        0.18 * np.sin(phase_r)
        + 0.10 * np.sin(phase_r * 2.003 + 0.4)
        + 0.08 * np.sin(phase_r * 3.005 + 1.1)
        + 0.05 * np.sin(phase_r * 4.002 + 2.0)
    )
    pad_r = (
        0.18 * np.sin(phase_r)
        + 0.10 * np.sin(phase_r * 1.997 + 0.9)
        + 0.08 * np.sin(phase_r * 2.995 + 1.8)
        + 0.05 * np.sin(phase_r * 3.998 + 0.5)
    )

    # Crisp 16th-note pulse drive in middle acts (2.1s..9.9s)
    step_s = beat_s * 0.5
    s_phase = np.mod(t, step_s)
    drive_gate = ((t >= 2.05) & (t < 9.85)).astype(np.float64)
    arp_env = np.exp(-s_phase * 28.0) * drive_gate * 0.14
    arp_idx = np.floor(t / step_s).astype(np.int64) % 4
    arp_mult = np.choose(arp_idx, [2.0, 3.0, 4.0, 3.0])
    arp_sig = np.sin(2.0 * np.pi * root * arp_mult * t) * arp_env

    # Clean tail fade after 12.6s so final 1.4s logo lockup breathes naturally
    tail = np.where(t < 12.6, 1.0, np.exp(-(t - 12.6) * 2.4))
    kick_gate = (t < 10.6).astype(np.float64)
    bed_l = (kick * kick_gate + pad_l + arp_sig * 0.85) * tail * 0.65
    bed_r = (kick * kick_gate + pad_r + arp_sig * 1.15) * tail * 0.65
    bed_path = SFX_DIR / "intro_bed.wav"
    _write_wav(bed_path, np.stack([bed_l, bed_r], axis=1))

    def save_cue(name: str, dur: float, fn) -> str:
        cn = int(round(dur * SAMPLE_RATE))
        x = np.arange(cn, dtype=np.float64) / SAMPLE_RATE
        sig = np.asarray(fn(x), dtype=np.float64)
        out = SFX_DIR / f"{name}.wav"
        _write_wav(out, np.stack([sig, sig], axis=1))
        return str(out)

    drop_hit = save_cue(
        "drop_hit", 0.55,
        lambda x: np.where(
            x >= 0.02,
            (0.85 * np.sin(2 * np.pi * (46 + 150 * np.exp(-(x - 0.02) * 32)) * (x - 0.02)) * np.exp(-(x - 0.02) * 9.0)
             + 0.35 * np.sin(2 * np.pi * (380 + 920 * (x - 0.02)) * (x - 0.02)) * np.exp(-(x - 0.02) * 26.0)),
            0.0,
        ),
    )
    roll_tick = save_cue(
        "roll_tick", 0.22,
        lambda x: np.where(
            x >= 0.015,
            0.70 * np.sin(2 * np.pi * 920 * (x - 0.015)) * np.exp(-(x - 0.015) * 44.0)
            + 0.45 * np.sin(2 * np.pi * 220 * (x - 0.015)) * np.exp(-(x - 0.015) * 25.0),
            0.0,
        ),
    )
    seam_whoosh = save_cue(
        "seam_whoosh", 0.50,
        lambda x: np.exp(-((x - 0.10) ** 2) / (2 * 0.075 ** 2))
        * (0.45 * rng.standard_normal(len(x)) + 0.55 * np.sin(2 * np.pi * (120 + 280 * x) * x)),
    )
    blocked_ping = save_cue(
        "blocked_ping", 0.65,
        lambda x: np.where(
            x >= 0.018,
            (0.65 * np.sin(2 * np.pi * 587.33 * (x - 0.018)) + 0.45 * np.sin(2 * np.pi * 622.25 * (x - 0.018)))
            * np.exp(-(x - 0.018) * 7.5),
            0.0,
        ),
    )
    band_slice = save_cue(
        "band_slice", 0.44,
        lambda x: np.where(
            x >= 0.016,
            (0.50 * rng.standard_normal(len(x)) + 0.50 * np.sin(2 * np.pi * (240 + 620 * (x - 0.016)) * (x - 0.016)))
            * np.exp(-(x - 0.016) * 14.0),
            0.0,
        ),
    )
    lock_chime = save_cue(
        "lock_chime", 0.90,
        lambda x: np.where(
            x >= 0.02,
            (0.58 * np.sin(2 * np.pi * 293.66 * (x - 0.02))
             + 0.44 * np.sin(2 * np.pi * 440.0 * (x - 0.02))
             + 0.34 * np.sin(2 * np.pi * 587.33 * (x - 0.02))) * np.exp(-(x - 0.02) * 4.2),
            0.0,
        ),
    )
    wet_drip = save_cue(
        "wet_drip", 0.28,
        lambda x: np.where(
            x >= 0.015,
            0.85 * np.sin(2 * np.pi * (520 + 1480 * (x - 0.015)) * (x - 0.015)) * np.exp(-(x - 0.015) * 32.0),
            0.0,
        ),
    )

    cues = [
        st.Cue(drop_hit, 10, 20, 0, 0.52, -4.5, "Opening blood droplet strike", pan=0.0),
        st.Cue(roll_tick, 52, 15, 0, 0.20, -9.5, "Roll to flag blockers", pan=-0.12),
        st.Cue(roll_tick, 88, 15, 0, 0.20, -9.5, "Roll to prove states", pan=0.12, speed=1.12),
        st.Cue(seam_whoosh, 126, 90, 0, 0.46, -6.5, "Optical seam split", pan=0.0),
        st.Cue(blocked_ping, 232, 18, 0, 0.62, -6.5, "BLOCKED (+2 sub) brake lock", pan=0.0),
        st.Cue(seam_whoosh, 294, 90, 0, 0.46, -7.0, "Advancing blood matte surge", pan=0.18, speed=0.88),
        st.Cue(band_slice, 468, 16, 0, 0.40, -7.0, "Staggered moving bands slice", pan=-0.2),
        st.Cue(roll_tick, 581, 15, 0, 0.20, -7.5, "Coarse resolution cut peak", pan=0.0, speed=0.72),
        st.Cue(lock_chime, 648, 20, 0, 0.85, -5.0, "5200-droplet emblem lockup", pan=0.0),
        st.Cue(wet_drip, 710, 15, 0, 0.25, -9.5, "Final wet specular drip", pan=0.08),
    ]
    ducks = [
        (10, 0.06, 0.20, 3.5),
        (232, 0.05, 0.22, 3.0),
        (648, 0.08, 0.35, 4.0),
    ]
    return str(bed_path), cues, ducks


def main():
    global PRE
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    for old in (PICTURE_MP4, FINAL_MP4, CUES_JSON):
        old.unlink(missing_ok=True)

    PRE = build_precomputed()
    print("Synthesizing 48 kHz stereo intro score & foley stems...")
    bed_path, cues, ducks = synthesize_audio()

    print(f"Rendering {TOTAL_FRAMES} frames ({SECONDS:.1f}s @ {FPS}fps, {W}x{H})...")
    st.render(
        scene,
        str(PICTURE_MP4),
        SECONDS,
        width=W,
        height=H,
        fps=FPS,
        samples=1,
        cuts=(126, 294, 468, 574, 594),
        crf=16,
        threads=max(2, min(8, (os.cpu_count() or 4))),
    )

    print(f"Mastering Rec.709 H.264 + -14.5 LUFS stereo AAC -> {FINAL_MP4}...")
    st.finish(
        str(PICTURE_MP4),
        str(FINAL_MP4),
        SECONDS,
        FPS,
        bed=(bed_path, 0.0),
        cues=cues,
        ducks=ducks,
        fade=0.8,
        lufs=-14.5,
        log=str(CUES_JSON),
    )
    print(f"Done: {FINAL_MP4} ({FINAL_MP4.stat().st_size / (1024 * 1024):.2f} MiB)")


if __name__ == "__main__":
    main()
