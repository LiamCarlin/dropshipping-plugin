#!/usr/bin/env python3
"""Turn candidates.json into a self-contained checkbox gallery.

Thumbnails are fetched, downscaled and inlined as base64 data URLs so the page
survives CDN link expiry, offline viewing, and being saved as an artifact.

Usage:
    python build_gallery.py candidates.json --out gallery.html
    python build_gallery.py candidates.json --out gallery.html --no-thumbs   # fast preview
"""
import argparse
import base64
import io
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

PLATFORM_META = {
    "tiktok":    ("TikTok",    "#ff2c55"),
    "instagram": ("Instagram", "#c13584"),
    "youtube":   ("YouTube",   "#ff0000"),
    "other":     ("Other",     "#6b7280"),
}
TIER_META = {
    "exact":    ("Exact match", "#059669"),
    "similar":  ("Close dupe",  "#0284c7"),
    "category": ("Category",    "#a16207"),
}


def fetch_thumb(cand, max_w=360):
    """Return a data: URL for the candidate's thumbnail, or None."""
    src = cand.get("thumbnail")
    if not src:
        return None
    if src.startswith("data:"):
        return src
    try:
        if src.startswith(("http://", "https://")):
            req = urllib.request.Request(src, headers={
                "User-Agent": UA,
                "Referer": cand.get("url", ""),
                "Accept": "image/avif,image/webp,image/*,*/*;q=0.8",
            })
            raw = urllib.request.urlopen(req, timeout=20).read()
        else:
            raw = Path(src).read_bytes()
    except Exception:
        return None  # caller falls back to the remote URL
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(raw))
        im = im.convert("RGB")
        if im.width > max_w:
            im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=78, optimize=True)
        raw = buf.getvalue()
    except Exception:
        pass  # ship the original bytes if PIL can't help
    return "data:image/jpeg;base64," + base64.b64encode(raw).decode()


def human(n):
    try:
        n = float(n)
    except (TypeError, ValueError):
        return None
    for cutoff, suffix in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if n >= cutoff:
            v = n / cutoff
            return f"{v:.1f}".rstrip("0").rstrip(".") + suffix
    return str(int(n))


def dur(s):
    try:
        s = int(float(s))
    except (TypeError, ValueError):
        return None
    return f"{s // 60}:{s % 60:02d}"


def card_html(c, thumb):
    cid = escape(str(c.get("id", "")))
    pname, pcolor = PLATFORM_META.get(c.get("platform", "other"), PLATFORM_META["other"])
    tier = c.get("tier", "")
    stats = " · ".join(x for x in [
        f"{human(c.get('views'))} views" if human(c.get("views")) else None,
        f"{human(c.get('likes'))} likes" if human(c.get("likes")) else None,
        dur(c.get("duration_s")),
        escape(str(c.get("posted"))) if c.get("posted") else None,
    ] if x)

    # Placeholder always sits underneath; the image (inlined, or remote as a
    # fallback) covers it and removes itself if it fails to load. This matters
    # because the machine building the page often cannot reach platform CDNs
    # while the machine *viewing* the page can.
    remote = c.get("thumbnail") or ""
    src = thumb or (escape(remote) if remote.startswith("http") else "")
    media = f'<div class="noimg" style="--c:{pcolor}"><span>{escape(pname)}</span><small>no preview</small></div>'
    if src:
        media += (f'<img loading="lazy" class="shot" src="{src}" alt="" '
                  f'referrerpolicy="no-referrer" onerror="this.remove()">')

    badges = [f'<span class="badge" style="background:{pcolor}">{escape(pname)}</span>']
    if tier in TIER_META:
        label, color = TIER_META[tier]
        badges.append(f'<span class="badge" style="background:{color}">{label}</span>')
    if c.get("account_type") and c["account_type"] != "creator":
        badges.append(f'<span class="badge badge-muted">{escape(str(c["account_type"]))}</span>')

    creator = escape(str(c.get("creator", "unknown")))
    creator_html = (f'<a class="creator" href="{escape(c["creator_url"])}" target="_blank" rel="noopener">{creator}</a>'
                    if c.get("creator_url") else f'<span class="creator">{creator}</span>')

    return f"""
    <article class="card" data-id="{cid}" data-platform="{escape(c.get('platform','other'))}" data-tier="{escape(tier)}">
      <label class="thumb">
        <input type="checkbox" class="pick" value="{cid}">
        <span class="tick" aria-hidden="true"></span>
        {media}
        <span class="badges">{''.join(badges)}</span>
      </label>
      <div class="body">
        <div class="row">{creator_html}<code class="cid">{cid}</code></div>
        <p class="caption">{escape(str(c.get('caption','')))[:190]}</p>
        {f'<p class="why">{escape(str(c["why"]))}</p>' if c.get("why") else ''}
        <div class="row foot">
          <span class="stats">{stats}</span>
          {f'<a class="open" href="{escape(c["url"])}" target="_blank" rel="noopener">open ↗</a>' if c.get('url') else ''}
        </div>
      </div>
    </article>"""


