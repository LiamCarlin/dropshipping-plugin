#!/usr/bin/env python3
"""
assemble.py — stitch Veo clips into one post-ready 9:16 TikTok video with
burned-in, TikTok-style captions.

Usage:
    python3 assemble.py edit.json

edit.json schema:
{
  "output": "final.mp4",
  "resolution": [1080, 1920],        # optional, default 1080x1920
  "fps": 30,                          # optional
  "caption": {                        # all optional
    "font": "Poppins",
    "size": 78,
    "outline": 6,
    "margin_v": 420,                  # px from bottom (keeps clear of TikTok UI)
    "primary": "&H00FFFFFF",          # ASS BGR hex
    "words_per_cue": 4,
    "uppercase": false
  },
  "music": {"file": "sound.mp3", "volume": 0.18},   # optional bed under the VO
  "clips": [
    {"file": "clip1.mp4", "text": "wait, this actually worked", "trim_start": 0.0, "trim_end": null},
    {"file": "clip2.mp4", "text": "..."}
  ]
}

Notes:
- "text" is what the creator SAYS in that clip. Captions are timed evenly across
  the clip, weighted by word length. If a clip has no text, no captions are drawn.
- Clips are normalized (scale+pad to the target frame, constant fps, 48k stereo AAC)
  before concatenation, so mismatched sources stitch cleanly.
- Clips with no audio track get silence added so A/V stays in sync.
"""

import json
import os
import shlex
import subprocess
import sys
import tempfile

FONT_CANDIDATES = ["Poppins", "Montserrat", "Inter", "DejaVu Sans"]


def run(cmd, **kw):
    proc = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if proc.returncode != 0:
        sys.stderr.write("FAILED: " + " ".join(shlex.quote(c) for c in cmd) + "\n")
        sys.stderr.write(proc.stderr[-4000:] + "\n")
        raise SystemExit(1)
    return proc.stdout


def probe(path, stream, field):
    try:
        out = run([
            "ffprobe", "-v", "error", "-select_streams", stream,
            "-show_entries", f"stream={field}" if stream != "fmt" else f"format={field}",
            "-of", "default=nw=1:nk=1", path,
        ]).strip().splitlines()
        return out[0] if out else None
    except SystemExit:
        return None


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=nw=1:nk=1", path]).strip()
    return float(out)


def has_audio(path):
    out = run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
               "stream=index", "-of", "csv=p=0", path]).strip()
    return bool(out)


def pick_font(preferred=None):
    names = ([preferred] if preferred else []) + FONT_CANDIDATES
    for name in names:
        try:
            out = subprocess.run(["fc-match", name], capture_output=True, text=True).stdout
            if name.split()[0].lower() in out.lower():
                return name
        except FileNotFoundError:
            break
    return "DejaVu Sans"


def ass_time(t):
    if t < 0:
        t = 0
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h:d}:{m:02d}:{s:05.2f}"


def chunk_words(text, per_cue):
    words = text.split()
    return [words[i:i + per_cue] for i in range(0, len(words), per_cue)] or []


