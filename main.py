#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Outputs the bundled entry.png (a frantic alarm clock failing to wake a
sleeping orange cat) to /output/entry.png and /output/image.png.
"""
import os
import shutil
import struct
import sys


MAX_BYTES = 1024 * 1024  # 1 MiB submission limit


def validate_png(path):
    """Check PNG signature, 1024x1024 IHDR dimensions, and <=1 MiB size."""
    if not os.path.isfile(path):
        raise ValueError(f"missing bundled image: {path}")
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, over the 1 MiB limit")
    with open(path, "rb") as f:
        header = f.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: bad signature")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file: missing IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (1024, 1024):
        raise ValueError(f"expected 1024x1024, got {width}x{height}")
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    validate_png(src)
    written = []
    for dest in ("/output/entry.png", "/output/image.png"):
        try:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copyfile(src, dest)
            if os.path.getsize(dest) != os.path.getsize(src):
                raise OSError(f"copy size mismatch for {dest}")
            written.append(dest)
        except OSError:
            continue
    if not written:
        print("failed to write any output", file=sys.stderr)
        return 1
    print("wrote " + ", ".join(written))
    return 0


if __name__ == "__main__":
    sys.exit(main())
