#!/usr/bin/env bun
/**
 * Orbix, "the stuck one": one world and one camera. A hall of small red terminals, one of which went quiet.
 *
 * Writes the nakkash scene `orbix-stuck.json` next to this file. Times are in seconds, sizes in pixels of a
 * 1920x1080 frame; the clock of the whole film is `T`, the camera's path is `moves`, the captions are the `say` lines.
 *
 *   bun run assets/stuck-film/build_scene.ts [out.json]
 */
import { createScene, type Point2D, type ShapeItem } from "@nakkash/sdk";
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { FPS, clamp, ease, fill, group, keys, lerp, linear, radial, round as r, smooth } from "./kit.ts";
import { mark } from "./mark.ts";

const C = { bg: "#000000", glass: "#0B0305", text: "#FAE2E6", sub: "#DBA7AF", dim: "#9E4E59", red: "#FF142A", accent: "#D90429" };
const MED = "JetBrainsMono-Medium", BOLD = "JetBrainsMono-Bold";
// The film speaks in Geist; only what stands on a terminal is JetBrains Mono. metrics.json (measure.py) says where its letters stand.
const SAY = "Geist-SemiBold", TAG = "Geist-Medium", TIGHT = -0.035, METRICS = JSON.parse(readFileSync(new URL("./metrics.json", import.meta.url), "utf8"));
/** Where letter `i` of `s` starts from the line's left, and the line's width, with the tracking in. */
const at1 = (s: string, i: number, z: number, w = "SemiBold") => (METRICS[w][s][i] + i * TIGHT) * z, wide = (s: string, z: number, w = "SemiBold") => at1(s, s.length, z, w) - TIGHT * z;
const W = 1920, H = 1080, DUR = 17.95, ART = "images/";
/** Every picture with the size it was cut to. */
const SIZES: Record<string, Point2D> = { "body.png": [1330, 1200], "body-lit.png": [1330, 1200], "body-dark.png": [1330, 1200], "floor.png": [1330, 760], "floor-lit.png": [1330, 760], "key.png": [990, 810], "key-lit.png": [990, 810], "key-floor.png": [990, 520], "key-floor-lit.png": [990, 520], "crown.png": [833.33, 750], "mound.png": [966.67, 183.33], "drop.png": [76.67, 77.5] };
const picture = (name: string) => ({ image: ART + name, box: SIZES[name]! });
const check = { offscreen: "intended", unsafe: "intended", overlap: "intended", contrast: "intended", easing: "intended", judder: "intended", small_text: "intended", text_hold: "intended", upscale: "intended" } as never;
const scene = createScene({ width: W, height: H, fps: FPS, dur: `${DUR}s`, bg: C.bg, shutter: "180 -90 12" }), S = scene as any;
const span = (a: number, b: number) => `${r(a, 4)}s-${r(b, 4)}s`;
const left = (u: number) => (u < 0 ? 1 : 0.7 * Math.exp(-u / 0.045) + 0.3 * Math.exp(-u / 0.16));

// ---------------------------------------------------------------- the clock
const T = { quiet: 1.2, near: 2.1, far: 3.7, which: 4.45, drop: 6.1, hit: 7.2, lit: 7.56, knows: 7.86, ask: 8.85, key: 11.1, yes: 11.65, press: 12.25, free: 12.7, work: 13.45, end: 14.7 };

// ---------------------------------------------------------------- the world: tiers of terminals, and the camera in front of them
const F = 1500, STEP = 2300, RISE = 1150, GAP = 1420, TIERS = 6, CARD = { w: 1330, h: 1200, x: 665, base: 1192, glass: [664, 473] as Point2D };
const HERO = { x: 0, y: -RISE, z: STEP };
type Cam = { x: number; y: number; z: number };
/** The camera from which the hero is drawn `s` times its size, and the world point (x, y) at its depth stands at (sx, sy). */
const see = (s: number, x: number, y: number, sx: number, sy: number): Cam => ({ z: HERO.z - F / s, x: x - (sx - 960) / s, y: y - (sy - 540) / s });
const glassY = HERO.y - CARD.base + CARD.glass[1], KEY = { x: 0, y: HERO.y + 1700 };
const CLOSE = see(0.74, 0, glassY, 960, 420), WAIT = see(0.95, 0, glassY, 960, 432), NEAR = see(1.16, 0, glassY, 960, 540), FAR: Cam = { x: -760, y: -1180, z: -5300 }, TOP = see(0.9, 0, HERO.y - CARD.base + 44, 960, 735), MID = see(0.66, 0, glassY, 960, 470), DOWN = see(0.86, KEY.x, KEY.y - 400, 960, 430);
const moves: Array<[number, number, (t: number) => Cam]> = [
  [0, 0, (t) => ({ ...CLOSE, z: CLOSE.z + 70 * t })],
  [T.near, 0.9, (t) => ({ ...WAIT, z: WAIT.z + 60 * (t - T.near) })],
  [T.far, 0.86, (t) => ({ ...FAR, x: FAR.x + 130 * (t - T.far), z: FAR.z + 90 * (t - T.far) })],
  [T.drop + 0.12, 0.78, (t) => ({ ...TOP, z: TOP.z + 60 * (t - T.drop) })],
  [T.hit + 0.5, 0.72, (t) => ({ ...MID, z: MID.z + 70 * (t - T.hit) })],
  [T.ask, 0.78, (t) => ({ ...NEAR, z: NEAR.z + 45 * (t - T.ask) })],
  [T.key, 0.62, (t) => ({ ...DOWN, z: DOWN.z + 70 * (t - T.key) })],
  [T.free, 0.86, (t) => ({ ...FAR, x: -260 + 110 * (t - T.free), z: FAR.z - 130 * (t - T.free) })]];