def build_ass(clips, offsets, cfg, w, h):
    font = pick_font(cfg.get("font"))
    size = int(cfg.get("size", 78))
    outline = cfg.get("outline", 6)
    margin_v = int(cfg.get("margin_v", 420))
    primary = cfg.get("primary", "&H00FFFFFF")
    per_cue = int(cfg.get("words_per_cue", 4))
    upper = bool(cfg.get("uppercase", False))

    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: UGC,{font},{size},{primary},&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,{outline},0,2,80,80,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    lines = []
    for clip, off in zip(clips, offsets):
        text = (clip.get("text") or "").strip()
        if not text:
            continue
        dur = clip["_dur"]
        cues = chunk_words(text, per_cue)
        if not cues:
            continue
        lead = min(0.15, dur * 0.05)
        usable = max(dur - lead - 0.05, 0.4)
        weights = [max(sum(len(x) for x in c), 1) for c in cues]
        total_w = sum(weights)
        t = off + lead
        for cue, weight in zip(cues, weights):
            seg = usable * (weight / total_w)
            body = " ".join(cue)
            if upper:
                body = body.upper()
            body = body.replace("{", "(").replace("}", ")").replace("\n", " ")
            lines.append(
                f"Dialogue: 0,{ass_time(t)},{ass_time(t + seg)},UGC,,0,0,0,,"
                f"{{\\fad(60,60)}}{body}"
            )
            t += seg
    return head + "\n".join(lines) + "\n"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(2)

    cfg_path = sys.argv[1]
    with open(cfg_path) as f:
        cfg = json.load(f)

    base = os.path.dirname(os.path.abspath(cfg_path))
    w, h = cfg.get("resolution", [1080, 1920])
    fps = cfg.get("fps", 30)
    clips = cfg["clips"]
    if not clips:
        raise SystemExit("no clips in config")

    out_path = cfg.get("output", "final.mp4")
    if not os.path.isabs(out_path):
        out_path = os.path.join(base, out_path)

    tmp = tempfile.mkdtemp(prefix="ugc_")
    normalized = []

    for i, clip in enumerate(clips):
        src = clip["file"]
        if not os.path.isabs(src):
            src = os.path.join(base, src)
        if not os.path.exists(src):
            raise SystemExit(f"missing clip: {src}")

        dst = os.path.join(tmp, f"n{i:02d}.mp4")
        vf = (f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
              f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black,"
              f"setsar=1,fps={fps}")

        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
        ts, te = clip.get("trim_start"), clip.get("trim_end")
        if ts:
            cmd += ["-ss", str(ts)]
        if te:
            cmd += ["-to", str(te)]
        cmd += ["-i", src]

        if not has_audio(src):
            cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                    "-shortest", "-map", "0:v:0", "-map", "1:a:0"]
        else:
            cmd += ["-map", "0:v:0", "-map", "0:a:0"]

        cmd += ["-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-ar", "48000", "-ac", "2", dst]
        run(cmd)
        clip["_dur"] = duration(dst)
        normalized.append(dst)

    offsets, acc = [], 0.0
    for clip in clips:
        offsets.append(acc)
        acc += clip["_dur"]
    total = acc

    list_path = os.path.join(tmp, "list.txt")
    with open(list_path, "w") as f:
        for p in normalized:
            f.write(f"file '{p}'\n")

    joined = os.path.join(tmp, "joined.mp4")
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat",
         "-safe", "0", "-i", list_path, "-c", "copy", joined])

    ass_path = os.path.join(tmp, "captions.ass")
    with open(ass_path, "w") as f:
        f.write(build_ass(clips, offsets, cfg.get("caption", {}), w, h))

    music = cfg.get("music")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", joined]
    filter_v = f"ass={shlex.quote(ass_path)}" if os.name != "nt" else f"ass='{ass_path}'"

    if music and music.get("file"):
        mpath = music["file"]
        if not os.path.isabs(mpath):
            mpath = os.path.join(base, mpath)
        vol = music.get("volume", 0.18)
        cmd += ["-stream_loop", "-1", "-i", mpath,
                "-filter_complex",
                f"[0:v]{filter_v}[v];"
                f"[1:a]volume={vol}[m];"
                f"[0:a][m]amix=inputs=2:duration=first:dropout_transition=0[a]",
                "-map", "[v]", "-map", "[a]"]
    else:
        cmd += ["-vf", filter_v]

    cmd += ["-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            out_path]
    run(cmd)

    print(json.dumps({
        "output": out_path,
        "duration_sec": round(total, 2),
        "clips": len(clips),
        "resolution": f"{w}x{h}",
        "captions": sum(1 for c in clips if c.get("text")),
    }, indent=2))


if __name__ == "__main__":
    main()
