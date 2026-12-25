import { describe, expect, test } from "bun:test";
import { gzipSync } from "bun";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

interface OrbixWasmExports {
  memory?: WebAssembly.Memory;
  __wasm_call_ctors?: () => void;
  orbix_wasm_drip_offset: (col: number, tick: number, width: number, height: number) => number;
  orbix_wasm_pixel_abgr: (x: number, y: number, tick: number, width: number, height: number) => number;
  orbix_wasm_resolve_agent_state: (
    hookState: number,
    screenState: number,
    blockedChildren: number,
  ) => number;
  orbix_wasm_contrast_milli: (fgRgb: number, bgRgb: number) => number;
}

const wasmPath = fileURLToPath(new URL("./dist/orbix_bloodhound.wasm", import.meta.url));
const wasmBytes = readFileSync(wasmPath);
const { module: wasmModule, instance: wasmInstance } = await WebAssembly.instantiate(wasmBytes, {});
const exportsObj = wasmInstance.exports as unknown as OrbixWasmExports;

if (typeof exportsObj.__wasm_call_ctors === "function") {
  exportsObj.__wasm_call_ctors();
}

describe("orbix_bloodhound.wasm artifact & exports", () => {
  test("artifact is ultra-compact (< 32768 bytes) with zero WASI/host imports", () => {
    expect(wasmBytes.byteLength).toBeGreaterThan(0);
    expect(wasmBytes.byteLength).toBeLessThan(32768);
    expect(gzipSync(wasmBytes).byteLength).toBeLessThan(16384);
    expect(WebAssembly.Module.imports(wasmModule)).toEqual([]);

    expect(typeof exportsObj.orbix_wasm_drip_offset).toBe("function");
    expect(typeof exportsObj.orbix_wasm_pixel_abgr).toBe("function");
    expect(typeof exportsObj.orbix_wasm_resolve_agent_state).toBe("function");
    expect(typeof exportsObj.orbix_wasm_contrast_milli).toBe("function");
  });

  test("orbix_wasm_drip_offset is bounds-safe, deterministic, and animated", () => {
    const drip = (c: number, t: number, w: number, h: number) =>
      exportsObj.orbix_wasm_drip_offset(c, t, w, h) >>> 0;

    expect(drip(0, 0, 0, 0)).toBe(0);
    expect(drip(10, 5, 0, 128)).toBe(0);
    expect(drip(10, 5, 128, 0)).toBe(0);
    expect(drip(0, 0, 1, 1)).toBeLessThanOrEqual(1);

    // Deterministic for identical inputs.
    expect(drip(32, 40, 128, 128)).toBe(drip(32, 40, 128, 128));

    // Bounded across all columns (including out-of-range col) and animated over ticks.
    const centerSamples = new Set<number>();
    for (let tick = 0; tick < 128; tick += 8) {
      for (let col = 0; col <= 64; col += 4) {
        expect(drip(col, tick, 64, 120)).toBeLessThanOrEqual(120);
      }
      centerSamples.add(drip(32, tick, 64, 120));
    }
    expect(centerSamples.size).toBeGreaterThan(3);
  });

  test("orbix_wasm_pixel_abgr renders opaque obsidian, crimson orbital ring, and wet drips", () => {
    const pixel = (x: number, y: number, t: number, w: number, h: number) =>
      exportsObj.orbix_wasm_pixel_abgr(x, y, t, w, h) >>> 0;

    // Zero & out-of-bounds dimensions safely return opaque Bloodhound obsidian (#100407).
    expect(pixel(0, 0, 0, 0, 0)).toBe(0xff070410);
    expect(pixel(0, 0, 0, 0, 64)).toBe(0xff070410);
    expect(pixel(0, 0, 0, 64, 0)).toBe(0xff070410);
    expect(pixel(96, 10, 0, 96, 96)).toBe(0xff070410);

    const w = 96;
    const h = 96;
    const bufA = new Uint32Array(w * h);
    const bufB = new Uint32Array(w * h);

    let crimsonCount = 0;
    let specularCount = 0;
    let diffCount = 0;

    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const pxA = pixel(x, y, 24, w, h);
        const pxB = pixel(x, y, 72, w, h);
        bufA[y * w + x] = pxA;
        bufB[y * w + x] = pxB;

        expect((pxA & 0xff000000) >>> 0).toBe(0xff000000);
        expect((pxB & 0xff000000) >>> 0).toBe(0xff000000);

        const r = pxA & 0xff;
        const g = (pxA >>> 8) & 0xff;
        const b = (pxA >>> 16) & 0xff;
        if (r >= 200 && g <= 45 && b >= 25 && b <= 65) crimsonCount++;
        if (r === 255 && g >= 26) specularCount++;
        if (pxA !== pxB) diffCount++;
      }
    }

    // Little-endian RGBA verification on bottom-left obsidian corner (#100407).
    const cornerBytes = new Uint8Array(bufA.buffer, ((h - 1) * w) * 4, 4);
    expect(Array.from(cornerBytes)).toEqual([0x10, 0x04, 0x07, 0xff]);
    expect(crimsonCount).toBeGreaterThan(200);
    expect(specularCount).toBeGreaterThan(20);
    expect(diffCount).toBeGreaterThan(100);
  });

  test("orbix_wasm_resolve_agent_state enforces full Agent State Authority matrix", () => {
    const resolve = (h: number, s: number, c: number) =>
      exportsObj.orbix_wasm_resolve_agent_state(h, s, c) >>> 0;

    for (const hook of [0, 1, 2, 3]) {
      for (const screen of [0, 1, 2]) {
        for (const children of [0, 1, 3]) {
          let expected: number;
          if (hook === 3 || children > 0) {
            expected = 2;
          } else if (hook === 2) {
            expected = 1;
          } else if (hook === 1) {
            expected = 0;
          } else if (screen === 2) {
            expected = 1;
          } else {
            expected = 0;
          }
          expect(resolve(hook, screen, children)).toBe(expected);
        }
      }
    }
  });

  test("orbix_wasm_contrast_milli computes exact WCAG 2.1 Bloodhound palette ratios", () => {
    const contrast = (fg: number, bg: number) =>
      exportsObj.orbix_wasm_contrast_milli(fg, bg) >>> 0;

    const obsidian = 0x100407;
    const primary = 0xf7e8eb;
    const arterial = 0xff1a2d;
    const crimson = 0xd90429;

    expect(contrast(primary, obsidian)).toBe(16976);
    expect(contrast(obsidian, primary)).toBe(16976);
    expect(contrast(arterial, obsidian)).toBe(5216);
    expect(contrast(obsidian, arterial)).toBe(5216);
    expect(contrast(crimson, obsidian)).toBe(3836);
    expect(contrast(obsidian, crimson)).toBe(3836);

    expect(contrast(0xffffff, 0x000000)).toBe(21000);
    expect(contrast(0x000000, 0xffffff)).toBe(21000);
    expect(contrast(obsidian, obsidian)).toBe(1000);
    expect(contrast(0xfff7e8eb, 0xff100407)).toBe(16976);
  });
});
