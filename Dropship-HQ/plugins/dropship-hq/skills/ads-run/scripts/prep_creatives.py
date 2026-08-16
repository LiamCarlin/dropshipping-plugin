#!/usr/bin/env python3
"""
Prepare ad creative for Meta's three placement ratios.

Scales to FIT and pads with a blurred version of the asset itself, so nothing is
ever cropped out. Meta's own flexible-media auto-crop is what cuts off headline
text and product; this avoids that failure by construction.

Also compresses video under the transfer ceilings. Default --max-mb is 9, which
clears all three caps that matter:

    Meta browser upload ...... ~10 MB per file
    device_commit_files ...... 20 MB per file
    SendUserFile ............. 30 MiB per call

Run stage_assets.py afterwards to slot and rename the output.

Usage:
  python3 prep_creatives.py --in ./creatives --out ./creatives/prepped
  python3 prep_creatives.py --in ./creatives --out ./prepped --max-mb 9 --json
"""

import argparse
import json
import os
import shutil
import subprocess
import sys

FORMATS = [
    ("vertical", 1080, 1920),
    ("square", 1080, 1080),
    ("horizontal", 1200, 628),
]

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".webm", ".avi", ".mkv"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".bmp"}

META_UPLOAD_MB = 10.0       # browser file upload ceiling
DEVICE_FILE_MB = 20.0       # device_commit_files per-file cap
TARGET_MB = 9.0             # default target, clears both


def have(binary):
    return shutil.which(binary) is not None


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path, entry):
    r = run(["ffprobe", "-v", "error", "-show_entries", entry,
             "-of", "default=nw=1:nk=1", path])
    return r.stdout.strip()


def probe_duration(path):
    try:
        return float(probe(path, "format=duration"))
    except (ValueError, AttributeError):
        return None


def probe_dims(path):
    try:
        r = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                 "-show_entries", "stream=width,height",
                 "-of", "csv=p=0:s=x", path])
        w, h = r.stdout.strip().split("x")[:2]
        return int(w), int(h)
    except Exception:
        return None, None


def mb(path):
    return os.path.getsize(path) / (1024 * 1024)


def build_vf(w, h):
    """Scale to fit inside WxH, pad with a blurred, zoom-filled copy of itself."""
    return (
        f"split=2[bg][fg];"
        f"[bg]scale={w}:{h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h},boxblur=luma_radius=min(h\\,w)/20:luma_power=1[blurred];"
        f"[fg]scale={w}:{h}:force_original_aspect_ratio=decrease[scaled];"
        f"[blurred][scaled]overlay=(W-w)/2:(H-h)/2,setsar=1"
    )


