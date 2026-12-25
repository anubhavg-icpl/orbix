#!/usr/bin/env python3
"""Orbix v1.0.0 Desktop, Multi-Arch Mesh & Blood Companion Showcase (1920x1080 @ 60 fps, 20.0 s).

Directed and built with Cinetic Studio v3 (`fx`, `kinetic`, `lettering`, `stage`).
Covers:
  - Shot 1 (0.0s..4.5s): orbix-app + orbix-shell Linux GPUI desktop, .blood syntax, fx.Front -> Bloodhound Win98 mod
  - Shot 2 (4.5s..9.0s): fx.split -> orbix-core (oc 1.0.0) SSH + Iroh TLS mesh (x86_64 & ARM64 static musl)
  - Shot 3 (9.0s..15.0s): fx.bands -> Blood v0.0.23 BFS proofs, 19.8 GB/s C-ABI SIMD race, & 9.6 KB WASM meniscus wave
  - Shot 4 (15.0s..20.0s): fx.coarse_cut + fx.Transfer (4,800 crimson droplets) -> dripping Orbix v1.0.0 signature
"""

from __future__ import annotations

import math
import os
import sys
import threading
import wave
from pathlib import Path

import numpy as np
import skia as sk

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILL_SCRIPTS = Path("/home/anubhavg/.gemini/config/skills/cinetic-studio/scripts")
if not SKILL_SCRIPTS.exists():
    SKILL_SCRIPTS = Path.home() / ".agents/skills/cinetic-studio/scripts"
sys.path.insert(0, str(SKILL_SCRIPTS))

import fx  # noqa: E402
import kinetic as kn  # noqa: E402
import stage as st  # noqa: E402

W, H = 1920, 1080
FPS = 60
SECONDS = 20.0
TOTAL_FRAMES = int(round(SECONDS * FPS))  # 1200
SAMPLE_RATE = 48000

FONT_SANS = str(REPO_ROOT / "orbix-app/assets/fonts/Geist.ttf")
FONT_MONO = str(REPO_ROOT / "orbix-app/assets/fonts/JetBrainsMono-Variable.ttf")

WORK_DIR = REPO_ROOT / ".local/cinetic-showcase-work"
SFX_DIR = WORK_DIR / "sfx"
PICTURE_MP4 = WORK_DIR / "picture.mp4"
CUES_JSON = WORK_DIR / "cues.json"
FINAL_MP4 = REPO_ROOT / "assets/orbix-blood-showcase.mp4"

# Bloodhound Red Palette
C_VOID = sk.Color(7, 1, 3)
C_PANEL = sk.Color(16, 4, 7)
C_SURFACE = sk.Color(26, 6, 11)
C_RAISED = sk.Color(44, 9, 18)
C_WIN98_DESK = sk.Color(59, 7, 14)       # #3b070e authentic Bloodhound Win98 desktop
C_WIN98_NAVY = sk.Color(89, 2, 11)       # #59020b Bloodhound Win98 titlebar start
C_WIN98_FACE = sk.Color(228, 206, 210)   # warm tinted classic chrome
C_BORDER = sk.Color(102, 16, 32)
C_CRIMSON = sk.Color(217, 4, 41)         # #d90429
C_ARTERIAL = sk.Color(255, 26, 45)       # #ff1a2d
C_SIGNAL = sk.Color(255, 92, 108)        # #ff5c6c
C_OXBLOOD = sk.Color(74, 2, 14)
C_IVORY = sk.Color(247, 232, 235)
C_ROSE = sk.Color(227, 194, 201)
C_MUTED = sk.Color(178, 120, 132)

_TLS = threading.local()
PRE: dict = {}


def _tls():
    res = getattr(_TLS, "res", None)
    if res is None:
        res = {
            "surface": sk.Surface(W, H),
            "sans": sk.Typeface.MakeFromFile(FONT_SANS),
            "mono": sk.Typeface.MakeFromFile(FONT_MONO),
        }
        _TLS.res = res
    return res


def _rgb(surface: sk.Surface) -> np.ndarray:
    arr = surface.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)
    return np.ascontiguousarray(arr[:, :, :3])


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
    r = 980.0 + 100.0 * pulse
    shader = sk.GradientShader.MakeRadial(
        (cx, cy),
        r,
        [sk.Color(int(40 + 24 * pulse), 5, 11), sk.Color(16, 3, 7), sk.Color(7, 1, 3)],
        [0.0, 0.52, 1.0],
        sk.TileMode.kClamp,
    )
    canvas.drawRect(sk.Rect.MakeWH(W, H), sk.Paint(Shader=shader))
    gp = sk.Paint(Color=sk.Color(90, 14, 28, int(20 + 10 * pulse)), StrokeWidth=1.0)
    for gx in range(160, W, 160):
        canvas.drawLine(gx, 0, gx, H, gp)
    for gy in range(135, H, 135):
        canvas.drawLine(0, gy, W, gy, gp)


def draw_centered(canvas: sk.Canvas, text: str, size: float, cx: float, cy: float, color, tf):
    font = sk.Font(tf, size)
    w = font.measureText(text)
    m = font.getMetrics()
    canvas.drawString(text, cx - w * 0.5, cy - (m.fAscent + m.fDescent) * 0.5, font, sk.Paint(Color=color, AntiAlias=True))


