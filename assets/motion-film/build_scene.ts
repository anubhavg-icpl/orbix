#!/usr/bin/env bun
/**
 * Parametric Nakkash scene generator for the Orbix v1.0.0 Bloodhound Red motion video.
 *
 * Emits a standalone, human-editable Nakkash JSON scene (`assets/motion-film/orbix-motion.json`)
 * covering every major component, proof, benchmark, and Linux/WASM artifact shipped in Orbix v1.0.0.
 *
 * Usage:
 *   NODE_PATH="$PWD/.local/nakkash-sdk/node_modules" bun run assets/motion-film/build_scene.ts --write
 */

import { writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { createScene, cubic, f, type CompBuilder } from "@nakkash/sdk";

// Bloodhound Red palette (all foreground colors verified WCAG AA/AAA on #100407 & #1A060B)
const C = {
  obsidian: "#100407",
  surface: "#1A060B",
  surfaceHi: "#260911",
  border: "#7A0210",
  borderSoft: "#4A0B16",
  crimson: "#D90429",
  arterial: "#FF1A2D",
  signal: "#FF5C6C",
  ivory: "#F7E8EB",
  rose: "#E3C2C9",
  muted: "#C99DA7",
  glowDark: "#59020B",
  ember: "#FF8A95",
} as const;

const SETTLE = cubic(0.16, 1, 0.3, 1);
const CINEMATIC = cubic(0.65, 0, 0.35, 1);

function addSectionHeader(
  b: CompBuilder,
  prefix: string,
  kicker: string,
  headline: string,
) {
  b.pivot({
    id: `${prefix}-hdr`,
    at: [960, 154],
    in: "fade-up 24px 12f out-cubic",
    mblur: true,
  });
  b.text({
    id: `${prefix}-kicker`,
    parent: `${prefix}-hdr`,
    text: kicker,
    fontSize: 24,
    weight: 700,
    fill: C.signal,
    tracking: 220,
    align: "center",
    at: [0, -44],
  });
  b.text({
    id: `${prefix}-title`,
    parent: `${prefix}-hdr`,
    text: headline,
    fontSize: 60,
    weight: 800,
    fill: C.ivory,
    tracking: -15,
    align: "center",
    at: [0, 26],
  });
  b.shapes({
    id: `${prefix}-rule`,
    parent: `${prefix}-hdr`,
    at: [0, 74],
    shapes: [
      { rect: [220, 4], round: 2 },
      {
        "gradient-fill": [
          { stop: C.crimson, opacity: 0 },
          { stop: C.arterial, offset: 0.5 },
          { stop: C.crimson, opacity: 0, offset: 1 },
        ],
        start: [-110, 0],
        end: [110, 0],
      },
    ],
    anim: {
      "scale-x": [
        [2, 0.15, SETTLE],
        [20, 1],
      ],
    },
  });
}

function addCardBox(
  b: CompBuilder,
  id: string,
  parent: string,
  w: number,
  h: number,
  fill: string,
  stroke: string,
  strokeWidth = 2,
  radius = 22,
  glow = false,
) {
  b.shapes({
    id,
    parent,
    at: [0, 0],
    shapes: [
      { rect: [w, h], round: radius },
      { fill },
      { stroke, width: strokeWidth },
    ],
    fx: glow
      ? [
          { "drop-shadow": 28, color: "#000000", opacity: 0.65, direction: 180, softness: 48 },
          { glow: 22, threshold: 0.55, intensity: 0.45 },
        ]
      : [
          { "drop-shadow": 24, color: "#000000", opacity: 0.55, direction: 180, softness: 42 },
        ],
  });
}

export function buildOrbixMotionScene(scale = 1) {
  const scene = createScene({
    width: 1920,
    height: 1080,
    scale,
    fps: 30,
    bg: C.obsidian,
    shutter: "180 -90 8",
  });

  scene.ease("settle", SETTLE);
  scene.ease("cinematic", CINEMATIC);

  // Layer 0: Opaque obsidian ground (required beneath any adjust:true layer)
  scene.rect({
    id: "ground",
    w: 1920,
    h: 1080,
    fill: C.obsidian,
    at: "center center",
    span: "0f-720f",
    check: { offscreen: "intended", unsafe: "intended" },
  });

  // Ambient arterial radial glow breathing across the whole film
  scene.shapes({
    id: "ambient-glow",
    at: [960, 520],
    span: "0f-720f",
    blend: "add",
    check: { offscreen: "intended", unsafe: "intended", easing: "intended" },
    shapes: [
      {
        group: [
          { ellipse: [1760, 1280] },
          {
            "gradient-fill": [
              { stop: C.glowDark, opacity: 0.68 },
              { stop: "#2E040A", opacity: 0.28, offset: 0.52 },
              { stop: C.obsidian, opacity: 0, offset: 1 },
            ],
            type: "radial",
            start: [0, 0],
            end: [880, 0],
          },
        ],
      },
    ],
    anim: {
      scale: [
        [0, [0.96, 0.96], "in-out-sine"],
        [180, [1.06, 1.04], "in-out-sine"],
        [360, [0.97, 0.97], "in-out-sine"],
        [540, [1.05, 1.03], "in-out-sine"],
        [720, [1.0, 1.0]],
      ],
    },
  });

  // Native 48 kHz stereo Bloodhound score mixed into the MP4 AAC audio track
  scene.audio({
    id: "score",
    audio: "score.ogg",
    span: "0f-720f",
    anim: {
      volume: [
        [0, 0.92, "hold"],
        [670, 0.92, "in-out-sine"],
        [720, 0],
      ],
    },
  });

  const tl = scene.timeline();

  // =========================================================================
  // BEAT 1 (0f..90f, 3.0s): Bloodhound Ignition & Dripping Mark
  // =========================================================================
  tl.beat("b1_open", { dur: f(90), out: "fade 8f in-out-sine" }, (b) => {
    // Rotating vector orbital ring + 24 reticle ticks
    b.pivot({
      id: "b1-mark-pivot",
      at: [960, 340],
      anim: {
        rotate: [
          [0, -14, SETTLE],
          [90, 8],
        ],
      },
    });

    b.shapes({
      id: "b1-ring",
      parent: "b1-mark-pivot",
      at: [0, 0],
      shapes: [
        {
          group: [
            { ellipse: [330, 330] },
            { stroke: C.crimson, width: 6, cap: "round" },
            {
              trim: 0,
              start: 0,
              anim: {
                end: [
                  [0, 0.25, CINEMATIC],
                  [28, 1],
                ],
                offset: [
                  [0, -90, SETTLE],
                  [40, 0],
                ],
              },
            },
          ],
        },
        {
          group: [
            { rect: [4, 18], position: [0, -196], round: 2 },
            { fill: C.arterial },
            {
              repeater: 0,
              position: [0, 0],
              anchor: [0, 0],
              rotate: 15,
              "start-opacity": 0.95,
              "end-opacity": 0.25,
              anim: {
                copies: [
                  [0, 6, SETTLE],
                  [26, 24],
                ],
              },
            },
          ],
        },
      ],
      fx: [{ glow: 24, threshold: 0.4, intensity: 0.6 }],
    });

    // Real Bloodhound Red dripping emblem (lighten blend melts dark #100407 corners into the crimson aura)
    b.image({
      id: "b1-logo",
      image: "../logo.png",
      box: [176, 176],
      fit: "contain",
      blend: "lighten",
      at: [960, 340],
      anim: {
        scale: [
          [0, [0.88, 0.88], SETTLE],
          [16, [1.0, 1.0], "in-out-sine"],
          [90, [1.04, 1.04]],
        ],
      },
    });

    // Viscous crimson droplets descending cleanly from the lower rim of the orbital ring
    b.pivot({
      id: "b1-drips",
      at: [960, 474],
      mblur: true,
      anim: {
        y: [
          [0, 474, SETTLE],
          [34, 502, "in-out-sine"],
          [88, 518],
        ],
        opacity: [
          [0, 0.2, "out-cubic"],
          [10, 0.95, "hold"],
          [78, 0.95, "in-out-sine"],
          [90, 0],
        ],
      },
    });
    b.shapes({
      id: "b1-drip-shapes",
      parent: "b1-drips",
      at: [0, 0],
      shapes: [
        {
          group: [
            { rect: [10, 36], round: 5, position: [-54, 0] },
            { ellipse: [14, 18], position: [-54, 20] },
            { fill: C.crimson },
          ],
        },
        {
          group: [
            { rect: [12, 48], round: 6, position: [0, 6] },
            { ellipse: [16, 20], position: [0, 32] },
            { fill: C.arterial },
          ],
        },
        {
          group: [
            { rect: [9, 30], round: 5, position: [56, -2] },
            { ellipse: [13, 16], position: [56, 14] },
            { fill: C.crimson },
          ],
        },
      ],
    });

    // Immediate crisp title (opaque by frame 8 = 0.27s per nakkash practice)
    b.text({
      id: "b1-title",
      text: "ORBIX v1.0.0",
      fontSize: 118,
      weight: 800,
      fill: C.ivory,
      tracking: -24,
      align: "center",
      at: [960, 622],
      in: "fade-up 24px 8f out-cubic",
      mblur: true,
    });

    // Crimson pulse rule
    b.shapes({
      id: "b1-line",
      at: [960, 704],
      shapes: [
        { rect: [680, 4], round: 2 },
        {
          "gradient-fill": [
            { stop: C.crimson, opacity: 0 },
            { stop: C.arterial, offset: 0.5 },
            { stop: C.crimson, opacity: 0, offset: 1 },
          ],
          start: [-340, 0],
          end: [340, 0],
        },
      ],
      anim: {
        "scale-x": [
          [6, 0.2, SETTLE],
          [30, 1],
        ],
      },
    });

    // Second beat punchline landing at ~0.7s, holding > 2.0s
    b.text({
      id: "b1-sub",
      text: "Terminal runtime for AI coding agents.",
      fontSize: 42,
      weight: 500,
      fill: C.rose,
      align: "center",
      at: [960, 774],
      span: "16f-90f",
      offset: "16f",
      in: "fade-up 20px 10f out-cubic",
    });

    b.text({
      id: "b1-tag",
      text: "RUST · GHOSTTY · GPUI · BLOOD",
      fontSize: 24,
      weight: 700,
      fill: C.signal,
      tracking: 220,
      align: "center",
      at: [960, 862],
      span: "24f-90f",
      offset: "24f",
      in: "fade 10f out-cubic",
    });
  });

  // =========================================================================
  // BEAT 2 (90f..186f, 3.2s): orbix TUI Multiplexer & Agent State Authority
  // =========================================================================
  tl.beat("b2_tui", { dur: f(96), out: "fade 8f in-out-sine" }, (b) => {
    addSectionHeader(
      b,
      "b2",
      "01 · TERMINAL WORKSPACE RUNTIME",
      "Persistent panes. Instant blocker jump.",
    );

    // Main terminal window frame as a single animated pivot (low crowd!)
    b.pivot({
      id: "b2-win",
      at: [960, 608],
      threeD: true,
      mblur: true,
      anim: {
        "rotate-y": [
          [6, 10, SETTLE],
          [26, 0],
        ],
        scale: [
          [6, [0.94, 0.94], SETTLE],
          [26, [1, 1]],
        ],
        opacity: [
          [4, 0, "out-cubic"],
          [16, 1],
        ],
      },
    });

    addCardBox(b, "b2-frame", "b2-win", 1480, 580, C.surface, C.border, 2, 24, false);

    // Window chrome header bar
    b.shapes({
      id: "b2-bar",
      parent: "b2-win",
      at: [0, -254],
      shapes: [
        { rect: [1476, 68], round: 20 },
        { fill: C.surfaceHi },
      ],
    });
    b.text({
      id: "b2-bar-l",
      parent: "b2-win",
      text: "ORBIX SERVER · CORE-RELEASE · 3 AGENTS",
      fontSize: 22,
      weight: 700,
      fill: C.rose,
      tracking: 80,
      align: "left",
      at: [-450, -254],
    });
    b.text({
      id: "b2-bar-r",
      parent: "b2-win",
      text: "LIBGHOSTTY-VT",
      fontSize: 20,
      weight: 700,
      fill: C.signal,
      tracking: 120,
      align: "right",
      at: [596, -254],
    });

    // Left BSP pane: claude-code (WORKING)
    b.pivot({ id: "b2-p1", parent: "b2-win", at: [-472, 24] });
    addCardBox(b, "b2-p1-box", "b2-p1", 452, 430, "#140509", C.borderSoft, 2, 16);
    b.text({
      id: "b2-p1-name",
      parent: "b2-p1",
      text: "claude-code",
      fontSize: 30,
      weight: 700,
      fill: C.ivory,
      align: "center",
      at: [0, -148],
    });
    b.text({
      id: "b2-p1-badge",
      parent: "b2-p1",
      text: "WORKING",
      fontSize: 22,
      weight: 700,
      fill: C.ember,
      tracking: 160,
      align: "center",
      at: [0, -86],
    });
    b.text({
      id: "b2-p1-log1",
      parent: "b2-p1",
      text: "cargo test --locked",
      fontSize: 24,
      weight: 500,
      fill: C.rose,
      align: "center",
      at: [0, 8],
    });
    b.text({
      id: "b2-p1-log2",
      parent: "b2-p1",
      text: "302 passed · 0 failed",
      fontSize: 24,
      weight: 600,
      fill: C.muted,
      align: "center",
      at: [0, 74],
    });

    // Center BSP pane: codex (BLOCKED +2 sub-agents — arterial highlight!)
    b.pivot({
      id: "b2-p2",
      parent: "b2-win",
      at: [0, 24],
      anim: {
        scale: [
          [24, [1, 1], SETTLE],
          [38, [1.03, 1.03], "in-out-sine"],
          [88, [1.01, 1.01]],
        ],
      },
    });
    addCardBox(b, "b2-p2-box", "b2-p2", 464, 430, "#24060D", C.arterial, 4, 16, true);
    b.text({
      id: "b2-p2-name",
      parent: "b2-p2",
      text: "codex",
      fontSize: 32,
      weight: 800,
      fill: C.ivory,
      align: "center",
      at: [0, -148],
    });
    b.text({
      id: "b2-p2-badge",
      parent: "b2-p2",
      text: "BLOCKED  (+2 SUB)",
      fontSize: 24,
      weight: 800,
      fill: C.signal,
      tracking: 140,
      align: "center",
      at: [0, -86],
    });
    b.text({
      id: "b2-p2-log1",
      parent: "b2-p2",
      text: "Needs approval on PR",
      fontSize: 26,
      weight: 600,
      fill: C.ivory,
      align: "center",
      at: [0, 8],
    });
    b.text({
      id: "b2-p2-log2",
      parent: "b2-p2",
      text: "Ctrl-A B  ->  instant jump",
      fontSize: 24,
      weight: 700,
      fill: C.ember,
      align: "center",
      at: [0, 74],
    });

    // Right BSP pane: opencode (DONE)
    b.pivot({ id: "b2-p3", parent: "b2-win", at: [472, 24] });
    addCardBox(b, "b2-p3-box", "b2-p3", 452, 430, "#140509", C.borderSoft, 2, 16);
    b.text({
      id: "b2-p3-name",
      parent: "b2-p3",
      text: "opencode",
      fontSize: 30,
      weight: 700,
      fill: C.ivory,
      align: "center",
      at: [0, -148],
    });
    b.text({
      id: "b2-p3-badge",
      parent: "b2-p3",
      text: "IDLE · READY",
      fontSize: 22,
      weight: 700,
      fill: C.muted,
      tracking: 140,
      align: "center",
      at: [0, -86],
    });
    b.text({
      id: "b2-p3-log1",
      parent: "b2-p3",
      text: "JSON socket API live",
      fontSize: 24,
      weight: 500,
      fill: C.rose,
      align: "center",
      at: [0, 8],
    });
    b.text({
      id: "b2-p3-log2",
      parent: "b2-p3",
      text: "Kitty graphics + hooks",
      fontSize: 24,
      weight: 600,
      fill: C.muted,
      align: "center",
      at: [0, 74],
    });

    // Footer capabilities ribbon
    b.text({
      id: "b2-foot",
      text: "DETACH · HOOKS · MOUSE-FIRST TUI",
      fontSize: 23,
      weight: 700,
      fill: C.muted,
      tracking: 160,
      align: "center",
      at: [960, 954],
      span: "16f-96f",
      offset: "16f",
      in: "fade 10f out-cubic",
    });
  });

  // =========================================================================
  // BEAT 3 (186f..282f, 3.2s): orbix-app + orbix-shell GPUI Desktop
  // =========================================================================
  tl.beat("b3_app", { dur: f(96), out: "fade 8f in-out-sine" }, (b) => {
    addSectionHeader(
      b,
      "b3",
      "02 · NATIVE LINUX GPUI DESKTOP",
      "orbix-app + orbix-shell mod runtime",
    );

    // 3 side-by-side GPUI panels entering under staggered pivots
    // Left: Agent & Worktree Sidebar
    b.pivot({
      id: "b3-left",
      at: [410, 616],
      in: "fade-up 30px 14f out-cubic @6f",
      mblur: true,
    });
    addCardBox(b, "b3-l-box", "b3-left", 420, 560, C.surface, C.border, 2, 22);
    b.text({
      id: "b3-l-h",
      parent: "b3-left",
      text: "GPUI SIDEBAR",
      fontSize: 24,
      weight: 700,
      fill: C.signal,
      tracking: 140,
      align: "center",
      at: [0, -214],
    });
    b.text({
      id: "b3-l-1",
      parent: "b3-left",
      text: "Worktrees & Git Diffs",
      fontSize: 28,
      weight: 700,
      fill: C.ivory,
      align: "center",
      at: [0, -110],
    });
    b.text({
      id: "b3-l-2",
      parent: "b3-left",
      text: "Bloodhound Dark / Light",
      fontSize: 26,
      weight: 500,
      fill: C.rose,
      align: "center",
      at: [0, -24],
    });
    b.text({
      id: "b3-l-3",
      parent: "b3-left",
      text: "Bloodhound Win98 Mod",
      fontSize: 26,
      weight: 500,
      fill: C.rose,
      align: "center",
      at: [0, 60],
    });
    b.text({
      id: "b3-l-4",
      parent: "b3-left",
      text: "269 / 269 Mod Tests",
      fontSize: 24,
      weight: 700,
      fill: C.ember,
      align: "center",
      at: [0, 162],
    });

    // Center: .blood Files Preview & QuickJS Runtime
    b.pivot({
      id: "b3-mid",
      at: [960, 616],
      in: "fade-up 34px 14f out-cubic @12f",
      mblur: true,
    });
    addCardBox(b, "b3-m-box", "b3-mid", 600, 560, "#1D070C", C.crimson, 3, 22, true);
    b.text({
      id: "b3-m-h",
      parent: "b3-mid",
      text: "QUICKJS JIT  ·  .BLOOD SYNTAX",
      fontSize: 24,
      weight: 700,
      fill: C.signal,
      tracking: 120,
      align: "center",
      at: [0, -214],
    });
    b.text({
      id: "b3-m-code1",
      parent: "b3-mid",
      text: "@export(\"orbix_vt_prescan\")",
      fontSize: 26,
      weight: 700,
      fill: C.ember,
      align: "center",
      at: [0, -104],
    });
    b.text({
      id: "b3-m-code2",
      parent: "b3-mid",
      text: "pub fn vt_prescan(buf: [u8])",
      fontSize: 26,
      weight: 600,
      fill: C.ivory,
      align: "center",
      at: [0, -22],
    });
    b.text({
      id: "b3-m-code3",
      parent: "b3-mid",
      text: "std.simd.u8x32.load_slice",
      fontSize: 26,
      weight: 500,
      fill: C.rose,
      align: "center",
      at: [0, 60],
    });
    b.text({
      id: "b3-m-foot",
      parent: "b3-mid",
      text: "First-class blood / bgrep / bfd tiles",
      fontSize: 24,
      weight: 700,
      fill: C.muted,
      align: "center",
      at: [0, 166],
    });

    // Right: Linux x86_64 Native Desktop Bundle
    b.pivot({
      id: "b3-right",
      at: [1510, 616],
      in: "fade-up 30px 14f out-cubic @18f",
      mblur: true,
    });
    addCardBox(b, "b3-r-box", "b3-right", 420, 560, C.surface, C.border, 2, 22);
    b.text({
      id: "b3-r-h",
      parent: "b3-right",
      text: "LINUX x86_64",
      fontSize: 24,
      weight: 700,
      fill: C.signal,
      tracking: 140,
      align: "center",
      at: [0, -214],
    });
    b.text({
      id: "b3-r-1",
      parent: "b3-right",
      text: "Zero Electron",
      fontSize: 34,
      weight: 800,
      fill: C.ivory,
      align: "center",
      at: [0, -104],
    });
    b.text({
      id: "b3-r-2",
      parent: "b3-right",
      text: "Wayland + X11 + Vulkan",
      fontSize: 25,
      weight: 500,
      fill: C.rose,
      align: "center",
      at: [0, -20],
    });
    b.text({
      id: "b3-r-3",
      parent: "b3-right",
      text: "37 MB .tar.gz Bundle",
      fontSize: 26,
      weight: 700,
      fill: C.ember,
      align: "center",
      at: [0, 66],
    });
    b.text({
      id: "b3-r-4",
      parent: "b3-right",
      text: "orbix-app 1.0.0",
      fontSize: 24,
      weight: 600,
      fill: C.muted,
      align: "center",
      at: [0, 162],
    });
  });

  // =========================================================================
  // BEAT 4 (282f..372f, 3.0s): orbix-core (oc 1.0.0) Multi-Machine Mesh
  // =========================================================================
  tl.beat("b4_core", { dur: f(90), out: "fade 8f in-out-sine" }, (b) => {
    addSectionHeader(
      b,
      "b4",
      "03 · HEADLESS REMOTE MESH DAEMON",
      "Several machines. One combined agent list.",
    );

    // Animated trim-path connection arcs between hub and remote nodes
    b.shapes({
      id: "b4-links",
      at: [960, 610],
      shapes: [
        {
          group: [
            { path: "M-430,0 C-220,-130 -120,-130 0,0" },
            { stroke: C.arterial, width: 5, cap: "round" },
            {
              trim: 0,
              start: 0,
              anim: {
                end: [
                  [8, 0, CINEMATIC],
                  [34, 1],
                ],
              },
            },
          ],
        },
        {
          group: [
            { path: "M0,0 C120,-130 220,-130 430,0" },
            { stroke: C.crimson, width: 5, cap: "round" },
            {
              trim: 0,
              start: 0,
              anim: {
                end: [
                  [14, 0, CINEMATIC],
                  [40, 1],
                ],
              },
            },
          ],
        },
        {
          group: [
            { path: "M-430,0 C-180,225 180,225 430,0" },
            { stroke: C.border, width: 3, cap: "round" },
            {
              trim: 0,
              start: 0,
              anim: {
                end: [
                  [18, 0, CINEMATIC],
                  [46, 1],
                ],
              },
            },
          ],
        },
      ],
      fx: [{ glow: 20, threshold: 0.45, intensity: 0.55 }],
    });

    // Left Node: Local Workstation
    b.pivot({
      id: "b4-n1",
      at: [420, 610],
      in: "fade-up 26px 12f out-cubic @4f",
      mblur: true,
    });
    addCardBox(b, "b4-n1-b", "b4-n1", 390, 290, C.surface, C.border, 2, 22);
    b.text({ id: "b4-n1-t", parent: "b4-n1", text: "LOCAL HOST", fontSize: 22, weight: 700, fill: C.signal, tracking: 140, align: "center", at: [0, -82] });
    b.text({ id: "b4-n1-m", parent: "b4-n1", text: "orbix + orbix-app", fontSize: 32, weight: 800, fill: C.ivory, align: "center", at: [0, -10] });
    b.text({ id: "b4-n1-s", parent: "b4-n1", text: "Endpoint Gen 1 Floor", fontSize: 24, weight: 500, fill: C.rose, align: "center", at: [0, 64] });

    // Center Hub: SSH + Iroh Relay (Rust Crypto Boundary)
    b.pivot({
      id: "b4-n2",
      at: [960, 610],
      in: "fade-up 26px 12f out-cubic @10f",
      mblur: true,
    });
    addCardBox(b, "b4-n2-b", "b4-n2", 420, 320, "#23070E", C.arterial, 3, 24, true);
    b.text({ id: "b4-n2-t", parent: "b4-n2", text: "RUST TLS / SSH TRANSPORT", fontSize: 21, weight: 700, fill: C.ember, tracking: 120, align: "center", at: [0, -96] });
    b.text({ id: "b4-n2-m", parent: "b4-n2", text: "orbix-core (oc)", fontSize: 38, weight: 800, fill: C.ivory, align: "center", at: [0, -18] });
    b.text({ id: "b4-n2-s", parent: "b4-n2", text: "Iroh Relay + aws-lc-rs", fontSize: 24, weight: 600, fill: C.rose, align: "center", at: [0, 56] });
    b.text({ id: "b4-n2-k", parent: "b4-n2", text: "Static Musl · 0 Runtime Deps", fontSize: 22, weight: 700, fill: C.signal, align: "center", at: [0, 114] });

    // Right Node: Multi-Arch Linux Servers
    b.pivot({
      id: "b4-n3",
      at: [1500, 610],
      in: "fade-up 26px 12f out-cubic @16f",
      mblur: true,
    });
    addCardBox(b, "b4-n3-b", "b4-n3", 390, 290, C.surface, C.border, 2, 22);
    b.text({ id: "b4-n3-t", parent: "b4-n3", text: "REMOTE FLEET", fontSize: 22, weight: 700, fill: C.signal, tracking: 140, align: "center", at: [0, -82] });
    b.text({ id: "b4-n3-m", parent: "b4-n3", text: "x86_64 + aarch64", fontSize: 32, weight: 800, fill: C.ivory, align: "center", at: [0, -10] });
    b.text({ id: "b4-n3-s", parent: "b4-n3", text: "Independent Reconnects", fontSize: 24, weight: 500, fill: C.rose, align: "center", at: [0, 64] });

    b.text({
      id: "b4-foot",
      text: "RUST CRYPTO · STATIC X86_64 & ARM64",
      fontSize: 23,
      weight: 700,
      fill: C.muted,
      tracking: 140,
      align: "center",
      at: [960, 944],
      span: "16f-90f",
      offset: "16f",
      in: "fade 10f out-cubic",
    });
  });

  // =========================================================================
  // BEAT 5 (372f..474f, 3.4s): Blood Formal Proofs & Native orbix.blood Plugin
  // =========================================================================
  tl.beat("b5_verify", { dur: f(102), out: "fade 8f in-out-sine" }, (b) => {
    addSectionHeader(
      b,
      "b5",
      "04 · ANOMALYCO/BLOOD VERIFICATION & PLUGIN",
      "Exhaustive BFS proofs. Zero-GC workflow plugin.",
    );

    // Left Card: blood/orbix-verify
    b.pivot({
      id: "b5-left",
      at: [550, 616],
      in: "fade-up 30px 14f out-cubic @6f",
      mblur: true,
    });
    addCardBox(b, "b5-l-box", "b5-left", 710, 560, C.surface, C.crimson, 3, 24, true);
    b.text({ id: "b5-l-k", parent: "b5-left", text: "BLOOD/ORBIX-VERIFY", fontSize: 24, weight: 700, fill: C.signal, tracking: 160, align: "center", at: [0, -214] });

    // Metric Row 1
    b.text({ id: "b5-m1-n", parent: "b5-left", text: "72 states · 546 transitions", fontSize: 34, weight: 800, fill: C.ivory, align: "center", at: [0, -124] });
    b.text({ id: "b5-m1-s", parent: "b5-left", text: "Agent State Authority Model — PROVED", fontSize: 24, weight: 500, fill: C.rose, align: "center", at: [0, -68] });
    b.shapes({
      id: "b5-bar1",
      parent: "b5-left",
      at: [0, -20],
      shapes: [
        { rect: [560, 10], round: 5 },
        { fill: C.arterial },
      ],
      anim: {
        "scale-x": [
          [12, 0.05, SETTLE],
          [34, 1],
        ],
      },
    });

    // Metric Row 2
    b.text({ id: "b5-m2-n", parent: "b5-left", text: "714 states · 4,998 transitions", fontSize: 34, weight: 800, fill: C.ivory, align: "center", at: [0, 54] });
    b.text({ id: "b5-m2-s", parent: "b5-left", text: "Workspace, Tab & Popup Focus — PROVED", fontSize: 24, weight: 500, fill: C.rose, align: "center", at: [0, 110] });
    b.shapes({
      id: "b5-bar2",
      parent: "b5-left",
      at: [0, 158],
      shapes: [
        { rect: [560, 10], round: 5 },
        { fill: C.crimson },
      ],
      anim: {
        "scale-x": [
          [18, 0.05, SETTLE],
          [42, 1],
        ],
      },
    });

    b.text({ id: "b5-m3", parent: "b5-left", text: "16.98 : 1 WCAG Contrast  ·  Shrinking Tape Tests", fontSize: 23, weight: 700, fill: C.ember, align: "center", at: [0, 224] });

    // Right Card: plugins/orbix-blood
    b.pivot({
      id: "b5-right",
      at: [1370, 616],
      in: "fade-up 30px 14f out-cubic @14f",
      mblur: true,
    });
    addCardBox(b, "b5-r-box", "b5-right", 710, 560, C.surface, C.border, 2, 24);
    b.text({ id: "b5-r-k", parent: "b5-right", text: "PLUGINS/ORBIX-BLOOD", fontSize: 24, weight: 700, fill: C.signal, tracking: 160, align: "center", at: [0, -214] });
    b.text({ id: "b5-r-h", parent: "b5-right", text: "orbix.blood Native Plugin", fontSize: 36, weight: 800, fill: C.ivory, align: "center", at: [0, -124] });

    b.text({ id: "b5-r-c1", parent: "b5-right", text: "triage  —  JSON blocker urgency ranker", fontSize: 26, weight: 600, fill: C.rose, align: "center", at: [0, -28] });
    b.text({ id: "b5-r-c2", parent: "b5-right", text: "pulse  —  Bloodhound ANSI popup HUD", fontSize: 26, weight: 600, fill: C.rose, align: "center", at: [0, 44] });
    b.text({ id: "b5-r-c3", parent: "b5-right", text: "focus-blocked  ·  scan-logs  ·  MemFs tests", fontSize: 25, weight: 600, fill: C.rose, align: "center", at: [0, 116] });
    b.text({ id: "b5-r-foot", parent: "b5-right", text: "687 KB Static Binary  ·  0 Lint Findings", fontSize: 23, weight: 700, fill: C.ember, align: "center", at: [0, 214] });
  });

  // =========================================================================
  // BEAT 6 (474f..576f, 3.4s): Blood SIMD Kernels, CLI, HUD & 9.6 KB WASM
  // =========================================================================
  tl.beat("b6_blood", { dur: f(102), out: "fade 8f in-out-sine" }, (b) => {
    addSectionHeader(
      b,
      "b6",
      "05 · HIGH-SPEED BLOOD COMPANION SUITE",
      "19.8 GB/s C-ABI SIMD. 9.6 KB WebAssembly.",
    );

    const cards = [
      {
        id: "c1",
        x: 560,
        y: 462,
        atFrame: 4,
        kicker: "BLOOD/ORBIX-KERNELS  ·  C-ABI",
        metric: "19.8 GB/s",
        detail: "u8x32 VT prescan · 0 heap allocs · .so/.a/.h",
        highlight: true,
      },
      {
        id: "c2",
        x: 1360,
        y: 462,
        atFrame: 10,
        kicker: "BLOOD/ORBIX-TOOLS  ·  SIMD CLI",
        metric: "655 MB/s",
        detail: "SIMD grep · Orbix JSON jq · recursive find",
        highlight: false,
      },
      {
        id: "c3",
        x: 560,
        y: 774,
        atFrame: 16,
        kicker: "BLOOD/ORBIX-CLIENT  ·  TERMINAL HUD",
        metric: "705 KB",
        detail: "Truecolor dashboard · report · next-blocked",
        highlight: false,
      },
      {
        id: "c4",
        x: 1360,
        y: 774,
        atFrame: 22,
        kicker: "BLOOD/ORBIX-WASM  ·  WASM32",
        metric: "9,676 B",
        detail: "5.2 KB gzip · 0 host imports · Canvas demo",
        highlight: true,
      },
    ];

    for (const card of cards) {
      b.pivot({
        id: `b6-${card.id}`,
        at: [card.x, card.y],
        in: `fade-up 24px 12f out-cubic @${card.atFrame}f`,
        mblur: true,
      });
      addCardBox(
        b,
        `b6-${card.id}-box`,
        `b6-${card.id}`,
        720,
        264,
        card.highlight ? "#22070D" : C.surface,
        card.highlight ? C.arterial : C.border,
        card.highlight ? 3 : 2,
        22,
        card.highlight,
      );
      b.text({
        id: `b6-${card.id}-k`,
        parent: `b6-${card.id}`,
        text: card.kicker,
        fontSize: 21,
        weight: 700,
        fill: C.signal,
        tracking: 120,
        align: "center",
        at: [0, -78],
      });
      b.text({
        id: `b6-${card.id}-m`,
        parent: `b6-${card.id}`,
        text: card.metric,
        fontSize: 64,
        weight: 800,
        fill: C.ivory,
        tracking: -16,
        align: "center",
        at: [0, 4],
      });
      b.text({
        id: `b6-${card.id}-d`,
        parent: `b6-${card.id}`,
        text: card.detail,
        fontSize: 24,
        weight: 500,
        fill: C.rose,
        align: "center",
        at: [0, 82],
      });
    }
  });

  // =========================================================================
  // BEAT 7 (576f..648f, 2.4s): All 15 Verified Linux & WASM Release Artifacts
  // =========================================================================
  tl.beat("b7_release", { dur: f(72), out: "fade 8f in-out-sine" }, (b) => {
    addSectionHeader(
      b,
      "b7",
      "06 · ORBIX v1.0.0 RELEASE MATRIX",
      "15 Linux & WebAssembly builds verified.",
    );

    const cols = [
      {
        id: "x64",
        x: 420,
        atFrame: 4,
        title: "LINUX x86_64",
        lines: [
          "orbix-linux-x86_64",
          "orbix-app-linux-x86_64.tar.gz",
          "orbix-core-linux-x86_64.tar.gz",
          "orbix-verify · orbix-blood",
        ],
      },
      {
        id: "arm",
        x: 960,
        atFrame: 10,
        title: "LINUX AARCH64",
        lines: [
          "orbix-linux-aarch64",
          "orbix-core-linux-aarch64",
          "orbix-core-linux-aarch64.tar.gz",
          "Static Musl via Zig 0.16.0",
        ],
      },
      {
        id: "blood",
        x: 1500,
        atFrame: 16,
        title: "BLOOD + WASM",
        lines: [
          "orbix-tools-linux-x86_64",
          "orbix-kernels-linux-x86_64.tar.gz",
          "orbix-client-linux-x86_64",
          "orbix_bloodhound.wasm · SHA256SUMS",
        ],
      },
    ];

    for (const col of cols) {
      b.pivot({
        id: `b7-${col.id}`,
        at: [col.x, 608],
        in: `fade-up 24px 10f out-cubic @${col.atFrame}f`,
        mblur: true,
      });
      addCardBox(b, `b7-${col.id}-box`, `b7-${col.id}`, 488, 490, C.surface, C.border, 2, 22);
      b.text({
        id: `b7-${col.id}-h`,
        parent: `b7-${col.id}`,
        text: col.title,
        fontSize: 25,
        weight: 800,
        fill: C.signal,
        tracking: 140,
        align: "center",
        at: [0, -172],
      });
      col.lines.forEach((line, idx) => {
        b.text({
          id: `b7-${col.id}-l${idx}`,
          parent: `b7-${col.id}`,
          text: line,
          fontSize: 24,
          weight: idx === 0 ? 700 : 500,
          fill: idx === 0 ? C.ivory : C.rose,
          align: "center",
          at: [0, -76 + idx * 74],
        });
      });
    }
  });

  // =========================================================================
  // BEAT 8 (648f..720f, 2.4s): End Card (lands within 8f = 0.27s, holds 2.13s)
  // =========================================================================
  tl.beat("b8_end", { dur: f(72) }, (b) => {
    b.pivot({
      id: "b8-stack",
      at: [960, 540],
      anim: {
        scale: [
          [0, [0.95, 0.95], SETTLE],
          [8, [1.0, 1.0], "in-out-sine"],
          [72, [1.02, 1.02]],
        ],
        opacity: [
          [0, 0, "out-cubic"],
          [8, 1],
        ],
      },
    });

    b.shapes({
      id: "b8-ring",
      parent: "b8-stack",
      at: [0, -210],
      shapes: [
        { ellipse: [228, 228] },
        { stroke: C.crimson, width: 4 },
      ],
      fx: [{ glow: 24, threshold: 0.4, intensity: 0.65 }],
    });

    b.image({
      id: "b8-logo",
      parent: "b8-stack",
      image: "../logo.png",
      box: [148, 148],
      fit: "contain",
      blend: "lighten",
      at: [0, -210],
    });

    b.text({
      id: "b8-title",
      parent: "b8-stack",
      text: "ORBIX v1.0.0",
      fontSize: 106,
      weight: 800,
      fill: C.ivory,
      tracking: -20,
      align: "center",
      at: [0, -4],
    });

    b.shapes({
      id: "b8-line",
      parent: "b8-stack",
      at: [0, 82],
      shapes: [
        { rect: [560, 4], round: 2 },
        {
          "gradient-fill": [
            { stop: C.crimson, opacity: 0 },
            { stop: C.arterial, offset: 0.5 },
            { stop: C.crimson, opacity: 0, offset: 1 },
          ],
          start: [-280, 0],
          end: [280, 0],
        },
      ],
    });

    b.text({
      id: "b8-url",
      parent: "b8-stack",
      text: "github.com/anubhavg-icpl/orbix",
      fontSize: 44,
      weight: 700,
      fill: C.signal,
      align: "center",
      at: [0, 162],
    });

    b.text({
      id: "b8-cta",
      parent: "b8-stack",
      text: "sh install.sh  ·  by anubhavg-icpl",
      fontSize: 30,
      weight: 500,
      fill: C.rose,
      align: "center",
      at: [0, 246],
    });
  });

  // Top-most film grade + subtle cinema grain over Layer 0 opaque ground
  scene.adjust({
    id: "film-grade",
    at: "center center",
    span: "0f-720f",
    check: { offscreen: "intended", unsafe: "intended" },
    fx: [
      { grade: 0.02, contrast: 0.04, saturation: 1.04 },
      { grain: 0.012, size: 1 },
    ],
  });

  return scene;
}

if (import.meta.main) {
  const dir = dirname(fileURLToPath(import.meta.url));
  const outPath = resolve(dir, "orbix-motion.json");
  const scene = buildOrbixMotionScene(1);
  writeFileSync(outPath, scene.serialize(true), "utf8");
  console.log(`wrote ${outPath} (${scene.toJSON().dur} @ ${scene.toJSON().fps}fps)`);
}
