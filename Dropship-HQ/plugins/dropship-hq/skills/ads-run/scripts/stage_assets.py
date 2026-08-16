#!/usr/bin/env python3
"""
Assign prepped creatives to numbered ad slots and plan their transfer.

Two problems this solves, both learned the hard way:

1. SEARCHABILITY. Meta's media picker is searched by filename. A file called
   `snaptik_7380045353254538539_v3__vertical_1080x1920.mp4` is unfindable, and
   searching a partial hash returns several near-identical results. After staging,
   typing `ad07` in the picker returns exactly one file, every time.

2. TRANSFER CAPS. The prepped files live where the scripts run; the browser runs on
   the user's machine. The bridge has hard limits, and zipping video does not help
   because MP4 is already compressed:

       SendUserFile ............ 30 MiB per call
       device_commit_files ..... 20 MB per file, 100 MB per call, 50 files per call
       Meta browser upload ..... ~10 MB per file

   `transfer_plan.json` batches the files so no batch violates any of them.

By default only the vertical 1080x1920 render of each video is staged — Meta derives
the other placements from it via the Crop step, and shipping three renders per video
triples the transfer for no gain. Images stage all three sizes, because the image
flow uses per-placement files directly.

Usage:
  python3 stage_assets.py --in ./prepped --out ./staged --count 12 --images-first
  python3 stage_assets.py --in ./prepped --out ./staged --all-video-sizes --json
"""

import argparse
import json
import os
import re
import shutil
import sys

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}

SEND_CALL_MB = 28.0        # SendUserFile cap is 30 MiB; leave headroom
COMMIT_FILE_MB = 19.0      # device_commit_files is 20 MB per file
COMMIT_CALL_MB = 95.0      # ...and 100 MB per call
COMMIT_CALL_FILES = 45     # ...and 50 files per call
META_UPLOAD_MB = 10.0

SIZE_RE = re.compile(r"__(vertical|square|horizontal)_(\d+)x(\d+)$")


def mb(path):
    return os.path.getsize(path) / (1024 * 1024)


def parse(fname):
    """prep_creatives.py writes `<stem>__<label>_<w>x<h><ext>`."""
    stem, ext = os.path.splitext(fname)
    m = SIZE_RE.search(stem)
    if not m:
        return None
    base = stem[: m.start()]
    return {
        "base": base,
        "label": m.group(1),
        "w": int(m.group(2)),
        "h": int(m.group(3)),
        "ext": ext.lower(),
    }


def descriptor(base):
    """Turn a source stem into something a human can read in an ad name."""
    s = re.sub(r"[^a-zA-Z0-9]+", "-", base).strip("-").lower()
    s = re.sub(r"-?\d{8,}-?", "-", s).strip("-")          # drop long id runs
    s = re.sub(r"-(v\d+|final|copy|edit|export)$", "", s)
    s = re.sub(r"-{2,}", "-", s).strip("-")
    parts = [p for p in s.split("-") if p and not p.isdigit()]
    return "-".join(parts[:4]) or "asset"


def pack(items, max_mb, max_files=10_000):
    """Greedy first-fit batching."""
    batches, cur, cur_mb = [], [], 0.0
    for it in items:
        if cur and (cur_mb + it["mb"] > max_mb or len(cur) >= max_files):
            batches.append(cur)
            cur, cur_mb = [], 0.0
        cur.append(it)
        cur_mb += it["mb"]
    if cur:
        batches.append(cur)
    return batches