// Distance is moved through as it is seen: evenly in size, not in metres.
const cam = (t: number): Cam => moves.reduce<Cam>((c, [at, long, to], i) => {
  if (!i) return to(t); if (t <= at) return c;
  const g = to(t), u = ease(t, at, at + long, 0.62, 0.1), d0 = HERO.z - c.z, d1 = HERO.z - g.z, d = Math.exp(lerp(Math.log(d0), Math.log(d1), u)), k = Math.abs(d1 - d0) < 1 ? u : (d - d0) / (d1 - d0);
  return { z: HERO.z - d, x: lerp(c.x, g.x, k), y: lerp(c.y, g.y, k) };
}, { x: 0, y: 0, z: 0 });
const at = (p: { x: number; y: number; z: number }, t: number) => { const c = cam(t), s = F / Math.max(40, p.z - c.z); return { s, x: 960 + (p.x - c.x) * s, y: 540 + (p.y - c.y) * s }; };

// ---------------------------------------------------------------- what stands on the screens
const LOGS = [
  ["$ cargo test", "running 214 tests", "relay::pair ... ok", "relay::revoke ... ok", "net::reconnect ... ok", "214 passed", "edit src/relay.rs", "+ self.drop(peer);", "$ cargo clippy", "no warnings"],
  ["reading docs/agents.md", "three links are stale", "edit docs/agents.md", "+ see install.md", "$ npm run lint", "checked 48 files", "no problems", "$ npm run build", "built in 3.1s"],
  ["searching \"reconnect\"", "src/net.rs:41", "src/net.rs:88", "three callers", "the backoff never resets", "edit src/net.rs", "+ self.backoff.reset();", "31 passed"],
  ["$ git diff --stat", "src/layout.rs | 42 ++-", "2 files changed", "edit src/layout.rs", "+ let ratio = self.ratio;", "$ cargo build", "finished in 8.4s"],
  ["profiling startup", "config   2.1ms", "layout   0.8ms", "restore 41.7ms", "restore reads twice", "edit src/restore.rs", "restore 19.2ms"]];
const FS = 42, LH = 74, LINES = 8, X0 = 262, Y0 = 232;
const ticks = (seed: number, a: number, b: number) => { const v = [a]; let t = a + 0.03 * seed; for (let i = 0; t < b; i++) { v.push(t); t += [0.11, 0.07, 0.24, 0.09, 0.15, 0.34, 0.1][(i * 3 + seed) % 7]!; } return v; };
/** While the one waits, the others' hours go by in a second. */
const rush = (v: number[]) => { const a = T.near + 0.35, b = T.far + 0.1, fast: number[] = []; for (let t = a; t < b; t += 2 / FPS) fast.push(t); return [...v.filter((t) => t < a), ...fast, ...v.filter((t) => t >= b)]; };
const row = (log: string[], k: number, n: number) => log[(k + n) % log.length]!;
LOGS.forEach((log, i) => scene.comp(`on${i}`, { width: CARD.w, height: CARD.h, dur: `${DUR}s` } as never, (c: any) => {
  c.shapes({ id: "glass", position: [0, 0], anchor: [0, 0], check, shapes: [group([{ rect: [1040, 820], round: 60 } as ShapeItem, radial([["#3A0C15", 0], ["#1C060B", 0.6], ["#0D0305", 1]], [0, 0], 620)], { position: CARD.glass })] });
  const steps = rush(ticks(i * 2 + 1, 0, DUR));
  for (let k = 0; k < LINES; k++) c.text({ id: `l${k}`, text: row(log, k, 0), font: `${MED} ${FS}`, fill: k > LINES - 3 ? "#FFF1F3" : C.sub, align: "left", anchor: [0, 0], position: [X0, Y0 + k * LH], check, anim: { text: steps.map((t, n) => [`${r(t, 4)}s`, row(log, k, n)]) } });
  c.image({ id: "body", ...picture("body.png"), anchor: [0, 0], position: [0, 0], check });
}));
scene.comp("off", { width: CARD.w, height: CARD.h, dur: `${DUR}s` } as never, (c: any) => {
  c.shapes({ id: "glass", position: [0, 0], anchor: [0, 0], check, shapes: [group([{ rect: [1040, 820], round: 60 } as ShapeItem, fill("#060102")], { position: CARD.glass })] });
  c.image({ id: "body", ...picture("body-dark.png"), anchor: [0, 0], position: [0, 0], check });
});

