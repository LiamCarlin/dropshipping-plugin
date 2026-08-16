# Decision rules

Everything is measured against **break-even CPA**. Compute it before reading a
single metric.

```
break-even CPA = price − COGS − shipping − payment fees
target CPA     = AOV ÷ target ROAS
```

If the ads carry a discount code, use the **discounted** price. That is what people
actually pay, and using list price makes every threshold too generous.

## Spend gates — the thing people get wrong

An ad's numbers mean nothing until it has spent enough for them to mean something.
At a $30 break-even CPA, an ad that has spent $40 with zero sales is entirely within
normal variance.

| Spend so far | What you may conclude |
|---|---|
| < 3× break-even CPA | Nothing. Do not touch it. |
| 3–5× break-even CPA | Directional only. Kill only on a catastrophic CTR (<0.5%). |
| 5–7× break-even CPA | Real signal. Scale decisions become valid here. |
| > 7× break-even CPA | Conclusive. Kill anything above break-even. |

Rules of thumb at typical margins: **don't touch under $150 spend; kill above
break-even past $200.**

## Per-ad decision table

| Spend | CPA | CTR | Action |
|---|---|---|---|
| < 5× BE CPA | any | > 1% | **Wait** |
| < 5× BE CPA | any | < 0.5% | **Kill** — hook is dead, don't fund it further |
| ≥ 5× BE CPA | > BE CPA | any | **Kill**, replace creative |
| ≥ 5× BE CPA | BE to target | any | **Hold** — profitable, not scalable |
| ≥ 5× BE CPA | < target CPA | any | **Graduate** to Scale |
| ≥ 7× BE CPA | no purchases | > 2% | **Kill the ad, audit the landing page** — traffic is fine, conversion isn't |

## Benchmarks

| Metric | Healthy | Acceptable | Problem |
|---|---|---|---|
| CTR (link) | > 2.5% | 1–2% | < 1% after 2–3 days |
| CPC (link) | < $1.00 | $1.00–2.00 | > $2.00, hard ceiling ~$1.50 US |
| CPM | $10–40 | varies by season | mostly outside your control — don't optimize for it |
| Frequency, prospecting | ~1.0–2.0 | up to 3 | > 3 means you're re-serving the same people |
| Frequency, retargeting 14d | 5–7 | 7–10 | > 10, cut budget |
| Conversion rate (retail avg) | ~3.3% | — | far below → landing page problem |

CTR reads the **hook**. CPC reads **creative-to-audience fit**. CPA reads the
**business**. Only the last one pays rent.

## Scaling

**Vertical — raise the budget**

+20–25% every 2–3 days while CPA holds:

```
$50 → $62 → $78 → $97 → $121 → $151 → $189 ...
```

Anything faster resets the learning phase. If performance breaks, **step back to the
last working level** — don't kill the campaign.

**Horizontal — duplicate the winner**

Graduate when an ad is (a) under target CPA and (b) among the top 2–3 spenders in
its campaign.

1. Hard **Duplicate** → Scale campaign / scale ad set
2. **Leave the original live** in prospecting
3. Blueprint L: also duplicate into interest ad sets

Why graduate at all: without it, the top 2–3 ads absorb all CBO spend, new creative
never gets a chance to prove itself, and raising the campaign budget gives no
guarantee the money lands on the ad you actually want to scale.

**Cost caps — $1,000/day and up**

Group proven ads by similar AOV. Cap = `AOV ÷ target ROAS`. Budget deliberately
high; the cap self-throttles. Set it at the true target or a dollar under — never at
a wish. A cap set too low simply won't deliver.

## Learning phase

Roughly **50 conversions per ad set per week** to exit and stabilize.

**Resets it:** budget changes over ~20%, audience edits, creative changes on an
existing ad, optimization event changes, attribution changes, pausing more than
~7 days.

**Doesn't:** turning individual ads on/off within an ad set, **adding new ads**,
renaming things.

`Learning limited` on everything means budget is spread too thin. Consolidate ad
sets — don't add more.

## Attribution reality

Meta under-reports conversions. Cross-check every session:

1. Meta reported purchases vs. **Shopify orders**, same window.
2. If Shopify is materially higher, Meta's CPA is overstated and ROAS understated.
3. Use Shopify for **absolute truth**, Meta for **relative comparison between ads** —
   the under-reporting is roughly uniform across ads in an account, so the ranking
   stays valid even when the levels don't.

Do not kill a marginal ad on Meta's numbers alone if Shopify shows the account is
profitable overall.

## When to kill the product, not the ad

After roughly **2 full creative rounds** (about 6–10 distinct creatives, 2 angles
each) at proper spend gates with no ad reaching break-even, the problem is usually
not the creative:

- Product doesn't solve a real problem — pure wow-factor, no repeat need
- Price/margin can't support paid acquisition in this category
- Category CPMs too competitive for the margin available
- Landing page converts far below ~2%
- **The creative was never actually about the product you sell.** Check this before
  blaming the market — a folder of UGC for an adjacent product will fail every test
  and tell you nothing about demand.

Never be emotionally attached to a product. Move on and keep the learnings.
