---
name: product-source
description: Find every viable supplier for a chosen product plus close variants, vet them against sold-count, stock, shipping and rating, research the competitor price band, set the retail price and quantity tiers, and present the candidates as a dashboard of listings for the operator to pick one. Use when the user says "source this product", "find a supplier", "find me listings", "where can I get this", "price this product", "check the margins on this", or has picked a product and needs a supplier.
---

# Product Source

Two outputs: **a set of real supplier listings to choose from**, and **the price this product will sell at**.

The division of labour is deliberate. Every analytical decision here is yours to make — which suppliers are viable, what the market price band is, what the retail price and tiers should be, what the margins look like. The operator makes exactly one decision: **which listing to go with.** They make it by clicking, from a dashboard of real links.

DSers import does **not** happen here. That's `/store-setup`, at the point the store actually exists.

## Arguments

- `--product <id>` — HQ watchlist or deep-dive ID
- A product name or URL also works

## Step 1 — Understand what's being sourced

Read the product record. If `/product-deep-dive` ran, its supplier landscape and pricing sections are the starting point — don't redo that work, extend it.

Identify the product precisely enough to search well: what it actually is, the category, the variants that matter (colours, sizes, capacities), and the specs that are non-negotiable versus nice to have.

## Step 2 — Search wide

Do not stop at the first good listing. Find:

- **The same product across multiple suppliers** — AliExpress primarily, plus Alibaba, CJDropshipping, Temu and any supplier the deep dive surfaced
- **Close variants** — the same product at a different quality tier, with an extra feature, in a different material or finish. These are often the better sell
- **Adjacent versions** — what a supplier offers alongside it. Sometimes the bundle is the product

Aim for 8–15 real listings before filtering. Breadth here is cheap and it's the only chance to catch a better version.

## Step 3 — Vet against the gates

Thresholds live in `config/thresholds.md` § Sourcing gates. For every listing:

| Check | Gate |
|---|---|
| Units sold | Prefer 1,000+. Never under 300 |
| Stock | Real, in stock now, enough of it |
| Ship time | Under 2 weeks, prefer under 1. This is the number that generates refunds |
| Seller rating | 95%+ positive |
| Variant coverage | Every colour and size intended for sale actually exists on this listing |
| Image quality | Usable product images at real resolution — a listing with only tiny images costs a whole photoshoot |

Drop anything that fails hard. Keep anything marginal and say why it's marginal — a listing with a 10-day ship time and excellent everything else is the operator's call, not a silent cut.

## Step 4 — Verify the claims

For the strongest candidates, mine the listing per `../store-build/references/source-verification.md`: the spec table verbatim, then the title and category, then **the reviews** — reviews are where contradictions live.

Produce a CONFIRMED / CONTRADICTED / NOT FOUND verdict per claim. Anything CONTRADICTED cannot appear on the store. This list carries forward to `/store-build`.

## Step 5 — Set the price

**Your decision, not the operator's.** Do the work:

1. **Research the real band.** What are competitors actually charging for this product right now? Not MSRP — the price on the page today, including their bundle and tier structure
2. **Set the retail price.** Land it deliberately against that band and say why
3. **Build the quantity tiers.** Per `config/operator.md` the operator prices low and pairs it with tiers rather than raising the single-unit price — e.g. $29, 2 for $52, 3 for $72. Model the tiers, don't just price the single unit
4. **Run the margin math** with `../ads-run/scripts/breakeven.py` for every candidate listing:

```
contribution    = price − COGS − shipping − fees
break-even CPA  = contribution
break-even ROAS = price ÷ contribution
```

If break-even CPA lands under ~$20, say plainly that paid acquisition on this will be very hard. That's a real finding, not a hedge. 3× markup is the floor.

## Step 6 — Build the supplier dashboard

Write `data/products/<id>/suppliers.json` per `config/state.md`. Each candidate:

```jsonc
{
  "rank", "supplier", "platform", "listingUrl", "imageUrl",
  "unitCost", "shippingCost", "shipDays", "unitsSold", "sellerRating",
  "variantsCovered", "gatesPassed": [], "gatesFailed": [],
  "contribution", "breakEvenCPA", "breakEvenROAS", "markup",
  "note"        // one line: why this one is here, what's good, what's marginal
}
```

Plus the pricing decision at the top level: retail price, tier structure, the competitor band it was set against, and the reasoning.

The HQ Sourcing page renders this as a card grid — image, key numbers, gate badges, and a link straight through to the live listing so the operator can look at the real thing before choosing.

## Step 7 — Take the pick

Present the shortlist in chat as well as the dashboard: a compact table, best candidates first, one line each on why.

Then ask for one thing only — **which listing.** Nothing else.

When the operator picks, write it to the product record: chosen supplier, unit cost, shipping, ship days, listing URL, retail price, tiers, and the full `economics` block per `config/state.md`. Set `stage` to sourcing complete and append to `history[]`.

That `economics` block is what every downstream ads decision reads. It is the reason `/ads-optimize` never has to ask for COGS again.

## Step 8 — Hand off

Name what's next and what carries forward: the chosen listing and the CONTRADICTED claims list go to `/store-setup` for the DSers import, and to `/store-build` so nothing unverifiable reaches the page.

## Hard rules

- Never present fewer than 3 candidates unless fewer than 3 genuinely clear the gates. Say so if that happens.
- Every listing carries a real, working URL the operator can open.
- Never guess a unit cost or ship time. Read them off the listing.
- Set the price yourself, and show the competitor band it was set against.
- Never let a CONTRADICTED claim through.
- Do not import to DSers here.
- Ask the operator exactly one question: which listing.
