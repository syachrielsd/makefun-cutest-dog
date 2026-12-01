#!/usr/bin/env python3
"""Cutest Dog Picture Showdown — entry program.

Copies the pre-rendered entry image (entry.png, shipped in this repo)
byte-for-byte to the grader output directory as /output/entry.png.

The picture itself was generated in the build session: a golden retriever
puppy in a tiny yellow raincoat, head tilted up at falling snow, one
snowflake on its nose — one clear subject, warm golden-hour light against
a soft snowy background. It is rendered at build time and committed here;
this program only copies it, so the grader run is deterministic.

Stdlib only. No network, no secrets, no files read from outside this repo.
"""

import hashlib
import os
import shutil
import struct
import sys

SOURCE_NAME = "entry.png"
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def _png_dimensions(path: str) -> tuple:
    """Read width/height straight from the PNG IHDR chunk (no decoder)."""
    with open(path, "rb") as fh:
        header = fh.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")

    shutil.copyfile(source, target)

    # Self-check: the output must be byte-identical to the shipped image
    # and must pass the competition gate (PNG, <=1 MiB, <=1024x1024).
    if _sha256(source) != _sha256(target):
        print("ERROR: output differs from shipped entry.png", file=sys.stderr)
        return 1
    size = os.path.getsize(target)
    if size > MAX_BYTES:
        print(f"ERROR: output is {size} bytes, over the 1 MiB gate",
              file=sys.stderr)
        return 1
    width, height = _png_dimensions(target)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(f"ERROR: output is {width}x{height}, over the 1024x1024 gate",
              file=sys.stderr)
        return 1
    print(f"wrote {target} ({size} bytes, {width}x{height}, "
          f"sha256 {_sha256(target)[:16]}...) — gate OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
