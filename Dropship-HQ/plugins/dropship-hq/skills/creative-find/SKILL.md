---
name: creative-find
description: Hunt TikTok, Instagram Reels and YouTube Shorts for 50-80 videos that actually feature a specific product, show them in a checkbox gallery to pick from, then either bulk-download the picks or hand back every selected URL for an external downloader. Use when the user says "find videos of this product", "get me UGC", "find clips", "find creators posting about this", "I need content to repost", "find TikToks for this", "fill the gallery", or shares a product and wants creator video.
---

# Creative Find

Fill a gallery with **50–80 clips that genuinely show this product**, let the operator pick, then get the picks out — as files or as links.

**Precision beats volume here.** A gallery of 200 where half are the wrong product is worse than a gallery of 60 that are all right, because the operator's time goes into sifting rather than choosing. Anything that isn't this product or a near-identical variant does not go in.

## Step 0 — Check what's reachable

Run `python scripts/ugc_tool.py preflight` first. It probes YouTube, TikTok and Instagram to determine whether this machine can reach them directly. Everything downstream branches on the answer, so don't assume — the answer differs between a cloud sandbox and the operator's own machine.

## Step 1 — Identify the product

- **Image** → reverse image search via `lens.google.com/uploadbyurl`
- **URL** → `WebFetch`
- **Name only** → `WebSearch` to pin down what it actually is

You need enough to recognise the product on sight in a video thumbnail, because that's the judgement every candidate gets tested against.

## Step 2 — Write the query ladder

6–10 search terms, broad to narrow: exact product name → name + "review" → brand and product hashtags → the benefit phrasing people actually use → category terms.

Show the ladder to the operator before searching. A bad ladder produces a bad gallery, and it's a ten-second fix at this stage.

## Step 3 — Hunt in parallel

Fan the ladder out across parallel agents rather than working through it sequentially — one agent per platform-and-term grouping. Target **50–80 keepers**, so search wider than that and expect to discard.

- **YouTube** — `ugc_tool.py youtube "<q>" --limit 25 --max-duration 180`. Works headless, no login
- **TikTok and Instagram** — through the operator's logged-in Chrome. Open the search URL, scroll 3–6 screens, inject `scripts/extract_results.js` and grab structured records. DOM-scrape, never screenshot

Platform-specific search URLs and DOM quirks are in `references/platforms.md`.

## Step 4 — Gate on relevance

**This is the step that determines whether the gallery is useful.** Tier every candidate:

| Tier | Meaning | Keep? |
|---|---|---|
| **Exact** | This product, clearly on screen | Yes |
| **Near-identical** | Same product, different seller, colourway or minor variant | Yes |
| Category | Same category, different product | **No** |
| Ambient | Product barely visible, or incidental | **No** |

Drop the bottom two. The operator would rather scroll 60 correct clips than 200 mixed ones.

For every keeper, record:

- `account_type` — creator, brand, or retailer
- **Repostability note** — one line: is there a watermark, is there burned-in text naming another store, when does the product first appear, is the audio usable
- Duration, view count, posting date, creator handle

Duration matters downstream: `/ads-run` wants **under 20 seconds** with the product visible in the first two seconds. Flag which clips qualify.

Dedupe on URL, and again on caption + duration to catch the same clip reposted.

## Step 5 — Build the gallery, then stop

`python scripts/build_gallery.py candidates.json --out gallery.html`

Self-contained, base64-inlined thumbnails, filterable, with a checkbox per clip. Deliver with `SendUserFile`, then `create_artifact` so it persists.

**Hard stop.** Nothing downloads until the operator picks.

The gallery gives two ways out, and both matter:

1. **Download selection** — writes a selection file the skill consumes to fetch the videos
2. **Copy all links** — puts every selected URL on the clipboard, so the operator can run them through Snaptik, an Instagram downloader, a YouTube downloader, or whatever they prefer

Make the copy-links button prominent. It's often the faster path and it sidesteps every download restriction.

## Step 6 — Download the picks

**If the platforms are reachable:**

```
ugc_tool.py download candidates.json --ids tt-004,ig-011 --out <media>/found
```

Produces `<platform>_<creator>_<id>.mp4`, `manifest.csv`, and `failed.json`. Instagram often needs `--cookies-from-browser chrome`.

**If they're blocked:**

```
ugc_tool.py script candidates.json --ids ... --out ./handoff
```

Writes `download_ugc.command` (self-installing yt-dlp), `manifest.csv` and `urls.txt`. Commit it to the operator's Mac; they double-click it. Keep this path — the sandbox frequently can't reach these platforms.

Either way, report what failed and why. A silent partial download is worse than a reported one.

## Step 7 — Write to HQ

Save into `media/<product>/found/`. Append each clip to `creative[]` per `config/state.md` with `kind: "video"`, `source: "found"`, the **source URL**, creator handle, duration, and the ad-candidate flag.

Append the **Creative found** section to `MEMORY.md`: how many, from where, and which are flagged as ad candidates.

## Hard rules

- 50–80 keepers. Precision over volume — drop category and ambient tiers entirely.
- Show the query ladder before searching.
- Never download before the operator picks.
- Every clip carries its source URL.
- Flag which clips qualify as ad candidates — under 20s, product visible in the first 2s, no competitor watermark.
- Report failures explicitly. Never a silent partial.
- Stop on a captcha or login wall. Never attempt to solve one.