def draw_liquid_drop(canvas: sk.Canvas, x: float, y: float, r: float, stretch: float = 1.0, alpha: float = 1.0):
    if alpha <= 0.01 or r <= 0.6:
        return
    h = r * 2.4 * stretch
    p = sk.Path()
    p.moveTo(x, y - h)
    p.cubicTo(x + r * 0.36, y - h * 0.42, x + r * 1.14, y - r * 0.12, x + r, y + r * 0.38)
    p.cubicTo(x + r * 0.85, y + r * 1.12, x - r * 0.85, y + r * 1.12, x - r, y + r * 0.38)
    p.cubicTo(x - r * 1.14, y - r * 0.12, x - r * 0.36, y - h * 0.42, x, y - h)
    p.close()
    a = int(max(0, min(255, round(255 * alpha))))
    sh = sk.GradientShader.MakeRadial(
        (x - r * 0.25, y - r * 0.1), r * 1.7,
        [sk.Color(255, 38, 56, a), sk.Color(217, 4, 41, a), sk.Color(90, 0, 14, a)],
        [0.0, 0.55, 1.0], sk.TileMode.kClamp,
    )
    canvas.drawPath(p, sk.Paint(Shader=sh, AntiAlias=True))
    canvas.drawOval(
        sk.Rect.MakeXYWH(x - r * 0.45, y - r * 0.30, r * 0.35, r * 0.60),
        sk.Paint(Color=sk.Color(255, 232, 236, int(190 * alpha)), AntiAlias=True),
    )


def draw_orbix_emblem(canvas: sk.Canvas, cx: float, cy: float, radius: float, drip_p: float = 1.0, glow: float = 1.0):
    if glow > 0.01:
        bl = sk.GradientShader.MakeRadial(
            (cx, cy), radius * 2.1,
            [sk.Color(255, 22, 42, int(88 * glow)), sk.Color(175, 4, 28, int(36 * glow)), sk.Color(16, 4, 7, 0)],
            [0.0, 0.45, 1.0], sk.TileMode.kClamp,
        )
        canvas.drawCircle(cx, cy, radius * 2.1, sk.Paint(Shader=bl))
    rect = sk.Rect.MakeLTRB(cx - radius, cy - radius, cx + radius, cy + radius)
    rp = sk.Paint(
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
    for deg in (-72, 48, 168):
        canvas.drawArc(rect, deg, 96, False, rp)
    canvas.drawCircle(cx, cy, radius * 0.66, sk.Paint(Color=C_PANEL, AntiAlias=True))
    canvas.drawCircle(cx, cy, radius * 0.66, sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=3.0, Color=C_BORDER, AntiAlias=True))
    s = radius * 0.30
    chev = sk.Path()
    chev.moveTo(cx - s * 0.85, cy - s * 0.52)
    chev.lineTo(cx - s * 0.06, cy)
    chev.lineTo(cx - s * 0.85, cy + s * 0.52)
    canvas.drawPath(chev, sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=radius * 0.11, StrokeCap=sk.Paint.kRound_Cap, StrokeJoin=sk.Paint.kRound_Join, Color=C_IVORY, AntiAlias=True))
    canvas.drawLine(cx + s * 0.12, cy + s * 0.50, cx + s * 0.88, cy + s * 0.50, sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=radius * 0.11, StrokeCap=sk.Paint.kRound_Cap, Color=C_ARTERIAL, AntiAlias=True))
    if drip_p > 0.01:
        for rx, dlen, dr in ((-0.54, 0.38, 0.11), (-0.06, 0.58, 0.14), (0.48, 0.42, 0.115)):
            dx = cx + rx * radius
            top = cy + radius * 0.86
            bot = top + dlen * radius * drip_p
            canvas.drawLine(dx, top, dx, bot, sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=max(3.0, dr * radius * 0.7), StrokeCap=sk.Paint.kRound_Cap, Color=C_CRIMSON, AntiAlias=True))
            draw_liquid_drop(canvas, dx, bot + dr * radius * 0.5, dr * radius, stretch=1.15, alpha=min(1.0, drip_p * 1.4))


