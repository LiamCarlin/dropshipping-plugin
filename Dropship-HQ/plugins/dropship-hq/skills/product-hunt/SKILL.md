---
name: product-hunt
description: Harvest 200-400 dropshipping product candidates from across the web in one run and load them into the Dropship HQ Product Hunt page, bucketed by why they surfaced — going viral, selling in volume, newly scaling ads, seasonal, last year's winners, and early upcomers. Use when the user says "find me products", "what should I sell", "product research", "find winning products", "hunt for products", "what's trending", "fill the product page", or names a niche they want to go into. This finds NEW candidates in bulk — use product-check to validate one specific product.
---

# Product Hunt

Fill the Product Hunt page in HQ with 200–400 candidates the operator can scroll through and react to.

**This skill does not decide what is worth selling.** It has no opinion about which product would make someone purchase — that judgement is the operator's, and they make it by looking. The job here is coverage, honest signal, and enough volume that a good product is somewhere in the set.

The only thing filtered out is liability. See `references/liability-exclusions.md`.

## Arguments

- `--niche "<niche>"` — narrow every bucket to one category instead of sweeping broadly
- `--count <n>` — target total, default **300**. Operator range is 200–400
- `--bucket <name>` — refill one bucket only

## Step 1 — Anchor the calendar

Get today's date with `Bash date`. Never guess it.

Compute and carry forward:
- The window **4–8 weeks out** — the shipping-lead window. Anything seasonal has to be found now to sell then
- The same window **last year**
- Named events, holidays and cultural moments landing in that window

## Step 2 — Fan out

Spawn agents in parallel via the Agent tool, one per bucket, each targeting roughly `count ÷ 6` candidates. Each returns a JSON list. Each is told to return fewer results rather than invent any.

| Bucket | What it hunts |
|---|---|
| **Going viral** | Products in high-engagement short-form video right now — TikTok, Reels, Shorts. Recent, accelerating |
| **Selling a lot** | Proven volume movers — AliExpress high sold-count, Amazon movers and best-sellers, TikTok Shop top sellers |
| **Newly scaling** | Meta Ad Library: advertisers who recently went from few ads to many. Someone else's money says this works |
| **Seasonal** | What the 4–8 week window and its events imply |
| **Last year** | What sold in this same window last year. Seasonal winners repeat |
| **Upcomers** | Early signal — rising search or social interest with few advertisers yet. The speculative bucket, and label it as such |

Run more than one agent per bucket where a bucket has several distinct sources. Volume is the point.

Each candidate:

```jsonc
{
  "name", "description", "category",
  "imageUrl", "sourceUrl", "sourcePlatform",
  "priceObserved",        // display string as seen
  "bucket",               // which bucket surfaced it
  "signal",               // the actual evidence: "12.4M views, posted 6d ago" / "4,800 sold" / "31 active ads, started 11d ago"
  "signalValue",          // the numeric part, for sorting
  "foundAt"
}
```

`signal` must be a real observed number with its unit. Never a vague descriptor.

## Step 3 — Merge and score

Dedupe on fuzzy name and image match. When the same product surfaces in more than one bucket, keep **one record listing every bucket it appeared in** — that overlap is both information and a scoring input.

Compute a `huntScore` from 0–100. Keep it basic and mechanical — four inputs, no interpretation:

| Input | Weight | How |
|---|---|---|
| Signal strength | 40 | `signalValue` normalised against the rest of its bucket |
| Bucket overlap | 25 | How many buckets surfaced it. Independent confirmation |
| Margin headroom | 20 | Observed retail price against typical supplier cost for the category. Higher spread scores higher |
| Recency | 15 | How fresh the signal is. A spike from last week beats one from three months ago |

Where an input can't be observed, drop it and re-weight the rest. Never guess a value to fill a slot.

`huntScore` is a **sort aid, not a recommendation.** It answers "which of these has the most evidence behind it," never "which of these will sell." The operator makes that call by looking.

Sort within each bucket by `huntScore`. **Do not rank across buckets and do not recommend picks** — no "here's what I'd test."

## Step 4 — Apply the liability filter

The single exclusion. Drop anything matching `references/liability-exclusions.md` and keep a count of what was dropped and why.

Everything else stays in, including products that look weak, saturated or strange. Leaving something in costs a scroll. Filtering it out costs a possible winner.

## Step 5 — Write the Product Hunt page

Write per `config/state.md`:

- `data/hunt/<run-date>.json` — the full run, all candidates, bucketed
- `data/hunt/index.json` — the page's data source: every candidate from recent runs, deduped, each with `name`, `imageUrl`, `priceObserved`, `bucket[]`, `signal`, `sourceUrl`, `sourcePlatform`, `foundAt`, and `status` (`new` / `saved` / `dismissed` / `checked`)

The HQ Product Hunt page reads `index.json` and renders it as a dense image grid, filterable by bucket, where the operator saves or dismisses with one click. A saved product is what `/product-check` runs on next.

Preserve `status` across runs — never reset a product the operator already dismissed.

## Step 6 — Report

Short. Total found, the per-bucket counts, how many were new versus already seen, and how many the liability filter dropped.

Then stop. Do not editorialise about which ones look good.

## Hard rules

- Never invent a product, a view count, a sold count or an ad count. Fewer real candidates beats padding.
- Every candidate carries a real, working source URL and an image.
- Every `signal` is an observed number with its unit.
- Do not rank across buckets, score products, or recommend picks.
- Filter only for liability. Nothing else is excluded.
- Never reset a dismissed product back to new.
