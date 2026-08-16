---
name: product-check
description: Run deep parallel demand research on a batch of shortlisted products — Google Trends, TikTok signal, Meta Ad Library, Pinterest, Amazon and competitor stores — score each against a five-factor rubric, and write the results into Dropship HQ. Use when the user says "check these products", "run the research", "validate these", "is this a good product", "check this on Google Trends", "research my shortlist", or pastes a list of products selected from the Product Hunt page.
---

# Product Check

The research pass on a shortlist. The operator has scrolled the Product Hunt page, saved a handful, and now wants to know which ones hold up.

**Always runs at full depth.** There is no quick mode. Picking the wrong product costs weeks and real ad spend — a few extra minutes of research is the cheapest money in this entire pipeline.

**Runs on a batch.** The dashboard generates one prompt containing every product the operator selected, so a run normally covers 3–10 products at once, not one.

## Arguments

- `--products <id,id,id>` — HQ hunt IDs, the normal path from the dashboard
- A pasted list of names or URLs also works
- A single product link or name also works

## Step 1 — Resolve the products

For each item in the batch, build a product object:

```jsonc
{ "productName", "description", "category", "priceObserved", "imageUrl", "sourceUrl", "sourcePlatform" }
```

If it came from the hunt page, most of this is already in `data/hunt/index.json` — read it rather than re-fetching. For anything given as a bare URL, `WebFetch` it; if the marketplace blocks fetching, fall back to `WebSearch` on the product name.

Confirm the resolved list back to the operator in one short block before starting — a bad parse is cheap to catch now and expensive later.

## Step 2 — Research each product

For every product in the batch, spawn **six agents in parallel** via the Agent tool. Do not use the Workflow tool — it needs per-session opt-in and will silently fail without it.

Batch sensibly: with 6 products that's 36 agents. Run product by product, six at a time, rather than launching all of them at once.

| Agent | Question it answers |
|---|---|
| Google Trends | Is search interest rising, flat or dying? Over 12 months and 5 years. Seasonality shape |
| TikTok signal | Is it in short-form video now? View counts, posting velocity, whether the product is the subject |
| Meta Ad Library | How many advertisers, how long have they run, are they scaling or stopping |
| Pinterest Trends | Saves and search direction — a good early indicator for home, beauty and apparel |
| Amazon validation | Price band, review volume and velocity, ratings, who already owns the category |
| Competitor stores | Who is dropshipping this already, at what price, how good is their store |

Every agent returns the same six fields so the dashboard renders one card type:

```jsonc
{ "label", "status": "completed|partial|unavailable",
  "summary", "keyDataPoints": [], "score": 0-10, "sourceLinks": [] }
```

`"unavailable"` is a real and honest answer. A product is never penalised for a data-access gap — the gap gets named in the narrative instead.

## Step 3 — Score

One synthesis agent per product, scoring the five factors:

1. **Trending & Validated**
2. **Novel or Recombined Angle**
3. **Solves a Real Pain Point**
4. **Wow Factor**
5. **Margin Potential**

Each `{factor, score 0-10, rationale}`. Then a weighted `overallScore` 0–100 — a considered weighting, not a blind average — plus `redFlags[]` and one of four verdicts: **Strong Candidate**, **Worth Testing**, **Weak Candidate**, **Avoid**.

Red flags to check every time: licensed IP, ingestibles, already at mass retail, sexual content, undifferentiated commodity, oversaturated niche, and anything caught by `../product-hunt/references/liability-exclusions.md`.

Score and verdict are input to the operator's decision, not a substitute for it.

## Step 4 — Write to HQ

Per `config/state.md`, for each product:

- Write the full record to `data/watchlist/<slug>-<YYYY-MM-DD>.json`. Get the date from `Bash date`, never guess it
- Set `status: "checked"` on its entry in `data/hunt/index.json`, carrying `overallScore` and `verdict` onto that entry so the hunt page shows them inline
- Flatten every `sourceLinks` into a deduped `sourcesConsulted`

On a re-run of the same product, reuse the same `id` so it overwrites in place rather than duplicating. Use a stable `productKey` separate from `id` so history survives re-analysis.

## Step 5 — Report

A comparison table across the batch: product, score, verdict, and the single most decision-relevant finding for each. Sorted by score.

Then stop. Do not pick one — that's the operator's call. Once they've chosen, `/product-deep-dive` is the next skill.

## Hard rules

- Never invent a number. `"unavailable"` beats a plausible guess.
- Never use the Workflow tool. Plain subagents only.
- Always full depth. No quick mode.
- Get today's date from `Bash date`.
- Never recommend a single winner out of the batch.