def render_shot1_gpui(frame: int) -> np.ndarray:
    """Shot 1a (f 0..144): Native Linux GPUI orbix-app + .blood syntax + QuickJS JIT mods."""
    res = _tls()
    surf = res["surface"]
    c = surf.getCanvas()
    draw_backdrop(c, pulse=0.25 + 0.20 * math.sin(frame * 0.08))

    draw_centered(c, "01 · NATIVE LINUX x86_64 GPUI DESKTOP", 23, W * 0.5, 92, C_SIGNAL, res["mono"])
    c.drawPath(PRE["s1_title"].path, sk.Paint(Color=C_IVORY, AntiAlias=True))

    # Main GPUI app frame sliding in crisply within 0.3s
    ent = _ease_expo(min(1.0, (frame + 2) / 18.0))
    wx, wy, ww, wh = 150, 232 + 28 * (1.0 - ent), 1620, 740
    rr = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(wx, wy, ww, wh), 22, 22)
    c.drawRRect(rr, sk.Paint(Color=C_PANEL, AntiAlias=True))
    c.drawRRect(rr, sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=2.5, Color=C_CRIMSON, AntiAlias=True))

    # Top title bar
    c.drawRoundRect(sk.Rect.MakeXYWH(wx + 2, wy + 2, ww - 4, 58), 20, 20, sk.Paint(Color=C_RAISED, AntiAlias=True))
    c.drawString("orbix-app 1.0.0   ·   Wayland / X11 / Vulkan   ·   Zero Electron", wx + 32, wy + 38, sk.Font(res["mono"], 20), sk.Paint(Color=C_ROSE, AntiAlias=True))
    c.drawString("37 MB .tar.gz", wx + ww - 186, wy + 38, sk.Font(res["mono"], 20), sk.Paint(Color=C_SIGNAL, AntiAlias=True))

    # Left sidebar rail (Bloodhound agent tree + blood program icon)
    sx, sy, sw, sh = wx + 24, wy + 80, 390, wh - 104
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx, sy, sw, sh), 14, 14), sk.Paint(Color=C_SURFACE, AntiAlias=True))
    c.drawString("WORKTREES & AGENTS", sx + 22, sy + 40, sk.Font(res["mono"], 18), sk.Paint(Color=C_SIGNAL, AntiAlias=True))
    rows = [
        ("blood test · orbix-verify", "PROVED", C_ARTERIAL, True),
        ("claude-code · main", "WORKING", C_SIGNAL, False),
        ("bgrep · SIMD search", "655 MB/s", C_ROSE, False),
        ("orbix-shell · QuickJS", "269/269 OK", C_ROSE, False),
        ("oc · aarch64-musl", "CONNECTED", C_MUTED, False),
    ]
    for ri, (lbl, badge, bcol, active) in enumerate(rows):
        ry = sy + 68 + ri * 106
        box_col = sk.Color(52, 9, 19) if active else sk.Color(20, 5, 9)
        c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + 16, ry, sw - 32, 88), 12, 12), sk.Paint(Color=box_col, AntiAlias=True))
        if active:
            c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(sx + 16, ry, sw - 32, 88), 12, 12), sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=2.0, Color=C_ARTERIAL, AntiAlias=True))
        # Blood droplet icon on first row
        if ri == 0:
            draw_liquid_drop(c, sx + 42, ry + 44, 10.0, stretch=1.2, alpha=1.0)
            c.drawString(lbl, sx + 64, ry + 38, sk.Font(res["mono"], 18), sk.Paint(Color=C_IVORY, AntiAlias=True))
        else:
            c.drawString(lbl, sx + 32, ry + 38, sk.Font(res["mono"], 18), sk.Paint(Color=C_IVORY, AntiAlias=True))
        c.drawString(badge, sx + 32, ry + 68, sk.Font(res["mono"], 17), sk.Paint(Color=bcol, AntiAlias=True))

    # Center-Right panel: Live .blood syntax-highlighted code pane with animated scan highlight
    ex, ey, ew, eh = wx + 438, wy + 80, ww - 462, wh - 104
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(ex, ey, ew, eh), 14, 14), sk.Paint(Color=sk.Color(19, 4, 8), AntiAlias=True))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(ex, ey, ew, eh), 14, 14), sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=1.5, Color=C_BORDER, AntiAlias=True))
    c.drawString("blood/orbix-kernels/main.blood   ·   .blood syntax highlighter", ex + 26, ey + 40, sk.Font(res["mono"], 19), sk.Paint(Color=C_SIGNAL, AntiAlias=True))

    code_lines = [
        ("@export(\"orbix_vt_prescan\")", C_ARTERIAL),
        ("pub fn vt_prescan(buf: [u8]) -> u64 {", C_IVORY),
        ("    let mut pos: u64 = 0;", C_ROSE),
        ("    while pos + 32 <= buf.len() {", C_IVORY),
        ("        let v = std.simd.u8x32.load_slice(buf, pos);", C_SIGNAL),
        ("        let ctrl = (v < lo) | (v > hi);", C_ROSE),
        ("        if ctrl.any() { return pos + ctrl.bitmask().tz(); }", C_IVORY),
        ("        pos += 32;", C_ROSE),
        ("    }", C_IVORY),
        ("    // @budget(max_heap_allocs: 0) -> 19.8 GB/s verified", C_MUTED),
        ("}", C_IVORY),
    ]
    active_line = int((frame / 11.0)) % len(code_lines)
    for li, (line, lcol) in enumerate(code_lines):
        ly = ey + 96 + li * 48
        if li == active_line:
            c.drawRect(sk.Rect.MakeXYWH(ex + 14, ly - 28, ew - 28, 40), sk.Paint(Color=sk.Color(58, 10, 20, 185)))
        c.drawString(f"{li + 1:2d}", ex + 26, ly, sk.Font(res["mono"], 20), sk.Paint(Color=C_MUTED, AntiAlias=True))
        c.drawString(line, ex + 74, ly, sk.Font(res["mono"], 22), sk.Paint(Color=lcol, AntiAlias=True))

    return _rgb(surf)


