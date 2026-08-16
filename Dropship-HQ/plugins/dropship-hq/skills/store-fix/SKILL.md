---
name: store-fix
description: Raise the conversion rate of a live store — find where the funnel actually leaks, rule out the causes that are not the store, fix what's provably broken, then make and judge deliberate conversion changes. Use when the user says "traffic but no sales", "why is nobody buying", "improve conversion", "conversion dropped", "people aren't converting", "fix the store", "my store broke", or the ads are working and the money isn't.
---

# Store Fix

Getting more of the people who land to actually buy.

This is the hardest thing in the pipeline and the skill should be honest about that. Traffic is purchasable; conversion is earned. Most stores that "need CRO" are actually suffering from something that isn't conversion at all — so the order below exists to stop expensive redesigns being aimed at problems the redesign can't fix.

**You cannot upload themes to Shopify.** Any change requiring a theme edit goes back through `/store-build`'s zip loop — you build, the operator uploads. Budget rounds accordingly and bundle theme changes rather than shipping a zip per tweak.

---

## Part 1 — Rule out what isn't the store

Work this order. Do not skip ahead, and do not touch the store until every one of these is cleared.

### 1 · Is the traffic real?

Check geography for the datacentre tells — **Boardman OR, Ashburn VA, Council Bluffs IA, The Dalles OR** are AWS and Google regions, not customers. Supporting signals: no referrer, high desktop share, arrivals at flat regular intervals.

Bot traffic inflates sessions and destroys the conversion rate you're measuring. Fix the measurement before fixing the store.

### 2 · Is the sample big enough to mean anything?

At a 2–3% conversion rate you expect roughly **2 orders per 83 sessions**. Zero orders on 60 sessions is ordinary variance, not a broken store. You need around **500 genuine sessions** before conversion rate carries information at all.

Say this plainly when it applies — it is very often the entire answer, and a redesign at this point is a decision made on noise.

### 3 · Can a customer in this market even check out?

- **Is the Shopify market Active?** Customers in an inactive market browse normally and then fail at checkout. This is the single most common silent blocker
- **Does a shipping rate exist for the market?** An active market with no rate still fails
- Complete a real add-to-cart → checkout in every market being advertised into

`../store-setup/references/shopify-setup.md` §1.2 and §3.2 have the full list of causes.

### 4 · Is anything actually dead?

Run the interaction pass in `references/live-qa.md` against the live URL with cache-busting fetches.

The invisible-failure class matters most here — these pass every automated check:

- Buttons rendering invisible, a link-style button inheriting a filled button's `color`, white on cream
- One null variant lookup killing the size picker, colour picker, price display and quantity tiers at once, **with no console error**
- Quantity tiers promised on the page and absent from Discounts. Verify with a real `/cart/add.js` loop at qty 1, 2 and 3
- A description that saves cleanly in the admin and still serves the old text on the storefront

### 5 · Has something broken since it worked?

The **sync-damage pattern**: a dropshipping app re-syncs and quietly rewrites the product handle, creates a duplicate, archives the original, and overwrites the description — so every link points at the archived copy.

Repair order matters. Find the archived original and the live duplicate; rename the archived one to `<handle>-backup` and **decline** the redirect Shopify offers; set the live product to the original handle and **accept** that redirect; re-crawl every internal link. Backwards leaves a redirect loop. Full procedure in `references/post-launch.md`.

---

## Part 2 — Find the leak

Only once Part 1 is clear. Pull the funnel from Shopify analytics via `/sales-sync`:

```
sessions → product views → added to cart → reached checkout → purchased
```

Convert each step to a percentage and compare against benchmark. **The largest gap versus benchmark is the only thing worth working on.** Everything else is a distraction.

| Step | Healthy | What a gap here means |
|---|---|---|
| Session → product view | most sessions on a one-product store | Landing experience, hero, load speed |
| Product view → ATC | 8–12% | Price, proof, images, objections, the under-ATC strip |
| ATC → checkout | 60–75% | Cart friction, shipping surprise, trust |
| Checkout → purchase | 45–65% | Shipping cost shock, payment options, forced account creation |
| **Overall** | **~3.3% retail average** | |

Cart-to-checkout at 100% on small numbers is evidence the store is **not** the blocker — read it that way rather than celebrating it.

---

## Part 3 — Fix, by leak

### Product view → ATC is low

The most common real leak, and the most work.

- **Under-ATC strip** — the strong/weak PDP divide. Never empty. Shipping, returns, guarantee, payment marks
- **Proof placement** — reviews and social proof above the fold, not buried at the bottom
- **Objections** — the FAQ answers the objections from `/product-deep-dive`, and the page answers the top three before they're asked
- **Images** — the gallery is colourways only; benefit is carried by section images. Grain reads as fake
- **Price and offer** — quantity tiers visible in the buy box, and matching what Discounts actually applies
- **Claims** — check both directions. Unbackable claims are a legal problem, and **over-hedging is a conversion problem**. Eleven individually-true caveats can argue against the product. See `../store-build/references/claim-calibration.md`
- **Trust** — 19% of abandonment is "didn't trust the site." Visual glitches read as evidence the site is hacked. `../store-build/references/trust-compliance.md`

### ATC → checkout is low

Shipping cost appearing for the first time at checkout is the classic killer. Put it in the under-ATC strip. Cart drawer must show tier pricing correctly. Remove every step that isn't necessary.

### Checkout → purchase is low

Forced account creation, missing payment methods, a delivery estimate that only appears at the end, no trust marks. `/store-setup` owns the settings; this is where you notice they're wrong.

### Session → product view is low

Load speed, hero clarity, and whether the ad's promise matches the page's headline. A mismatch between ad creative and landing page is a conversion problem that looks like a store problem — check `/ads-run`'s copy against the page.

---

## Part 4 — Judging a change honestly

**At dropshipping test volumes you cannot run a statistically valid A/B test.** Pretending otherwise produces confident conclusions from noise. So:

1. Fix everything provably broken first — that's free and needs no measurement
2. Then make **one bundled set** of changes aimed at the single biggest leak
3. Give it enough sessions to mean something before reading it
4. Only act on a large directional move. A conversion rate wobbling from 1.8% to 2.1% on 300 sessions has told you nothing
5. Write what you changed and what happened to `MEMORY.md`. Across products, that record becomes the only real evidence you have

If two rounds aimed at the biggest leak move nothing, the honest conclusion is often that the **product or the offer** is the problem, not the page. Say so — `config/thresholds.md` § Kill the product covers when that's the call.

---

## Hard rules

- Never skip Part 1. A redesign aimed at bot traffic or a 60-session sample is wasted work.
- Never conclude anything from fewer than ~500 genuine sessions.
- Work the largest gap versus benchmark. Nothing else.
- Verify every repair against the storefront with a cache-busting fetch.
- Never delete a product — archive it.
- Theme changes go through `/store-build`'s zip loop. Bundle them.
- Report what you tested and what you changed, not that it works.
