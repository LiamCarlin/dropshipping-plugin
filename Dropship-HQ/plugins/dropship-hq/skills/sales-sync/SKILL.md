---
name: sales-sync
description: Read Shopify's Reports tab through the browser and pull revenue, orders, AOV, conversion rate and per-product breakdown into Dropship HQ. Use when the user says "sync my sales", "how many orders", "pull the Shopify numbers", "what's my revenue", "update sales data", or when hq-refresh needs sales figures.
---

# Sales Sync

Shopify has no connector here, so this reads the admin Reports tab through browser automation. It's what makes net profit real instead of a Meta-attributed guess — Meta reports what it thinks it drove, which is not what the bank shows.

## Step 1 — Reach the reports

Open the store's Shopify admin, Analytics → Reports. Techniques and traps in `../shopify-admin/SKILL.md`.

Set the date range explicitly. Never trust an inherited range.

## Step 2 — Pull the numbers

For today, 7d and 30d:

| Report | Fields |
|---|---|
| Sales over time | gross sales, discounts, returns, net sales, total sales |
| Sales by product | units, net sales per product |
| Conversion | sessions, sessions that added to cart, reached checkout, converted |
| Orders | count, AOV |

Prefer the report table over the summary tiles — the tiles round and the rounding compounds.

## Step 3 — Reconcile, with a fixed rule about who is right

Shopify and Meta will not agree on revenue, and that is expected — the pixel takes
time to attribute, and Meta's attribution window claims conversions Shopify has
already recorded differently. **Do not try to reconcile them into one number.**

The rule, and it is not negotiable:

| Number | Source of truth | Why |
|---|---|---|
| **Ad spend** | **Meta** | It's Meta's money meter. Nothing else sees it |
| **Revenue, orders, AOV** | **Shopify** | It's the actual till. Money either arrived or it didn't |
| Meta-attributed revenue | **Ignore for P&L** | Lagging and over-attributed. Not a profit input |

So **true ROAS = Shopify revenue ÷ Meta spend.** That is the real number, and it is
the one the dashboard shows. Never present Meta's reported ROAS as the business's
ROAS.

**The one place Meta's attributed numbers are still useful:** per ad set and per ad,
Meta is the *only* source — Shopify cannot tell you which ad set produced an order.
Use them there as **relative signal** for comparing one ad against another, never as
absolute truth. Ad A outperforming ad B is trustworthy. Ad A's stated ROAS of 3.2
is not.

Compute true net: Shopify net sales − COGS (from `economics`) − shipping cost −
Meta ad spend − fees.

Record both figures with their sources so the gap is visible rather than silently
resolved. A widening gap between Shopify and Meta revenue is itself worth flagging —
it usually means attribution is degrading.

## Step 4 — Write to HQ

Write into the product and store records and into today's snapshot per `config/state.md`, with an explicit `as_of` timestamp. Stale data must announce itself.

## Step 5 — Report

Revenue, orders, AOV, conversion rate, and true net profit per product. Flag any product whose true net is negative even where ROAS looks acceptable — that's the gap COGS hides.

## Hard rules

- Read the report table, not the rounded summary tiles.
- Set the date range explicitly every time.
- **Shopify is truth for revenue. Meta is truth for spend. Meta's revenue is ignored for P&L.**
- True ROAS is Shopify revenue ÷ Meta spend. Never surface Meta's ROAS as the business's ROAS.
- Meta's per-ad numbers are relative signal only — fine for ranking ads, not for stating profit.
- Always stamp `as_of`. Never present stale numbers as current.