CSS = """
*{box-sizing:border-box}
body{margin:0;font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif;
 background:#0f1115;color:#e8eaed}
header{position:sticky;top:0;z-index:20;background:#151922ee;backdrop-filter:blur(10px);
 border-bottom:1px solid #262c38;padding:14px 22px}
h1{margin:0 0 2px;font-size:17px;font-weight:650}
.sub{margin:0;color:#96a0b0;font-size:13px}
.bar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:12px}
button{font:inherit;font-size:13px;border:1px solid #333c4c;background:#1d2431;color:#e8eaed;
 border-radius:8px;padding:7px 13px;cursor:pointer}
button:hover{background:#26303f}
button.on{background:#2f6df6;border-color:#2f6df6;color:#fff}
button.primary{background:#2f6df6;border-color:#2f6df6;color:#fff;font-weight:600}
button.primary:disabled{background:#1d2431;border-color:#333c4c;color:#5d6675;cursor:not-allowed}
.spacer{flex:1}
.count{font-variant-numeric:tabular-nums;color:#96a0b0;font-size:13px}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:15px;padding:20px}
.card{background:#161b24;border:1px solid #242c3a;border-radius:12px;overflow:hidden;
 display:flex;flex-direction:column;transition:border-color .12s,transform .12s}
.card:hover{border-color:#3a465a}
.card.sel{border-color:#2f6df6;box-shadow:0 0 0 1px #2f6df6}
.card.hide{display:none}
.thumb{position:relative;display:block;aspect-ratio:4/5;background:#0b0e13;cursor:pointer;overflow:hidden}
.thumb img.shot{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;z-index:1}
.thumb input{position:absolute;opacity:0;pointer-events:none}
.tick{position:absolute;top:9px;left:9px;width:24px;height:24px;border-radius:7px;
 border:2px solid #ffffffcc;background:#0009;z-index:2;transition:.12s}
.thumb input:checked ~ .tick{background:#2f6df6;border-color:#2f6df6}
.thumb input:checked ~ .tick:after{content:"";position:absolute;left:7px;top:3px;width:5px;height:10px;
 border:solid #fff;border-width:0 2.5px 2.5px 0;transform:rotate(43deg)}
.noimg{position:absolute;inset:0;width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;
 gap:3px;background:linear-gradient(165deg,color-mix(in srgb,var(--c) 26%,#131820),#0d1117);
 color:#cfd6e2;font-weight:600;font-size:13px}
.noimg small{font-weight:400;font-size:11.5px;opacity:.6}
.badges{position:absolute;bottom:8px;left:8px;z-index:2;display:flex;gap:5px;flex-wrap:wrap;max-width:92%}
.badge{font-size:10.5px;font-weight:600;letter-spacing:.02em;color:#fff;padding:3px 7px;border-radius:999px}
.badge-muted{background:#4b5563}
.body{padding:11px 12px 12px;display:flex;flex-direction:column;gap:6px;flex:1}
.row{display:flex;justify-content:space-between;align-items:center;gap:8px}
.creator{font-weight:600;font-size:13px;color:#dbe3ef;text-decoration:none;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
a.creator:hover{text-decoration:underline}
.cid{font-size:10.5px;color:#68758a;background:#11161f;padding:2px 5px;border-radius:5px}
.caption{margin:0;font-size:12.5px;color:#aab3c2;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.why{margin:0;font-size:12px;color:#7f8b9d;font-style:italic;border-left:2px solid #2b3444;padding-left:7px}
.foot{margin-top:auto;padding-top:4px}
.stats{font-size:11.5px;color:#68758a}
.open{font-size:11.5px;color:#5b93ff;text-decoration:none}
.open:hover{text-decoration:underline}
#toast{position:fixed;bottom:22px;left:50%;transform:translateX(-50%) translateY(140%);
 background:#2f6df6;color:#fff;padding:11px 20px;border-radius:10px;font-size:13.5px;font-weight:500;
 transition:transform .22s;z-index:50}
#toast.show{transform:translateX(-50%) translateY(0)}
.empty{padding:60px 22px;color:#68758a;text-align:center}
@media(max-width:600px){main{grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:11px;padding:12px}}
"""

