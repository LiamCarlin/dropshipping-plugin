#!/usr/bin/env python3
"""
Optimize product images for a Shopify theme.

Converts to progressive JPEG, caps the long edge, and renames to semantic
slugs so the theme's fallback-image references stay readable.

Usage:
    python3 optimize_images.py <src_dir> <out_dir> [--prefix ew] [--max 2048] [--quality 82]
    python3 optimize_images.py <src_dir> <out_dir> --map map.json

The optional map.json lets you assign meaningful names:
    {"IMG_2201.png": "hero-group", "IMG_2202.png": "in-hand"}
Unmapped files fall back to <prefix>-01, <prefix>-02, ...

Why this exists: Shopify's CDN handles format negotiation, but it can't fix a
6000px source. Uploading sensible resolutions is the one image job that's
actually yours, and doing it by hand every build wastes time.
"""

import argparse
import json
import os
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is required:  pip install Pillow --break-system-packages")

EXTS = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--prefix", default="img")
    ap.add_argument("--max", type=int, default=2048, help="max long edge in px")
    ap.add_argument("--quality", type=int, default=82)
    ap.add_argument("--map", help="JSON file mapping source filename -> slug")
    args = ap.parse_args()

    name_map = {}
    if args.map:
        with open(args.map) as fh:
            name_map = json.load(fh)

    os.makedirs(args.out, exist_ok=True)

    files = sorted(
        f for f in os.listdir(args.src)
        if os.path.splitext(f)[1].lower() in EXTS
    )
    if not files:
        sys.exit(f"No images found in {args.src}")

    total = 0
    for i, fname in enumerate(files, start=1):
        slug = name_map.get(fname) or f"{args.prefix}-{i:02d}"
        dest = os.path.join(args.out, f"{args.prefix}-{slug}.jpg"
                            if not slug.startswith(args.prefix) else f"{slug}.jpg")

        im = Image.open(os.path.join(args.src, fname))
        # Flatten transparency onto white so JPEG conversion is predictable
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            bg = Image.new("RGB", im.size, (255, 255, 255))
            bg.paste(im, mask=im.split()[-1])
            im = bg
        else:
            im = im.convert("RGB")

        if max(im.size) > args.max:
            im.thumbnail((args.max, args.max), Image.LANCZOS)

        im.save(dest, "JPEG", quality=args.quality, optimize=True, progressive=True)
        size = os.path.getsize(dest)
        total += size
        print(f"{os.path.basename(dest):32s} {im.size[0]}x{im.size[1]:<5} {size // 1024:>5} KB")

    print(f"\n{len(files)} images · {total // 1024} KB total")
    if total > 3 * 1024 * 1024:
        print("Heads up: over 3MB total. Consider fewer gallery images or a lower --max.")


if __name__ == "__main__":
    main()