def render_shot1_win98(frame: int) -> np.ndarray:
    """Shot 1b (f 144..270): Bloodhound Red Win98 Desktop Mod (authentic #3b070e + #59020b->#d90429)."""
    res = _tls()
    surf = res["surface"]
    c = surf.getCanvas()
    lf = max(0, frame - 144)

    # Authentic Bloodhound Win98 #3b070e crimson desktop surface
    c.drawRect(sk.Rect.MakeWH(W, H), sk.Paint(Color=C_WIN98_DESK))
    # Subtle radial vignette over Win98 desktop
    vig = sk.GradientShader.MakeRadial(
        (W * 0.5, H * 0.48), 1080.0,
        [sk.Color(92, 10, 22, 120), sk.Color(30, 3, 7, 190)],
        [0.0, 1.0], sk.TileMode.kClamp,
    )
    c.drawRect(sk.Rect.MakeWH(W, H), sk.Paint(Shader=vig))

    draw_centered(c, "01 · BLOODHOUND RED WIN98 MOD  ·  269 / 269 BUN TESTS PASS", 23, W * 0.5, 92, C_IVORY, res["mono"])
    c.drawPath(PRE["s1b_title"].path, sk.Paint(Color=C_IVORY, AntiAlias=True))

    # Classic beveled Win98 window with Bloodhound Red titlebar gradient (#59020b -> #d90429)
    wx, wy, ww, wh = 270, 240, 1380, 680
    # Bevel border
    c.drawRect(sk.Rect.MakeXYWH(wx - 4, wy - 4, ww + 8, wh + 8), sk.Paint(Color=sk.Color(246, 224, 228)))
    c.drawRect(sk.Rect.MakeXYWH(wx, wy, ww + 4, wh + 4), sk.Paint(Color=sk.Color(48, 4, 10)))
    c.drawRect(sk.Rect.MakeXYWH(wx, wy, ww, wh), sk.Paint(Color=C_PANEL))

    tb_grad = sk.GradientShader.MakeLinear(
        [(wx, wy), (wx + ww, wy)], [C_WIN98_NAVY, C_CRIMSON, C_ARTERIAL], [0.0, 0.65, 1.0]
    )
    c.drawRect(sk.Rect.MakeXYWH(wx + 6, wy + 6, ww - 12, 54), sk.Paint(Shader=tb_grad))
    c.drawString("Orbix 98 — Bloodhound Crimson Desktop", wx + 24, wy + 40, sk.Font(res["sans"], 25), sk.Paint(Color=C_IVORY, AntiAlias=True))

    # Classic square close/max/min buttons
    for bi, sym in enumerate(("—", "□", "×")):
        bx = wx + ww - 140 + bi * 42
        c.drawRect(sk.Rect.MakeXYWH(bx, wy + 14, 34, 34), sk.Paint(Color=C_WIN98_FACE))
        draw_centered(c, sym, 22, bx + 17, wy + 31, C_VOID, res["mono"])

    # Live terminal inside Win98 frame with animated pulse
    lines = [
        ("C:\\ORBIX> orbix --version", C_IVORY),
        ("orbix 1.0.0 (Bloodhound Red)", C_ARTERIAL),
        ("C:\\ORBIX> bun run test:scripts", C_IVORY),
        (" 269 pass   0 fail   2261 expect() calls", C_SIGNAL),
        ("C:\\ORBIX> theme active", C_IVORY),
        ("desktop=#3b070e  title=#59020b->#d90429  accent=#7a0210", C_ROSE),
    ]
    shown = min(len(lines), 2 + int(lf / 14))
    for i in range(shown):
        text, col = lines[i]
        c.drawString(text, wx + 46, wy + 136 + i * 74, sk.Font(res["mono"], 28), sk.Paint(Color=col, AntiAlias=True))

    # Blinking cursor at bottom line
    if (lf // 12) % 2 == 0:
        cy = wy + 136 + shown * 74 - 16
        c.drawRect(sk.Rect.MakeXYWH(wx + 46, cy - 22, 18, 30), sk.Paint(Color=C_ARTERIAL))

    # Classic Win98 Taskbar along bottom with Start button & Bloodhound clock
    c.drawRect(sk.Rect.MakeXYWH(0, H - 64, W, 64), sk.Paint(Color=sk.Color(42, 6, 12)))
    c.drawLine(0, H - 64, W, H - 64, sk.Paint(Color=C_CRIMSON, StrokeWidth=2.5))
    c.drawRoundRect(sk.Rect.MakeXYWH(18, H - 54, 152, 44), 4, 4, sk.Paint(Color=C_CRIMSON))
    draw_centered(c, "START", 22, 94, H - 32, C_IVORY, res["sans"])
    c.drawString("orbix-app 1.0.0  ·  Bloodhound Win98", 196, H - 25, sk.Font(res["mono"], 20), sk.Paint(Color=C_ROSE, AntiAlias=True))
    c.drawString("100% BLOOD RED", W - 220, H - 25, sk.Font(res["mono"], 20), sk.Paint(Color=C_SIGNAL, AntiAlias=True))

    return _rgb(surf)


def render_shot2_mesh(frame: int) -> np.ndarray:
    """Shot 2 (f 270..540): orbix-core (oc 1.0.0) SSH + Iroh TLS multi-arch mesh (x86_64 & ARM64)."""
    res = _tls()
    surf = res["surface"]
    c = surf.getCanvas()
    lf = max(0, frame - 270)  # 0..270
    draw_backdrop(c, pulse=0.30 + 0.25 * math.sin(lf * 0.10))

    draw_centered(c, "02 · ORBIX-CORE (oc 1.0.0)  ·  RUST TLS / SSH MESH", 23, W * 0.5, 92, C_SIGNAL, res["mono"])
    c.drawPath(PRE["s2_title"].path, sk.Paint(Color=C_IVORY, AntiAlias=True))

    # Three topology nodes
    nodes = [
        (360, 560, "LOCAL WORKSTATION", "orbix + orbix-app", "Endpoint Gen 1 Floor", False),
        (960, 560, "IROH + SSH RELAY", "orbix-core (oc)", "aws-lc-rs · Rust Crypto", True),
        (1560, 410, "LINUX x86_64", "24 MB static musl", "8.9 MB .tar.gz · HTTP 200", False),
        (1560, 720, "LINUX AARCH64", "21 MB static musl", "Zig 0.16.0 ARM64 cross", False),
    ]

    # Animated glowing packet lines connecting Workstation -> Hub -> x86_64 & aarch64
    paths = [
        ((540, 560), (760, 560)),
        ((1160, 520), (1380, 410)),
        ((1160, 600), (1380, 720)),
    ]
    for pi, ((x0, y0), (x1, y1)) in enumerate(paths):
        c.drawLine(x0, y0, x1, y1, sk.Paint(Color=C_BORDER, StrokeWidth=4.0, AntiAlias=True))
        # Animated traveling crimson packet pulses
        for k in range(3):
            u = (lf * 0.018 + k / 3.0 + pi * 0.17) % 1.0
            px = x0 + (x1 - x0) * u
            py = y0 + (y1 - y0) * u
            c.drawCircle(px, py, 12.0, sk.Paint(Color=sk.Color(255, 26, 45, 90), AntiAlias=True))
            c.drawCircle(px, py, 6.0, sk.Paint(Color=C_ARTERIAL, AntiAlias=True))

    for nx, ny, tag, title, sub, is_hub in nodes:
        nw, nh = (420, 290) if is_hub else (370, 230)
        rect = sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(nx - nw * 0.5, ny - nh * 0.5, nw, nh), 22, 22)
        c.drawRRect(rect, sk.Paint(Color=sk.Color(36, 7, 14) if is_hub else C_SURFACE, AntiAlias=True))
        c.drawRRect(
            rect,
            sk.Paint(
                Style=sk.Paint.kStroke_Style,
                StrokeWidth=3.5 if is_hub else 2.0,
                Color=C_ARTERIAL if is_hub else C_CRIMSON,
                AntiAlias=True,
            ),
        )
        draw_centered(c, tag, 19, nx, ny - nh * 0.28, C_SIGNAL, res["mono"])
        draw_centered(c, title, 34 if is_hub else 28, nx, ny, C_IVORY, res["sans"])
        draw_centered(c, sub, 20, nx, ny + nh * 0.27, C_ROSE, res["mono"])

    # Live reconnect proof strip along bottom
    st_text = "RECONNECTING..." if (115 <= lf < 145) else "302 / 302 CORE TESTS PASS   ·   INDEPENDENT RECONNECTS ACTIVE"
    st_col = C_ARTERIAL if (115 <= lf < 145) else C_ROSE
    draw_centered(c, st_text, 23, W * 0.5, 956, st_col, res["mono"])
    return _rgb(surf)


