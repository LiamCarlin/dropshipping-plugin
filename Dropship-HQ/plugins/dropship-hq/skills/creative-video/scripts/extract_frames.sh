#!/usr/bin/env bash
# extract_frames.sh — pull readable frames out of a reference video for teardown.
#
# Usage:
#   ./extract_frames.sh reference.mp4 [outdir] [n_frames]
#
# Produces two sets in outdir:
#   even_XX.jpg   — n evenly spaced frames (default 10), for pacing/beat mapping
#   scene_XX.jpg  — frames at detected scene cuts, for the shot list
# Also prints the video duration and the detected cut timestamps.

set -euo pipefail

SRC="${1:?usage: extract_frames.sh <video> [outdir] [n_frames]}"
OUT="${2:-frames}"
N="${3:-10}"

mkdir -p "$OUT"

DUR=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$SRC")
echo "duration: ${DUR}s"

# Evenly spaced frames
FPS=$(python3 -c "print(max($N/float($DUR), 0.05))")
ffmpeg -y -loglevel error -i "$SRC" -vf "fps=${FPS},scale=720:-2" -q:v 3 "$OUT/even_%02d.jpg"

# Scene-change frames (threshold 0.3 catches hard cuts, not camera motion)
ffmpeg -y -loglevel error -i "$SRC" \
  -vf "select='gt(scene,0.3)',scale=720:-2,showinfo" -vsync vfr -q:v 3 \
  "$OUT/scene_%02d.jpg" 2> "$OUT/_scenes.log" || true

echo "cut timestamps:"
grep -o 'pts_time:[0-9.]*' "$OUT/_scenes.log" 2>/dev/null | cut -d: -f2 | head -40 || echo "  (none detected — likely a single continuous take)"

echo "wrote: $(ls "$OUT" | grep -c '\.jpg$') frames to $OUT/"