def main():
    ap = argparse.ArgumentParser(description="Slot and stage prepped creatives")
    ap.add_argument("--in", dest="src", required=True, help="prep_creatives.py output folder")
    ap.add_argument("--out", dest="dst", required=True)
    ap.add_argument("--count", type=int, default=12, help="ad slots to fill (hard max 15)")
    ap.add_argument("--images-first", action="store_true",
                    help="give images the low slot numbers (they build fastest)")
    ap.add_argument("--images", type=int, default=None,
                    help="cap how many image creatives to stage (rest of --count goes to video)")
    ap.add_argument("--videos", type=int, default=None,
                    help="cap how many video creatives to stage")
    ap.add_argument("--all-video-sizes", action="store_true",
                    help="stage all three renders per video instead of vertical only")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if not os.path.isdir(a.src):
        print(f"ERROR: not a folder: {a.src}", file=sys.stderr)
        return 1
    if a.count > 15:
        print("ERROR: 15 creatives is the hard max for one ad set.", file=sys.stderr)
        return 1

    groups = {}
    for f in sorted(os.listdir(a.src)):
        full = os.path.join(a.src, f)
        if not os.path.isfile(full) or f.startswith("."):
            continue
        info = parse(f)
        if not info:
            continue
        kind = "video" if info["ext"] in VIDEO_EXT else "image" if info["ext"] in IMAGE_EXT else None
        if not kind:
            continue
        g = groups.setdefault(info["base"], {"kind": kind, "renders": {}})
        g["renders"][info["label"]] = {"file": f, "path": full, "mb": round(mb(full), 2),
                                       "dims": f"{info['w']}x{info['h']}"}

    if not groups:
        print(f"ERROR: no prep_creatives.py output found in {a.src}. "
              "Run prep_creatives.py first.", file=sys.stderr)
        return 1

    images = [(b, g) for b, g in groups.items() if g["kind"] == "image"]
    videos = [(b, g) for b, g in groups.items() if g["kind"] == "video"]

    warnings = []

    # Explicit mix beats "whatever the folder happened to contain".
    if a.images is not None or a.videos is not None:
        n_img = a.images if a.images is not None else max(0, a.count - (a.videos or 0))
        n_vid = a.videos if a.videos is not None else max(0, a.count - n_img)
        if len(images) < n_img:
            warnings.append(f"Asked for {n_img} images, only {len(images)} available.")
        if len(videos) < n_vid:
            warnings.append(f"Asked for {n_vid} videos, only {len(videos)} available.")
        images, videos = images[:n_img], videos[:n_vid]

    ordered = (images + videos) if a.images_first else (videos + images)
    if len(ordered) > a.count:
        warnings.append(
            f"{len(ordered)} creatives available, staging the first {a.count}. "
            "Beyond ~12 a $50/day budget starves every ad of signal."
        )
    if len(ordered) < 3:
        warnings.append(f"Only {len(ordered)} creative(s). 3 is the practical minimum, 8-12 ideal.")
    if not videos:
        warnings.append("No video. Meta will nag about mixing formats, and it's right — "
                        "images and video reach different people.")
    if not images:
        warnings.append("No images. Same point in reverse.")

    os.makedirs(a.dst, exist_ok=True)

    slots, to_send = [], []
    for i, (base, g) in enumerate(ordered[: a.count], start=1):
        nn = f"{i:02d}"
        desc = descriptor(base)
        kind = g["kind"]
        wanted = ["vertical", "square", "horizontal"] if (kind == "image" or a.all_video_sizes) \
            else ["vertical"]

        staged = []
        for label in wanted:
            r = g["renders"].get(label)
            if not r:
                continue
            ext = os.path.splitext(r["file"])[1].lower()
            new = f"ad{nn}_{kind}_{label}_{r['dims']}{ext}"
            out = os.path.join(a.dst, new)
            shutil.copy2(r["path"], out)
            item = {"slot": nn, "file": new, "path": out, "mb": round(mb(out), 2),
                    "label": label, "dims": r["dims"]}
            staged.append(item)
            to_send.append(item)
            if item["mb"] > META_UPLOAD_MB:
                warnings.append(
                    f"{new} is {item['mb']} MB — over Meta's ~{META_UPLOAD_MB:.0f} MB "
                    "browser upload cap. Re-run prep_creatives.py with a lower --max-mb."
                )
            if item["mb"] > COMMIT_FILE_MB:
                warnings.append(
                    f"{new} is {item['mb']} MB — over the {COMMIT_FILE_MB:.0f} MB "
                    "per-file device transfer cap. It cannot reach the user's machine."
                )

        slots.append({
            "slot": nn,
            "ad_name": f"{kind}_{desc}_{nn}",
            "search_term": f"ad{nn}",
            "kind": kind,
            "source": base,
            "files": staged,
        })

    send_batches = pack(to_send, SEND_CALL_MB)
    commit_batches = pack(to_send, COMMIT_CALL_MB, COMMIT_CALL_FILES)

    plan = {
        "note": (
            "Never zip video to move it — MP4 is already compressed and a zip will "
            "exceed both caps silently. Send files individually per batch below."
        ),
        "send_user_file_batches": [[i["path"] for i in b] for b in send_batches],
        "device_commit_batches": [[i["file"] for i in b] for b in commit_batches],
        "total_mb": round(sum(i["mb"] for i in to_send), 2),
        "file_count": len(to_send),
    }

    result = {
        "input_folder": a.src,
        "output_folder": a.dst,
        "slots_filled": len(slots),
        "slots": slots,
        "transfer_plan": plan,
        "warnings": warnings,
        "next_steps": [
            "SendUserFile each batch in transfer_plan.send_user_file_batches",
            "device_commit_files each file into one folder on the user's machine",
            "Tell the user to drag that ONE folder into Meta's media picker, once",
            "In the picker, search the slot's search_term (e.g. ad07) to get exactly one hit",
        ],
    }

    with open(os.path.join(a.dst, "transfer_plan.json"), "w") as fh:
        json.dump(result, fh, indent=2)

    if a.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"\n  Staged {len(slots)} slot(s), {len(to_send)} file(s), "
              f"{plan['total_mb']} MB -> {a.dst}\n")
        for w in warnings:
            print(f"  ! {w}")
        if warnings:
            print()
        for s in slots:
            files = ", ".join(f"{f['label']} {f['mb']}MB" for f in s["files"])
            print(f"  ad{s['slot']}  {s['ad_name']:<38} [{files}]")
        print(f"\n  SendUserFile batches:      {len(send_batches)}")
        print(f"  device_commit batches:     {len(commit_batches)}")
        print(f"  plan written to:           {os.path.join(a.dst, 'transfer_plan.json')}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
