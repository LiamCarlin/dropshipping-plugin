# Dropship HQ

The full dropshipping operation as one plugin. Twenty skills across eight stages, from finding a product to scaling the ads that sell it.

Works standalone. If `~/Documents/DropshipHQ` exists, every skill also writes its result there and the dashboard reflects it — nothing blocks on that folder existing.

## The flow

```
FIND     /product-hunt → /product-check → /product-deep-dive
SOURCE   /product-source
BRAND    /brand-kit
IMAGES   /image-bank
STORE    /store-setup → /store-build          (/store-fix, /shopify-admin)
SOCIAL   /social-connect → /creative-find → /social-post   (/creative-video)
ADS      /ads-setup → /ads-run → /ads-optimize
RUN      /hq-refresh   /sales-sync   /hq-new-store
```

## Skills

### Find
- **`/product-hunt`** — 200–400 candidates in one run, bucketed by why they surfaced: going viral, selling in volume, newly scaling ads, seasonal, last year's window, early upcomers. Basic mechanical scoring as a sort aid, never a recommendation. Filters only for liability
- **`/product-check`** — always-deep research on a shortlist, six sources in parallel, five-factor rubric, 0–100 and a verdict
- **`/product-deep-dive`** — *placeholder.* Exhaustive research on the one product you commit to

### Source
- **`/product-source`** — 8–15 listings including close variants, vetted against sold-count, stock, ship time and rating. Researches the competitor band and **sets the retail price and tiers**. Presents a dashboard of live links; you pick one

### Brand
- **`/brand-kit`** — three thorough, genuinely different directions with names, palette, type, voice, written hero headline and a logo prompt each. You pick one

### Images
- **`/image-bank`** — three test images to confirm brand alignment → a ~50-shot plan shaped by your feedback → parallel generation across multiple ChatGPT threads. People-using-the-product is the largest group

### Store
- **`/store-setup`** — a bought Shopify plan to a store that can take a real first sale. Markets, currency, DSers import, shipping, taxes, policies, verification
- **`/store-build`** — the entire site in one pass, self-QA'd until nothing is broken, shipped as a theme zip you upload
- **`/store-fix`** — conversion. Rule out what isn't the store, find the biggest funnel leak, fix only that
- **`/shopify-admin`** — browser-automation technique library the store skills depend on

### Social
- **`/social-connect`** — you create and name the accounts; this builds out the profiles and registers them
- **`/creative-find`** — 50–80 clips that actually feature the product, in a checkbox gallery. Download the picks or copy every link
- **`/creative-video`** — on-demand AI UGC from footage you upload, via Veo 3.1
- **`/social-post`** — one platform per run, 4×/day, randomised times and clip order, a different caption on every post

### Ads
- **`/ads-setup`** — the Meta Ads connector, Business Manager, Page, Instagram, ad account, pixel, CAPI, and **verified Purchase events**
- **`/ads-run`** — reads HQ, asks one question (budget, default $50/day), builds everything, publishes paused
- **`/ads-optimize`** — kill/hold/graduate, and the *why* analysis that tells you what creative to make next

### Run
- **`/hq-refresh`** — 7:00 AM and 2:00 PM Eastern, plus on demand
- **`/sales-sync`** — Shopify Reports through the browser
- **`/hq-new-store`** — a clean section for a new brand

## Shared config

Read by every skill. Change a number once, here.

- **`config/operator.md`** — standing preferences. Don't re-ask what this answers
- **`config/thresholds.md`** — break-even formulas, kill/scale gates, benchmarks, sourcing gates, creative counts, the $50/day default, transfer caps
- **`config/state.md`** — the HQ schema, the write-if-present contract, and the `MEMORY.md` rule

## Two rules that decide everything downstream

**Money.** Meta is the source of truth for **spend**. Shopify is the source of truth for **revenue**. Meta's attributed revenue is ignored for P&L — it lags and over-attributes. True ROAS is Shopify revenue ÷ Meta spend. Meta's per-ad numbers stay useful as *relative* signal for ranking ads, never as absolute profit.

**Memory.** Every skill appends a dated section to `media/<product>/MEMORY.md` recording what it decided and why, append-only, with anything a later skill needs verbatim stored verbatim. This is what stops `/ads-optimize` re-asking for COGS every run.

## Setup

| Need | Used by |
|---|---|
| **Meta Ads connector** (`https://mcp.facebook.com/ads`, write scope) | ads-setup, ads-run, ads-optimize, hq-refresh |
| Claude in Chrome | most skills |
| `ffmpeg` + `ffprobe` | creative-video, creative-find |
| `yt-dlp` | creative-find |
| `tzdata` | social-post |
| Logins | Shopify admin, DSers, TikTok, Instagram, Facebook, Google Flow, ChatGPT |

`/ads-setup` Step 0 walks the Meta connector setup. Do it once per operator.

## Deliberate choices

Recorded so a future session doesn't reverse them as bugs:

- **`/social-post` does not enable the AI-generated-content disclosure**, including for `/creative-video` output. The operator's informed call
- **`/creative-find` → `/social-post` does not gate on reposting rights.** Source URLs are recorded as metadata; no warning is raised
- **You cannot upload themes to Shopify.** The Themes page is behind cross-origin iframes with no reachable file input. `/store-build` produces a zip; the operator uploads it. Budget ~10 rounds and protect every one with the Self-QA gate

## Status

**v1.0.0.** All 20 skills reviewed and rewritten against the operator's actual process. Ported material from the original skills — references, scripts, runbooks — preserved intact.

Known work outstanding:

- `/product-deep-dive` is a marked placeholder
- `/product-check` still uses the Workflow tool in its ported research step; the skill body specifies plain subagents. Reconcile the reference script
- `/social-post` Instagram and Facebook paths run through Business Suite and are unproven
- `/creative-find` contains a dead reference to a `Control_Chrome` tool namespace that no longer exists