// ---------------------------------------------------------------- the hall, from the back
const few = (points: Array<[number, number]>) => points.map(([t, v], i) => [Math.round(t * FPS), v, ...(i ? ["in-out-sine"] : [])]);
const gone = (t: number) => 1 - smooth((t - T.end) / 0.45);
/** How far a terminal is from the one: light travels by it. */
const reach = (x: number, k: number) => Math.hypot(x / GAP, (k - 1) * 1.25);
const tier = (k: number) => {
  const z = k * STEP, y = -k * RISE, seen = (t: number) => z - cam(t).z > 420;
  const P = `tier${k}`; S.pivot({ id: P, position: [0, 0], anchor: [0, 0], anim: { position: keys((t) => { const q = at({ x: 0, y, z }, t); return [r(q.x, 2), r(q.y, 2)]; }, 0, DUR), scale: keys((t) => r(at({ x: 0, y, z }, t).s, 5), 0, DUR) } });
  const spans: Array<[number, number]> = []; const last = Math.round(DUR * FPS); for (let f = 0, from = -1; f <= last; f++) { const v = seen(f / FPS) && f < last; if (v && from < 0) from = f; if (!v && from >= 0) { spans.push([from / FPS, f / FPS]); from = -1; } }
  const half = Math.ceil((960 + 1000 * (F / (z + 5600))) / (F / (z + 5600)) / GAP);
  for (let i = -half; i <= half; i++) {
    const x = i * GAP + (k % 2 ? 0 : GAP / 2); if (k === 1 && !i) continue;
    const q = reach(x, k), n = Math.abs(i * 2 + k * 3) % LOGS.length;
    const out = T.drop - 0.12 + 0.34 * (1 - Math.min(1, q / 7)), back = T.free + 0.42 + 0.085 * q, end = T.end + 0.02 * q;
    spans.forEach(([a, b], j) => {
      const pose = { parent: P, anchor: [CARD.x, CARD.base], position: [x, 0], check };
      const keep = (v: Array<[number, number]>) => { const val = (t: number) => { let o = v[0]![1]; v.forEach(([q1, o1], m) => { if (m && t >= v[m - 1]![0]) o = t >= q1 ? o1 : lerp(v[m - 1]![1], o1, smooth((t - v[m - 1]![0]) / (q1 - v[m - 1]![0]))); }); return o; }; return few([[a, val(a)], ...v.filter(([t]) => t > a && t < b), [b, val(b)]]); };
      if (k < 2) S.image({ id: `m${k}_${i}_${j}`, ...picture("floor.png"), span: span(a, b), ...pose, anchor: [CARD.x, 0], anim: { opacity: keep([[0, 1], [out, 1], [out + 0.3, 0], [back, 0], [back + 0.4, 1], [end, 1], [end + 0.4, 0]]) } });
      const clip = (p: number, q: number, f: (p: number, q: number) => void) => { const [p1, q1] = [Math.max(a, p), Math.min(b, q)]; if (q1 - p1 > 0.5 / FPS) f(p1, q1); };
      const cut = (id: string, comp: string, p: number, q: number, v: Array<[number, number]>, blur = false) => clip(p, q, (p1, q1) => { const all = keep(v) as any[], val = (t: number) => { let o = all[0][1]; for (let m = 1; m < all.length; m++) { const [f0, o0] = all[m - 1], [f1, o1] = all[m]; if (t * FPS >= f1) o = o1; else if (t * FPS > f0) return lerp(o0, o1, smooth((t * FPS - f0) / (f1 - f0))); } return o; }; S.compLayer({ id, comp, span: span(p1, q1), ...pose, ...(blur ? { mblur: true } : {}), anim: { opacity: keys((t) => r(val(t), 3), p1, q1) } }); });
      // The dark one is only drawn while its light is not full.
      const dark: Array<[number, number]> = [[0, 1], [T.hit - 0.6, 1], [T.hit, 0.5], [T.ask + 0.5, 0], [T.free + 0.1, 0], [T.free + 0.5, 1]], light: Array<[number, number]> = [[0, 1], [out, 1], [out + 0.16, 0], [back, 0], [back + 0.22, 1], [end, 1], [end + 0.4, 0]];
      cut(`d${k}_${i}_${j}a`, "off", out, T.ask + 0.5, dark); cut(`d${k}_${i}_${j}b`, "off", T.free + 0.1, back + 0.24, dark);
      // Smeared only while the camera flies.
      const fly = T.far + 0.72; cut(`o${k}_${i}_${j}a`, `on${n}`, 0, T.far, light); cut(`o${k}_${i}_${j}b`, `on${n}`, T.far, fly, light, true); cut(`o${k}_${i}_${j}c`, `on${n}`, fly, out + 0.18, light); cut(`o${k}_${i}_${j}d`, `on${n}`, back, end + 0.42, light);
    });
  }
};
const draw = (id: string, a: number, b: number, shapes: ShapeItem[], extra: object = {}) => S.shapes({ id, position: [0, 0], anchor: [0, 0], span: span(a, b), check, shapes, ...extra });
draw("ground", 0, DUR, [group([{ rect: [W + 8, H + 8] } as ShapeItem, fill("#000000")], { position: [960, 540] })]);
/** Thin black between the tiers: the depth of the air. */
const fog = (k: number) => draw(`fog${k}`, 0, DUR, [group([{ rect: [W + 8, H + 8] } as ShapeItem, fill("#000000")], { position: [960, 540] })], { anim: { opacity: keys((t) => r([0, 0, 0.3, 0.3, 0.34, 0.4][k]! * clamp(1 - ease(t, T.ask, T.ask + 0.5, 0.4, 0.4) + ease(t, T.free + 0.1, T.free + 0.5, 0.4, 0.4) - ease(t, T.end, T.end + 0.5, 0.4, 0.4)), 3), 0, DUR) } });
for (let k = TIERS - 1; k >= 2; k--) { tier(k); fog(k); }

