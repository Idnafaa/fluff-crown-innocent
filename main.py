#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""What cushion? Nobody touched any cushion.

A golden retriever sits tall on a green sofa that has plainly
exploded: torn cushions, stuffing everywhere, a crown of fluff on
the suspect's head, and an expression of wounded innocence aimed
somewhere safely past the camera. The painting ships beside this
file as picture.png; running the program checks it against the
square-canvas and size rules, then serves a byte-identical copy
as entry.png for the judge.
"""

import os
import sys

CANVAS_EDGE = 1024
BYTE_CEILING = 1 << 20
PAINTING = "picture.png"
SERVED_AS = "entry.png"
PREFERRED_HOMES = ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR")


def find_painting():
    """The copy travelling with the code wins over the cwd."""
    here = os.path.dirname(os.path.abspath(__file__))
    for spot in (os.path.join(here, PAINTING), os.path.join(os.getcwd(), PAINTING)):
        if os.path.isfile(spot):
            return spot
    sys.exit("picture.png is missing; the dog denies everything")


def pick_destination():
    """First writable home for entry.png, hints before fallbacks."""
    homes = [os.environ[name] for name in PREFERRED_HOMES if os.environ.get(name)]
    homes += ["/output", os.path.join(os.getcwd(), "output")]
    for home in homes:
        try:
            os.makedirs(home, exist_ok=True)
        except OSError:
            continue
        if os.access(home, os.W_OK):
            return home
    sys.exit("nowhere writable to serve entry.png")


def inspect(blob):
    """Refuse anything that is not a 1024x1024 PNG under 1 MiB."""
    if not blob.startswith(b"\x89PNG\r\n\x1a\n"):
        sys.exit("the bundled painting is not a PNG")
    width = int.from_bytes(blob[16:20], "big")
    height = int.from_bytes(blob[20:24], "big")
    if (width, height) != (CANVAS_EDGE, CANVAS_EDGE):
        sys.exit(f"canvas must be {CANVAS_EDGE}x{CANVAS_EDGE}, found {width}x{height}")
    if len(blob) > BYTE_CEILING:
        sys.exit(f"{len(blob)} bytes breaks the 1 MiB ceiling")


def serve_copy(blob, destination_dir):
    """Write the painting out unchanged, chunk by chunk, and
    confirm the copy on disk is exactly as large as the source
    before declaring the alibi intact."""
    served = os.path.join(destination_dir, SERVED_AS)
    with open(served, "wb") as handle:
        for start in range(0, len(blob), 65536):
            handle.write(blob[start:start + 65536])
    if os.path.getsize(served) != len(blob):
        sys.exit("served copy came out a different size; evidence tampered")
    return served


def main():
    with open(find_painting(), "rb") as handle:
        blob = handle.read()
    inspect(blob)
    served = serve_copy(blob, pick_destination())
    print(f"innocence served: {served} ({len(blob)} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
