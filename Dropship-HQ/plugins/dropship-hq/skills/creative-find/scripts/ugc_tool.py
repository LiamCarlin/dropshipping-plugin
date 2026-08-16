#!/usr/bin/env python3
"""yt-dlp wrapper for the ugc-finder skill: search, enrich, download.

Subcommands
-----------
youtube   Search YouTube (Shorts-length by default) and emit candidate records.
enrich    Take a list of URLs (TikTok/IG/YT) and fill in metadata + thumbnails.
merge     Combine several candidate JSON files, dedupe, renumber IDs.
download  Fetch selected candidates by ID into a folder, plus manifest.csv.

Examples
--------
    python ugc_tool.py youtube "carter move mug review" --limit 25 -o yt.json
    python ugc_tool.py enrich urls.txt --platform tiktok -o tt.json
    python ugc_tool.py merge yt.json tt.json ig.json -o candidates.json --product "Fellow Carter Move Mug"
    python ugc_tool.py download candidates.json --ids tt-004,ig-011 --out ./downloads
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

PREFIX = {"tiktok": "tt", "instagram": "ig", "youtube": "yt", "other": "ot"}
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


def run(cmd, timeout=300):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def platform_of(url):
    u = (url or "").lower()
    if "tiktok" in u:
        return "tiktok"
    if "instagram" in u:
        return "instagram"
    if "youtu" in u:
        return "youtube"
    return "other"


def best_thumb(info):
    thumbs = info.get("thumbnails") or []
    # prefer something around 400px wide; fall back to whatever exists
    sized = [t for t in thumbs if t.get("url") and t.get("width")]
    if sized:
        return min(sized, key=lambda t: abs(t["width"] - 400))["url"]
    for t in reversed(thumbs):
        if t.get("url"):
            return t["url"]
    return info.get("thumbnail")


def to_candidate(info, platform=None, tier="", why=""):
    platform = platform or platform_of(info.get("webpage_url") or info.get("url") or "")
    date = info.get("upload_date") or ""
    if len(date) == 8:
        date = f"{date[:4]}-{date[4:6]}-{date[6:]}"
    handle = info.get("uploader_id") or info.get("channel_id") or info.get("uploader") or ""
    if handle and not handle.startswith("@") and platform != "youtube":
        handle = "@" + handle.lstrip("@")
    return {
        "id": "",  # assigned by merge/renumber
        "platform": platform,
        "url": info.get("webpage_url") or info.get("url") or "",
        "creator": handle or (info.get("uploader") or "unknown"),
        "creator_url": info.get("uploader_url") or info.get("channel_url") or "",
        "caption": (info.get("description") or info.get("title") or "").strip()[:400],
        "thumbnail": best_thumb(info) or "",
        "duration_s": info.get("duration"),
        "views": info.get("view_count"),
        "likes": info.get("like_count"),
        "posted": date,
        "tier": tier,
        "account_type": "creator",
        "why": why,
    }


def ytdlp_json(target, flags):
    """Run yt-dlp --dump-json and yield parsed dicts."""
    cmd = ["yt-dlp", "--dump-json", "--no-warnings", "--ignore-errors",
           "--user-agent", UA] + flags + [target]
    p = run(cmd, timeout=420)
    out = []
    for line in p.stdout.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    if not out and p.stderr:
        print(p.stderr.strip()[-1200:], file=sys.stderr)
    return out


def renumber(cands):
    counters = {}
    for c in cands:
        p = PREFIX.get(c.get("platform", "other"), "ot")
        counters[p] = counters.get(p, 0) + 1
        c["id"] = f"{p}-{counters[p]:03d}"
    return cands


def norm(s):
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())[:90]


def dedupe(cands):
    seen, out = set(), []
    for c in cands:
        keys = [("u", c.get("url", "").split("?")[0])]
        cap = norm(c.get("caption"))
        if cap and c.get("duration_s"):
            keys.append(("c", cap, int(c["duration_s"])))
        if any(k in seen for k in keys):
            continue
        seen.update(keys)
        out.append(c)
    return out


# ---------------------------------------------------------------- subcommands

def cmd_youtube(a):
    flags = ["--flat-playlist"] if a.fast else []
    infos = ytdlp_json(f"ytsearch{a.limit}:{a.query}", flags)
    cands = []
    for i in infos:
        d = i.get("duration")
        if a.max_duration and d and d > a.max_duration:
            continue
        c = to_candidate(i, "youtube")
        if c["url"]:
            cands.append(c)
    write(a.out, {"candidates": renumber(cands)})
    print(f"youtube: {len(cands)} candidates -> {a.out}")


def cmd_enrich(a):
    src = Path(a.urls)
    if src.suffix == ".json":
        raw = json.loads(src.read_text())
        urls = raw if isinstance(raw, list) else raw.get("urls", [])
        urls = [u if isinstance(u, str) else u.get("url") for u in urls]
    else:
        urls = [l.strip() for l in src.read_text().splitlines() if l.strip()]
    urls = [u for u in urls if u]

    cands, failed = [], []
    for u in urls:
        infos = ytdlp_json(u, [])
        if infos:
            cands.append(to_candidate(infos[0], a.platform or platform_of(u)))
        else:
            failed.append(u)
            print(f"  ! no metadata: {u}", file=sys.stderr)
    write(a.out, {"candidates": renumber(cands), "failed": failed})
    print(f"enrich: {len(cands)} ok, {len(failed)} failed -> {a.out}")


def cmd_merge(a):
    pool = []
    for f in a.files:
        d = json.loads(Path(f).read_text())
        pool.extend(d.get("candidates", d if isinstance(d, list) else []))
    before = len(pool)
    pool = renumber(dedupe(pool))
    out = {"product": {"name": a.product} if a.product else {}, "candidates": pool}
    write(a.out, out)
    print(f"merge: {before} -> {len(pool)} after dedupe -> {a.out}")


def cmd_download(a):
    data = json.loads(Path(a.candidates).read_text())
    by_id = {c["id"]: c for c in data.get("candidates", [])}

    if a.ids:
        ids = [i.strip() for i in a.ids.replace("\n", ",").split(",") if i.strip()]
    elif a.selection:
        sel = json.loads(Path(a.selection).read_text())
        ids = sel.get("selected", sel if isinstance(sel, list) else [])
    else:
        sys.exit("need --ids or --selection")

    outdir = Path(a.out)
    outdir.mkdir(parents=True, exist_ok=True)
    rows, failed = [], []

    for n, cid in enumerate(ids, 1):
        c = by_id.get(cid)
        if not c:
            print(f"  ! unknown id {cid}", file=sys.stderr)
            failed.append({"id": cid, "url": "", "reason": "id not in candidates.json"})
            continue
        safe = re.sub(r"[^A-Za-z0-9_.-]", "", (c.get("creator") or "unknown").lstrip("@"))[:32] or "unknown"
        stem = f"{c['platform']}_{safe}_{cid}"
        print(f"[{n}/{len(ids)}] {cid} {c['url']}")
        cmd = ["yt-dlp", c["url"], "-o", str(outdir / f"{stem}.%(ext)s"),
               "-f", a.format, "--merge-output-format", "mp4",
               "--no-warnings", "--no-playlist", "--user-agent", UA,
               "--retries", "3", "--fragment-retries", "3"]
        if a.cookies_from_browser:
            cmd += ["--cookies-from-browser", a.cookies_from_browser]
        if a.cookies:
            cmd += ["--cookies", a.cookies]
        p = run(cmd, timeout=600)
        hit = sorted(outdir.glob(f"{stem}.*"))
        if p.returncode != 0 or not hit:
            reason = (p.stderr.strip().splitlines() or ["unknown error"])[-1][:200]
            print(f"      failed: {reason}", file=sys.stderr)
            failed.append({"id": cid, "url": c["url"], "reason": reason})
            continue
        f = hit[0]
        rows.append({
            "file": f.name, "id": cid, "platform": c["platform"],
            "creator": c.get("creator", ""), "creator_url": c.get("creator_url", ""),
            "url": c["url"], "posted": c.get("posted", ""),
            "views": c.get("views", ""), "duration_s": c.get("duration_s", ""),
            "caption": (c.get("caption") or "").replace("\n", " ")[:300],
            "size_mb": round(f.stat().st_size / 1e6, 2),
        })

    if rows:
        mf = outdir / "manifest.csv"
        with mf.open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"\nmanifest: {mf}")
    if failed:
        (outdir / "failed.json").write_text(json.dumps(failed, indent=2))
    total = sum(r["size_mb"] for r in rows)
    print(f"downloaded {len(rows)}/{len(ids)} ({total:.1f} MB) into {outdir}")
    if failed:
        print(f"FAILED ({len(failed)}): " + ", ".join(f["id"] for f in failed))


SH_TEMPLATE = """#!/bin/bash
# Downloads the UGC clips you picked. Double-click this file, or run:
#   bash "$0"
# It needs yt-dlp; the script installs it with Homebrew if it's missing.
cd "$(dirname "$0")" || exit 1
# No `set -u`: macOS still ships bash 3.2, where an empty array trips it.

