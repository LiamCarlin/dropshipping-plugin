# Design System From a Stated Direction

The operator's direction drives every value here. This file is a method for translating words like "premium and minimal" or "loud and fun" into tokens — not a house style.

## Step 1: Read the product images before choosing anything

Open every image. Extract:

- **A dominant and an accent colour from the product itself.** Product-derived accents always look intentional; invented ones look arbitrary. If the product has a coloured trim, cable, stitch, or logo, that's the accent.
- **The photography's temperature and contrast.** Bright even studio light suggests a light, airy chrome. Moody low-key shots support dark sections.
- **What's missing.** No in-scale shot, no detail macro, inconsistent aspect ratios, visible watermarks — flag these to the operator rather than designing around the gap.

## Step 2: Fill the token block

Fill every value from the stated direction. Do not carry values over from a previous build.

```css
:root {
  /* Colour — 3 max: ground, ink, one accent */
  --color-bg:      /* near-white or a warm tint; dark grounds only when the direction demands it */
  --color-ink:     /* near-black beats pure black in almost every direction */
  --color-accent:  /* pulled from the product */
  --color-surface: /* secondary ground for alternating bands */
  --color-muted:   /* secondary text */
  --color-line:    /* hairline borders, usually ink at ~10% */

  /* Type */
  --font-body:     /* system stack unless the direction needs a specific voice */
  --track-tight:   /* heading letter-spacing; negative for large sans */
  --track-eyebrow: /* positive for uppercase labels */

  /* Shape */
  --radius-s / --radius-m / --radius-l / --radius-pill;

  /* Rhythm */
  --page-max:  /* 1100–1400px */
  --page-pad:  /* clamp() so it breathes on mobile */
  --ease:      /* one easing curve, used everywhere */
}
```

## Step 3: Apply the rules that hold everywhere

A few things are near-universal across successful storefronts regardless of aesthetic:

**Let the photography supply the colour.** Stores that keep chrome to a neutral ground plus one accent look more expensive than stores that colour everything. When the product is photogenic, near-zero chrome colour is a strong default.

**Sans-serif headings.** This holds even for vintage, craft, and romantic brands. A serif can appear as an accent, but leading with one reads dated in most categories.

**Type scale with `clamp()`.** One fluid scale from mobile to desktop beats breakpoint-hopping, and large headings need negative letter-spacing to avoid looking loose.

**Buttons: pick one shape and never deviate.** Pill or slightly-rounded rectangle, consistent across every button on the site. Mixed button shapes are the fastest way to look templated.

**Generous vertical rhythm.** Section padding scaling roughly `clamp(3.5rem, 9vw, 7rem)` reads considered. Cramped sections read cheap.

**One accent, used sparingly.** Icons, links, small badges. An accent on large surfaces stops being an accent.

## Step 4: Fonts and the speed tradeoff

Shopify serves a curated font library free on every plan; you cannot upload a custom font through the picker on any plan. A `.woff2` in Settings → Files plus an `@font-face` in the Custom CSS box works, since URLs must be on `cdn.shopify.com`.

Every webfont is a download, and speed is conversion. If you spend one, spend it on headings and keep body text on the system stack. A pure system stack renders as SF Pro on iPhones — which is where most paid traffic lands, and which reads as premium for free.

## Direction → tokens, worked examples

These illustrate the translation. Don't reuse them; derive fresh each time.

**"Minimal, premium, like Apple crossed with Lululemon"** → white ground, near-black ink, single accent lifted from the product, system font stack, tight negative tracking on huge headings, pill buttons, full-bleed dark sections for drama, very generous spacing.

**"Warm, handmade, small-batch"** → cream ground, warm dark-brown ink, muted earth accent, humanist sans headings, softly rounded rectangles, tighter rhythm, texture and process photography.

**"Loud, fun, gen-Z DTC"** → saturated ground, high-contrast ink, two accents used at full strength, heavy grotesque headings at large sizes, hard-edged or fully-pill buttons, tighter sections, energetic UGC.

The pipeline doesn't change. Only the tokens do.

## Sanity check before building sections

- Does the accent actually appear in the product photography?
- Is body text at least 4.5:1 against its ground, and muted text still readable?
- Does the largest heading survive a 390px viewport without awkward breaks?
- Is there exactly one button shape and one easing curve?
- Would a stranger describe the result using the operator's own words?