def process_video(src, dst, w, h, target_mb, duration):
    """CRF encode, then a bitrate-targeted pass if still oversized."""
    vf = build_vf(w, h)
    cmd = ["ffmpeg", "-y", "-i", src, "-vf", vf,
           "-c:v", "libx264", "-preset", "medium", "-crf", "23",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           "-c:a", "aac", "-b:a", "128k", dst]
    r = run(cmd)
    if r.returncode != 0:
        return False, r.stderr.strip().splitlines()[-1] if r.stderr else "ffmpeg failed"

    if mb(dst) <= target_mb or not duration:
        return True, None

    audio_kbps = 128
    total_kbps = (target_mb * 8 * 1024) / duration
    video_kbps = max(400, int(total_kbps - audio_kbps))
    cmd2 = ["ffmpeg", "-y", "-i", src, "-vf", vf,
            "-c:v", "libx264", "-preset", "medium",
            "-b:v", f"{video_kbps}k", "-maxrate", f"{int(video_kbps * 1.5)}k",
            "-bufsize", f"{video_kbps * 2}k",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-c:a", "aac", "-b:a", f"{audio_kbps}k", dst]
    r2 = run(cmd2)
    if r2.returncode != 0:
        return False, "compression pass failed"
    return True, None


def process_image(src, dst, w, h):
    vf = build_vf(w, h)
    r = run(["ffmpeg", "-y", "-i", src, "-vf", vf, "-frames:v", "1", "-q:v", "2", dst])
    if r.returncode != 0:
        return False, r.stderr.strip().splitlines()[-1] if r.stderr else "ffmpeg failed"
    return True, None


def main():
    p = argparse.ArgumentParser(description="Prep creative for Meta placements")
    p.add_argument("--in", dest="src", required=True)
    p.add_argument("--out", dest="dst", required=True)
    p.add_argument("--max-mb", type=float, default=TARGET_MB)
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    if not have("ffmpeg") or not have("ffprobe"):
        print("ERROR: ffmpeg and ffprobe are required.", file=sys.stderr)
        return 1
    if not os.path.isdir(a.src):
        print(f"ERROR: input folder not found: {a.src}", file=sys.stderr)
        return 1

    os.makedirs(a.dst, exist_ok=True)

    assets = sorted(
        f for f in os.listdir(a.src)
        if os.path.isfile(os.path.join(a.src, f))
        and os.path.splitext(f)[1].lower() in (VIDEO_EXT | IMAGE_EXT)
        and not f.startswith(".")
    )
    if not assets:
        print(f"ERROR: no video or image files in {a.src}", file=sys.stderr)
        return 1

    manifest, warnings = [], []

    if len(assets) > 15:
        warnings.append(
            f"{len(assets)} assets found. Max 15 per ad set — more starves each ad "
            "of signal. stage_assets.py will take the first N."
        )
    if len(assets) < 3:
        warnings.append(f"Only {len(assets)} asset(s). 3 is the practical minimum, 8-12 is ideal.")

    for fname in assets:
        src = os.path.join(a.src, fname)
        stem, ext = os.path.splitext(fname)
        is_video = ext.lower() in VIDEO_EXT
        duration = probe_duration(src) if is_video else None
        sw, sh = probe_dims(src)

        entry = {
            "source": fname,
            "type": "video" if is_video else "image",
            "duration_sec": round(duration, 1) if duration else None,
            "source_dimensions": f"{sw}x{sh}" if sw else None,
            "source_mb": round(mb(src), 2),
            "outputs": {},
            "flags": [],
        }

        if is_video and sw and sh and (sw < 1080 or sh < 1920) and sh > sw:
            entry["flags"].append(
                f"Source is {sw}x{sh}, below 1080x1920. This is usually a re-compressed "
                "download rather than the original export. Upscaled output will look "
                "soft next to competitors — re-prep from the source file if it exists."
            )

        if is_video and duration and duration > 60:
            entry["flags"].append(
                f"{duration:.0f}s is long for feed. Under 60s performs better; "
                "the hook must land in the first 2-3s regardless."
            )

        for label, w, h in FORMATS:
            out_ext = ".mp4" if is_video else ".jpg"
            out_name = f"{stem}__{label}_{w}x{h}{out_ext}"
            out_path = os.path.join(a.dst, out_name)

            if is_video:
                ok, err = process_video(src, out_path, w, h, a.max_mb, duration)
            else:
                ok, err = process_image(src, out_path, w, h)

            if not ok:
                entry["outputs"][label] = {"error": err}
                entry["flags"].append(f"{label} failed: {err}")
                continue

            size = round(mb(out_path), 2)
            entry["outputs"][label] = {
                "file": out_name, "path": out_path, "mb": size,
                "dimensions": f"{w}x{h}",
            }
            if size > META_UPLOAD_MB:
                entry["flags"].append(
                    f"{label} is {size} MB — over Meta's {META_UPLOAD_MB:.0f} MB upload cap. "
                    "Shorten the clip or lower --max-mb."
                )
            elif size > DEVICE_FILE_MB:
                entry["flags"].append(
                    f"{label} is {size} MB — over the {DEVICE_FILE_MB:.0f} MB per-file "
                    "device transfer cap. It cannot reach the user's machine."
                )

        entry["flags"].append(
            "Blurred-fill padding used. A hand-cropped 1080x1920 will outperform this — "
            "review the vertical before shipping."
        )
        manifest.append(entry)

    result = {
        "input_folder": a.src,
        "output_folder": a.dst,
        "asset_count": len(assets),
        "files_written": sum(1 for e in manifest for o in e["outputs"].values() if "file" in o),
        "warnings": warnings,
        "assets": manifest,
        "next_step": (
            f"python3 stage_assets.py --in {a.dst} --out <staged folder> --count 12"
        ),
    }

    if a.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"\n  Prepped {len(assets)} asset(s) -> {result['files_written']} files")
        print(f"  Output: {a.dst}\n")
        for w in warnings:
            print(f"  ! {w}")
        if warnings:
            print()
        for e in manifest:
            src_dims = f", {e['source_dimensions']}" if e.get("source_dimensions") else ""
            print(f"  {e['source']}  ({e['type']}{src_dims}, {e['source_mb']} MB)")
            for label, o in e["outputs"].items():
                if "file" in o:
                    print(f"      {label:<11} {o['dimensions']:>9}  {o['mb']:>6} MB")
                else:
                    print(f"      {label:<11} FAILED: {o['error']}")
            for f in e["flags"]:
                if "Blurred-fill" not in f:
                    print(f"      ! {f}")
            print()
        print(f"  Next: {result['next_step']}\n")
        print(json.dumps(result, indent=2))

    return 0


if __name__ == "__main__":
    sys.exit(main())