JS = """
const cards=[...document.querySelectorAll('.card')];
const picks=()=>cards.filter(c=>c.querySelector('.pick').checked);
const countEl=document.getElementById('count');
const copyBtn=document.getElementById('copy');
const dlBtn=document.getElementById('dl');

function sync(){
  cards.forEach(c=>c.classList.toggle('sel',c.querySelector('.pick').checked));
  const n=picks().length;
  countEl.textContent=n+' of '+cards.length+' selected';
  copyBtn.disabled=dlBtn.disabled=(n===0);
}
document.addEventListener('change',e=>{if(e.target.classList.contains('pick'))sync()});

document.querySelectorAll('[data-filter]').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('[data-filter]').forEach(x=>x.classList.remove('on'));
  b.classList.add('on');
  const f=b.dataset.filter;
  cards.forEach(c=>c.classList.toggle('hide',
    f!=='all' && c.dataset.platform!==f && c.dataset.tier!==f));
});

document.getElementById('all').onclick=()=>{
  const vis=cards.filter(c=>!c.classList.contains('hide'));
  const on=vis.some(c=>!c.querySelector('.pick').checked);
  vis.forEach(c=>c.querySelector('.pick').checked=on); sync();
};

function toast(m){const t=document.getElementById('toast');t.textContent=m;
  t.classList.add('show');setTimeout(()=>t.classList.remove('show'),2600)}

copyBtn.onclick=()=>{
  const ids=picks().map(c=>c.dataset.id).join(', ');
  const done=()=>toast('Copied '+picks().length+' IDs — paste them back in the chat');
  if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(ids).then(done).catch(()=>fb(ids,done))}
  else fb(ids,done);
};
function fb(t,done){const a=document.createElement('textarea');a.value=t;a.style.position='fixed';
  a.style.opacity=0;document.body.appendChild(a);a.select();
  try{document.execCommand('copy');done()}catch(e){prompt('Copy these IDs:',t)}a.remove()}

dlBtn.onclick=()=>{
  const sel=picks().map(c=>c.dataset.id);
  const blob=new Blob([JSON.stringify({selected:sel,count:sel.length},null,2)],{type:'application/json'});
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);
  a.download='ugc-selection.json';a.click();URL.revokeObjectURL(a.href);
  toast('Saved ugc-selection.json — attach it in the chat');
};
sync();
"""


def build(data, thumbs=True, workers=8):
    cands = data.get("candidates", [])
    prod = data.get("product", {}) or {}

    if thumbs and cands:
        print(f"fetching {len(cands)} thumbnails...", file=sys.stderr)
        with ThreadPoolExecutor(max_workers=workers) as ex:
            imgs = list(ex.map(fetch_thumb, cands))
        got = sum(1 for i in imgs if i)
        if got < len(cands):
            print(f"  inlined {got}/{len(cands)}; the rest fall back to remote URLs, "
                  f"which usually load fine in the viewer's own browser", file=sys.stderr)
    else:
        imgs = [None] * len(cands)

    order = {"exact": 0, "similar": 1, "category": 2}
    pairs = sorted(zip(cands, imgs),
                   key=lambda p: (order.get(p[0].get("tier"), 3),
                                  -(float(p[0].get("views") or 0))))

    title = prod.get("name") or prod.get("brand") or "Product"
    plats = sorted({c.get("platform", "other") for c in cands})
    tiers = [t for t in ("exact", "similar", "category") if any(c.get("tier") == t for c in cands)]

    filters = ['<button data-filter="all" class="on">All</button>']
    for p in plats:
        filters.append(f'<button data-filter="{escape(p)}">{escape(PLATFORM_META.get(p, PLATFORM_META["other"])[0])}</button>')
    for t in tiers:
        filters.append(f'<button data-filter="{t}">{TIER_META[t][0]}</button>')

    cards = "\n".join(card_html(c, t) for c, t in pairs) or '<p class="empty">No candidates yet.</p>'

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>UGC — {escape(title)}</title><style>{CSS}</style></head>
<body>
<header>
  <h1>UGC for {escape(title)}</h1>
  <p class="sub">{len(cands)} videos found{' · ' + escape(', '.join(PLATFORM_META.get(p, PLATFORM_META['other'])[0] for p in plats)) if plats else ''}. Check the ones you want downloaded.</p>
  <div class="bar">
    {' '.join(filters)}
    <button id="all">Toggle visible</button>
    <span class="spacer"></span>
    <span class="count" id="count"></span>
    <button id="copy" class="primary">Copy picks</button>
    <button id="dl">Download selection file</button>
  </div>
</header>
<main>{cards}</main>
<div id="toast"></div>
<script>{JS}</script>
</body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("candidates")
    ap.add_argument("--out", default="gallery.html")
    ap.add_argument("--no-thumbs", action="store_true")
    a = ap.parse_args()

    data = json.loads(Path(a.candidates).read_text())
    html = build(data, thumbs=not a.no_thumbs)
    Path(a.out).write_text(html)
    kb = len(html.encode()) / 1024
    print(f"wrote {a.out} ({kb:.0f} KB, {len(data.get('candidates', []))} cards)")


if __name__ == "__main__":
    main()
