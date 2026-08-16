---
name: store-build
description: Build an entire custom-coded Shopify storefront around one product in a single pass — every page, not just the product page — self-QA it until nothing is broken, ship it as an importable theme zip, then iterate with the operator. Use when the user says "build the store", "build the site", "make the site", "design the PDP", "build the storefront", "make me a theme", "turn this into a store", or has a brand, a product and images and needs the site built.
---

# Store Build

**The whole site in one pass.** Not the product page, not section by section — every template, every page, complete, then handed over as a zip.

Assumes `/store-setup` already made the commerce layer work. If checkout doesn't complete, stop and run that first.

## The iteration budget — read this before building

This store takes roughly **ten rounds** to reach the operator's bar. That's the reality to design around, and the rounds are not the same kind:

| Round | What it's for |
|---|---|
| **1** | Direction. The first build won't land, and the first edit is a **big** change |
| **2–10** | Dead buttons, wrong copy, more features |

**Dead buttons in rounds 2–10 are your failure, not the operator's taste.** They cost a full import cycle each and they are the single largest waste in this process. The Self-QA gate below exists to make sure a bug never reaches the operator. Copy and feature rounds are legitimate; broken-interaction rounds are not.

Per `config/operator.md`: the operator clicks around and checks anything you say is done. Assume every claim gets tested.

## Step 1 — Intake

Everything needed already exists. Read it, don't re-ask:

- `MEMORY.md` — brand direction, tokens, voice, claim tier
- `media/<product>/images/` — the full image bank with placements
- The product record — economics, retail price, quantity tiers, CONTRADICTED claims list

Per `config/operator.md`: Route A, custom theme, no build sheet. The operator uploads and publishes the zip — that part is genuinely theirs, so say it early rather than burning attempts on it.

## Step 2 — Research the category

Pull the converting product pages in this niche. Under-ATC strip contents, page length, section order, what proof they lead with, guarantee framing, how they handle objections. Borrow structure, never brand. Per `config/operator.md`, do this without being asked.

If `/product-deep-dive` ran, its competitor teardown is already here — extend it rather than repeating it.

## Step 3 — Design system

Brand tokens → CSS custom properties. Method and worked examples in `references/design-system.md`.

**Every colour comes from a token.** The invisible-button defect — a link-style button inheriting a filled button's `color`, rendering white on cream — happens when a colour is set outside the system. See `references/custom-theme.md`.

## Step 4 — Prepare images

`scripts/optimize_images.py` over the image bank. Grain is a build failure, not a taste question — read `references/image-pipeline.md` before exporting anything.

Map each image to its planned placement. Gallery is **colourways only**, three per colour, swapping on swatch click. Lifestyle and detail live in page sections.

## Step 5 — Build the entire site

Architecture, file inventory and the five structural patterns are in `references/theme-architecture.md`. Page spine and section order in `references/store-blueprint.md`. Copy in `references/copy-system.md`.

Build **all** of it:

| Template | Notes |
|---|---|
| **Product** | The main event. Buy box first — variants, quantity tiers, ATC, under-ATC strip |
| **Home** | The spine from `store-blueprint.md`. Every path leads to the product |
| Cart / drawer | Tiers must display correctly at every quantity |
| About | Brand story in brand voice |
| Contact | A route that actually reaches the operator |
| FAQ | Built from the objections in the deep dive |
| Shipping & returns | Honest dated delivery, matching `/store-setup`'s configuration |
| Policy pages | Themed. No `[INSERT]` survives |
| 404 | Branded, routes back to the product |
| Collection / list | Must not 404 even on a one-product store — use the `shop-url` snippet that resolves to the product and falls back safely |
| Password | Branded, for pre-launch |

Per `config/operator.md`: **page shorter than your instinct.** Cut sections rather than shortening them. Every section needs a reason to follow the one above it — if two can swap without anyone noticing, one is filler. Six sections that each earn their place beat eleven that half do.

Mobile first, designed at 390px.

## Step 6 — Self-QA gate

**Nothing ships to the operator until every check below passes.** This is the step that buys back rounds 2–10.

**1 · Validate.** `scripts/validate_theme.py` — ten checks, exit 1 on failure. Then `shopify theme check`. The script catches things Theme Check cannot, including the range-step value that 404s an entire template.

**2 · Render.** `scripts/qa_screenshots.mjs` at 390px and 1440px, every template. **Then actually look at the screenshots.** A stale mock produces a confident screenshot of something that doesn't exist.