def render_shot3_blood(frame: int) -> np.ndarray:
    """Shot 3 (f 540..900): Blood v0.0.23 formal BFS proofs, 19.8 GB/s SIMD race, & 9.6 KB WASM meniscus."""
    res = _tls()
    surf = res["surface"]
    c = surf.getCanvas()
    lf = max(0, frame - 540)  # 0..360
    draw_backdrop(c, pulse=0.32 + 0.24 * math.sin(lf * 0.11))

    draw_centered(c, "03 · ANOMALYCO/BLOOD v0.0.23  ·  6 ZERO-GC COMPANION PACKAGES", 23, W * 0.5, 92, C_SIGNAL, res["mono"])
    c.drawPath(PRE["s3_title"].path, sk.Paint(Color=C_IVORY, AntiAlias=True))

    # Left card: orbix-verify BFS State Space + Mutant Caught Proof
    lx, ly, lw, lh = 110, 238, 820, 740
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(lx, ly, lw, lh), 24, 24), sk.Paint(Color=C_SURFACE, AntiAlias=True))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(lx, ly, lw, lh), 24, 24), sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=2.5, Color=C_CRIMSON, AntiAlias=True))
    c.drawString("BLOOD/ORBIX-VERIFY  ·  EXHAUSTIVE BFS", lx + 30, ly + 48, sk.Font(res["mono"], 20), sk.Paint(Color=C_SIGNAL, AntiAlias=True))

    p_bfs = _ease_out(min(1.0, lf / 96.0))
    c.drawString(f"{int(round(786 * p_bfs))} states PROVED", lx + 30, ly + 132, sk.Font(res["sans"], 54), sk.Paint(Color=C_IVORY, AntiAlias=True))
    c.drawString(f"{int(round(5544 * p_bfs)):,} transitions  ·  mutant caught in 2 steps", lx + 30, ly + 182, sk.Font(res["mono"], 21), sk.Paint(Color=C_ROSE, AntiAlias=True))

    # Animated BFS graph lattice
    cx, cy = lx + lw * 0.5, ly + 425
    pts = []
    for ring in (1, 2, 3):
        cnt = ring * 8
        for j in range(cnt):
            a = (j / cnt) * 2.0 * math.pi + lf * (0.008 if ring % 2 else -0.006)
            rx = ring * 94.0
            ry = ring * 56.0
            pts.append((cx + math.cos(a) * rx, cy + math.sin(a) * ry, ring))
    lit_n = int(len(pts) * p_bfs)
    for idx, (px, py, ring) in enumerate(pts):
        lit = idx <= lit_n
        c.drawLine(cx, cy, px, py, sk.Paint(Color=sk.Color(217, 4, 41, 80 if lit else 18), StrokeWidth=1.5, AntiAlias=True))
        c.drawCircle(px, py, 6.0 if lit else 3.5, sk.Paint(Color=C_ARTERIAL if lit else C_OXBLOOD, AntiAlias=True))
    c.drawCircle(cx, cy, 16, sk.Paint(Color=C_IVORY, AntiAlias=True))
    c.drawCircle(cx, cy, 9, sk.Paint(Color=C_ARTERIAL, AntiAlias=True))

    c.drawString("plugins/orbix-blood: triage · pulse · focus-blocked · 0 lint", lx + 30, ly + lh - 34, sk.Font(res["mono"], 19), sk.Paint(Color=C_SIGNAL, AntiAlias=True))

    # Right top card: SIMD Throughput Race (19.8 GB/s vs 655 MB/s)
    rx, ry, rw, rh = 980, 238, 830, 360
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx, ry, rw, rh), 24, 24), sk.Paint(Color=C_SURFACE, AntiAlias=True))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(rx, ry, rw, rh), 24, 24), sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=2.5, Color=C_ARTERIAL, AntiAlias=True))
    c.drawString("C-ABI SIMD KERNELS  ·  ZERO HEAP ALLOCS", rx + 30, ry + 48, sk.Font(res["mono"], 20), sk.Paint(Color=C_SIGNAL, AntiAlias=True))

    p_r = _ease_expo(min(1.0, max(0.0, (lf - 16) / 72.0)))
    bars = [
        ("orbix-kernels u8x32", f"{19.8 * p_r:4.1f} GB/s", 0.96 * p_r, C_ARTERIAL),
        ("orbix-tools SIMD", f"{int(round(655 * p_r)):3d} MB/s", 0.68 * p_r, C_CRIMSON),
        ("orbix-client HUD", "705 KB exe", 0.54 * p_r, C_SIGNAL),
    ]
    for bi, (lbl, val, frac, col) in enumerate(bars):
        by = ry + 114 + bi * 78
        c.drawString(lbl, rx + 30, by, sk.Font(res["mono"], 21), sk.Paint(Color=C_IVORY, AntiAlias=True))
        c.drawString(val, rx + rw - 172, by, sk.Font(res["mono"], 22), sk.Paint(Color=C_SIGNAL, AntiAlias=True))
        c.drawRoundRect(sk.Rect.MakeXYWH(rx + 30, by + 14, rw - 60, 20), 10, 10, sk.Paint(Color=sk.Color(42, 8, 16), AntiAlias=True))
        c.drawRoundRect(sk.Rect.MakeXYWH(rx + 30, by + 14, max(20.0, (rw - 60) * frac), 20), 10, 10, sk.Paint(Color=col, AntiAlias=True))

    # Right bottom card: orbix_bloodhound.wasm live animated Bloodhound meniscus drip curve!
    wx, wy, ww, wh = 980, 628, 830, 350
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(wx, wy, ww, wh), 24, 24), sk.Paint(Color=C_PANEL, AntiAlias=True))
    c.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(wx, wy, ww, wh), 24, 24), sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=2.5, Color=C_BORDER, AntiAlias=True))
    c.drawString("ORBIX_BLOODHOUND.WASM  ·  9,676 B RAW  ·  0 HOST IMPORTS", wx + 30, wy + 46, sk.Font(res["mono"], 19), sk.Paint(Color=C_SIGNAL, AntiAlias=True))

    # Animated crimson meniscus wave across the WASM viewport
    wave_path = sk.Path()
    x0, x1 = wx + 28, wx + ww - 28
    base_y = wy + 122
    wave_path.moveTo(x0, wy + 70)
    wave_path.lineTo(x1, wy + 70)
    steps = 44
    for si in range(steps, -1, -1):
        u = si / steps
        px = x0 + (x1 - x0) * u
        drip = (
            38.0 * math.sin(u * 5.0 * math.pi + lf * 0.09) ** 2
            + 26.0 * math.cos(u * 3.0 * math.pi - lf * 0.06) ** 2
            + 18.0 * math.sin(u * 9.0 * math.pi + lf * 0.14)
        )
        wave_path.lineTo(px, base_y + drip)
    wave_path.close()
    wgrad = sk.GradientShader.MakeLinear(
        [(wx, wy + 70), (wx, wy + 250)], [C_OXBLOOD, C_CRIMSON, C_ARTERIAL], [0.0, 0.55, 1.0]
    )
    c.drawPath(wave_path, sk.Paint(Shader=wgrad, AntiAlias=True))
    c.drawString("5.2 KB gzip  ·  Bun WebAssembly 5/5 pass  ·  16.98:1 WCAG", wx + 30, wy + wh - 32, sk.Font(res["mono"], 19), sk.Paint(Color=C_ROSE, AntiAlias=True))

    return _rgb(surf)