// ---------------------------------------------------------------- the one
const jolt = (t: number) => (t < T.hit ? 0 : 7 * Math.exp(-(t - T.hit) / 0.07) * Math.sin(46 * (t - T.hit)));
const hero = (t: number) => { const q = at(HERO, t); return { ...q, y: q.y + jolt(t) * q.s }; };
/** A point of its card, on the frame. */
const on = (x: number, y: number, t: number): Point2D => { const q = hero(t); return [r(q.x + (x - CARD.x) * q.s, 2), r(q.y + (y - CARD.base) * q.s, 2)]; };
const heat = (t: number) => ease(t, T.lit, T.lit + 0.42, 0.5, 0.3) * (1 - 0.35 * ease(t, T.ask + 0.3, T.ask + 0.9)) * (1 - ease(t, T.press + 0.02, T.press + 0.4)) * (1 + 0.06 * Math.sin(9 * t));
const A1 = T.key + 0.75, A2 = T.free - 0.05; // out of sight while the camera looks at the key
const shownAt: Array<[number, number]> = [[0, A1], [A2, DUR]];
const scaled = (x: number, y: number, a: number, b: number) => ({ position: keys((t) => on(x, y, t), a, b), scale: keys((t) => r(hero(t).s, 5), a, b) });
tier(1);
shownAt.forEach(([a, b], j) => {
  const dark = (t: number) => r(gone(t), 3);
  S.image({ id: `hm${j}`, ...picture("floor.png"), anchor: [CARD.x, 0], position: [0, 0], span: span(a, b), check, anim: { ...scaled(CARD.x, CARD.base, a, b), opacity: keys(dark, a, b) } });
  S.image({ id: `hml${j}`, ...picture("floor-lit.png"), anchor: [CARD.x, 0], position: [0, 0], span: span(a, b), check, anim: { ...scaled(CARD.x, CARD.base, a, b), opacity: keys((t) => r(clamp(heat(t)) * gone(t), 3), a, b) } });
  const plate = (id: string, paint: ShapeItem, o: (t: number) => number) => draw(`${id}${j}`, a, b, [{ ...group([{ rect: [1040, 820], round: 60 } as ShapeItem, paint]), anim: scaled(CARD.glass[0], CARD.glass[1], a, b) } as ShapeItem], { anim: { opacity: keys((t) => r(clamp(o(t)), 3), a, b) } });
  plate("hg", fill("#080203"), gone);
  plate("hw", radial([["#3A0C15", 0], ["#1C060B", 0.6], ["#0D0305", 1]], [0, 0], 620), (t) => (1 - smooth((t - T.quiet) / 0.06) + smooth((t - T.far - 0.28) / 0.06) * (1 - smooth((t - T.drop + 0.04) / 0.14)) + smooth((t - T.ask - 0.45) / 0.3)) * gone(t));
});
type Words = { size?: number; font?: string; color?: string; right?: boolean; texts?: Array<[number, string]> };
const put = (id: string, s: string, x: number, y: number, a: number, b: number, o: Words = {}) => S.text({ id, text: s, font: `${o.font ?? MED} ${o.size ?? FS}`, fill: o.color ?? C.sub, align: o.right ? "right" : "left", anchor: [0, 0], position: [0, 0], span: span(a, b), check, anim: { ...scaled(x, y, a, b), ...(o.texts ? { text: o.texts.map(([t, v]) => [`${r(t, 4)}s`, v]) } : {}) } });
const block = (id: string, a: number, b: number, box: (t: number) => [number, number, number, number], o: (t: number) => number = () => 1, color = C.red) => draw(id, a, b, [{ ...group([{ rect: [2, 2], anim: { size: keys((t) => { const [x0, y0, x1, y1] = box(t), s = hero(t).s; return [r((x1 - x0) * s, 2), r((y1 - y0) * s, 2)]; }, a, b) } } as never, fill(color)]), anim: { position: keys((t) => { const [x0, y0, x1, y1] = box(t); return on((x0 + x1) / 2, (y0 + y1) / 2, t); }, a, b) } } as ShapeItem], { anim: { opacity: keys((t) => r(clamp(o(t)), 3), a, b) } });
const blink = (t: number, from: number) => ((t - from) % 0.56 < 0.34 ? 1 : 0);
// It works, like the rest; then not.
{ const log = ["reading src/session.rs", "the token expires", "$ cargo test session", "session::opens ... ok", "session::renews FAILED", "the token is never renewed", "edit src/session.rs", "+ let fresh = renew()?;", "+ store.put(id, fresh);"], steps = ticks(3, 0, T.quiet - 0.12);
  for (let k = 0; k < LINES; k++) put(`w${k}`, row(log, k, 0), X0, Y0 + k * LH, 0, T.quiet, { color: k > LINES - 3 ? "#FFF1F3" : C.sub, texts: steps.map((t, n) => [t, row(log, k, n)]) });
}
// From afar it looks like all the others. Only it does not move.
{ const still = ["session::renews FAILED", "the token is never renewed", "edit src/session.rs", "+ let fresh = renew()?;", "+ store.put(id, fresh);", "", "save this change? (y/n)"], a = T.far + 0.3, b = T.drop - 0.02;
  still.forEach((q, k) => q && put(`q${k}`, q, X0, Y0 + k * LH, a, b, { color: k > 4 ? "#FFF1F3" : C.sub })); }
