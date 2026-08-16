# Platform playbook

Search URL shapes, what the DOM gives you, and what to do when a platform pushes back.

---

## TikTok

**Search URLs** (`<q>` = URL-encoded query)

| Purpose | URL |
|---|---|
| Video search | `https://www.tiktok.com/search/video?q=<q>` |
| General search | `https://www.tiktok.com/search?q=<q>` |
| Hashtag feed | `https://www.tiktok.com/tag/<tag>` |
| Brand's own posts | `https://www.tiktok.com/@<handle>` |
| Product on TikTok Shop | search the product name, then the "Shop" tab |

**Notes**

- Results are lazy-loaded. Scroll 3–6 screens before extracting or you'll get ~10 rows.
- Video permalinks look like `tiktok.com/@handle/video/7412…`. Strip the query string — the tracking params make dedupe fail.
- `data-e2e` attributes are TikTok's own test hooks and are the most stable selectors on the page; `extract_results.js` leans on them.
- Hashtag pages are often richer than keyword search for a specific product, because creators tag brands even when the caption doesn't name them.

**When it pushes back**

- A captcha or "log in to continue" wall means the session isn't authenticated. Say so and ask the user to log in in that tab; don't try to solve it.
- If `yt-dlp` refuses this container's IP on download, retry once, then try the `vm.tiktok.com` short link or `m.tiktok.com` form, then fall back to fetching through the browser.

---

## Instagram

**Search URLs**

| Purpose | URL |
|---|---|
| Hashtag | `https://www.instagram.com/explore/tags/<tag>/` |
| Keyword search | `https://www.instagram.com/explore/search/keyword/?q=<q>` |
| Account's reels | `https://www.instagram.com/<handle>/reels/` |
| Tagged-in posts | `https://www.instagram.com/<handle>/tagged/` |

**Notes**

- `/<handle>/tagged/` is the single best source of authentic UGC for a brand — it's literally other people's posts featuring them. Check it early for any product with a real brand account.
- Instagram is login-gated harder than TikTok. Almost nothing works logged out.
- Grid tiles expose the caption through `img[alt]`, which is usually enough to tier a candidate without opening it.
- Instagram's CDN thumbnails are referrer-locked, so fetching them from this container often 403s. `build_gallery.py` degrades to a labeled placeholder card — that's expected, not a bug. If previews matter for a batch, screenshot the grid in the browser and point `thumbnail` at a local file path instead.

**When it pushes back**

- Rate-limit interstitials ("Please wait a few minutes") mean back off entirely for that platform; hammering risks the user's account.
- Downloads of reels frequently need cookies. `yt-dlp --cookies-from-browser chrome` only works where Chrome actually lives — not in this container — so the practical fallback is asking the user to export a `cookies.txt`, or skipping the file and giving them the link.

---

## YouTube Shorts

Prefer the cloud path — no browser, no login, high reliability:

```bash
python scripts/ugc_tool.py youtube "<query>" --limit 25 --max-duration 180
```

`--max-duration 180` is what keeps you in short-form territory; raise it if the user wants long-form reviews too.

Browser fallback: `https://www.youtube.com/results?search_query=<q>`. Appending `&sp=EgIQAQ%3D%3D` restricts to videos — glance at the filter chip to confirm it applied, since YouTube rotates these tokens. `youtube.com/@<handle>/shorts` gives a channel's shorts.

YouTube is the most permissive of the three for programmatic access, so when the other two are being difficult it's worth widening the YouTube pass to compensate.

---

## Cross-platform habits

- **Reposts are everywhere.** The same viral clip lives on all three platforms with different watermarks. Dedupe on caption + duration, keep the highest-engagement copy, and prefer the un-watermarked one when it's obvious.
- **Watermarks matter for reuse.** A TikTok-watermarked clip reposted to Reels gets suppressed. If you can tell from the thumbnail, mention it in the `why` field — it's exactly the kind of thing that decides whether a clip is usable.
- **Engagement is a weak signal for UGC.** A 900-view clip with a clean product shot can be more useful than a 2M-view meme where the product appears for half a second. Tier on product visibility first, sort on engagement second.
- **Recency.** Anything older than a couple of years usually looks dated in format. Not a hard filter, but worth noting in `why`.
