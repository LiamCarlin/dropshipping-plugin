---
name: brand-kit
description: Produce three thorough, genuinely different brand directions for a product — each with its own names, palette, type, voice, positioning and logo prompt — as a visual comparison board for the operator to choose from, then write the chosen package to memory for every downstream skill to read. Use when the user says "build the brand", "name this store", "what should I call this", "define the brand", "make a brand kit", "brand this product", or names a look they want like "make it feel like Glossier".
---

# Brand Kit

Three complete brand directions. The operator picks one by looking at them.

Branding is the most taste-driven decision in the pipeline and the one where a single generated answer is least likely to land. So this produces three, and each one has to be **thorough enough to actually judge** — not a mood board, not three adjectives and a colour. If a direction can't be evaluated without more work, it isn't finished.

Run after `/product-deep-dive`. Its positioning and audience work is the input.

## Step 1 — Ground the directions

Read the product record: what it is, who buys it, the angles, the price and tiers from `/product-source`, and the competitor teardown.

Ask the operator for a reference brand if they have one. If they don't, don't stall — `config/operator.md` gives the standing reference set (**SKIMS, Glossier, Rhode**: bright white and cream grounds, diffused natural light, generous negative space, editorial not e-commerce, sans-serif wordmark with generous letter-spacing, colour from product photography and never from UI). Use it as the centre of gravity and vary around it.

## Step 2 — Build three directions

They must be **genuinely different**, not three shades of one idea. A useful spread:

- **A — the reference, played straight.** The operator's stated aesthetic executed well
- **B — more premium, more restrained.** Quieter, more editorial, higher perceived price
- **C — bolder, more direct-response.** More contrast, more urgency, more obviously selling

Adjust the spread to the product. A category where everyone looks the same is a reason for one direction to look nothing like them.

### What every direction must contain

Thorough means all of this, for each of the three:

| Element | Specifics |
|---|---|
| **Names** | 4–6 candidates for this direction. Pronounceable on first read, spellable after hearing once, no awkward letter collisions when joined into a domain. Do **not** check domain availability — the operator handles that |
| **Positioning line** | One sentence. What this is and who it's for |
| **Palette** | Ground, ink, accent, and one line on where colour is allowed to come from. Real hex values |
| **Type pairing** | Display and body by name, with weights, letter-spacing and a size scale |
| **Wordmark direction** | Typeface class, weight, spacing, lockup |
| **Voice** | Three rules, a banned-word list, and a **40-word sample of the brand actually talking** — the brand speaking, not a description of how it speaks |
| **Announcement bar** | The three rotating lines, per `../store-build/references/copy-system.md` |
| **Guarantee** | The four-part wording, promising only what the operator can honour |
| **Claim tier** | Which rung of `../store-build/references/claim-calibration.md`. Default is the middle tier led without a caveat, per `config/operator.md` |
| **Hero headline + sub** | Written, not described. This is the fastest way to tell if a direction works |
| **Logo image prompt** | See Step 3 |
| **What this direction is not** | One line naming what it deliberately rejects. Forces the three apart |

Use `../store-build/references/design-system.md` for the reference-to-tokens method — it has the procedure and three worked examples.

## Step 3 — Write a logo prompt for each direction

Every direction carries a **draft image prompt for its logo**, written in the same shape `/image-bank` consumes: a system-prompt block describing the brand, then the image prompt describing the mark itself.

Don't generate the logo here. Write the prompt, save it, and `/image-bank` pulls it and generates the logo alongside the rest of the set. Specify wordmark versus symbol, weight, spacing, the ground it sits on, and what it must never look like.

## Step 4 — Show all three

Write `media/<product>/brand-directions.html` — a visual comparison board rendering all three side by side: palette swatches, type specimens set in the real typefaces, the hero headline as it would appear, voice sample, names. Something to look at, not read.

Deliver it with `SendUserFile`, then persist it with `create_artifact` so the operator can reopen it later.

Also present a compact text summary in chat.

## Step 5 — Take the pick

Ask one question: **which direction**, and which name from it.

The operator may mix — the name from A, the palette from B. Take that without argument and assemble the hybrid.

## Step 6 — Save to memory

Per `config/state.md`, write the chosen package to:

- `data/stores/<store>/brand.json` — the structured tokens every skill reads
- `media/<product>/MEMORY.md` — append the **Brand** section: chosen direction and why, the name, the tokens, the voice sample, the claim tier, and the **logo image prompt verbatim** so `/image-bank` can pull it without re-deriving it

Keep the two rejected directions in `brand.json` under `rejected[]`. A direction that lost today is often the right answer for the next product.

## Hard rules

- Three directions, every one thorough enough to judge without further work.
- Never check domain availability. Not this skill's job.
- The voice sample is the brand talking, not a description of it.
- Write the hero headline. Do not describe it.
- Every direction carries a logo prompt. Never generate the logo here.
- Colour comes from product photography, not UI chrome.
- Do not hedge the differentiator into meaninglessness — over-hedging is a documented failure mode, see `claim-calibration.md`.
- Ask exactly one question: which direction.
