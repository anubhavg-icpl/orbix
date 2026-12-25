#!/usr/bin/env python3
"""Verify the Blood-compiled orbix-kernels C-ABI shared library via ctypes."""

from __future__ import annotations

import ctypes
from pathlib import Path
import sys


U8Ptr = ctypes.POINTER(ctypes.c_uint8)


def _u8_slice(data: bytes | None) -> tuple[ctypes.Array | None, int]:
    if data is None:
        return None, 0
    n = len(data)
    if n == 0:
        return (ctypes.c_uint8 * 1)(), 0
    return (ctypes.c_uint8 * n).from_buffer_copy(data), n


def main() -> int:
    lib_path = Path(__file__).resolve().parent / "build" / "liborbix_kernels.so"
    if not lib_path.is_file():
        print(f"missing shared library: {lib_path}", file=sys.stderr)
        return 1

    lib = ctypes.CDLL(str(lib_path))

    # Blood C-ABI runtime thread/trap hooks.
    lib.blood_thread_enter.argtypes = []
    lib.blood_thread_enter.restype = ctypes.c_int32
    lib.blood_thread_leave.argtypes = []
    lib.blood_thread_leave.restype = None
    lib.blood_last_trap_code.argtypes = []
    lib.blood_last_trap_code.restype = ctypes.c_int32
    lib.blood_last_trap_msg.argtypes = []
    lib.blood_last_trap_msg.restype = ctypes.c_char_p

    # Exported kernel symbols (matching build/orbix_kernels.h).
    lib.orbix_vt_prescan.argtypes = [U8Ptr, ctypes.c_size_t]
    lib.orbix_vt_prescan.restype = ctypes.c_uint64

    lib.orbix_fuzzy_score.argtypes = [U8Ptr, ctypes.c_size_t, U8Ptr, ctypes.c_size_t]
    lib.orbix_fuzzy_score.restype = ctypes.c_int64

    lib.orbix_snapshot_changed_lines.argtypes = [
        U8Ptr,
        ctypes.c_size_t,
        U8Ptr,
        ctypes.c_size_t,
    ]
    lib.orbix_snapshot_changed_lines.restype = ctypes.c_uint64

    lib.orbix_wcag_contrast_milli.argtypes = [ctypes.c_uint32, ctypes.c_uint32]
    lib.orbix_wcag_contrast_milli.restype = ctypes.c_uint32

    def check_no_trap(label: str) -> None:
        code = lib.blood_last_trap_code()
        if code != 0:
            msg = lib.blood_last_trap_msg()
            raise AssertionError(f"{label} trapped with code={code} msg={msg!r}")

    def call_vt_prescan(data: bytes | None) -> int:
        ptr, length = _u8_slice(data)
        res = int(lib.orbix_vt_prescan(ptr, length))
        check_no_trap("orbix_vt_prescan")
        return res

    def call_fuzzy_score(query: bytes | None, cand: bytes | None) -> int:
        q_ptr, q_len = _u8_slice(query)
        c_ptr, c_len = _u8_slice(cand)
        res = int(lib.orbix_fuzzy_score(q_ptr, q_len, c_ptr, c_len))
        check_no_trap("orbix_fuzzy_score")
        return res

    def call_snapshot_diff(prev: bytes | None, curr: bytes | None) -> int:
        p_ptr, p_len = _u8_slice(prev)
        c_ptr, c_len = _u8_slice(curr)
        res = int(lib.orbix_snapshot_changed_lines(p_ptr, p_len, c_ptr, c_len))
        check_no_trap("orbix_snapshot_changed_lines")
        return res

    def call_wcag_contrast(fg: int, bg: int) -> int:
        res = int(lib.orbix_wcag_contrast_milli(fg, bg))
        check_no_trap("orbix_wcag_contrast_milli")
        return res

    rc = lib.blood_thread_enter()
    assert rc == 0, f"blood_thread_enter failed: {rc}"
    try:
        # 1. orbix_vt_prescan (SIMD u8x32 fast path + control/DEL/UTF-8 stops)
        assert call_vt_prescan(None) == 0
        assert call_vt_prescan(b"") == 0
        assert call_vt_prescan(b"A" * 96) == 96
        assert (
            call_vt_prescan(
                b"orbix terminal fast path payload 0123456789\x1b[31mred"
            )
            == 43
        )
        assert call_vt_prescan(b"B" * 70 + b"\x00tail") == 70
        assert call_vt_prescan(b"C" * 33 + b"\x7ftail") == 33
        assert call_vt_prescan("hello world \u2603".encode("utf-8")) == 12
        assert call_vt_prescan(b"line1\nline2") == 5

        # 2. orbix_fuzzy_score (case-insensitive subsequence ranking)
        assert call_fuzzy_score(None, b"orbix") == 0
        assert call_fuzzy_score(b"", b"orbix") == 0
        assert call_fuzzy_score(b"zzz", b"orbix-kernels") == -1
        assert call_fuzzy_score(b"orbix!", b"orbix") == -1
        assert call_fuzzy_score(b"orbix", b"orbix-kernels") == 1614

        s_exact = call_fuzzy_score(b"orbix", b"orbix")
        s_prefix = call_fuzzy_score(b"orbix", b"orbix-core")
        s_word = call_fuzzy_score(b"orbix", b"my-orbix")
        s_mid = call_fuzzy_score(b"orbix", b"xxorbix")
        assert s_exact > s_prefix > s_word > s_mid > 0

        assert call_fuzzy_score(b"vp", b"vtPrescan") > call_fuzzy_score(
            b"vp", b"vtprescan"
        )
        assert call_fuzzy_score(b"foo", b"f_bar_foo") > call_fuzzy_score(
            b"foo", b"f_bar_xoo"
        )
        assert call_fuzzy_score(b"ORBIX", b"orbix") > 0

        # 3. orbix_snapshot_changed_lines (zero-alloc LF line diff count)
        assert call_snapshot_diff(None, None) == 0
        assert call_snapshot_diff(b"", b"") == 0
        assert call_snapshot_diff(b"a\nb\nc\n", b"a\nb\nc\n") == 0
        assert call_snapshot_diff(b"", b"a\nb\nc\n") == 3
        assert (
            call_snapshot_diff(
                b"row0\nrow1\nrow2\n",
                b"row0\nrow1-edited\nrow2\nrow3\n",
            )
            == 2
        )
        assert call_snapshot_diff(b"row0\nrow1\nrow2\n", b"row0\n") == 2

        # 4. orbix_wcag_contrast_milli (exact WCAG 2.1 LUT contrast x1000)
        assert call_wcag_contrast(0xF7E8EB, 0x100407) == 16976
        assert call_wcag_contrast(0x100407, 0xF7E8EB) == 16976
        assert call_wcag_contrast(0xFF1A2D, 0x100407) == 5216
        assert call_wcag_contrast(0xD90429, 0x100407) == 3836
        assert call_wcag_contrast(0xFFFFFF, 0x000000) == 21000
        assert call_wcag_contrast(0x000000, 0x000000) == 1000
    finally:
        lib.blood_thread_leave()

    print("FFI_VERIFIED_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