// Found: the whole glass is red, and closes to the one line that matters.
const Q0 = T.ask + 0.5, rowBox: [number, number, number, number] = [206, 318, 1122, 394];
{ const a = T.lit + 0.44, b = A1, box = (t: number): [number, number, number, number] => { const u = (d: number) => ease(t, Q0 + d, Q0 + d + 0.42, 0.55, 0.08); return [lerp(150, rowBox[0], u(0)), lerp(84, rowBox[1], u(0.03)), lerp(1180, rowBox[2], u(0)), lerp(890, rowBox[3], u(0))]; };
  // The light comes down behind the glass, from where the drop went in.
  draw("pour-m", T.lit, a + 0.05, [{ ...group([{ rect: [1040, 806], round: 60 } as never, fill("#FFFFFF")]), anim: scaled(665, 487, T.lit, a + 0.05) } as ShapeItem], { hidden: true });
  draw("pour", T.lit, a + 0.05, [{ ...group([{ rect: [1050, 1500] } as ShapeItem, linear([[C.red, 0, 1], [C.red, 0.58, 1], [C.red, 0.78, 0.45], [C.red, 1, 0]], [0, -750], [0, 750])]), anim: { position: keys((t) => on(665, lerp(-690, 760, ease(t, T.lit, a, 0.45, 0.35)), t), T.lit, a + 0.05), scale: keys((t) => r(hero(t).s, 5), T.lit, a + 0.05) } } as ShapeItem], { matte: "pour-m alpha" });
  block("alarm", a, b, box);
  const t1 = Q0 + 0.2; put("i0", "approvals · 1 blocked", 232, 262, t1, b, { font: BOLD, color: C.text, size: 44 });
  put("i1", "❯ session  api", 226, 371, Q0 + 0.26, b, { font: BOLD, color: "#FFFFFF", size: 44 }); put("i2", "40m", 1100, 371, Q0 + 0.26, b, { font: BOLD, color: "#FFFFFF", size: 44, right: true });
  put("i3", "+ let fresh = renew()?;", 290, 474, Q0 + 0.16, b, { size: 42, color: C.dim }); put("i4", "save this change? (y/n)", 290, 556, Q0 + 0.14, b, { size: 42, font: BOLD, color: C.text }); put("i5", "y yes · n no", 232, 716, Q0 + 0.2, b, { size: 42, color: C.sub }); }
