/** What the scene is written with: smooth motion, paints, and SVG outlines nakkash can read. */
import { type Keyframe, type Point2D, type ShapeItem, solveCubicBezier } from "@nakkash/sdk";

export const FPS = 60;
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const round = (v: number, d = 3) => Math.round(v * 10 ** d) / 10 ** d;

/** From 0 to 1 with no jump in speed, nor in its change, at either end. */
export const smooth = (x: number) => {
  const u = clamp(x);
  return u * u * u * (u * (6 * u - 15) + 10);
};

/** A CSS curve, held at its ends. */
export const bezier = (x: number, x1: number, y1: number, x2: number, y2: number) =>
  x <= 0 ? 0 : x >= 1 ? 1 : solveCubicBezier(x1, y1, x2, y2, x);

/** A move from `t0` to `t1` that leaves softly and settles long. */
export const ease = (t: number, t0: number, t1: number, leave = 0.62, settle = 0.1) =>
  bezier((t - t0) / (t1 - t0), leave, 0, settle, 1);

/** One linear key a frame, without the ones that say nothing new. */
export function keys<T extends number | string | number[]>(fn: (t: number) => T, from: number, to: number): Keyframe[] {
  const all: Array<[number, T]> = [];
  for (let f = Math.round(from * FPS); f <= Math.round(to * FPS); f++) all.push([f, fn(f / FPS)]);
  const same = (a: T, b: T) => JSON.stringify(a) === JSON.stringify(b);
  return all
    .filter(([, v], i) => i === 0 || i === all.length - 1 || !(same(all[i - 1]![1], v) && same(v, all[i + 1]![1])))
    .map(([f, v]) => [f, v as Point2D, "linear"]);
}

export const fill = (color: string, extra: ShapeItem = {}): ShapeItem => ({ fill: color, ...extra });
export const stroke = (color: string, width: number, extra: ShapeItem = {}): ShapeItem => ({ stroke: color, width, cap: "round", join: "round", ...extra });
export const group = (items: ShapeItem[], extra: ShapeItem = {}): ShapeItem => ({ group: items, ...extra });
export const path = (d: string): ShapeItem => ({ path: d });

export type Stop = [color: string, offset: number, opacity?: number];
const stops = (s: Stop[]) => s.map(([stop, offset, opacity]) => ({ stop, offset, ...(opacity === undefined ? {} : { opacity }) }));
export const linear = (s: Stop[], start: Point2D, end: Point2D, extra: ShapeItem = {}): ShapeItem => ({ "gradient-fill": stops(s) as never, type: "linear", start, end, ...extra }) as ShapeItem;
export const radial = (s: Stop[], centre: Point2D, radius: number, extra: ShapeItem = {}): ShapeItem => ({ "gradient-fill": stops(s) as never, type: "radial", start: centre, end: [centre[0] + radius, centre[1]], ...extra }) as ShapeItem;

/** SVG path data with arcs, as the lines and cubics nakkash reads (absolute M, L, C, A, Z). */
export function cubics(d: string): string {
  const tok = d.match(/[MLCAZ]|-?[\d.]+/g)!;
  let i = 0, cmd = "", [x, y] = [0, 0], out = "";
  const n = () => Number(tok[i++]);
  while (i < tok.length) {
    if (/[A-Z]/.test(tok[i]!)) cmd = tok[i++]!;
    if (cmd === "Z") { out += " Z"; continue; }
    if (cmd === "M" || cmd === "L") { [x, y] = [n(), n()]; out += ` ${cmd}${x},${y}`; cmd = "L"; continue; }
    if (cmd === "C") { const p = [n(), n(), n(), n(), n(), n()]; [x, y] = [p[4]!, p[5]!]; out += ` C${p[0]},${p[1]} ${p[2]},${p[3]} ${x},${y}`; continue; }
    const [rx, , , large, sweep, x1, y1] = [n(), n(), n(), n(), n(), n(), n()]; // circles only
    const q = Math.hypot(x1 - x, y1 - y), R = Math.max(rx, q / 2), h = Math.sqrt(Math.max(0, R * R - (q * q) / 4)) * (large === sweep ? -1 : 1);
    const cx = (x + x1) / 2 - (h * (y1 - y)) / q, cy = (y + y1) / 2 + (h * (x1 - x)) / q;
    let a = Math.atan2(y - cy, x - cx), b = Math.atan2(y1 - cy, x1 - cx);
    if (sweep && b < a) b += 2 * Math.PI;
    if (!sweep && b > a) b -= 2 * Math.PI;
    const parts = Math.ceil(Math.abs(b - a) / (Math.PI / 2)), s = (b - a) / parts, k = (4 / 3) * Math.tan(s / 4);
    for (let j = 0; j < parts; j++, a += s) {
      const [c0, s0, c1, s1] = [Math.cos(a), Math.sin(a), Math.cos(a + s), Math.sin(a + s)];
      out += ` C${[cx + R * (c0 - k * s0), cy + R * (s0 + k * c0), cx + R * (c1 + k * s1), cy + R * (s1 - k * c1), cx + R * c1, cy + R * s1].map((v, m) => (m ? (m % 2 ? "," : " ") : "") + v.toFixed(3)).join("")}`;
    }
    [x, y] = [x1!, y1!];
  }
  return out.trim();
}
