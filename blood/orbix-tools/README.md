# `orbix-tools` — High-Speed SIMD Companion CLI Suite

Zero-GC, zero-dependency companion CLI toolkit for Orbix written in pure Blood (`std` only, v0.0.23). Uses 32-byte SIMD (`std.simd.u8x32` with unrolled 2×32-byte AVX2 block scanning and `boolx32.bitmask`) and renders Bloodhound-Red truecolor ANSI output or structured `@derive(std.Json)` payloads.

## Subcommands

### `grep` — SIMD Workspace & File Search

```bash
orbix-tools grep [--ignore-case|-i] [--count|-c] [--json] <PATTERN> [PATH...]
```

- Vectorized 32-byte (`std.simd.u8x32`) two-byte candidate filtering for case-sensitive and ASCII case-insensitive (`-i`) search.
- Whole-file SIMD precheck skips non-matching files without splitting lines; SIMD NUL detection skips binary files.
- Recursively walks directories while skipping `.git`, `target`, `node_modules`, `.blood`, `build`, and `bin`.
- Emits Bloodhound-Red ANSI (`\x1b[38;2;217;4;41m` path, `\x1b[38;2;255;26;45m` match highlight, `\x1b[38;2;247;232;235m` text) or structured JSON (`--json`).

### `jq` — Zero-GC Orbix Payload Query & Projection

```bash
orbix-tools jq <QUERY> [--input FILE] [--table|--compact|--pretty]
```

- Accepts raw JSON arrays `[...]`, wrapped `{"agents": [...]}`, and Orbix CLI envelopes `{"result": {"agents": [...]}}` from `--input FILE` or stdin.
- Queries: `.agents`, `.blocked`, `.working`, `.done`, `.idle`, `.summary`, `.count`.
- Output formats: `--pretty` (default), `--compact`, or `--table` (Bloodhound-Red ANSI table).

### `find` — `bfd`-Style Deterministic File Finder

```bash
orbix-tools find [--ext EXT] [--name SUBSTR] [--json] [ROOT]
```

- Recursively discovers files under `ROOT` (default `.`) while skipping `.git`, `target`, `node_modules`, `.blood`, `build`, and `bin`.
- Filters by file extension (`--ext`) and filename substring (`--name`, smart-case SIMD matching).
- Deterministically lexicographically sorted; renders Bloodhound-Red ANSI or structured JSON (`--json`).

## Build, Test, Lint & Benchmark

```bash
export PATH="$HOME/.blood/bin:$PATH"
cd blood/orbix-tools

# Unit, MemFs, and shrinking std.Tape property tests
blood test

# Type/effect check and linter
blood check
blood lint

# SIMD grep benchmark (`bench_simd_grep`)
blood bench

# Release binary
mkdir -p build
blood build --release -o build/orbix-tools
./build/orbix-tools --help
```