// Back at work.
{ const log = ["saved src/session.rs", "$ cargo test session", "running 38 tests", "session::renews ... ok", "38 passed", "$ cargo clippy", "no warnings", "writing the change note"], steps = ticks(2, A2, DUR);
  for (let k = 0; k < LINES; k++) put(`z${k}`, row(log, k, 0), X0, Y0 + k * LH, A2, T.end + 0.3, { color: k > LINES - 3 ? "#FFF1F3" : C.sub, texts: steps.map((t, n) => [t, row(log, k, n)]) }); }
shownAt.forEach(([a, b], j) => {
  S.image({ id: `hb${j}`, ...picture("body.png"), anchor: [CARD.x, CARD.base], position: [0, 0], span: span(a, b), check, mblur: true, anim: { ...scaled(CARD.x, CARD.base, a, b), opacity: keys((t) => r(gone(t) * (1 - 0.72 * ease(t, T.drop, T.drop + 0.3) * (1 - 0.72 * ease(t, T.hit - 0.45, T.hit)) * (1 - ease(t, T.lit, T.lit + 0.4))), 3), a, b) } });
  S.image({ id: `hl${j}`, ...picture("body-lit.png"), anchor: [CARD.x, CARD.base], position: [0, 0], span: span(a, b), check, mblur: true, anim: { ...scaled(CARD.x, CARD.base, a, b), opacity: keys((t) => r(clamp(heat(t)) * gone(t), 3), a, b) } });
});
// A softbox lies on its glass.
draw("sheen", 0, A1, [{ ...group([{ path: "M-330,-60 C-120,-84 120,-84 330,-60 L262,44 C90,26 -90,26 -262,44 Z" } as ShapeItem, linear([["#FFFFFF", 0, 0.2], ["#FFFFFF", 1, 0.03]], [0, -70], [0, 50])]), anim: scaled(664, 200, 0, A1) } as ShapeItem]);
tier(0);

// The hours: the light of the room goes round, twice.
{ const a = T.near + 0.3, b = T.far + 0.12; [0, 0.62].forEach((d, i) => draw(`hour${i}`, a + d, a + d + 0.82, [{ ...group([{ rect: [2300, 1700] } as ShapeItem, linear([["#000000", 0, 0], ["#000000", 0.35, 0.82], ["#000000", 0.62, 0.82], ["#000000", 1, 0]], [-1150, 0], [1150, 0])], { rotate: 14 } as never), anim: { position: keys((t) => [r(lerp(-1500, 3420, (t - a - d) / 0.82), 1), 540], a + d, a + d + 0.82) } } as ShapeItem])); }

// It has asked something, and nobody answers. The room goes dark around it; it keeps its own light.
{ const a = T.quiet + 0.04, b = T.far + 0.3, Z = 86, type = (q: string, t0: number, by: number): Array<[number, string]> => Array.from({ length: q.length + 1 }, (_, n) => [n ? t0 + n * by : a, q.slice(0, n)]);
  put("ask0", "+ store.put(id, fresh);", X0 - 26, 330, a, b, { size: 42, color: C.dim });
  put("ask1", "", X0 - 30, 478, a, b, { size: Z, font: BOLD, color: C.text, texts: type("save this change?", a, 0.016) });
  put("ask2", "", X0 - 30, 598, a, b, { size: Z, font: BOLD, color: C.sub, texts: type("(y/n)", a + 0.3, 0.016) });
  block("c1", a + 0.4, b, () => [X0 + 256, 528, X0 + 308, 618], (t) => blink(t, a + 0.4)); }

