---
name: image-bank
description: Build a product's full image set in three gated phases — three test images to confirm brand alignment, then a diverse ~50-shot plan shaped by that feedback and reviewed before it runs, then parallel generation across multiple ChatGPT threads. Use when the user says "make the images", "generate the image bank", "create the creative images", "I need product images", "make the image guide", "start the image generation", or has a chosen brand and needs visuals before the store gets built.
---

# Image Bank

Every image the store, the ads and the social grid will use. Runs in three phases with an operator gate between each — because a fifty-image run that's subtly off-brand wastes hours, and the cheapest moment to catch that is at image three.

Run after `/brand-kit`. Read `media/<product>/MEMORY.md` first — the brand tokens, voice, and the **logo image prompt** are already there. Do not re-derive them.

---

## Phase 1 — Three test images

**Purpose: confirm brand alignment before writing fifty prompts.**

Write the **brand system prompt** — the block that will be identical across every image in the set. Aesthetic, palette, lighting quality, grain, depth of field, negative space, mood, and what this brand never looks like. This block is the entire mechanism for a coherent set; get it right here and the other 49 inherit it.

Pick the three shots that most reveal whether the brand is landing. They must be different *kinds* of image, not three angles of one:

1. **Product on the brand ground** — the hero. Tests palette, lighting and surface
2. **A person using the product** — tests casting, styling, setting and whether the brand reads human
3. **Lifestyle or context** — the product in the world it belongs to. Tests whether the brand has a point of view

Generate all three, save to `media/<product>/images/test/`, and show them.

Then stop and ask: **do these feel like the brand?** Invite specific reactions — too warm, too clinical, wrong person, wrong surface, too much negative space.

## Phase 2 — The plan

**Only after the test images are approved.** Fold every comment into a revised brand system prompt before writing a single shot prompt. If the operator said the lighting was too hard, that changes the shared block, not one entry.

Write `media/<product>/images/PLAN.md`. Every entry has exactly this shape:

```markdown
## 07 — In-scale, held in hand
**Placement:** PDP section 2, left of the benefit copy

**System prompt**
[The revised brand block. Byte-identical in every entry.]

**Image prompt**
[This shot only — subject, framing, angle, lighting direction, background,
what's in frame, aspect ratio.]
```

### Variety is the requirement

The failure mode is fifty near-duplicates of the three approved shots. Actively fight it. The set must read like a real brand's full library, and it must cover the whole page — per `config/operator.md`, a sparse page reads as unfinished, but images that are merely present read as a glossary. **Every entry names its placement.**

Minimum coverage, roughly 50 total:

| Group | Count | Notes |
|---|---|---|
| Product alone | 6–8 | On-white, on brand ground, three-quarter, back, macro detail, texture, mechanism/closure |
| Colourways | 3 per colour | Identical framing so the gallery swap reads clean. Gallery is colourways **only** |
| Scale | 3–4 | In hand, worn, beside a known object |
| **People using the product** | **10–12** | **The largest group.** Different people, ages, body types, skin tones. Different rooms, times of day, wardrobes. Some full-frame, some product-focused with the person partial. This is what makes it feel real |
| Lifestyle / context | 6–8 | The product's world. Flat lays, in-situ, the moment before and after use |
| Utility | 5–6 | Sizing guide, what's-in-the-box, how-it-works steps, comparison, care |
| Store furniture | 6–8 | Hero banner (wide crop), section headers, announcement background, footer texture, about-page image |
| Social | 4–6 | Square grid tiles, 9:16 story frames, testimonial backgrounds |
| Logo | 1–2 | Pulled verbatim from `MEMORY.md`. Do not rewrite it |

Hard variety rules:
- No two people shots share the same model, setting **and** framing
- Vary aspect ratios by placement — wide for banners, square for grid, 9:16 for story, 4:5 for PDP
- At least three distinct lighting setups across the set, all within the brand's range
- No shot type exceeds 20% of the total

Then **stop and show the plan.** The operator reads fifty prompts, cuts what they don't want, and names anything missing. Cheaper than regenerating.

## Phase 3 — Generate

**Only after the plan is approved.**

**Logo first.** It appears in the store header and inside other images, and it's the asset most likely to need a retry. Generate it, show it, confirm it, then continue.

**Run in parallel.** Open several Chrome tabs, each on its own ChatGPT thread — or separate accounts if the operator has them. Round-robin the queue across tabs. Threads drift over a long session, so re-paste the full system prompt with every image rather than relying on thread context.

Save each result to `media/<product>/images/<NN>-<slug>.png`.

**Checkpoint after every single image.** Write `STATUS.json` with per-entry state (`pending` / `done` / `failed` / `skipped`) and the tab it ran on. On re-run, read it and resume from the first unfinished entry. Never restart a completed set.

**On a rate cap:** report how many landed, which entry is next, and roughly how long to wait. Do not spin. Fall back to **Gemini 2.5 Flash Image** for volume shots — section headers, textures, backgrounds — while keeping hero, product, people and logo on ChatGPT where quality carries. The Gemini path is documented in `../creative-video/references/veo-prompting.md`.

## Phase 4 — Verify and hand off

Look at the output as a set, not as files. Check it reads as one brand — consistent ground, lighting and grain. Flag anything that drifted.

Run `../store-build/scripts/optimize_images.py` over the folder. Grain is a build failure, not a taste question — see `../store-build/references/image-pipeline.md`.

Report: how many landed, which slots are empty and why, which drifted and should be regenerated.

Write to HQ per `config/state.md` — append each image to `creative[]` with `kind: "image"`, `source: "generated"`, `aiGenerated: true`, and its placement. Append the **Images** section to `MEMORY.md`: the final brand system prompt verbatim, what the test round changed, and what got cut from the plan.

## Hard rules

- Never skip a gate. Three test images before the plan; plan approved before generation.
- The system prompt is byte-identical across every entry. That is the whole mechanism.
- Re-paste the system prompt on every image. Never trust thread context.
- Checkpoint after every image.
- People shots are the largest group and must be genuinely varied.
- Every entry names its placement.
- Pull the logo prompt verbatim from `MEMORY.md`.
- Never fabricate an image that didn't generate. A missing slot stays missing and gets reported.
- No image implying a health, medical or body-transformation claim the operator can't back — see `../store-build/references/regulated-claims.md`.