if ! command -v yt-dlp >/dev/null 2>&1; then
  echo "yt-dlp not found — installing..."
  if command -v brew >/dev/null 2>&1; then brew install yt-dlp
  elif command -v pipx >/dev/null 2>&1; then pipx install yt-dlp
  else python3 -m pip install --user yt-dlp; fi
fi

OUT="__OUTDIR__"
mkdir -p "$OUT"
FAILED=()

__JOBS__

echo
N=${#FAILED[@]}
if [ "$N" -eq 0 ]; then
  echo "All done. Your videos are in: $(pwd)/$OUT"
else
  echo "Finished, but $N clip(s) could not be downloaded:"
  printf '  %s\\n' "${FAILED[@]}"
  echo "Instagram usually needs a login — rerun with: --cookies-from-browser chrome"
fi
echo "Attribution for every clip is in manifest.csv."
read -r -p "Press return to close."
"""


def cmd_script(a):
    """Emit a double-clickable downloader for the user's own machine.

    Needed whenever the machine running this skill can't reach the platforms
    (sandboxed egress) but the user's machine can.
    """
    data = json.loads(Path(a.candidates).read_text())
    by_id = {c["id"]: c for c in data.get("candidates", [])}
    if a.ids:
        ids = [i.strip() for i in a.ids.replace("\n", ",").split(",") if i.strip()]
    elif a.selection:
        sel = json.loads(Path(a.selection).read_text())
        ids = sel.get("selected", sel if isinstance(sel, list) else [])
    else:
        sys.exit("need --ids or --selection")

    jobs, rows = [], []
    for n, cid in enumerate(ids, 1):
        c = by_id.get(cid)
        if not c:
            print(f"  ! unknown id {cid}", file=sys.stderr)
            continue
        safe = re.sub(r"[^A-Za-z0-9_.-]", "", (c.get("creator") or "unknown").lstrip("@"))[:32] or "unknown"
        stem = f"{c['platform']}_{safe}_{cid}"
        jobs.append(
            f'echo "[{n}/{len(ids)}] {cid}  {c["url"]}"\n'
            f'yt-dlp "{c["url"]}" -o "$OUT/{stem}.%(ext)s" '
            f'-f "{a.format}" --merge-output-format mp4 --no-playlist '
            f'--retries 3 --no-warnings || FAILED+=("{cid}  {c["url"]}")'
        )
        rows.append({
            "file": f"{stem}.mp4", "id": cid, "platform": c["platform"],
            "creator": c.get("creator", ""), "creator_url": c.get("creator_url", ""),
            "url": c["url"], "posted": c.get("posted", ""), "views": c.get("views", ""),
            "duration_s": c.get("duration_s", ""),
            "caption": (c.get("caption") or "").replace("\n", " ")[:300],
        })

    outdir = Path(a.out)
    outdir.mkdir(parents=True, exist_ok=True)
    sh = outdir / "download_ugc.command"
    sh.write_text(SH_TEMPLATE.replace("__OUTDIR__", a.subdir).replace("__JOBS__", "\n\n".join(jobs)))
    sh.chmod(0o755)

    if rows:
        with (outdir / "manifest.csv").open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    (outdir / "urls.txt").write_text("\n".join(r["url"] for r in rows) + "\n")
    print(f"wrote {sh} ({len(jobs)} videos), manifest.csv, urls.txt into {outdir}")


def cmd_preflight(a):
    """Can this machine actually reach the platforms? Answer before promising downloads."""
    targets = {"youtube": "https://www.youtube.com/robots.txt",
               "tiktok": "https://www.tiktok.com/robots.txt",
               "instagram": "https://www.instagram.com/robots.txt"}
    import urllib.request
    ok = {}
    for name, url in targets.items():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            urllib.request.urlopen(req, timeout=12).read(64)
            ok[name] = True
        except Exception as e:
            ok[name] = False
            print(f"  {name}: unreachable ({type(e).__name__})", file=sys.stderr)
    reachable = [k for k, v in ok.items() if v]
    print(json.dumps({"reachable": reachable, "blocked": [k for k, v in ok.items() if not v]}))
    if not reachable:
        print("\nNo platform is reachable from here — use `script` to hand the user a "
              "downloader they run on their own machine.", file=sys.stderr)


def write(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    y = sub.add_parser("youtube")
    y.add_argument("query")
    y.add_argument("--limit", type=int, default=25)
    y.add_argument("--max-duration", type=int, default=180, help="seconds; 0 disables")
    y.add_argument("--fast", action="store_true", help="flat playlist, less metadata")
    y.add_argument("-o", "--out", default="youtube.json")
    y.set_defaults(func=cmd_youtube)

    e = sub.add_parser("enrich")
    e.add_argument("urls", help=".txt (one URL per line) or .json list")
    e.add_argument("--platform")
    e.add_argument("-o", "--out", default="enriched.json")
    e.set_defaults(func=cmd_enrich)

    m = sub.add_parser("merge")
    m.add_argument("files", nargs="+")
    m.add_argument("--product")
    m.add_argument("-o", "--out", default="candidates.json")
    m.set_defaults(func=cmd_merge)

    d = sub.add_parser("download")
    d.add_argument("candidates")
    d.add_argument("--ids", help="comma separated candidate IDs")
    d.add_argument("--selection", help="ugc-selection.json from the gallery")
    d.add_argument("--out", default="./downloads")
    d.add_argument("--format", default="mp4/bestvideo[ext=mp4]+bestaudio/best")
    d.add_argument("--cookies-from-browser", help="e.g. chrome — only works where the browser lives")
    d.add_argument("--cookies", help="path to a cookies.txt file")
    d.set_defaults(func=cmd_download)

    s = sub.add_parser("script", help="emit a double-clickable downloader for the user's machine")
    s.add_argument("candidates")
    s.add_argument("--ids")
    s.add_argument("--selection")
    s.add_argument("--out", default="./handoff", help="where to write the script + manifest")
    s.add_argument("--subdir", default="videos", help="folder the script downloads into, relative to itself")
    s.add_argument("--format", default="mp4/bestvideo[ext=mp4]+bestaudio/best")
    s.set_defaults(func=cmd_script)

    pf = sub.add_parser("preflight", help="check whether the platforms are reachable from here")
    pf.set_defaults(func=cmd_preflight)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
