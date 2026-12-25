# orbix-kernels

Pure, zero-allocation Blood hot-path kernels compiled to C-ABI shared (`liborbix_kernels.so`) and static (`liborbix_kernels.a`) libraries with an auto-generated C11 header (`build/orbix_kernels.h`).

## Exported C-ABI Kernels

| C Symbol | Blood Helper | Purpose |
| --- | --- | --- |
| `orbix_vt_prescan` | `vt_prescan` | `std.simd.u8x32` vectorized scanner returning the first byte index needing VT state-machine handling (`< 0x20`, `0x7f`, or `>= 0x80`), or `data_len` for pure printable ASCII. |
| `orbix_fuzzy_score` | `fuzzy_score` | Zero-allocation ASCII case-insensitive subsequence fuzzy scorer (`-1` miss, `0` empty query, `> 0` rewarding exact prefix, word boundaries `/ - _ . space`, camelCase, consecutive streaks, and tighter length). |
| `orbix_snapshot_changed_lines` | `snapshot_changed_lines` | Zero-allocation LF-delimited line diff counter across two terminal screen snapshots, including extra or removed trailing lines. |
| `orbix_wcag_contrast_milli` | `wcag_contrast_milli` | Exact WCAG 2.1 sRGB linearization LUT contrast ratio scaled by `1000` (e.g. `#f7e8eb` on `#100407` -> `16976`). |

## Prerequisites

Ensure the Blood toolchain is on `PATH`:

```sh
export PATH="$HOME/.blood/bin:$PATH"
```

## Build C-ABI Artifacts

```sh
sh build.sh
```

This emits:

- `build/liborbix_kernels.so` — release C-ABI shared library (`--emit cdylib`)
- `build/liborbix_kernels.a` — release C-ABI static archive (`--emit staticlib`)
- `build/orbix_kernels.h` — generated C header with kernel prototypes and Blood runtime thread/trap hooks

## C Header Usage

Foreign threads calling into the library must bracket calls with `blood_thread_enter()` / `blood_thread_leave()` and inspect `blood_last_trap_code()` (0 = success) immediately after each call:

```c
#include "build/orbix_kernels.h"
#include <assert.h>
#include <stdint.h>

void example(void) {
    assert(blood_thread_enter() == 0);

    const uint8_t buf[] = "printable fast path\x1b[0m";
    uint64_t idx = orbix_vt_prescan(buf, sizeof(buf) - 1);
    assert(blood_last_trap_code() == 0);
    assert(idx == 19);

    uint32_t cr = orbix_wcag_contrast_milli(0xf7e8eb, 0x100407);
    assert(blood_last_trap_code() == 0);
    assert(cr == 16976);

    blood_thread_leave();
}
```

## Verify FFI with Python `ctypes`

```sh
python3 verify_ffi.py
```

Loads `build/liborbix_kernels.so`, exercises all 4 exported C-ABI symbols (including `(NULL, 0)` empty slices), verifies `blood_last_trap_code() == 0` after every call, and prints `FFI_VERIFIED_OK`.

## Testing, Linting, and Benchmarks

```sh
blood check
blood lint
blood test
blood bench
```

`orbix_kernels_tests.blood` includes deterministic unit tests across unaligned SIMD lengths (`0..=100`), a shrinking `std.Tape` property test verifying SIMD `vt_prescan` against a scalar reference, and an `@budget(max_heap_allocs: 0, max_buffer_copies: 0)` proof covering all 4 kernels.
