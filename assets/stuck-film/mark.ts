/** The mark: its ring closes, the drips run down, the prompt lights. Outlines from assets/logo.svg (512 x 512); layers from the bottom up. */
import type { ShapeItem } from "@nakkash/sdk";
import { cubics, ease, group, keys, linear, path, round as r, smooth, stroke } from "./kit.ts";

const LOGO = {
  drip1: "M 122 276 C 130 296 135 312 134 330 C 133 345 127 355 132 366 C 136 374 148 375 153 367 C 158 358 152 346 151 331 C 150 315 157 302 168 292 Z",
  drip2: "M 157 310 C 170 330 176 348 176 374 C 176 394 170 407 170 420 C 170 434 177 443 186 443 C 195 443 202 434 202 420 C 202 406 195 393 195 374 C 195 352 203 336 216 325 Z",
  drip3: "M 206 330 C 218 346 223 362 222 382 C 221 394 217 403 220 413 C 223 421 234 422 239 414 C 244 406 239 395 238 381 C 237 363 243 348 255 335 Z",
  drip4: "M 254 334 C 267 350 273 368 272 396 C 271 416 264 430 265 444 C 266 458 275 467 284 467 C 293 467 302 458 302 444 C 302 430 294 416 293 395 C 292 368 299 350 314 331 Z",
  drip5: "M 314 316 C 327 332 332 346 332 367 C 332 380 327 390 331 399 C 335 407 347 408 352 400 C 357 391 351 380 351 364 C 351 345 357 327 371 305 Z",
  ring: "M 399.5 205.5 A 144 144 0 1 1 348.6 107.7 L 319.0 142.9 A 98 98 0 1 0 353.6 209.5 Z",
  shard: "M 366.3 125.4 A 144 144 0 0 1 395.1 180.7 L 350.7 192.6 A 98 98 0 0 0 331.1 155.0 Z",
  gloss1: "M 134 186 A 126 126 0 0 1 280 94",
  shardGloss: "M 358 140 A 124 124 0 0 1 376 172",
} as const;
/** The prompt: two drips and the chevron; the underscore is drawn below. */
const REST = [
  "M 197 254 C 199 266 198 278 198 286 C 198 292.5 202.5 297 207 297 C 211.5 297 216 292.5 216 286 C 216 277 212 266 214 252 Z",
  "M 192 174 C 196.5 168.5 204.5 167.8 210 172.3 L 257 209.8 C 263.2 214.8 263.2 224.2 257 229.2 L 210 266.7 C 204.5 271.2 196.5 270.5 192 265 C 187.5 259.5 188.3 251.5 193.8 247 L 228.5 219.5 L 193.8 192 C 188.3 187.5 187.5 179.5 192 174 Z",
  "M 303 258 C 305 268 303 278 304 285 C 304.8 290.8 308.5 294.5 312.5 294.5 C 316.5 294.5 320.2 290.8 320.8 285 C 321.5 277 318 267 321 256 Z",
] as const;

const DRIPS = [["drip1", 280, 0.5], ["drip2", 318, 0.35], ["drip3", 334, 0.62], ["drip4", 334, 0.42], ["drip5", 312, 0.7]] as const;
export function mark(S: any, at: number, end: number, where: [number, number], size: number, check: unknown) {
  const body = linear([["#FF263B", 0], ["#D90429", 0.3], ["#9C0212", 0.6], ["#FF1A2D", 1]], [112, 20], [400, 500]);
  const drips = DRIPS.map(([name, y, late]) => ({
    ...group([path(cubics(LOGO[name])), body], { anchor: [256, y], position: [256, y] }),
    anim: { scale: keys((t) => [1, r(0.02 + 0.98 * ease(t, at + late, at + late + 1.1, 0.3, 0.1) + 0.05 * Math.sin(3 * (t - late)) * Math.exp(-1.4 * Math.max(0, t - at - late - 1.1)) * smooth((t - at - late - 1) * 4), 4)], at, end), opacity: keys((t) => r(smooth((t - at - late) / 0.1), 3), at, end) },
  })) as ShapeItem[];
  const sweep = group([path(cubics("M 363.5 149 A 121 121 0 0 0 256 97 A 121 121 0 1 0 376.6 207.5")), { trim: 0, anim: { end: keys((t) => r(ease(t, at, at + 0.8, 0.5, 0.15), 4), at, end) } } as never, { ...stroke("#FFFFFF", 47), cap: "butt" } as never]);
  const on = (late: number, long: number) => keys((t) => r(smooth((t - at - late) / long), 3), at, end);
  // Each piece is filled by itself: together, where two lie over each other, the fill would leave a hole.
  const lamp = linear([["#FF4757", 0], ["#E50926", 0.5], ["#B80518", 1]], [192, 168], [320, 296]);
  const prompt = { ...group([REST[1], "M 276 243 L 313 243 A 11.5 11.5 0 0 1 313 266 L 276 266 A 11.5 11.5 0 0 1 276 243 Z", REST[0], REST[2]].map((d) => group([path(cubics(d)), lamp]))), anim: { opacity: on(0.3, 0.08) } } as ShapeItem;
  const gloss = { ...group([group([path(cubics(LOGO.gloss1)), stroke("#FFC9D0", 10, { opacity: 0.5 })]), group([path(cubics(LOGO.shardGloss)), stroke("#FFDCE0", 4.5, { opacity: 0.68 })])]), anim: { opacity: on(0.7, 0.35) } } as ShapeItem;
  const shard = { ...group([path(cubics(LOGO.shard)), linear([["#FF4757", 0], ["#E50926", 0.5], ["#8F0210", 1]], [330, 110], [396, 192])], { anchor: [256, 218], position: [256, 218] }), anim: { scale: keys((t) => r(0.6 + 0.4 * ease(t, at + 0.5, at + 0.95, 0.2, 0.1), 4), at, end), opacity: on(0.5, 0.1) } } as ShapeItem;
  const pose = { anchor: [256, 256], position: where, scale: size, span: `${at}s-${end}s`, check };
  S.shapes({ id: "mark-drips", ...pose, shapes: drips });
  S.shapes({ id: "mark-sweep", ...pose, hidden: true, shapes: [sweep] });
  S.shapes({ id: "mark-ring", ...pose, matte: "mark-sweep alpha", shapes: [group([path(cubics(LOGO.ring)), body])] });
  S.shapes({ id: "mark-front", ...pose, shapes: [gloss, prompt, shard], fx: [{ glow: 26, threshold: 0.35, intensity: 0.5 }] });
}
