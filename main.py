#!/usr/bin/env python3
"""Funniest Screenshot On Your Phone — make.fun entry program.

Deterministically copies the entry screenshot (assets/entry.png) to
/output/entry.png and validates it against the competition gate:
whole PNG, at most 1024x1024 px, at most 1,048,576 bytes.

Stdlib only. No network, no environment variables, no secrets.
"""

import os
import shutil
import struct
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "assets", "entry.png")
OUT_DIR = "/output"
OUT_PATH = os.path.join(OUT_DIR, "entry.png")

MAX_DIM = 1024
MAX_BYTES = 1_048_576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def read_png_size(path):
    """Return (width, height) of a PNG by parsing its IHDR chunk."""
    with open(path, "rb") as fh:
        header = fh.read(33)
    if header[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file (bad magic bytes)")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file (missing IHDR chunk)")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    if not os.path.isfile(SRC):
        print(f"missing source image: {SRC}", file=sys.stderr)
        return 1

    with open(SRC, "rb") as fh:
        magic = fh.read(8)
    if magic != PNG_MAGIC:
        print("source image is not a PNG", file=sys.stderr)
        return 1

    width, height = read_png_size(SRC)
    size = os.path.getsize(SRC)
    if width > MAX_DIM or height > MAX_DIM:
        print(f"image too large: {width}x{height} "
              f"(max {MAX_DIM}x{MAX_DIM})", file=sys.stderr)
        return 1
    if size > MAX_BYTES:
        print(f"image too big: {size} bytes "
              f"(max {MAX_BYTES})", file=sys.stderr)
        return 1

    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(SRC, OUT_PATH)

    # Re-validate the file that actually landed in /output:
    # magic bytes, dimensions and byte size must all match the source.
    with open(OUT_PATH, "rb") as fh:
        out_magic = fh.read(8)
    if out_magic != PNG_MAGIC:
        print("output image failed PNG magic check", file=sys.stderr)
        return 1
    out_width, out_height = read_png_size(OUT_PATH)
    out_size = os.path.getsize(OUT_PATH)
    assert (out_width, out_height) == (width, height)
    assert out_size == size

    print(f"output: {OUT_PATH}")
    print(f"dimensions: {out_width}x{out_height}")
    print(f"size: {out_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
