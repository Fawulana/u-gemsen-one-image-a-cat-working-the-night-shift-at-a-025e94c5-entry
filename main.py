# SPDX-License-Identifier: MIT
"""Write the night-shift cat artwork to the entry output.

The picture itself is a bundled asset generated for this entry: a deadpan
orange tabby in a teal uniform, coffee in one paw, scanning a can of tuna
at 3 a.m. This program only copies those bytes, so every run is offline,
deterministic, and identical, and it writes nowhere except the output.
"""

import hashlib
import os
import sys

# The grader runs with -P, so put this file's folder on the path explicitly.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "assets", "night-shift-cat.jpg")

# Pinned so a corrupted or swapped asset fails loudly instead of shipping.
ASSET_SHA256 = "31df995ead3dac18adb0baec274a82816b55f5ca8e2c644613c53895cac4c2d5"
MAX_BYTES = 1024 * 1024


def output_path():
    """Grader path by default; OUTPUT env override for local verification."""
    return os.environ.get("OUTPUT", "/output/entry.png")


def jpeg_dimensions(data):
    """Read (width, height) from the JPEG start-of-frame segment."""
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            break
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[pos + 5 : pos + 7], "big")
            width = int.from_bytes(data[pos + 7 : pos + 9], "big")
            return width, height
        length = int.from_bytes(data[pos + 2 : pos + 4], "big")
        pos += 2 + length
    raise SystemExit("artwork asset has no JPEG frame header")


def load_artwork():
    with open(ASSET, "rb") as handle:
        data = handle.read()
    if hashlib.sha256(data).hexdigest() != ASSET_SHA256:
        raise SystemExit("artwork asset checksum mismatch")
    if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
        raise SystemExit("artwork asset is not a whole JPEG")
    if len(data) > MAX_BYTES:
        raise SystemExit("artwork asset exceeds the 1 MiB cap")
    if jpeg_dimensions(data) != (1024, 1024):
        raise SystemExit("artwork asset is not 1024x1024")
    return data


def main():
    data = load_artwork()
    target = output_path()
    parent = os.path.dirname(os.path.abspath(target))
    os.makedirs(parent, exist_ok=True)
    # Write via a sibling temp file, then rename, so a partial file can
    # never be mistaken for the finished entry.
    tmp = target + ".tmp"
    with open(tmp, "wb") as handle:
        handle.write(data)
    os.replace(tmp, target)
    print(f"wrote {target} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
