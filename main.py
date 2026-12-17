#!/usr/bin/env python3
"""Check the prepared entry.png beside this script and mirror it to /output."""

import shutil, struct, sys
from pathlib import Path

EXPECTED_EDGE, MAX_BYTES = 1024, 1_048_576
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
OUTPUT_DIR, OUTPUT_NAMES = Path("/output"), ("entry.png", "image.png")

def inspect_artwork(path: Path) -> None:
    """Raise ValueError unless path is a 1024x1024 PNG within budget."""
    if not path.is_file():
        raise ValueError(f"missing artwork file: {path}")
    size = path.stat().st_size
    if size > MAX_BYTES:
        raise ValueError(f"artwork is {size} bytes; the limit is {MAX_BYTES}")
    header = path.read_bytes()[:24]
    if len(header) < 24 or header[:8] != PNG_MAGIC:
        raise ValueError("artwork does not start with a PNG signature")
    if header[12:16] != b"IHDR":
        raise ValueError("first PNG chunk is not IHDR")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (EXPECTED_EDGE, EXPECTED_EDGE):
        raise ValueError(f"expected 1024x1024, found {width}x{height}")

def publish(source: Path) -> list[Path]:
    """Copy source to each output name; keep going if one copy fails."""
    written: list[Path] = []
    for name in OUTPUT_NAMES:
        target = OUTPUT_DIR / name
        try:
            OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        except OSError as exc:
            print(f"warning: could not write {target}: {exc}", file=sys.stderr)
        else:
            written.append(target)
    return written


def main() -> int:
    # Resolve beside this script so the caller's cwd does not matter.
    source = Path(__file__).resolve().parent / "entry.png"
    try:
        inspect_artwork(source)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    written = publish(source)
    if not written:
        print("error: no output copy succeeded", file=sys.stderr)
        return 1
    for target in written:
        print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
