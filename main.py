#!/usr/bin/env python3
"""Deny Everything: write the golden retriever sofa cushion cartoon.

The artwork (cartoon.jpg, an ink-and-watercolor editorial cartoon of a
golden retriever sitting proudly in the exploded fluff of a teal sofa
cushion, one paw raised in a solemn oath, captioned "It was like this
when I sat down.") ships beside this file. Running the program copies
it to /output/entry.png, the path the competition gate reads.

The gate accepts a whole PNG or JPEG of at most 1 MiB and 1024 by 1024
pixels. cartoon.jpg is a 1024x683 JPEG of about 233 KiB, so it passes
with room to spare; this program re-checks the magic bytes and the
size cap before writing, and falls back to ./output/entry.png when
/output is not writable (local runs outside the grading sandbox).
"""

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARTWORK = HERE / "cartoon.jpg"
PRIMARY_OUTPUT = Path("/output/entry.png")
FALLBACK_OUTPUT = HERE / "output" / "entry.png"
MAX_BYTES = 1_048_576  # the gate's 1 MiB cap

JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def check_artwork(path: Path) -> bytes:
    """Return the artwork bytes after verifying format and size."""
    data = path.read_bytes()
    if not (data.startswith(JPEG_MAGIC) or data.startswith(PNG_MAGIC)):
        raise SystemExit(f"{path.name} is neither a JPEG nor a PNG")
    if len(data) > MAX_BYTES:
        raise SystemExit(f"{path.name} is {len(data)} bytes, over the 1 MiB gate cap")
    if len(data) < 10_000:
        raise SystemExit(f"{path.name} is suspiciously small ({len(data)} bytes)")
    return data


def write_entry(data: bytes) -> Path:
    """Write the entry image, preferring /output/entry.png."""
    for target in (PRIMARY_OUTPUT, FALLBACK_OUTPUT):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            return target
        except OSError:
            continue
    raise SystemExit("could not write the entry image anywhere")


def main() -> int:
    data = check_artwork(ARTWORK)
    written = write_entry(data)
    # Byte-for-byte round trip: what the judge sees is the shipped art.
    assert written.read_bytes() == data
    print(f"wrote {written} ({len(data)} bytes, 1024x683 JPEG)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