def render_shot4_brand(frame: int) -> np.ndarray:
    """Shot 4 (f 900..1200): 4,800 arterial droplets condense into the dripping Orbix v1.0.0 signature."""
    res = _tls()
    surf = res["surface"]
    c = surf.getCanvas()
    lf = max(0, frame - 900)  # 0..300
    is_hold = frame >= 1116   # last 1.40s completely stationary!

    pulse = 0.40 if is_hold else (0.28 + 0.35 * math.exp(-abs(lf - 72) / 22.0))
    draw_backdrop(c, pulse=pulse, cy=H * 0.40)

    if lf < 74:
        bg_rgb = _rgb(surf)
        cov = PRE["transfer"].at(_ease_io(lf / 70.0), sigma=1.35)
        plate = fx.matte(bg_rgb, PRE["crimson_plate"], cov)
        if lf > 48:
            plate = fx.spill(plate, cov, (255, 26, 45), radius=34, gain=0.62 * ((lf - 48) / 26.0))
        return plate

    drip_p = 1.0 if is_hold else _ease_out(min(1.0, (lf - 72) / 56.0))
    glow = 0.85 if is_hold else (0.85 + 0.35 * math.exp(-max(0.0, (lf - 74) / 20.0)))
    draw_orbix_emblem(c, W * 0.5, 385.0, 142.0, drip_p=drip_p, glow=glow)

    ta = 1.0 if is_hold else _ease_out(min(1.0, max(0.0, (lf - 80) / 24.0)))
    if ta > 0.01:
        a = int(255 * ta)
        c.drawPath(PRE["end_title"].path, sk.Paint(Color=sk.Color(247, 232, 235, a), AntiAlias=True))
    sa = 1.0 if is_hold else _ease_out(min(1.0, max(0.0, (lf - 98) / 24.0)))
    if sa > 0.01:
        a = int(255 * sa)
        draw_centered(c, "15 verified Linux (x86_64 + aarch64) & WebAssembly builds.", 34, W * 0.5, 762, sk.Color(227, 194, 201, a), res["sans"])
        draw_centered(c, "github.com/anubhavg-icpl/orbix   ·   v1.0.0", 24, W * 0.5, 832, sk.Color(255, 92, 108, a), res["mono"])
    lw = 480.0 * (1.0 if is_hold else _ease_expo(min(1.0, max(0.0, (lf - 86) / 28.0))))
    if lw > 2.0:
        c.drawLine(W * 0.5 - lw * 0.5, 708, W * 0.5 + lw * 0.5, 708, sk.Paint(Color=C_CRIMSON, StrokeWidth=3.5, AntiAlias=True))
    return _rgb(surf)