// ---------------------------------------------------------------- the drop that finds it: photographed, like everything here. It falls, stands up as a crown for a breath, and sinks in.
{ const X = 664, Y = 47, G = 3300, a = T.hit - 0.46, IMP = T.hit;
  const shot = (id: string, src: string, anchor: Point2D, a: number, b: number, p: (t: number) => Point2D, k: (t: number) => Point2D, o: (t: number) => number = () => 1) => S.image({ id, ...picture(src), anchor, position: [0, 0], span: span(a, b), check, mblur: true, anim: { position: keys((t) => { const [x, y] = p(t); return on(x, y, t); }, a, b), scale: keys((t) => { const [x, y] = k(t), z = hero(t).s; return [r(x * z, 5), r(y * z, 5)]; }, a, b), opacity: keys((t) => r(clamp(o(t)), 3), a, b) } });
  const B: Point2D = [38.33, 38.75];
  // beads let go by its points, each on its own arc; behind the crown
  ([[-240, -560, -0.30, 0.50, 0.62], [205, -610, 0.34, 0.62, 0.86], [-330, -330, -0.55, 0.42, 0.5], [260, -330, 0.62, 0.36, 0.42], [-60, -420, -0.08, 0.80, 0.36], [70, -400, 0.14, 0.66, 0.3]] as const).forEach(([dx, dy, vx, vy, k], i) => { const t0 = IMP + 0.07 + 0.012 * i, g = 4300, v = vy * 1500, b = t0 + (v + Math.sqrt(v * v + 2 * g * (-dy + 30))) / g;
    shot(`bead${i}`, "drop.png", B, t0, b, (t) => { const u = t - t0; return [X + dx * 0.9 + vx * 620 * u, Y + dy * 0.9 - v * u + 0.5 * g * u * u]; }, () => [k, k], (t) => smooth((t - t0) / 0.06)); });
  // the crown: up in a tenth of a second, held by its own slowness, then down
  const up = (t: number) => { const u = t - IMP; return (1 - Math.exp(-u / 0.045)) * (0.86 + 0.12 * clamp(u / 0.3)) * (1 - ease(t, IMP + 0.22, IMP + 0.54, 0.6, 0.2)); };
  shot("crown", "crown.png", [416.7 - 23, 730.8], IMP, IMP + 0.54, () => [X, Y], (t) => { const u = t - IMP; return [0.62 + 0.38 * (1 - Math.exp(-u / 0.07)) + 0.10 * clamp(u / 0.3) - 0.62 * ease(t, IMP + 0.27, IMP + 0.52, 0.5, 0.2), Math.max(0.02, up(t))]; }, (t) => 1 - smooth((t - IMP - 0.46) / 0.07));
  // the mound it leaves, rocking to rest and soaking in as the light comes on
  const rest = (u: number) => 1 + 0.3 * Math.exp(-u / 0.16) * Math.cos(15 * u);
  shot("mound", "mound.png", [429, 154], IMP + 0.28, T.lit + 0.85, () => [X, Y + 3], (t) => { const u = t - IMP - 0.48, k = ease(t, IMP + 0.28, IMP + 0.48), sink = ease(t, T.lit + 0.12, T.lit + 0.85, 0.5, 0.3); return [(0.8 + 0.2 * ease(t, IMP + 0.28, IMP + 0.7)) * (1 + 0.25 * sink), Math.max(0.02, k * (u > 0 ? rest(u) : 1.3) * (1 - sink))]; }, (t) => smooth((t - IMP - 0.28) / 0.1));
  // the drop
  const y0 = -960, v0 = 1150, g = (2 * (Y - 66 - y0 - v0 * 0.46)) / 0.46 ** 2;
  shot("drop", "drop.png", B, a, IMP + 0.035, (t) => { const u = Math.min(t, IMP) - a; return [X, y0 + v0 * u + 0.5 * g * u * u + Math.max(0, t - IMP) * 900]; }, (t) => { const w = 0.07 * Math.sin(26 * (t - a)), q = clamp((t - IMP) / 0.035); return [2.0 * (0.95 - w) * (1 + 0.5 * q), 2.0 * (1.08 + w) * (1 - 0.6 * q)]; }); }

// ---------------------------------------------------------------- the answer
{ const a = T.key + 0.1, b = T.free + 0.55, kz = { x: KEY.x, y: KEY.y, z: HERO.z }, k = (x: number, y: number, t: number): Point2D => { const q = at(kz, t); return [r(q.x + (x - 495) * q.s, 2), r(q.y + (y - 782) * q.s, 2)]; };
  const down = (t: number) => 34 * ease(t, T.press - 0.07, T.press, 0.5, 0.3) * (1 - 0.7 * ease(t, T.press + 0.12, T.press + 0.4, 0.3, 0.1)), lit = (t: number) => ease(t, T.press - 0.02, T.press + 0.05, 0.3, 0.3) * fade(t), fade = (t: number) => 1 - smooth((t - T.free - 0.12) / 0.3), show = (t: number) => ease(t, a, a + 0.3, 0.3, 0.3) * fade(t);
  const pose = (x: number, y: number, dy: (t: number) => number = () => 0) => ({ position: keys((t) => k(x, y + dy(t), t), a, b), scale: keys((t) => r(at(kz, t).s, 5), a, b) });
  const img = (id: string, src: string, anchor: Point2D, x: number, y: number, o: (t: number) => number, dy?: (t: number) => number) => S.image({ id, ...picture(src), anchor, position: [0, 0], span: span(a, b), check, mblur: true, anim: { ...pose(x, y, dy), opacity: keys((t) => r(clamp(o(t)), 3), a, b) } });
  img("km", "key-floor.png", [495, 0], 495, 782, show); img("kml", "key-floor-lit.png", [495, 0], 495, 782, lit); img("kb", "key.png", [495, 782], 495, 782, show, down); img("kl", "key-lit.png", [495, 782], 495, 782, lit, down);
  S.text({ id: "y", text: "y", font: `${SAY} 270`, fill: "#FFF4F5", align: "center", anchor: [0, 0], position: [0, 0], span: span(a, b), check, mblur: true, anim: { position: keys((t) => k(495, 268 + down(t), t), a, b), scale: keys((t) => { const s = at(kz, t).s; return [r(s, 5), r(s * 0.66, 5)]; }, a, b), opacity: keys((t) => r(show(t), 3), a, b) } }); }

