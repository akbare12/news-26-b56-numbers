#!/usr/bin/env python3
"""Entry program for the make.fun news-image-20261126 bounty (b56, V54).

The image itself is rendered at build time by gen.py (Pillow) and shipped in
this repository as entry.png. At grade time this program runs with the
standard library only, in a sandbox with no network and a read-only copy of
the repository, so all it does is copy that PNG into the output directory
the grader provides through MAKEFUN_OUTPUT_DIR. Nothing is downloaded,
generated, or read from outside the repository, and the output bytes are
exactly the bytes of the shipped file, so the two grader runs agree.

Layout V54 ("split-page, two columns, 1x5 vertical cards"): a masthead with
a two-line DATE CHECK, a tall Macy's hero on the left over five stacked
cards, Hormuz and tariff heroes stacked on the right over five more stacked
cards and a 12-pin world map, then a 37-item ALSO section, a timeline strip
and a sources footer. Fifty stories in total, across more than ten regions,
all of them events of Thursday 26 November 2026 (or first reported that day,
as the DATE CHECK in the image states).

Usage: MAKEFUN_OUTPUT_DIR=out python3 main.py
Result: out/entry.png, byte-identical to the repository's entry.png.
The program is deterministic: same input bytes, same output bytes, every run.
"""

import hashlib
import os
import shutil
import sys

# The PNG we ship. It sits next to this file at the repository root, so the
# copy works no matter which directory the grader starts the program from.
SOURCE_NAME = "entry.png"

# Hard limits from the bounty rules: at most 1024 by 1024 pixels and at
# most 1 MiB. The PNG header is checked for the 8-byte PNG signature and
# the IHDR chunk, so a truncated or non-PNG file fails loudly here instead
# of silently shipping bad bytes to the judge.
MAX_BYTES = 1048576
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def repo_dir():
    """Directory holding this file, i.e. the repository root at grade time."""
    return os.path.dirname(os.path.abspath(__file__))


def output_path():
    """Destination path, honouring the grader's output directory."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(out_dir, "entry.png")


def read_png_dimensions(path):
    """Return (width, height) parsed from the PNG IHDR chunk, or None."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != PNG_SIGNATURE:
        return None
    if head[12:16] != b"IHDR":
        return None
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    return width, height


def sha256_file(path):
    """SHA-256 of a file, streamed so memory stays small."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    source = os.path.join(repo_dir(), SOURCE_NAME)
    dest = output_path()
    if not os.path.isfile(source):
        print("missing shipped image: %s" % source, file=sys.stderr)
        return 1
    size = os.path.getsize(source)
    if size <= 0 or size > MAX_BYTES:
        print("entry.png size out of bounds: %d bytes" % size, file=sys.stderr)
        return 1
    dims = read_png_dimensions(source)
    if dims is None:
        print("entry.png is not a valid PNG file", file=sys.stderr)
        return 1
    width, height = dims
    if width <= 0 or width > MAX_WIDTH or height <= 0 or height > MAX_HEIGHT:
        print("entry.png dimensions out of bounds: %dx%d" % (width, height),
              file=sys.stderr)
        return 1
    out_dir = os.path.dirname(dest)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(source, dest)
    if sha256_file(source) != sha256_file(dest):
        print("copy mismatch: destination differs from source", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, %dx%d, sha256 %s)"
          % (dest, size, width, height, sha256_file(dest)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