def scene(t_sec: float, frame: int) -> np.ndarray:
    """Master 60fps compositor for the 20-second Desktop, Mesh & Blood Showcase."""
    # Shot 1a: GPUI desktop (0..144)
    if frame < 144:
        return render_shot1_gpui(frame)

    # Advancing blood matte GPUI -> Bloodhound Win98 mod (144..174)
    if frame < 174:
        t = _ease_io((frame - 144) / 30.0)
        cov, rim = PRE["win98_front"].at(t, width=0.06)
        plate = fx.matte(render_shot1_gpui(143), render_shot1_win98(frame), cov)
        return fx.spill(plate, rim, (255, 26, 45), radius=38, gain=0.80)

    # Shot 1b: Bloodhound Win98 mod (174..270)
    if frame < 270:
        return render_shot1_win98(frame)

    # Optical seam split Win98 -> orbix-core multi-arch mesh (270..294)
    if frame < 294:
        t = _ease_io((frame - 270) / 24.0)
        return fx.split(render_shot1_win98(269), render_shot2_mesh(frame), t, axis="x", pivot=0.5, bend=0.26, roll=0.30)

    # Shot 2: orbix-core mesh (294..540)
    if frame < 540:
        return render_shot2_mesh(frame)

    # Moving bands Mesh -> Blood proofs + SIMD + WASM (540..570)
    if frame < 570:
        t = _ease_io((frame - 540) / 30.0)
        return fx.bands(
            render_shot2_mesh(539),
            render_shot3_blood(frame),
            t,
            cuts=[270, 540, 810],
            order=[0.35, 0.0, 0.25, 0.85],
            lag=0.40,
            blur=24,
            direction=1,
        )

    # Shot 3: Blood proofs + SIMD + WASM (570..880)
    if frame < 880:
        return render_shot3_blood(frame)

    # Coarse resolution cut Blood -> Transfer start (880..900)
    if frame < 900:
        t = (frame - 880) / 20.0
        return fx.coarse_cut(render_shot3_blood(879), render_shot4_brand(900), t, cell=48, origin=(W // 2, 390), peak=7.0 / 17.0)

    # Shot 4: Transfer + dripping Orbix v1.0.0 signature (900..1200)
    return render_shot4_brand(frame)


def build_precomputed() -> dict:
    s1_title = kn.title(FONT_SANS, "Native GPUI desktop on Linux.", size=62, frame=(W, H), center=(0.5, 0.155))
    s1b_title = kn.title(FONT_SANS, "Bloodhound Red — all the way to Win98.", size=58, frame=(W, H), center=(0.5, 0.155))
    s2_title = kn.title(FONT_SANS, "Static x86_64 & ARM64 mesh daemon.", size=60, frame=(W, H), center=(0.5, 0.155))
    s3_title = kn.title(FONT_SANS, "Proved in Blood. Compiled to 9.6 KB WASM.", size=58, frame=(W, H), center=(0.5, 0.155))
    end_title = kn.title(FONT_SANS, "orbix v1.0.0", size=88, frame=(W, H), center=(0.5, 0.59))

    # Advancing matte mask starting from the .blood editor window center
    wm = np.zeros((H, W), dtype=np.float32)
    wm[360:740, 620:1300] = 1.0
    win98_front = fx.Front.from_mask(wm, cell=14, jitter=0.06, seed=11)

    # Transfer source contours (the 3 Shot-3 cards) -> destination Orbix emblem
    s_src = sk.Surface(W, H)
    sc = s_src.getCanvas()
    sc.clear(sk.Color(0, 0, 0, 0))
    pw = sk.Paint(Style=sk.Paint.kStroke_Style, StrokeWidth=10.0, Color=sk.Color(255, 255, 255, 255), AntiAlias=True)
    sc.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(110, 238, 820, 740), 24, 24), pw)
    sc.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(980, 238, 830, 360), 24, 24), pw)
    sc.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(980, 628, 830, 350), 24, 24), pw)
    a_src = np.ascontiguousarray(s_src.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, 3]).astype(np.float32) / 255.0

    s_dst = sk.Surface(W, H)
    dc = s_dst.getCanvas()
    dc.clear(sk.Color(0, 0, 0, 0))
    draw_orbix_emblem(dc, W * 0.5, 385.0, 142.0, drip_p=0.5, glow=0.0)
    a_dst = np.ascontiguousarray(s_dst.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, 3]).astype(np.float32) / 255.0

    transfer = fx.Transfer(a_src, a_dst, count=4800, bend=(-32, -24), spread=6.5, stagger=0.25, seed=9)

    cp = sk.Surface(W, H)
    cp.getCanvas().drawRect(
        sk.Rect.MakeWH(W, H),
        sk.Paint(Shader=sk.GradientShader.MakeRadial((W * 0.5, 385.0), 420.0, [C_ARTERIAL, C_CRIMSON, sk.Color(150, 4, 24)], [0.0, 0.55, 1.0], sk.TileMode.kClamp)),
    )
    return {
        "s1_title": s1_title,
        "s1b_title": s1b_title,
        "s2_title": s2_title,
        "s3_title": s3_title,
        "end_title": end_title,
        "win98_front": win98_front,
        "transfer": transfer,
        "crimson_plate": _rgb(cp),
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
    """Original 124 BPM C-minor modular synth score + foley stems (distinct from D-minor 132 BPM intro)."""
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    n = int(round((SECONDS + 1.0) * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float64) / SAMPLE_RATE
    rng = np.random.default_rng(124)

    beat_s = 60.0 / 124.0
    b_phase = np.mod(t, beat_s)
    # Warm analog pulse bass on 8th notes
    eighth = np.mod(t, beat_s * 0.5)
    bass_env = np.exp(-eighth * 16.0) * (1.0 - np.exp(-eighth * 350.0))

    # C minor progression: Cm (0..4.5s), Ab (4.5..9.0s), Fm (9.0..15.0s), C5 resolve (15.0..20.0s)
    root = np.where(t < 4.5, 65.41, np.where(t < 9.0, 51.91, np.where(t < 15.0, 43.65, 65.41)))
    pr = np.cumsum(2.0 * np.pi * root / SAMPLE_RATE)
    bass = (0.36 * np.sin(pr) + 0.14 * np.sin(pr * 2.0)) * bass_env * (t < 16.8).astype(np.float64)

    # Lush stereo fifth + minor-third synth pad
    pad_l = 0.14 * np.sin(pr * 2.002 + 0.3) + 0.10 * np.sin(pr * 2.382 + 1.2) + 0.08 * np.sin(pr * 3.004 + 2.1)
    pad_r = 0.14 * np.sin(pr * 1.998 + 0.8) + 0.10 * np.sin(pr * 2.374 + 1.7) + 0.08 * np.sin(pr * 2.996 + 0.4)

    # Crisp hi-hat/clock ticks during Mesh & Blood telemetry (4.5s..15.0s)
    tick_gate = ((t >= 4.5) & (t < 15.0)).astype(np.float64)
    tick_p = np.mod(t, beat_s * 0.25)
    ticks = rng.standard_normal(n) * np.exp(-tick_p * 95.0) * tick_gate * 0.06

    tail = np.where(t < 18.4, 1.0, np.exp(-(t - 18.4) * 2.1))
    bed_l = (bass + pad_l + ticks * 0.9) * tail * 0.65
    bed_r = (bass + pad_r + ticks * 1.1) * tail * 0.65
    bed_path = SFX_DIR / "showcase_bed.wav"
    _write_wav(bed_path, np.stack([bed_l, bed_r], axis=1))

    def save_cue(name: str, dur: float, fn) -> str:
        cn = int(round(dur * SAMPLE_RATE))
        x = np.arange(cn, dtype=np.float64) / SAMPLE_RATE
        sig = np.asarray(fn(x), dtype=np.float64)
        out = SFX_DIR / f"{name}.wav"
        _write_wav(out, np.stack([sig, sig], axis=1))
        return str(out)

    surge = save_cue(
        "surge", 0.60,
        lambda x: np.exp(-((x - 0.12) ** 2) / (2 * 0.09 ** 2))
        * (0.45 * rng.standard_normal(len(x)) + 0.55 * np.sin(2 * np.pi * (100 + 240 * x) * x)),
    )
    snap = save_cue(
        "snap", 0.24,
        lambda x: np.where(
            x >= 0.015,
            0.75 * np.sin(2 * np.pi * 784 * (x - 0.015)) * np.exp(-(x - 0.015) * 40.0)
            + 0.45 * np.sin(2 * np.pi * 196 * (x - 0.015)) * np.exp(-(x - 0.015) * 22.0),
            0.0,
        ),
    )
    chord = save_cue(
        "chord", 0.95,
        lambda x: np.where(
            x >= 0.02,
            (0.55 * np.sin(2 * np.pi * 261.63 * (x - 0.02))
             + 0.42 * np.sin(2 * np.pi * 392.00 * (x - 0.02))
             + 0.34 * np.sin(2 * np.pi * 523.25 * (x - 0.02))) * np.exp(-(x - 0.02) * 3.8),
            0.0,
        ),
    )
    drip = save_cue(
        "drip", 0.28,
        lambda x: np.where(
            x >= 0.015,
            0.85 * np.sin(2 * np.pi * (490 + 1380 * (x - 0.015)) * (x - 0.015)) * np.exp(-(x - 0.015) * 32.0),
            0.0,
        ),
    )

    cues = [
        st.Cue(snap, 10, 15, 0, 0.22, -8.5, "GPUI window arrival", pan=0.0),
        st.Cue(surge, 144, 110, 0, 0.55, -6.5, "Advancing matte to Bloodhound Win98", pan=0.0),
        st.Cue(surge, 270, 110, 0, 0.55, -7.0, "Seam split to orbix-core mesh", pan=-0.15, speed=1.12),
        st.Cue(snap, 415, 15, 0, 0.22, -8.5, "Mesh reconnect lock", pan=0.15, speed=1.18),
        st.Cue(surge, 540, 110, 0, 0.55, -6.8, "Moving bands to Blood suite", pan=0.15, speed=0.92),
        st.Cue(snap, 887, 15, 0, 0.22, -7.5, "Coarse cut collapse", pan=0.0, speed=0.75),
        st.Cue(chord, 974, 20, 0, 0.90, -5.0, "4800-droplet emblem lockup", pan=0.0),
        st.Cue(drip, 1046, 15, 0, 0.25, -9.5, "Final blood droplet release", pan=0.06),
    ]
    ducks = [(144, 0.06, 0.24, 3.0), (540, 0.06, 0.24, 3.0), (974, 0.08, 0.35, 4.0)]
    return str(bed_path), cues, ducks


def main():
    global PRE
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    for old in (PICTURE_MP4, FINAL_MP4, CUES_JSON):
        old.unlink(missing_ok=True)

    PRE = build_precomputed()
    print("Synthesizing 48 kHz stereo showcase score & foley stems...")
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
        cuts=(144, 270, 540, 880, 900),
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