**3 · Interact.** Click every interactive element on the rendered theme:

- Every button and link — does it *do* something, and is it *visible*? Check computed colour against its background, not just that the element exists
- Variant picker — every option. One null variant lookup can kill the size picker, the colour picker, the price display and the quantity tiers at once, **with no console error**
- Quantity selector at 1, 2 and 3
- Gallery swatch swap
- Cart drawer open, update, remove
- Every nav item, footer link and announcement-bar link

**4 · Crawl.** Every internal link resolves. No 404s, no links to archived products.

**5 · Cart math.** A real `/cart/add.js` loop at quantity 1, 2 and 3, confirming the tier prices the page promises are the prices the cart charges. A tier promised on the page and absent from Discounts is worse than no tier at all.

**6 · Console.** Zero errors on every template.

`references/live-qa.md` and `references/qa-checklist.md` have the full procedures. **Report what you tested, not that it works.**

## Step 7 — Ship the zip

**You cannot upload the theme to Shopify.** The Themes page and theme upload sit behind cross-origin iframes with no reachable file input — this has been tried and it does not work. Do not burn attempts on it.

The loop is fixed and it is the operator's time you are spending:

```
you build → you self-QA → you produce the zip → SendUserFile
  → operator downloads, uploads to Shopify, publishes, looks
  → operator says what to change
  → you rebuild → repeat
```

Every round costs the operator a download, an upload, a publish and a look. **That is the cost the Self-QA gate is protecting.** A round spent on a dead button is a round entirely wasted.

Mechanics:

- `rm` the old archive before zipping — `zip` updates rather than replaces, so deleted files survive into handover and reappear on the operator's store
- Bump `theme_version` every round so the operator can tell versions apart
- **Warn every single time:** re-uploading resets template JSON, and app blocks must be re-added after publish. This is a documented way to lose work between rounds

Hand over with: what changed this round, what you tested, and the ordered list of anything the operator must do.

## Step 8 — Iterate

**Round 1** — expect a large directional change. Ask for it plainly: what's wrong with the direction, not the details. Rebuild fully rather than patching.

**Rounds 2+** — take the feedback, and sort it before acting:

- **Bugs** — fix, then work out why the Self-QA gate missed it and add that check
- **Copy** — rewrite against `references/copy-system.md` and the claim tier
- **Features** — build, then re-run the full gate

Every round re-runs Step 6 in full. A fix that breaks something else is how ten rounds becomes twenty.

## Step 9 — Live QA after publish

Once the operator has published, run `references/live-qa.md` against the real URL. Cache-busting fetches — the tab caches stale CDN responses and will lie to you.

Write the **Store build** section to `MEMORY.md`: what shipped, what changed each round, what's still open.

## Non-negotiables

- The whole site in one pass. Never ship a partial build.
- Never ship a zip that hasn't passed the full Self-QA gate.
- The under-ATC strip is the strong/weak PDP divide — never leave it empty.
- Dated delivery, never durations. Specific dates lift conversion 13–25%.
- Never promise on the page what isn't in the admin.
- Never ship an unverified spec, and never a CONTRADICTED claim.
- Every colour comes from a token.
- Six storefront apps maximum.
- Verify every write against the storefront, never the admin form.
- Report what you tested, not that it works.

## References

| File | What's in it |
|---|---|
| `evidence.md` | The 50-store teardown with named stores |
| `store-blueprint.md` | Page specs, section order, homepage spine |
| `copy-system.md` | Voice rules, banned words, formulas, line bank |
| `design-system.md` | Visual direction → tokens, worked examples |
| `theme-architecture.md` | Build order, file inventory, structural patterns |
| `custom-theme.md` | The ten Liquid defects that actually bite |
| `claim-calibration.md` | The claim tier ladder and the over-hedging trap |
| `regulated-claims.md` | FDA/FTC/DSHEA depth, Meta policy, banned vocabulary |
| `trust-compliance.md` | Abandonment data, 16 CFR 465, trust-badge research |
| `source-verification.md` | Three-pass listing mining, review text mining |
| `image-pipeline.md` | The four causes of grainy images |
| `live-qa.md` | Behaviour QA on the published URL |
| `qa-checklist.md` | ~150 checkboxes across 11 sections |
| `shopify-platform.md` | Basic-plan corrections, app list, DSers failure modes |
| `shopify-admin.md` | Cross-origin iframe constraint, delegation plan |