// ---------------------------------------------------------------- what is said: one place, one size, one way to come and go
const SIZE = 104, BASE = 990;
draw("shade", 0, DUR, [{ ...group([{ rect: [W, 420] } as ShapeItem, linear([["#000000", 0, 0], ["#000000", 0.55, 0.72], ["#000000", 1, 0.95]], [0, -210], [0, 210])], { position: [960, 875] }), anim: { opacity: keys((t) => r(clamp(1 - ease(t, T.ask, T.ask + 0.5) + ease(t, T.free, T.free + 0.7)), 3), 0, DUR) } } as ShapeItem]);
draw("say-m", 0, DUR, [group([{ rect: [W, SIZE * 1.2] } as ShapeItem, fill("#FFFFFF")], { position: [960, BASE - SIZE * 0.3] })], { hidden: true });
const say = (id: string, s: string, a: number, b: number) => { const x0 = 960 - wide(s, SIZE) / 2; let c = 0; s.split(" ").forEach((w, i) => { const x = x0 + at1(s, c, SIZE), t0 = a + i * 0.06; c += w.length + 1; S.text({ id: `${id}${i}`, text: w, font: `${SAY} ${SIZE}`, tracking: TIGHT * 1000, fill: C.text, align: "left", anchor: [0, 0], position: [x, BASE], span: span(t0, b), check, mblur: true, matte: "say-m alpha", anim: { position: keys((t) => [r(x, 2), r(BASE + 104 * left(t - t0) - 108 * ease(t, b - 0.22, b, 0.7, 0.5), 2)], t0, b) } }); }); };
say("s1", "one of your agents", 0.15, T.quiet + 0.04); say("s2", "went quiet.", T.quiet + 0.06, T.near + 0.3); say("s2b", "40 minutes ago.", T.near + 0.32, T.far + 0.12); say("s3", "which one?", T.which, T.drop + 0.1); say("s4", "orbix knows.", T.knows, T.ask + 0.32); say("s5", "say yes.", T.yes, T.free + 0.2); say("s6", "back to work.", T.work, T.end + 0.2);

// ---------------------------------------------------------------- the mark, its name, its promise
{ const a = T.end + 0.3, MS = 1.24, M: Point2D = [960, 372], n = a + 0.62, NS = 212, word = "orbix", x0 = 960 - wide(word, NS) / 2;
  mark(S, a, DUR, M, MS, check);
  draw("name-m", n, DUR, [group([{ rect: [W, 250] } as ShapeItem, fill("#FFFFFF")], { position: [960, 765] })], { hidden: true });
  [...word].forEach((q, i) => S.text({ id: `n${i}`, text: q, font: `${SAY} ${NS}`, fill: C.text, align: "left", anchor: [0, 0], position: [x0 + at1(word, i, NS), 840], span: span(n + i * 0.035, DUR), check, mblur: true, matte: "name-m alpha", anim: { position: keys((t) => [r(x0 + at1(word, i, NS), 2), r(840 + 230 * left(t - n - i * 0.035), 2)], n + i * 0.035, DUR) } }));
  const s = "never hunt for the stuck one.", z = 54; draw("tag-m", n, DUR, [group([{ rect: [W, 70] } as ShapeItem, fill("#FFFFFF")], { position: [960, 928] })], { hidden: true }); let c = 0;
  s.split(" ").forEach((w, i) => { const x = 960 - wide(s, z, "Medium") / 2 + at1(s, c, z, "Medium"), t0 = n + 0.35 + i * 0.045; c += w.length + 1; S.text({ id: `t${i}`, text: w, font: `${TAG} ${z}`, tracking: TIGHT * 1000, fill: C.sub, align: "left", anchor: [0, 0], position: [x, 940], span: span(t0, DUR), check, matte: "tag-m alpha", anim: { position: keys((t) => [r(x, 2), r(940 + 64 * left(t - t0), 2)], t0, DUR) } }); }); }

const outFile = process.argv[2] ?? fileURLToPath(new URL("./orbix-stuck.json", import.meta.url));
writeFileSync(outFile, `${JSON.stringify(scene.toJSON())}\n`);
console.log(outFile);
