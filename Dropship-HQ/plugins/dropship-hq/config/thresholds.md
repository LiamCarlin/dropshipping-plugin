# Shared thresholds

Every skill in this plugin reads these numbers from here. Do not duplicate them into a skill body — if a number needs to change, it changes once, here.

Lifted from `ads-run/scripts/breakeven.py` and `ads-optimize/references/decision-rules.md`, which are the tested source of truth.

---

## Unit economics

```
fees            = price × 2.9% + $0.30        # Shopify Payments US default
contribution    = price − COGS − shipping − fees
break-even CPA  = contribution
margin %        = contribution ÷ price
break-even ROAS = price ÷ contribution
target ROAS     = 2.0×                        # default
target CPA      = AOV ÷ target ROAS           # AOV defaults to price
cost cap value  = target CPA
```

Refuse to proceed if contribution ≤ 0. If a discount code runs in the ads, compute at the **discounted** price and use those as the live thresholds.

## Decision thresholds

```
don't touch below spend    = min(150, BE_CPA × 5)      # note: min
kill if CPA above BE_CPA   past spend max(200, BE_CPA × 7)   # note: max
scale if CPA below target  past spend max(150, BE_CPA × 5)   # note: max
```

The asymmetry is deliberate — the don't-touch floor is a `min`, the kill and scale floors are `max`.

## Spend gates

| Spend | Conclusion |
|---|---|
| < 3× BE CPA | Nothing. Do not touch. |
| 3–5× BE CPA | Directional only. Kill only on catastrophic CTR (<0.5%). |
| 5–7× BE CPA | Real signal. Scale decisions valid here. |
| > 7× BE CPA | Conclusive. Kill anything above break-even. |

Rule of thumb: **don't touch under $150 spend; kill above break-even past $200.**

## Per-ad decisions

| Spend | CPA | CTR | Action |
|---|---|---|---|
| < 5× BE | any | > 1% | Wait |
| < 5× BE | any | < 0.5% | Kill — hook is dead |
| ≥ 5× BE | > BE CPA | any | Kill, replace creative |
| ≥ 5× BE | BE→target | any | Hold — profitable, not scalable |
| ≥ 5× BE | < target CPA | any | Graduate to Scale |
| ≥ 7× BE | no purchases | > 2% | Kill ad, audit landing page |

## Benchmarks

| Metric | Healthy | Acceptable | Problem |
|---|---|---|---|
| CTR (link) | > 2.5% | 1–2% | < 1% after 2–3 days |
| CPC (link) | < $1.00 | $1.00–2.00 | > $2.00 |
| CPM | $10–40 | seasonal | not worth optimizing |
| Frequency, prospecting | 1.0–2.0 | up to 3 | > 3 |
| Frequency, retargeting 14d | 5–7 | 7–10 | > 10 → cut hard |
| Conversion rate | ~3.3% retail avg | — | far below → landing page |

## Scaling

+20–25% every 2–3 days while CPA holds: `$50 → $62 → $78 → $97 → $121 → $151 → $189`. Never more than ~25% in one move. On breakage, step back to the last working level.

Graduate an ad when it's under target CPA **and** among the top 2–3 spenders in its campaign. Leave the original running.

Retargeting budget is driven by 14-day frequency, not CPA: under 5 raise, 7–10 lower, over 10 cut hard.

## Learning phase

~**50 conversions per ad set per week**.

```
supportable_ad_sets = max(1, floor((daily_budget × 7 ÷ BE_CPA) ÷ 50))
```

**Resets:** budget change >~20%, audience edits, creative change on an existing ad, optimization-event change, attribution change, pause >7 days.
**Does not reset:** toggling individual ads, adding new ads, renaming.

## Default starting budget

```
default daily budget = $50/day
```

**`/ads-run` asks one question: the budget**, defaulting to $50/day. Everything else it used to ask for now comes from HQ:

| Was asked | Now read from |
|---|---|
| Creative folder | `media/<product>/ads/` |
| Product URL | store record |
| Ad account | `vault.json` |
| Price, COGS, shipping | `economics` — written by `/product-source` |
| Break-even CPA and ROAS | `economics` — computed once, never re-derived |

If a value genuinely isn't in HQ, ask for that one thing rather than falling back to the full intake.

## Campaign blueprint

```
weekly_conv = daily_budget × 7 ÷ BE_CPA
blueprint   = S if weekly_conv < 50 else M if weekly_conv < 150 else L
```

| | Budget | Split |
|---|---|---|
| **S** | under $150/day | prospecting only |
| **M** | $150–500/day | 75% prospecting / 15% retargeting / 10% scale |
| **L** | over $500/day | + retention lane |

**Overrides:** a brand-new store gets **M at most** regardless of budget. L's retention lane requires 1,000+ existing customers. A retargeting lane requires the store to already have traffic.

## Creative

3 minimum · **8–12 ideal** · 15 hard max per ad set. Default mix 4 images + 8 video. Copy: 5 primary texts + 5 headlines (30–60 chars), offer in at least 2.

**Ad-video candidates:** under 20 seconds, product visible in the first 2 seconds, no competitor watermark.

## Transfer caps

`SendUserFile` 28 MB/call · `device_commit_files` 19 MB/file, 95 MB/call, 45 files/call · Meta browser upload ~10 MB. Prep target `--max-mb 9`. **Never zip video.**

## Sourcing gates

Applied by `/product-source` before anything downstream runs:

| Check | Threshold |
|---|---|
| Units sold | high — prefer 1,000+, never under 300 |
| Stock | real, in stock now |
| Shipping time | under 2 weeks, prefer under 1 |
| Seller rating | 95%+ positive |
| Margin | contribution must clear break-even math above with room — target 3× markup minimum |

## Kill the product, not the ad

After ~2 full creative rounds (6–10 distinct creatives, 2 angles each) at proper spend gates with nothing reaching break-even.
