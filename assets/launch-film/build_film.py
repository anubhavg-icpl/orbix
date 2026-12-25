#!/usr/bin/env python3
"""Orbix Bloodhound Red Launch Film (1920x1080 @ 60 fps, 22.0 s).

Directed and built with Cinetic Studio (stage, fx, motion, lettering).
Generates:
  - assets/orbix-launch.mp4 (Rec.709 H.264 + 48 kHz stereo AAC mastered to -14.5 LUFS)
  - .local/cinetic-work/ (intermediate picture, procedural audio stems, review artifacts)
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
import lettering as lt  # noqa: E402
import motion  # noqa: E402
import stage as st  # noqa: E402

W, H = 1920, 1080
FPS = 60
SECONDS = 22.0
TOTAL_FRAMES = int(round(SECONDS * FPS))  # 1320
SAMPLE_RATE = 48000

FONT_SANS = str(REPO_ROOT / "orbix-app/assets/fonts/Geist.ttf")
FONT_MONO = str(REPO_ROOT / "orbix-app/assets/fonts/JetBrainsMono-Variable.ttf")

WORK_DIR = REPO_ROOT / ".local/cinetic-work"
SFX_DIR = WORK_DIR / "sfx"
PICTURE_MP4 = WORK_DIR / "picture.mp4"
FINAL_MP4 = REPO_ROOT / "assets/orbix-launch.mp4"

# Bloodhound Red Palette (100% real blood / crimson / obsidian hierarchy)
C_VOID = sk.Color(7, 1, 3)
C_PANEL = sk.Color(16, 4, 7)
C_SURFACE = sk.Color(24, 5, 9)
C_RAISED = sk.Color(38, 9, 16)
C_ACTIVE_ROW = sk.Color(56, 10, 19)
C_BORDER = sk.Color(82, 14, 27)
C_ACCENT = sk.Color(217, 4, 41)        # #d90429 Bloodhound Red
C_BRIGHT = sk.Color(255, 26, 45)       # #ff1a2d Hot arterial scarlet
C_VERMILION = sk.Color(255, 59, 48)    # #ff3b30 Working pulse
C_SCARLET = sk.Color(255, 82, 99)      # #ff5263 Done highlight
C_CRIMSON = sk.Color(177, 6, 15)       # #b1060f Deep blood
C_OXBLOOD = sk.Color(74, 0, 10)        # #4a000a Clotted blood
C_TEXT = sk.Color(250, 226, 230)       # #fae2e6 Warm blood-tinted ivory
C_MUTED = sk.Color(199, 140, 150)      # #c78c96 Muted rose-ash
C_DIM = sk.Color(142, 74, 86)          # #8e4a56 Subtle dim
C_SPECULAR = sk.Color(255, 228, 232)   # #ffe4e8 Wet liquid sheen

_TLS = threading.local()


def _thread_resources():
    res = getattr(_TLS, "res", None)
    if res is None:
        res = {
            "surface": sk.Surface(W, H),
            "mono_reg": sk.Typeface.MakeFromFile(FONT_MONO),
            "sans_reg": sk.Typeface.MakeFromFile(FONT_SANS),
            "captions": {},
        }
        _TLS.res = res
    return res


def _caption_run(text: str, size: float, y_frac: float, font_path: str = FONT_SANS, tracking: float = 0.0):
    res = _thread_resources()
    key = (text, size, y_frac, font_path, tracking)
    run = res["captions"].get(key)
    if run is None:
        shaped = lt.shape(font_path, text, tracking=tracking)
        placed = shaped.place(size, W * 0.5, H * y_frac, align=0.5)
        cx = (placed.ink[0] + placed.ink[2]) * 0.5
        cy = (placed.ink[1] + placed.ink[3]) * 0.5
        dx = W * 0.5 - cx
        dy = H * y_frac - cy
        path = sk.Path(placed.path)
        path.offset(dx, dy)
        bounds = (
            placed.ink[0] + dx,
            placed.ink[1] + dy,
            placed.ink[2] + dx,
            placed.ink[3] + dy,
        )
        run = (path, bounds)
        res["captions"][key] = run
    return run


def _surface_rgb(surface: sk.Surface) -> np.ndarray:
    img = surface.makeImageSnapshot()
    arr = img.toarray(colorType=sk.kRGBA_8888_ColorType)
    return np.ascontiguousarray(arr[:, :, :3])


# ---------------------------------------------------------------------------
# Procedural Visceral Liquid-Blood Drawing Helpers (Skia Vector)
# ---------------------------------------------------------------------------


def draw_blood_backdrop(canvas: sk.Canvas, pulse: float = 0.0, center=(W * 0.5, H * 0.48)):
    """Deep obsidian-blood canvas with dark arterial vignette and subtle pulse."""
    cx, cy = center
    r = 980 + 80 * pulse
    shader = sk.GradientShader.MakeRadial(
        (cx, cy),
        r,
        [
            sk.Color(int(36 + 18 * pulse), 4, 10),
            sk.Color(15, 2, 5),
            sk.Color(6, 1, 2),
        ],
        [0.0, 0.52, 1.0],
        sk.TileMode.kClamp,
    )
    canvas.drawRect(sk.Rect.MakeWH(W, H), sk.Paint(Shader=shader))


def draw_liquid_drop(canvas: sk.Canvas, x: float, y: float, r: float, stretch: float = 1.0, alpha: float = 1.0):
    """Draw a glossy 3D-shaded liquid blood teardrop with specular wet highlight."""
    if alpha <= 0.005 or r <= 0.5:
        return
    h = r * 2.4 * stretch
    path = sk.Path()
    path.moveTo(x, y - h)
    path.cubicTo(x + r * 0.35, y - h * 0.45, x + r, y - r * 0.35, x + r, y + r * 0.12)
    path.cubicTo(x + r, y + r * 0.72, x + r * 0.56, y + r, x, y + r)
    path.cubicTo(x - r * 0.56, y + r, x - r, y + r * 0.72, x - r, y + r * 0.12)
    path.cubicTo(x - r, y - r * 0.35, x - r * 0.35, y - h * 0.45, x, y - h)
    path.close()

    shader = sk.GradientShader.MakeRadial(
        (x - r * 0.28, y - r * 0.18),
        r * 1.9,
        [
            sk.Color(255, 42, 60, int(255 * alpha)),
            sk.Color(208, 4, 28, int(255 * alpha)),
            sk.Color(102, 0, 12, int(255 * alpha)),
            sk.Color(48, 0, 6, int(255 * alpha)),
        ],
        [0.0, 0.42, 0.80, 1.0],
        sk.TileMode.kClamp,
    )
    canvas.drawPath(path, sk.Paint(Shader=shader, AntiAlias=True))

    # Glossy wet specular glint on upper-left shoulder
    canvas.save()
    canvas.translate(x - r * 0.34, y + r * 0.06)
    canvas.rotate(-14)
    glint = sk.Paint(Color=sk.Color(255, 228, 232, int(215 * alpha)), AntiAlias=True)
    canvas.drawOval(sk.Rect.MakeXYWH(-r * 0.19, -r * 0.42, r * 0.36, r * 0.72), glint)
    canvas.restore()


def draw_hanging_drip(
    canvas: sk.Canvas,
    x: float,
    anchor_y: float,
    length: float,
    neck_w: float,
    bulb_r: float,
    alpha: float = 1.0,
):
    """Draw a smooth surface-tension liquid blood tendril hanging from anchor_y."""
    if length <= 2.0 or alpha <= 0.005:
        return
    tip_y = anchor_y + length
    flare = neck_w * 2.4
    p = sk.Path()
    p.moveTo(x - flare, anchor_y)
    p.cubicTo(
        x - neck_w * 1.15,
        anchor_y + length * 0.22,
        x - neck_w * 0.85,
        anchor_y + length * 0.56,
        x - bulb_r,
        tip_y - bulb_r * 0.45,
    )
    p.cubicTo(
        x - bulb_r * 1.05,
        tip_y + bulb_r * 0.35,
        x - bulb_r * 0.55,
        tip_y + bulb_r * 0.85,
        x,
        tip_y + bulb_r * 0.85,
    )
    p.cubicTo(
        x + bulb_r * 0.55,
        tip_y + bulb_r * 0.85,
        x + bulb_r * 1.05,
        tip_y + bulb_r * 0.35,
        x + bulb_r,
        tip_y - bulb_r * 0.45,
    )
    p.cubicTo(
        x + neck_w * 0.85,
        anchor_y + length * 0.56,
        x + neck_w * 1.15,
        anchor_y + length * 0.22,
        x + flare,
        anchor_y,
    )
    p.close()

    shader = sk.GradientShader.MakeLinear(
        [(x, anchor_y), (x, tip_y + bulb_r)],
        [
            sk.Color(115, 0, 14, int(255 * alpha)),
            sk.Color(186, 3, 24, int(255 * alpha)),
            sk.Color(238, 12, 36, int(255 * alpha)),
            sk.Color(255, 36, 54, int(255 * alpha)),
        ],
        [0.0, 0.46, 0.82, 1.0],
        sk.TileMode.kClamp,
    )
    canvas.drawPath(p, sk.Paint(Shader=shader, AntiAlias=True))

    # Glossy wet reflection on bulb
    canvas.save()
    canvas.translate(x - bulb_r * 0.36, tip_y + bulb_r * 0.05)
    canvas.rotate(-10)
    canvas.drawOval(
        sk.Rect.MakeXYWH(-bulb_r * 0.22, -bulb_r * 0.48, bulb_r * 0.42, bulb_r * 0.90),
        sk.Paint(Color=sk.Color(255, 228, 232, int(218 * alpha)), AntiAlias=True),
    )
    canvas.restore()


def draw_orbix_emblem(
    canvas: sk.Canvas,
    cx: float,
    cy: float,
    scale: float = 1.0,
    drip_progress: float = 1.0,
    fall_progress: float = 0.0,
    alpha: float = 1.0,
    glow: float = 1.0,
):
    """Draw the exact Orbix Bloodhound Red orbital ring, >_ prompt, and animated blood drips."""
    if alpha <= 0.005:
        return
    canvas.save()
    canvas.translate(cx, cy)
    canvas.scale(scale, scale)

    # Crimson radial aura behind emblem
    if glow > 0:
        aura_shader = sk.GradientShader.MakeRadial(
            (0, -10),
            245,
            [
                sk.Color(217, 4, 41, int(84 * alpha * glow)),
                sk.Color(125, 0, 16, int(30 * alpha * glow)),
                sk.Color(10, 1, 3, 0),
            ],
            [0.0, 0.55, 1.0],
            sk.TileMode.kClamp,
        )
        canvas.drawCircle(0, -10, 245, sk.Paint(Shader=aura_shader))

    # Drip specs anchored INSIDE the lower ring rim so they flow seamlessly (center 0,0; R=144)
    dp = max(0.0, min(1.0, drip_progress))
    drips = [
        (-114.0, 62.0, 86.0 * dp, 9.0, 11.5 * min(1.0, dp * 1.4)),
        (-70.0, 96.0, 128.0 * dp, 10.5, 15.0 * min(1.0, dp * 1.25)),
        (-24.0, 114.0, 80.0 * dp, 8.5, 11.0 * min(1.0, dp * 1.35)),
        (28.0, 114.0, 146.0 * dp, 11.0, 16.5 * min(1.0, dp * 1.2)),
        (84.0, 92.0, 96.0 * dp, 9.5, 12.0 * min(1.0, dp * 1.35)),
    ]
    for dx, ay, dlen, nw, br in drips:
        draw_hanging_drip(canvas, dx, ay, dlen, nw, br, alpha=alpha)

    # Main fractured orbital ring (-5 deg clockwise around to -50 deg -> sweep 315 deg)
    R, r = 144.0, 98.0
    ring = sk.Path()
    ring.arcTo(sk.Rect.MakeLTRB(-R, -R, R, R), -5.0, 315.0, True)
    ring.arcTo(sk.Rect.MakeLTRB(-r, -r, r, r), 310.0, -315.0, False)
    ring.close()

    ring_shader = sk.GradientShader.MakeLinear(
        [(-120, -145), (120, 155)],
        [
            sk.Color(255, 38, 59, int(255 * alpha)),
            sk.Color(217, 4, 41, int(255 * alpha)),
            sk.Color(148, 2, 18, int(255 * alpha)),
            sk.Color(92, 0, 12, int(255 * alpha)),
        ],
        [0.0, 0.34, 0.72, 1.0],
        sk.TileMode.kClamp,
    )
    shadow_paint = sk.Paint(
        Color=sk.Color(18, 0, 3, int(195 * alpha)),
        MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 10),
        AntiAlias=True,
    )
    canvas.save()
    canvas.translate(0, 8)
    canvas.drawPath(ring, shadow_paint)
    canvas.restore()
    canvas.drawPath(ring, sk.Paint(Shader=ring_shader, AntiAlias=True))

    # Floating orbital blood arc shard (-40 deg to -15 deg)
    shard = sk.Path()
    shard.arcTo(sk.Rect.MakeLTRB(-R, -R, R, R), -40.0, 25.0, True)
    shard.arcTo(sk.Rect.MakeLTRB(-r, -r, r, r), -15.0, -25.0, False)
    shard.close()
    shard_shader = sk.GradientShader.MakeLinear(
        [(70, -100), (140, -35)],
        [sk.Color(255, 72, 88, int(255 * alpha)), sk.Color(217, 4, 41, int(255 * alpha))],
        None,
        sk.TileMode.kClamp,
    )
    canvas.drawPath(shard, sk.Paint(Shader=shard_shader, AntiAlias=True))

    # Glossy wet specular arcs on ring & shard
    gloss_shader = sk.GradientShader.MakeLinear(
        [(-125, -45), (30, -130)],
        [sk.Color(255, 230, 234, int(220 * alpha)), sk.Color(255, 108, 122, int(90 * alpha)), sk.Color(255, 30, 50, 0)],
        [0.0, 0.55, 1.0],
        sk.TileMode.kClamp,
    )
    gloss_arc = sk.Path()
    gloss_arc.addArc(sk.Rect.MakeLTRB(-124, -124, 124, 124), 192.0, 84.0)
    canvas.drawPath(
        gloss_arc,
        sk.Paint(Shader=gloss_shader, Style=sk.Paint.kStroke_Style, StrokeWidth=11, StrokeCap=sk.Paint.kRound_Cap, AntiAlias=True),
    )
    thin_arc = sk.Path()
    thin_arc.addArc(sk.Rect.MakeLTRB(-117, -117, 117, 117), 205.0, 56.0)
    canvas.drawPath(
        thin_arc,
        sk.Paint(
            Color=sk.Color(255, 238, 240, int(155 * alpha)),
            Style=sk.Paint.kStroke_Style,
            StrokeWidth=3.5,
            StrokeCap=sk.Paint.kRound_Cap,
            AntiAlias=True,
        ),
    )
    shard_glint = sk.Path()
    shard_glint.addArc(sk.Rect.MakeLTRB(-122, -122, 122, 122), -35.0, 15.0)
    canvas.drawPath(
        shard_glint,
        sk.Paint(
            Color=sk.Color(255, 224, 228, int(175 * alpha)),
            Style=sk.Paint.kStroke_Style,
            StrokeWidth=4.5,
            StrokeCap=sk.Paint.kRound_Cap,
            AntiAlias=True,
        ),
    )

    # Core Orbix terminal prompt '>_ ' with tiny hanging blood drops
    prompt_shader = sk.GradientShader.MakeLinear(
        [(-64, -46), (68, 52)],
        [
            sk.Color(255, 76, 92, int(255 * alpha)),
            sk.Color(232, 8, 36, int(255 * alpha)),
            sk.Color(145, 2, 18, int(255 * alpha)),
        ],
        [0.0, 0.45, 1.0],
        sk.TileMode.kClamp,
    )
    # Prompt glow
    chev = sk.Path()
    chev.moveTo(-54, -36)
    chev.lineTo(-4, 2)
    chev.lineTo(-54, 40)
    chev_glow = sk.Paint(
        Color=sk.Color(255, 16, 40, int(92 * alpha * glow)),
        Style=sk.Paint.kStroke_Style,
        StrokeWidth=28,
        StrokeCap=sk.Paint.kRound_Cap,
        StrokeJoin=sk.Paint.kRound_Join,
        MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 10),
        AntiAlias=True,
    )
    canvas.drawPath(chev, chev_glow)
    # Tiny drips under '>' and '_'
    if dp > 0.25:
        pdp = (dp - 0.25) / 0.75
        draw_hanging_drip(canvas, -49.0, 36.0, 32.0 * pdp, 4.5, 7.2 * pdp, alpha=alpha)
        draw_hanging_drip(canvas, 56.0, 42.0, 28.0 * pdp, 4.2, 6.6 * pdp, alpha=alpha)

    canvas.drawPath(
        chev,
        sk.Paint(
            Shader=prompt_shader,
            Style=sk.Paint.kStroke_Style,
            StrokeWidth=23,
            StrokeCap=sk.Paint.kRound_Cap,
            StrokeJoin=sk.Paint.kRound_Join,
            AntiAlias=True,
        ),
    )
    bar_rect = sk.Rect.MakeXYWH(8, 28, 60, 21)
    canvas.drawRoundRect(bar_rect, 10.5, 10.5, sk.Paint(Shader=prompt_shader, AntiAlias=True))

    # Wet specular lines on '>_'
    spec_p = sk.Paint(
        Color=sk.Color(255, 232, 236, int(190 * alpha)),
        Style=sk.Paint.kStroke_Style,
        StrokeWidth=3.4,
        StrokeCap=sk.Paint.kRound_Cap,
        AntiAlias=True,
    )
    canvas.drawLine(-52, -39, -9, -5, spec_p)
    canvas.drawLine(17, 33, 58, 33, spec_p)

    # Detached falling droplets
    if dp > 0.72:
        f1 = min(1.0, (dp - 0.72) / 0.28)
        draw_liquid_drop(canvas, -70.0, 248.0 + 26.0 * f1 + 190.0 * fall_progress, 9.2, 1.0 + 0.25 * fall_progress, alpha=alpha * max(0.0, 1.0 - fall_progress * 1.15))
        draw_liquid_drop(canvas, 28.0, 272.0 + 22.0 * f1 + 260.0 * fall_progress, 8.6, 1.0 + 0.35 * fall_progress, alpha=alpha * max(0.0, 1.0 - fall_progress * 1.05))
        draw_liquid_drop(canvas, 84.0, 210.0 + 20.0 * f1 + 140.0 * fall_progress, 6.8, 1.0 + 0.15 * fall_progress, alpha=alpha * max(0.0, 1.0 - fall_progress * 1.25))

    canvas.restore()


# ---------------------------------------------------------------------------
# Measured Bloodhound-Red Orbix Workspace UI Renderer
# ---------------------------------------------------------------------------


def _draw_mono(canvas: sk.Canvas, text: str, x: float, y: float, size: float, color: int, bold: bool = False):
    res = _thread_resources()
    font = sk.Font(res["mono_reg"], size)
    paint = sk.Paint(Color=color, AntiAlias=True)
    if bold:
        paint.setStyle(sk.Paint.kStrokeAndFill_Style)
        paint.setStrokeWidth(0.55)
    canvas.drawString(text, x, y, font, paint)


def _draw_sans(canvas: sk.Canvas, text: str, x: float, y: float, size: float, color: int, bold: bool = False):
    res = _thread_resources()
    font = sk.Font(res["sans_reg"], size)
    paint = sk.Paint(Color=color, AntiAlias=True)
    if bold:
        paint.setStyle(sk.Paint.kStrokeAndFill_Style)
        paint.setStrokeWidth(0.55)
    canvas.drawString(text, x, y, font, paint)


def render_workspace_plate(
    t: float,
    frame: int,
    *,
    mode: str = "quad",
    blocked_gpu: bool = False,
    blocked_pulse: float = 0.0,
    helper_spawn: float = 0.0,
    helper_done: bool = False,
    ssh_banner: str | None = None,
    camera: st.Pose | None = None,
) -> np.ndarray:
    """Render a crisp, measured Bloodhound-Red Orbix workspace window (1920x1080)."""
    res = _thread_resources()
    surface = res["surface"]
    canvas = surface.getCanvas()
    canvas.save()
    draw_blood_backdrop(canvas, pulse=0.35 + 0.25 * math.sin(t * 2.4))

    if camera is not None:
        canvas.translate(camera.x, camera.y)
        if camera.angle:
            canvas.rotate(math.degrees(camera.angle))
        if camera.scale != 1.0:
            canvas.scale(camera.scale, camera.scale)

    # Main Orbix window frame positioned below editorial headline band
    wx, wy, ww, wh = 136, 152, 1648, 868
    win_rect = sk.Rect.MakeXYWH(wx, wy, ww, wh)

    # Outer crimson drop glow
    canvas.drawRoundRect(
        win_rect,
        16,
        16,
        sk.Paint(
            Color=sk.Color(177, 6, 15, 72),
            MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 28),
            AntiAlias=True,
        ),
    )
    canvas.drawRoundRect(win_rect, 16, 16, sk.Paint(Color=C_PANEL, AntiAlias=True))

    # Window top chrome / tab bar
    bar_h = 48
    canvas.save()
    clip = sk.Path()
    clip.addRRect(sk.RRect.MakeRectXY(win_rect, 16, 16))
    canvas.clipPath(clip, doAntiAlias=True)

    canvas.drawRect(sk.Rect.MakeXYWH(wx, wy, ww, bar_h), sk.Paint(Color=C_SURFACE))
    canvas.drawLine(wx, wy + bar_h, wx + ww, wy + bar_h, sk.Paint(Color=C_BORDER, StrokeWidth=1.5))

    # Mini Orbix blood badge in top-left chrome
    canvas.drawCircle(wx + 28, wy + 24, 9, sk.Paint(Color=C_ACCENT, AntiAlias=True))
    canvas.drawCircle(wx + 28, wy + 24, 4.5, sk.Paint(Color=C_PANEL, AntiAlias=True))
    _draw_sans(canvas, "orbix", wx + 46, wy + 29, 17, C_TEXT, bold=True)
    _draw_mono(canvas, "BLOODHOUND", wx + 102, wy + 29, 12, C_BRIGHT, bold=True)

    # Tabs across top bar
    tabs = [
        ("1  runtime-core", True),
        ("2  gpu-eval", mode == "machines"),
        ("3  release-ops", False),
    ]
    tx = wx + 290
    for label, active in tabs:
        tw = 196
        tr = sk.Rect.MakeXYWH(tx, wy + 8, tw, 32)
        if active:
            canvas.drawRoundRect(tr, 8, 8, sk.Paint(Color=C_ACTIVE_ROW, AntiAlias=True))
            canvas.drawRoundRect(tr, 8, 8, sk.Paint(Color=C_ACCENT, Style=sk.Paint.kStroke_Style, StrokeWidth=1.5, AntiAlias=True))
        _draw_mono(canvas, label, tx + 14, wy + 29, 14, C_TEXT if active else C_DIM, bold=active)
        tx += tw + 10

    # Right side status pill
    pill_text = "orbix-core · 4 agents live" if mode != "machines" else "3 machines · 6 agents"
    _draw_mono(canvas, pill_text, wx + ww - 275, wy + 29, 14, C_MUTED)
    canvas.drawCircle(wx + ww - 292, wy + 24, 5, sk.Paint(Color=C_BRIGHT, AntiAlias=True))

    # Left Sidebar (292px wide)
    sb_w = 292
    sb_y = wy + bar_h
    sb_h = wh - bar_h
    canvas.drawRect(sk.Rect.MakeXYWH(wx, sb_y, sb_w, sb_h), sk.Paint(Color=sk.Color(20, 4, 8)))
    canvas.drawLine(wx + sb_w, sb_y, wx + sb_w, wy + wh, sk.Paint(Color=C_BORDER, StrokeWidth=1.5))

    # Slow viscous blood drip along the active sidebar divider rail!
    rail_drip_len = 36 + 24 * math.sin(t * 1.1)
    draw_hanging_drip(canvas, wx + sb_w, sb_y + 18, rail_drip_len, 3.2, 5.2, alpha=0.92)

    if mode == "machines":
        _draw_mono(canvas, "MACHINES", wx + 20, sb_y + 34, 12.5, C_DIM, bold=True)
        machines = [
            ("local", "connected", 2, False),
            ("gpu-rig (ssh)", "blocked" if blocked_gpu else "working", 3, blocked_gpu),
            ("prod-eu (ssh)", "connected", 1, False),
        ]
        my = sb_y + 52
        for mname, mstate, count, alert in machines:
            mr = sk.Rect.MakeXYWH(wx + 12, my, sb_w - 24, 54)
            bg_c = sk.Color(86, 10, 22) if alert else (C_ACTIVE_ROW if mname.startswith("gpu") else C_SURFACE)
            canvas.drawRoundRect(mr, 8, 8, sk.Paint(Color=bg_c, AntiAlias=True))
            if alert:
                canvas.drawRoundRect(mr, 8, 8, sk.Paint(Color=C_BRIGHT, Style=sk.Paint.kStroke_Style, StrokeWidth=2.0, AntiAlias=True))
            dot_c = C_BRIGHT if alert else (C_VERMILION if mstate == "working" else C_ACCENT)
            canvas.drawCircle(wx + 28, my + 27, 5.5 + (2.5 * blocked_pulse if alert else 0), sk.Paint(Color=dot_c, AntiAlias=True))
            _draw_mono(canvas, mname, wx + 44, my + 25, 14.5, C_TEXT, bold=True)
            _draw_mono(canvas, f"{mstate} · {count} panes", wx + 44, my + 43, 12, C_BRIGHT if alert else C_MUTED)
            my += 64

        _draw_mono(canvas, "AGENTS", wx + 20, my + 24, 12.5, C_DIM, bold=True)
        agents = [
            ("claude-code", "local", "WORKING", C_VERMILION, False),
            ("codex", "gpu-rig", "BLOCKED" if blocked_gpu else "WORKING", C_BRIGHT if blocked_gpu else C_VERMILION, blocked_gpu),
            ("opencode", "gpu-rig", "WORKING", C_VERMILION, False),
            ("cursor", "prod-eu", "DONE", C_SCARLET, False),
        ]
        ay = my + 40
    else:
        _draw_mono(canvas, "SPACES", wx + 20, sb_y + 34, 12.5, C_DIM, bold=True)
        spaces = [
            ("O", "orbix", "master", True, C_ACCENT),
            ("A", "orbix-app", "bloodhound", False, C_CRIMSON),
            ("C", "orbix-core", "main", False, sk.Color(142, 6, 26)),
        ]
        sy = sb_y + 50
        for badge, sname, br, act, bcol in spaces:
            sr = sk.Rect.MakeXYWH(wx + 12, sy, sb_w - 24, 46)
            if act:
                canvas.drawRoundRect(sr, 8, 8, sk.Paint(Color=C_ACTIVE_ROW, AntiAlias=True))
                canvas.drawRoundRect(sr, 8, 8, sk.Paint(Color=C_ACCENT, Style=sk.Paint.kStroke_Style, StrokeWidth=1.4, AntiAlias=True))
            canvas.drawRoundRect(sk.Rect.MakeXYWH(wx + 22, sy + 11, 24, 24), 6, 6, sk.Paint(Color=bcol, AntiAlias=True))
            _draw_sans(canvas, badge, wx + 29, sy + 28, 13.5, C_TEXT, bold=True)
            _draw_mono(canvas, sname, wx + 56, sy + 24, 14.5, C_TEXT if act else C_MUTED, bold=act)
            _draw_mono(canvas, br, wx + 56, sy + 40, 11.5, C_ACCENT if act else C_DIM)
            sy += 54

        _draw_mono(canvas, "AGENTS", wx + 20, sy + 26, 12.5, C_DIM, bold=True)
        agents = [
            ("claude-code", "pane 1", "WORKING", C_VERMILION, True),
            ("codex", "pane 2", "DONE" if helper_done else "WORKING", C_SCARLET if helper_done else C_VERMILION, False),
            ("opencode", "pane 3", "WORKING", C_VERMILION, False),
            ("cursor", "pane 4", "IDLE", C_CRIMSON, False),
        ]
        if helper_spawn > 0.15:
            agents.insert(1, ("└ codex-fix", "helper", "DONE" if helper_done else "WORKING", C_SCARLET if helper_done else C_BRIGHT, True))
        ay = sy + 42

    for aname, loc, status, scol, focus in agents:
        ar = sk.Rect.MakeXYWH(wx + 12, ay, sb_w - 24, 52)
        if focus:
            canvas.drawRoundRect(ar, 8, 8, sk.Paint(Color=sk.Color(68, 10, 20), AntiAlias=True))
            canvas.drawRoundRect(ar, 8, 8, sk.Paint(Color=scol, Style=sk.Paint.kStroke_Style, StrokeWidth=1.6, AntiAlias=True))
        pulse_r = 5.0 + (1.6 * abs(math.sin(t * 7.0)) if status in ("WORKING", "BLOCKED") else 0.0)
        canvas.drawCircle(wx + 28, ay + 26, pulse_r, sk.Paint(Color=scol, AntiAlias=True))
        _draw_mono(canvas, aname, wx + 44, ay + 24, 14, C_TEXT, bold=focus)
        _draw_mono(canvas, f"{loc} · {status}", wx + 44, ay + 42, 11.5, scol if status in ("BLOCKED", "DONE") else C_MUTED)
        ay += 60

    # Pane area to the right of sidebar
    px0 = wx + sb_w + 14
    py0 = sb_y + 14
    pw = ww - sb_w - 28
    ph = sb_h - 28
    gap = 12
    tick = int(t * 8)

    def draw_pane(x, y, w, h, title, status, scol, lines, focused=False, drip_edge=False):
        pr = sk.Rect.MakeXYWH(x, y, w, h)
        canvas.drawRoundRect(pr, 10, 10, sk.Paint(Color=sk.Color(21, 5, 9), AntiAlias=True))
        # Header
        canvas.drawRect(sk.Rect.MakeXYWH(x + 1, y + 1, w - 2, 34), sk.Paint(Color=sk.Color(32, 7, 13)))
        canvas.drawLine(x, y + 35, x + w, y + 35, sk.Paint(Color=C_ACCENT if focused else C_BORDER, StrokeWidth=1.2))
        canvas.drawCircle(x + 18, y + 18, 5, sk.Paint(Color=scol, AntiAlias=True))
        _draw_mono(canvas, title, x + 32, y + 23, 14, C_TEXT, bold=True)
        # Status pill on right of header
        pill_w = len(status) * 9.5 + 18
        pill_r = sk.Rect.MakeXYWH(x + w - pill_w - 10, y + 6, pill_w, 22)
        canvas.drawRoundRect(pill_r, 5, 5, sk.Paint(Color=sk.Color(68, 8, 18) if focused else sk.Color(42, 7, 14), AntiAlias=True))
        _draw_mono(canvas, status, x + w - pill_w - 1, y + 21, 12, scol, bold=True)

        # Border
        canvas.drawRoundRect(
            pr,
            10,
            10,
            sk.Paint(
                Color=C_BRIGHT if (focused and status == "BLOCKED") else (C_ACCENT if focused else C_BORDER),
                Style=sk.Paint.kStroke_Style,
                StrokeWidth=2.2 if focused else 1.2,
                AntiAlias=True,
            ),
        )
        # Animated blood drips on right side of active pane header (clear of terminal text)
        if drip_edge:
            draw_hanging_drip(canvas, x + w - 42, y + 34, 24 + 18 * abs(math.sin(t * 1.4)), 2.8, 4.6, alpha=0.95)
            draw_hanging_drip(canvas, x + w - 128, y + 34, 15 + 10 * abs(math.cos(t * 1.2)), 2.2, 3.6, alpha=0.88)

        # Terminal text lines
        ly = y + 60
        for idx, (text_line, col) in enumerate(lines):
            if ly > y + h - 18:
                break
            _draw_mono(canvas, text_line, x + 16, ly, 14.5, col)
            ly += 24
        # Blinking blood-red cursor block
        if focused and (frame // 18) % 2 == 0 and ly <= y + h - 18:
            canvas.drawRect(sk.Rect.MakeXYWH(x + 16, ly - 14, 10, 18), sk.Paint(Color=C_BRIGHT))

    if mode == "quad":
        hw = (pw - gap) / 2
        hh = (ph - gap) / 2
        steps_done = min(48, 12 + tick)
        draw_pane(
            px0, py0, hw, hh,
            "claude-code · ~/orbix", "WORKING", C_VERMILION,
            [
                ("$ claude \"migrate render pipeline\"", C_MUTED),
                ("● Reading src/ui/panes.rs (842 lines)", C_TEXT),
                ("● Applying Bloodhound palette tokens", C_BRIGHT),
                (f"  patched 14/14 surfaces · {steps_done}s elapsed", C_SCARLET),
                ("▸ cargo check --locked ... ok", C_TEXT),
            ],
            focused=True,
            drip_edge=True,
        )
        draw_pane(
            px0 + hw + gap, py0, hw, hh,
            "codex · ~/orbix", "WORKING", C_VERMILION,
            [
                ("$ codex --no-daemon \"verify icons\"", C_MUTED),
                ("● Auditing assets/logo.svg -> 512x512", C_TEXT),
                ("● Validating ICO + ICNS bundle sizes", C_TEXT),
                (f"  [{('█' * (6 + tick % 10)).ljust(16, '░')}] 84%", C_BRIGHT),
                ("  0 regressions across 6 targets", C_MUTED),
            ],
            focused=False,
        )
        draw_pane(
            px0, py0 + hh + gap, hw, hh,
            "opencode · ~/orbix-core", "WORKING", C_VERMILION,
            [
                ("$ opencode \"stress test PTY replay\"", C_MUTED),
                ("● Spawning 15 headless sessions", C_TEXT),
                (f"  throughput: {420 + (tick * 7) % 90} MB/s zero-drop", C_SCARLET),
                ("  daemon uptime: 14h 22m · detached ok", C_MUTED),
            ],
            focused=False,
        )
        draw_pane(
            px0 + hw + gap, py0 + hh + gap, hw, hh,
            "cursor · ~/orbix-app", "IDLE", C_CRIMSON,
            [
                ("$ agent \"update default layout look\"", C_MUTED),
                ("✓ Updated terminals.json -> bloodhound", C_SCARLET),
                ("✓ Verified contrast ratios >= 4.5:1", C_SCARLET),
                ("  waiting for next prompt...", C_DIM),
            ],
            focused=False,
        )
    elif mode == "machines":
        hw = (pw - gap) / 2
        draw_pane(
            px0, py0, hw, ph,
            "codex @ gpu-rig (ssh)",
            "BLOCKED" if blocked_gpu else "WORKING",
            C_BRIGHT if blocked_gpu else C_VERMILION,
            [
                ("ssh://gpu-rig · ~/evals/bench", C_MUTED),
                ("● Running 64-pane GPU frame profile", C_TEXT),
                ("  p99 frame time: 2.14 ms (60 fps ok)", C_SCARLET),
                ("", C_TEXT),
                ("▲ APPROVAL REQUIRED" if blocked_gpu else "● Continuing evaluation pass...", C_BRIGHT if blocked_gpu else C_TEXT),
                ("  Apply kernel ring buffer patch?" if blocked_gpu else "  streaming telemetry...", C_TEXT if blocked_gpu else C_DIM),
                ("  [y] Allow   [n] Deny   [d] Diff" if blocked_gpu else "", C_BRIGHT),
            ],
            focused=True,
            drip_edge=True,
        )
        draw_pane(
            px0 + hw + gap, py0, hw, (ph - gap) / 2,
            "claude-code @ local", "WORKING", C_VERMILION,
            [
                ("local · ~/orbix", C_MUTED),
                ("● Building release artifacts", C_TEXT),
                ("  linux-x86_64 · macos-arm64 · win64", C_MUTED),
                ("  all checksums verified", C_SCARLET),
            ],
        )
        draw_pane(
            px0 + hw + gap, py0 + (ph - gap) / 2 + gap, hw, (ph - gap) / 2,
            "cursor @ prod-eu (ssh)", "DONE", C_SCARLET,
            [
                ("ssh://prod-eu · /srv/orbix", C_MUTED),
                ("✓ Reloaded orbix-core zero-downtime", C_SCARLET),
                ("✓ 18 sessions reattached cleanly", C_SCARLET),
            ],
        )
    elif mode == "spawn":
        hw = (pw - gap) / 2
        draw_pane(
            px0, py0, hw if helper_spawn > 0.0 else pw, ph,
            "claude-code · parent agent",
            "DONE" if helper_done else "WORKING",
            C_SCARLET if helper_done else C_VERMILION,
            [
                ("$ orbix agent spawn codex --wait \\", C_BRIGHT),
                ("    \"fix flaky lock ordering test\"", C_BRIGHT),
                ("", C_TEXT),
                ("● Spawned helper pane p-42 (codex-fix)", C_TEXT),
                ("● Streaming child state via socket API", C_MUTED),
                ("✓ Helper finished: 142/142 tests pass" if helper_done else "◌ Waiting for helper pane p-42...", C_SCARLET if helper_done else C_VERMILION),
                ("✓ Merged patch & closed helper" if helper_done else "  parent stays focused, zero polling", C_TEXT if helper_done else C_DIM),
            ],
            focused=not helper_done,
            drip_edge=True,
        )
        if helper_spawn > 0.02:
            draw_pane(
                px0 + hw + gap, py0, hw, ph,
                "codex-fix · spawned helper (p-42)",
                "DONE" if helper_done else "WORKING",
                C_SCARLET if helper_done else C_BRIGHT,
                [
                    ("spawned by claude-code via orbix CLI", C_MUTED),
                    ("● Inspecting src/server/lock.rs", C_TEXT),
                    ("+ acquire workspace lock before PTY", C_BRIGHT),
                    ("+ drop guard prior to client fanout", C_BRIGHT),
                    ("", C_TEXT),
                    ("$ cargo nextest run lock_ordering", C_MUTED),
                    ("  PASS  142 passed; 0 failed (0.41s)" if helper_done else "  RUN   118/142 tests...", C_SCARLET if helper_done else C_VERMILION),
                ],
                focused=helper_done,
                drip_edge=True,
            )

    # Optional SSH disconnect overlay pill inside workspace
    if ssh_banner:
        bw, bh = 540, 56
        br = sk.Rect.MakeXYWH(wx + (ww - bw) * 0.5, wy + wh - 92, bw, bh)
        canvas.drawRoundRect(br, 10, 10, sk.Paint(Color=sk.Color(48, 4, 12, 240), AntiAlias=True))
        canvas.drawRoundRect(br, 10, 10, sk.Paint(Color=C_BRIGHT, Style=sk.Paint.kStroke_Style, StrokeWidth=2.0, AntiAlias=True))
        _draw_mono(canvas, ssh_banner, wx + (ww - bw) * 0.5 + 24, wy + wh - 58, 16, C_TEXT, bold=True)

    canvas.restore()  # unclip window
    # Outer crisp crimson rim around whole window
    canvas.drawRoundRect(
        win_rect,
        16,
        16,
        sk.Paint(Color=C_ACCENT, Style=sk.Paint.kStroke_Style, StrokeWidth=1.8, AntiAlias=True),
    )
    canvas.restore()
    return _surface_rgb(surface)


def render_detached_daemon_plate(t: float) -> np.ndarray:
    """Dark arterial daemon heartbeat plate while client is detached (frames 210..258)."""
    res = _thread_resources()
    surface = res["surface"]
    canvas = surface.getCanvas()
    pulse = 0.5 + 0.5 * math.sin(t * 14.0)
    draw_blood_backdrop(canvas, pulse=0.6 * pulse)

    # Subtle arterial ECG pulse line across center
    ecg = sk.Path()
    cy = H * 0.54
    for x in range(280, 1640, 6):
        u = ((x - 280) / 1360.0 + t * 0.65) % 1.0
        spike = 0.0
        if 0.45 < u < 0.55:
            p = (u - 0.50) / 0.05
            spike = -110.0 * math.exp(-18 * p * p) * math.cos(p * 5.2)
        y = cy + spike
        if x == 280:
            ecg.moveTo(x, y)
        else:
            ecg.lineTo(x, y)
    canvas.drawPath(
        ecg,
        sk.Paint(
            Color=sk.Color(217, 4, 41, 120),
            Style=sk.Paint.kStroke_Style,
            StrokeWidth=8,
            MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 8),
            AntiAlias=True,
        ),
    )
    canvas.drawPath(ecg, sk.Paint(Color=C_BRIGHT, Style=sk.Paint.kStroke_Style, StrokeWidth=2.8, AntiAlias=True))

    # Central daemon card
    cr = sk.Rect.MakeXYWH(620, 420, 680, 210)
    canvas.drawRoundRect(cr, 14, 14, sk.Paint(Color=sk.Color(18, 3, 7, 235), AntiAlias=True))
    canvas.drawRoundRect(cr, 14, 14, sk.Paint(Color=C_ACCENT, Style=sk.Paint.kStroke_Style, StrokeWidth=2.0, AntiAlias=True))
    _draw_mono(canvas, "SSH DISCONNECTED · CLIENT DETACHED", 664, 472, 16, C_BRIGHT, bold=True)
    _draw_mono(canvas, "orbix-core daemon active in background", 664, 514, 18, C_TEXT, bold=True)
    _draw_mono(canvas, "● claude-code   ● codex   ● opencode   ● cursor", 664, 558, 15, C_SCARLET)
    _draw_mono(canvas, "4 / 4 agents running · 0 processes lost", 664, 594, 15, C_MUTED)
    return _surface_rgb(surface)


def draw_editorial_line(
    rgb: np.ndarray,
    text: str,
    y_frac: float,
    size: float,
    alpha: float,
    y_shift: float = 0.0,
    color=(250, 226, 230),
) -> np.ndarray:
    """Stamp crisp measured sans copy onto an existing RGB plate."""
    if alpha <= 0.005:
        return rgb
    path, _ = _caption_run(text, size, y_frac)
    res = _thread_resources()
    surf = res["surface"]
    canvas = surf.getCanvas()
    # Blit existing RGB onto surface via Skia image
    rgba = np.empty((H, W, 4), dtype=np.uint8)
    rgba[:, :, :3] = rgb
    rgba[:, :, 3] = 255
    img = sk.Image.fromarray(rgba, colorType=sk.kRGBA_8888_ColorType)
    canvas.drawImage(img, 0, 0)
    canvas.save()
    canvas.translate(0, y_shift)
    # Subtle dark blood shadow behind headline for phone-size legibility
    canvas.drawPath(
        path,
        sk.Paint(
            Color=sk.Color(10, 1, 3, int(210 * alpha)),
            MaskFilter=sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 6),
            AntiAlias=True,
        ),
    )
    canvas.drawPath(
        path,
        sk.Paint(Color=sk.Color(color[0], color[1], color[2], int(255 * alpha)), AntiAlias=True),
    )
    canvas.restore()
    return _surface_rgb(surf)


# ---------------------------------------------------------------------------
# Precomputed Masks & Compositor Objects (Built Once Before Rendering)
# ---------------------------------------------------------------------------


def build_precomputed():
    # 1. Advancing blood matte for Shot 4 helper pane spawn (covers right half of workspace)
    pane_mask = np.zeros((H, W), dtype=np.float32)
    # Seed inside the split seam at left edge of right pane so matte grows organically across it
    pane_mask[240:980, 1118:1165] = 1.0
    spawn_front = fx.Front.from_mask(pane_mask, cell=14, jitter=0.075, seed=13)
    right_region = np.zeros((H, W), dtype=np.float32)
    right_region[204:1016, 1110:1778] = 1.0

    # 2. Arterial Ink Transfer (Shot 5): workspace crimson borders -> centered Orbix logo mark
    # Compute optical centered bounds for the final lockup via motion.center_mark
    surf_a = sk.Surface(W, H)
    ca = surf_a.getCanvas()
    ca.clear(sk.Color(0, 0, 0, 0))
    p_src = sk.Paint(Color=sk.Color(255, 255, 255, 255), Style=sk.Paint.kStroke_Style, StrokeWidth=10, AntiAlias=True)
    ca.drawRoundRect(sk.Rect.MakeXYWH(136, 152, 1648, 868), 16, 16, p_src)
    ca.drawLine(428, 200, 428, 1020, p_src)
    ca.drawLine(1112, 214, 1112, 1006, p_src)
    alpha_src = surf_a.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, 3].astype(np.float32) / 255.0

    # Compute final signature optical offset via motion.center_mark
    logo_cx, logo_cy, logo_scale = 960.0, 395.0, 0.96
    word_path, word_ink = _caption_run("orbix", 84.0, 0.72, tracking=0.02)
    tag_path, tag_ink = _caption_run("the runtime your coding agents live on.", 34.0, 0.815)
    logo_box = (logo_cx - 144 * logo_scale, logo_cy - 144 * logo_scale, logo_cx + 144 * logo_scale, logo_cy + 265 * logo_scale)
    dx_m, dy_m = motion.center_mark([logo_box, word_ink, tag_ink], frame=(W, H))

    surf_b = sk.Surface(W, H)
    cb = surf_b.getCanvas()
    cb.clear(sk.Color(0, 0, 0, 0))
    draw_orbix_emblem(cb, logo_cx + dx_m, logo_cy + dy_m, scale=logo_scale, drip_progress=1.0, fall_progress=0.0, alpha=1.0, glow=0.0)
    alpha_dst = surf_b.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, 3].astype(np.float32) / 255.0

    # Downscale transfer to 960x540 for ultra-fast smooth rendering, then upscale alpha cleanly
    a_small = cv.resize(alpha_src, (960, 540), interpolation=cv.INTER_AREA)
    b_small = cv.resize(alpha_dst, (960, 540), interpolation=cv.INTER_AREA)
    transfer = fx.Transfer(a_small, b_small, count=4800, bend=(40, -26), spread=4.5, stagger=0.26, seed=7)

    # Crimson liquid foreground plate for Transfer particles
    crimson_plate = np.zeros((H, W, 3), dtype=np.uint8)
    crimson_plate[:, :] = (232, 10, 38)

    return {
        "spawn_front": spawn_front,
        "right_region": right_region,
        "transfer": transfer,
        "crimson_plate": crimson_plate,
        "mark_offset": (dx_m, dy_m),
        "logo_pos": (logo_cx + dx_m, logo_cy + dy_m, logo_scale),
    }


PRE = None


def render_shot1(t: float, frame: int) -> np.ndarray:
    """Shot 1 (0..132): Viscous crimson blood drop impacts & blooms into the Orbix emblem."""
    res = _thread_resources()
    surf = res["surface"]
    canvas = surf.getCanvas()

    impact_f = 18
    after = max(0.0, (frame - impact_f) / 60.0)
    pulse = math.exp(-after * 3.5) if frame >= impact_f else 0.0
    draw_blood_backdrop(canvas, pulse=0.75 * pulse, center=(W * 0.5, 445))

    if frame < impact_f:
        # Falling heavy glossy blood droplet accelerating from top
        p = (frame / impact_f) ** 2.2
        dy = st.mix(-80.0, 445.0, p)
        draw_liquid_drop(canvas, W * 0.5, dy, r=24.0 + 6.0 * p, stretch=1.6 + 1.1 * p, alpha=1.0)
    else:
        # Expanding crimson shockwave rings on impact
        if after < 0.85:
            rp = after / 0.85
            ring_r = 40 + 460 * (1 - (1 - rp) ** 3)
            ring_a = int(190 * (1 - rp) ** 2)
            canvas.drawCircle(
                W * 0.5,
                445,
                ring_r,
                sk.Paint(Color=sk.Color(255, 28, 48, ring_a), Style=sk.Paint.kStroke_Style, StrokeWidth=6 * (1 - rp) + 1.5, AntiAlias=True),
            )
            ring_r2 = 20 + 290 * (1 - (1 - rp) ** 2.2)
            canvas.drawCircle(
                W * 0.5,
                445,
                ring_r2,
                sk.Paint(Color=sk.Color(217, 4, 41, int(130 * (1 - rp) ** 2)), Style=sk.Paint.kStroke_Style, StrokeWidth=3, AntiAlias=True),
            )

        # Blood-dripping Orbix emblem blooms cleanly with animated drips extending down
        bloom = st.settle(t, 0.30, 0.82)
        drip_p = st.arrive(t, 0.42, 1.85)
        draw_orbix_emblem(
            canvas,
            W * 0.5,
            430,
            scale=0.32 + 0.72 * bloom,
            drip_progress=drip_p,
            fall_progress=0.0,
            alpha=min(1.0, after * 5.0),
            glow=0.85 + 0.45 * pulse,
        )

    rgb = _surface_rgb(surf)
    if frame >= 28:
        a = st.arrive(t, 28 / FPS, 44 / FPS)
        shift = 14.0 * (1.0 - a)
        fade_out = 1.0 - st.phase(t, 122 / FPS, 132 / FPS)
        rgb = draw_editorial_line(rgb, "Your agents live here.", 0.84, 58.0, a * fade_out, y_shift=shift)
    return rgb


def render_final_signature(t: float, frame: int, *, emblem_alpha: float = 1.0) -> np.ndarray:
    """Shot 5 signature lockup — completely stationary for frames 1230..1320 (1.5s hold)."""
    res = _thread_resources()
    surf = res["surface"]
    canvas = surf.getCanvas()
    dx_m, dy_m = PRE["mark_offset"]
    lx, ly, ls = PRE["logo_pos"]

    # Clamp all motion cleanly by frame 1226 so frames 1230..1320 are bit-for-bit identical!
    t_clamped = min(t, 1226 / FPS)
    drip_p = st.arrive(t_clamped, 1044 / FPS, 1140 / FPS)
    fall_p = st.phase(t_clamped, 1145 / FPS, 1224 / FPS)
    # After fall completes at frame 1224, droplets have left frame; keep rest clean!
    draw_blood_backdrop(canvas, pulse=0.18, center=(lx, ly))
    draw_orbix_emblem(
        canvas,
        lx,
        ly,
        scale=ls,
        drip_progress=0.45 + 0.55 * drip_p,
        fall_progress=fall_p,
        alpha=emblem_alpha,
        glow=0.95,
    )

    # Wordmark + tagline optically centered via motion.center_mark
    text_a = st.arrive(t_clamped, 1048 / FPS, 1076 / FPS)
    text_shift = 12.0 * (1.0 - text_a)
    if text_a > 0.005:
        wpath, _ = _caption_run("orbix", 84.0, 0.72, tracking=0.02)
        tpath, _ = _caption_run("the runtime your coding agents live on.", 34.0, 0.815)
        canvas.save()
        canvas.translate(dx_m, dy_m + text_shift)
        canvas.drawPath(wpath, sk.Paint(Color=sk.Color(250, 226, 230, int(255 * text_a)), AntiAlias=True))
        canvas.drawPath(tpath, sk.Paint(Color=sk.Color(217, 118, 130, int(240 * text_a)), AntiAlias=True))
        canvas.restore()

    return _surface_rgb(surf)


def scene(t: float, frame: int) -> np.ndarray:
    # Shot 1: 0..132 (Opening crimson drop & Orbix emblem)
    if frame < 132:
        return render_shot1(t, frame)

    # Shot 2: 132..384 (Seam split into workspace + SSH detach/reattach coarse_cut)
    if frame < 384:
        if frame < 164:
            p = st.travel(t, 132 / FPS, 164 / FPS)
            plate_a = render_shot1(131 / FPS, 131)
            plate_b = render_workspace_plate(t, frame, mode="quad")
            out = fx.split(plate_a, plate_b, p, axis="y", pivot=0.5, bend=0.28, roll=0.44)
            # Arterial contact light along the opening seam
            rim_y = int(H * 0.5)
            seam = np.zeros((H, W), dtype=np.float32)
            band = max(4, int(24 * math.sin(p * math.pi)))
            seam[max(0, rim_y - band) : min(H, rim_y + band), :] = math.sin(p * math.pi)
            out = fx.spill(out, seam, (235, 12, 42), radius=48, gain=0.95)
        elif frame < 210:
            banner = "SSH CONNECTION LOST — DETACHING..." if frame >= 194 else None
            out = render_workspace_plate(t, frame, mode="quad", ssh_banner=banner)
        elif frame < 230:
            p = st.phase(t, 210 / FPS, 230 / FPS)
            plate_a = render_workspace_plate(209 / FPS, 209, mode="quad", ssh_banner="SSH CONNECTION LOST — DETACHING...")
            plate_b = render_detached_daemon_plate(t)
            out = fx.coarse_cut(plate_a, plate_b, p, cell=44, origin=(960, 560), peak=0.45)
        elif frame < 258:
            out = render_detached_daemon_plate(t)
        elif frame < 278:
            p = st.phase(t, 258 / FPS, 278 / FPS)
            plate_a = render_detached_daemon_plate(257 / FPS)
            plate_b = render_workspace_plate(t, frame, mode="quad", ssh_banner="REATTACHED — 4/4 AGENTS ALIVE")
            out = fx.coarse_cut(plate_a, plate_b, p, cell=44, origin=(960, 560), peak=0.45)
        else:
            banner = "REATTACHED — 4/4 AGENTS ALIVE" if frame < 306 else None
            out = render_workspace_plate(t, frame, mode="quad", ssh_banner=banner)

        a_in = st.arrive(t, 146 / FPS, 162 / FPS)
        a_out = 1.0 - st.phase(t, 372 / FPS, 384 / FPS)
        return draw_editorial_line(out, "Close the window. Every agent keeps running.", 0.075, 48.0, a_in * a_out, y_shift=10 * (1 - a_in))

    # Shot 3: 384..672 (Multi-machine fleet bands + camera focus into BLOCKED alert)
    if frame < 672:
        blocked = frame >= 510
        bp = max(0.0, math.sin((frame - 510) * 0.28)) if blocked else 0.0
        # Camera glides toward sidebar + blocked gpu-rig pane then eases back
        cam = None
        if frame >= 474:
            p_in = st.travel(t, 474 / FPS, 536 / FPS)
            p_out = st.travel(t, 608 / FPS, 660 / FPS)
            z_blend = p_in * (1.0 - p_out)
            if z_blend > 0.002:
                z = st.zoom(1.0, 1.24, z_blend)
                cam = st.Pose.focus((560, 440), (740, 480), z)

        plate_m = render_workspace_plate(t, frame, mode="machines", blocked_gpu=blocked, blocked_pulse=bp, camera=cam)

        if frame < 414:
            p = st.travel(t, 384 / FPS, 414 / FPS)
            plate_prev = render_workspace_plate(383 / FPS, 383, mode="quad")
            out = fx.bands(plate_prev, plate_m, p, cuts=[320, 560, 800], order=[0.22, 0.0, 0.36, 0.14], lag=0.40, blur=26, direction=-1)
        else:
            out = plate_m

        # Arterial contact shockwave spill right when BLOCKED triggers at Frame 510
        if 510 <= frame < 556:
            sp = (frame - 510) / 46.0
            emitter = np.zeros((H, W), dtype=np.float32)
            cv.circle(emitter, (680, 440), int(40 + 260 * sp), float(1.0 - sp), thickness=28)
            out = fx.spill(out, emitter, (255, 22, 42), radius=42, gain=1.0)

        a_in = st.arrive(t, 400 / FPS, 416 / FPS)
        a_out = 1.0 - st.phase(t, 658 / FPS, 672 / FPS)
        return draw_editorial_line(out, "Several machines. One instant signal.", 0.075, 48.0, a_in * a_out, y_shift=10 * (1 - a_in))

    # Shot 4: 672..984 (Agent-native orchestration with fx.Front advancing blood matte)
    if frame < 984:
        helper_done = frame >= 910
        if frame < 730:
            out = render_workspace_plate(t, frame, mode="spawn", helper_spawn=0.0, helper_done=False)
        elif frame < 792:
            p = st.travel(t, 730 / FPS, 792 / FPS)
            plate_before = render_workspace_plate(t, frame, mode="spawn", helper_spawn=0.01, helper_done=False)
            plate_after = render_workspace_plate(t, frame, mode="spawn", helper_spawn=1.0, helper_done=False)
            cover, rim = PRE["spawn_front"].at(p, softness=0.025, width=0.06)
            mixed = fx.matte(plate_before, plate_after, cover)
            out = fx.matte(plate_before, mixed, PRE["right_region"])
            out = fx.spill(out, rim * PRE["right_region"], (255, 24, 46), radius=38, gain=1.05)
        else:
            out = render_workspace_plate(t, frame, mode="spawn", helper_spawn=1.0, helper_done=helper_done)
            if 910 <= frame < 944:
                sp = (frame - 910) / 34.0
                emitter = np.zeros((H, W), dtype=np.float32)
                cv.rectangle(emitter, (1120, 214), (1770, 260), float(1.0 - sp), thickness=-1)
                out = fx.spill(out, emitter, (255, 62, 78), radius=34, gain=0.85)

        a_in = st.arrive(t, 680 / FPS, 696 / FPS)
        a_out = 1.0 - st.phase(t, 970 / FPS, 984 / FPS)
        return draw_editorial_line(out, "Agents spawn panes and drive each other.", 0.075, 48.0, a_in * a_out, y_shift=10 * (1 - a_in))

    # Shot 5: 984..1320 (Arterial ink transfer -> final Blood-Dripping Orbix lockup + 1.5s hold)
    if frame < 1044:
        p = st.travel(t, 984 / FPS, 1044 / FPS)
        # Background smoothly darkens from last workspace plate into void
        bg_ws = render_workspace_plate(983 / FPS, 983, mode="spawn", helper_spawn=1.0, helper_done=True)
        bg_sig = render_final_signature(t, frame, emblem_alpha=0.0)
        w_bg = min(1.0, p * 1.45)
        fade_bg = cv.addWeighted(bg_ws, 1.0 - w_bg, bg_sig, w_bg, 0)
        # 4,800 arterial blood droplets arc inward into the Orbix emblem silhouette
        small_alpha = PRE["transfer"].at(p, sigma=1.15)
        full_alpha = np.clip(cv.resize(small_alpha, (W, H), interpolation=cv.INTER_LINEAR), 0.0, 1.0)
        out = fx.matte(fade_bg, PRE["crimson_plate"], full_alpha)
        out = fx.spill(out, full_alpha * math.sin(p * math.pi), (255, 22, 42), radius=28, gain=0.75)
        # Crossfade smoothly into the full glossy emblem over the final 10 frames of transfer
        if p > 0.80:
            blend_logo = (p - 0.80) / 0.20
            sig = render_final_signature(t, frame, emblem_alpha=1.0)
            out = cv.addWeighted(out, 1.0 - blend_logo, sig, blend_logo, 0)
        return out

    return render_final_signature(t, frame, emblem_alpha=1.0)


# ---------------------------------------------------------------------------
# Original Procedural 48 kHz Stereo Score & Liquid-Blood Foley Synthesis
# ---------------------------------------------------------------------------


def _write_wav(path: Path, stereo: np.ndarray):
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(stereo, -0.999, 0.999)
    pcm = (clipped * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def synthesize_audio():
    """Generate deterministic original dark-industrial D-minor score + liquid-blood foley cues."""
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026)

    # 1. Original 22.5s dark cinematic blood-pulse score @ 120 BPM (D minor)
    dur = SECONDS + 0.6
    n = int(dur * SAMPLE_RATE)
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE

    # Deep D1 (36.71 Hz) & D2 (73.42 Hz) arterial bass bed with evolving chord roots
    # Chord progression: Dm (0..6.4s) -> Bb (6.4..11.2s) -> Gm (11.2..16.4s) -> Dm (16.4..22s)
    root = np.full(n, 73.42)
    root[(t >= 6.4) & (t < 11.2)] = 58.27
    root[(t >= 11.2) & (t < 16.4)] = 65.41
    # Smooth pitch glide across transitions
    kernel = np.ones(2400) / 2400.0
    root = np.convolve(root, kernel, mode="same")
    phase = 2 * np.pi * np.cumsum(root) / SAMPLE_RATE

    # Warm detuned bowed dark-pad harmonics (left/right slight stereo detune)
    pad_l = (
        0.38 * np.sin(phase)
        + 0.22 * np.sin(phase * 1.498 + 0.4)   # fifth
        + 0.16 * np.sin(phase * 2.003 + 1.1)   # octave
        + 0.10 * np.sin(phase * 2.378)         # minor third above octave
    )
    pad_r = (
        0.38 * np.sin(phase * 1.0015 + 0.2)
        + 0.22 * np.sin(phase * 1.501)
        + 0.16 * np.sin(phase * 1.997 + 0.7)
        + 0.10 * np.sin(phase * 2.382 + 0.5)
    )
    pad_env = np.clip((t - 0.25) / 1.4, 0, 1) * np.clip((21.4 - t) / 1.8, 0, 1)

    # Heartbeat sub-bass double-thump every 1.0s (60 BPM heartbeat locked to 120 BPM grid)
    sub = np.zeros(n, dtype=np.float64)
    for beat_s in np.arange(0.30, 19.8, 1.0):
        for offset, amp in ((0.0, 0.78), (0.25, 0.42)):
            s0 = int((beat_s + offset) * SAMPLE_RATE)
            ln = int(0.24 * SAMPLE_RATE)
            if s0 + ln < n:
                lt_arr = np.arange(ln) / SAMPLE_RATE
                f_sweep = 78.0 * np.exp(-lt_arr * 15.0) + 34.0
                ph = 2 * np.pi * np.cumsum(f_sweep) / SAMPLE_RATE
                sub[s0 : s0 + ln] += amp * np.sin(ph) * np.exp(-lt_arr * 11.5)

    # Crisp dark-tech 16th-note pulse during workspace proof (2.2s .. 16.4s)
    arp_l = np.zeros(n, dtype=np.float64)
    arp_r = np.zeros(n, dtype=np.float64)
    notes = [293.66, 349.23, 440.0, 523.25, 440.0, 349.23, 329.63, 293.66]
    step_s = 0.125  # 16th note at 120 BPM
    for idx, ts in enumerate(np.arange(2.20, 16.40, step_s)):
        s0 = int(ts * SAMPLE_RATE)
        ln = int(0.11 * SAMPLE_RATE)
        if s0 + ln < n:
            lt_arr = np.arange(ln) / SAMPLE_RATE
            freq = notes[idx % len(notes)]
            tone = (0.65 * np.sin(2 * np.pi * freq * lt_arr) + 0.35 * np.sin(4 * np.pi * freq * lt_arr)) * np.exp(-lt_arr * 26.0)
            pan = 0.5 + 0.35 * math.sin(idx * 0.9)
            arp_l[s0 : s0 + ln] += 0.15 * tone * (1.0 - pan * 0.5)
            arp_r[s0 : s0 + ln] += 0.15 * tone * (0.5 + pan * 0.5)

    bed_l = (0.34 * pad_l * pad_env + 0.42 * sub + arp_l) * 0.72
    bed_r = (0.34 * pad_r * pad_env + 0.42 * sub + arp_r) * 0.72
    bed_path = SFX_DIR / "score_bed.wav"
    _write_wav(bed_path, np.column_stack((bed_l, bed_r)))

    # 2. Dedicated Foley Cues (all have sharp, deterministic attack around hit_ms=24ms)
    def save_cue(name: str, length_s: float, gen):
        ln = int(length_s * SAMPLE_RATE)
        lt_arr = np.arange(ln, dtype=np.float64) / SAMPLE_RATE
        sig = gen(lt_arr)
        if sig.ndim == 1:
            sig = np.column_stack((sig, sig))
        peak = float(np.max(np.abs(sig))) or 1.0
        p = SFX_DIR / f"{name}.wav"
        _write_wav(p, sig / peak * 0.92)
        return str(p)

    # Wet liquid blood drop impact (hit at 24ms)
    drop_impact = save_cue(
        "drop_impact",
        0.55,
        lambda x: (
            np.where(
                x >= 0.024,
                0.85 * np.sin(2 * np.pi * (110 * np.exp(-(x - 0.024) * 18) + 38) * (x - 0.024)) * np.exp(-(x - 0.024) * 9.5)
                + 0.48 * np.sin(2 * np.pi * (420 + 680 * (x - 0.024) * 8) * (x - 0.024)) * np.exp(-(x - 0.024) * 32.0)
                + 0.18 * rng.standard_normal(len(x)) * np.exp(-(x - 0.024) * 38.0),
                0.0,
            )
        ),
    )

    # Seam split crimson whoosh + metallic slice (hit at 32ms)
    seam_tear = save_cue(
        "seam_tear",
        0.48,
        lambda x: (
            np.exp(-((x - 0.032) ** 2) / (2 * 0.045**2)) * 0.55 * rng.standard_normal(len(x))
            + np.where(x >= 0.030, 0.72 * np.sin(2 * np.pi * (180 * np.exp(-(x - 0.030) * 12) + 52) * (x - 0.030)) * np.exp(-(x - 0.030) * 11.0), 0.0)
        ),
    )

    # Relay snap (disconnect / reconnect)
    relay_snap = save_cue(
        "relay_snap",
        0.26,
        lambda x: np.where(
            x >= 0.018,
            0.75 * np.sin(2 * np.pi * 880 * (x - 0.018)) * np.exp(-(x - 0.018) * 42.0)
            + 0.55 * np.sin(2 * np.pi * 165 * (x - 0.018)) * np.exp(-(x - 0.018) * 24.0),
            0.0,
        ),
    )

    # Urgent dark harmonic crimson BLOCKED ping
    blocked_ping = save_cue(
        "blocked_ping",
        0.65,
        lambda x: np.where(
            x >= 0.020,
            (0.65 * np.sin(2 * np.pi * 587.33 * (x - 0.020)) + 0.45 * np.sin(2 * np.pi * 622.25 * (x - 0.020)))
            * np.exp(-(x - 0.020) * 7.5),
            0.0,
        ),
    )

    # Advancing liquid surge
    matte_surge = save_cue(
        "matte_surge",
        0.72,
        lambda x: (
            np.exp(-((x - 0.14) ** 2) / (2 * 0.11**2))
            * (0.45 * rng.standard_normal(len(x)) + 0.55 * np.sin(2 * np.pi * (95 + 160 * x) * x))
        ),
    )

    # Crisp DONE completion chord (D5 + A5)
    done_chime = save_cue(
        "done_chime",
        0.60,
        lambda x: np.where(
            x >= 0.020,
            (0.60 * np.sin(2 * np.pi * 587.33 * (x - 0.020)) + 0.45 * np.sin(2 * np.pi * 880.0 * (x - 0.020)))
            * np.exp(-(x - 0.020) * 8.5),
            0.0,
        ),
    )

    # Delicate wet blood droplet plink
    drip_drop = save_cue(
        "drip_drop",
        0.28,
        lambda x: np.where(
            x >= 0.018,
            0.90 * np.sin(2 * np.pi * (540 + 1450 * (x - 0.018)) * (x - 0.018)) * np.exp(-(x - 0.018) * 34.0),
            0.0,
        ),
    )

    cues = [
        st.Cue(drop_impact, 18, 24, 0, 0.50, -5.0, "Opening blood impact", pan=0.0),
        st.Cue(seam_tear, 132, 32, 0, 0.44, -7.0, "Emblem seam split", pan=0.0),
        st.Cue(relay_snap, 210, 18, 0, 0.22, -9.0, "SSH detach snap", pan=-0.15),
        st.Cue(relay_snap, 258, 18, 0, 0.22, -8.5, "Client reattach lock", pan=0.15, speed=1.18),
        st.Cue(seam_tear, 384, 32, 0, 0.44, -8.0, "Multi-machine bands sweep", pan=-0.2, speed=1.12),
        st.Cue(blocked_ping, 510, 20, 0, 0.60, -7.5, "gpu-rig BLOCKED beacon", pan=-0.25),
        st.Cue(matte_surge, 730, 120, 0, 0.68, -8.0, "Advancing blood matte spawn", pan=0.22),
        st.Cue(done_chime, 910, 20, 0, 0.55, -8.5, "Helper tests passed DONE", pan=0.25),
        st.Cue(drop_impact, 1044, 24, 0, 0.52, -6.0, "Arterial transfer lockup", pan=0.0),
        st.Cue(drip_drop, 1155, 18, 0, 0.24, -10.0, "Final blood droplet release", pan=0.06),
    ]
    ducks = [
        (18, 0.08, 0.22, 3.5),
        (510, 0.06, 0.25, 3.0),
        (1044, 0.10, 0.30, 4.0),
    ]
    return str(bed_path), cues, ducks


def main():
    global PRE
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    PRE = build_precomputed()

    print("Synthesizing 48 kHz stereo score & blood-foley stems...")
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
        cuts=(132, 210, 258, 384, 672, 984),
        crf=16,
        threads=max(2, min(6, (os.cpu_count() or 4))),
    )

    print(f"Mastering audio (-14.5 LUFS) and muxing Rec.709 deliverable -> {FINAL_MP4}...")
    st.finish(
        str(PICTURE_MP4),
        str(FINAL_MP4),
        SECONDS,
        FPS,
        bed=(bed_path, 0.0),
        cues=cues,
        ducks=ducks,
        fade=0.9,
        lufs=-14.5,
        log=str(WORK_DIR / "cues.json"),
    )
    print("Done:", FINAL_MP4, f"({FINAL_MP4.stat().st_size / (1024 * 1024):.2f} MiB)")


if __name__ == "__main__":
    main()
