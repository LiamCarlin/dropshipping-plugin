# Operator profile — Liam (Aurélle, and brands after it)

Standing preferences, learned from a full build. Treat these as defaults, not
rules — confirm anything that would cost real money — but **stop re-asking
questions this file already answers.**

---

## Access and build path

**Always Route A + custom theme.** He hands over a store URL and expects you to
drive the admin. He does not want a build sheet. Don't offer routes B or C
unless he's on a machine you can't reach.

He *will* do the one thing you genuinely can't: **uploading and publishing the
theme zip.** Say so early and plainly rather than burning attempts on it.

---

## Aesthetic

The reference set is **SKIMS, Glossier, Rhode**. Concretely:

- Bright white and cream grounds, diffused natural light, lots of negative space
- Editorial not e-commerce — it should read as a brand that also sells, not a
  store that also has a logo
- Sans-serif wordmark, generous letter-spacing, restrained chrome
- Colour comes from product photography, never from UI

He uses the words *clean, soft, modern, confident, intimate, premium,
effortless* and *high fashion / exclusive*. When a design choice is between
"more" and "less," he wants less — but **less is not the same as sparse**, see
the next two sections.

**Page length: shorter than your instinct.** He explicitly pushed back on a long
page. Cut sections before you shorten them; six sections that each earn their
place beat eleven that half do.

**The PDP must flow.** His words: it shouldn't "seem like there's just a bunch."
Every section needs a reason to follow the one above it. If you can shuffle two
sections without anyone noticing, one of them is filler.

---

## Images

He notices image quality before anything else, and he will tell you twice.

- **Use a lot of images.** He supplies large folders and expects them used. A
  sparse page reads as unfinished to him, even when the layout is clean.
- **Every image needs a placement reason.** He rejected a build for having a
  "glossary feel" — images that were merely present. Group them into named
  sections that each make a point.
- **Reserve the product gallery for colourway images only.** Three per colour,
  swapping when a swatch is clicked. Lifestyle and detail shots live in page
  sections, not in the gallery.
- **Grain is a build failure, not a taste question.** See
  `references/image-pipeline.md` — read it before exporting anything.

---

## Pricing

He prices **below** where you'll want to. Offered $58 / $68 / $48 for a premium
bodysuit, he picked **$29** — and paired it with quantity tiers (2 for $52,
3 for $72) rather than a higher single-unit price.

So: present a low anchor in your options, and expect the aggressive one to win.
Build the multi-buy tiers into the buy box by default — but see the QA file,
because a tier promised on the page and absent from Discounts is worse than no
tier at all.

---

## Store shape

**One-product store.** Nothing links to a collection or catalogue — every path
leads to the single product. Implement with a `shop-url` snippet that resolves
to the product and falls back safely, so it survives the second product being
added later.

---

## Copy and claims

**This is where the default skill posture was wrong, and it cost a rebuild.**

He chose the middle tier of the claim ladder in `references/claim-calibration.md`
— *confident about what the product does while worn* — and he chose to lead with
the strongest differentiator **without a caveat attached**.

Practical translation:

- Write the benefit in the customer's language, in the present tense, describing
  what they'll see in the mirror while wearing it
- Do not hedge a true claim into meaninglessness
- Do not build sections that argue against the product's main selling point
- Still refuse permanence, health and regulated claims — he accepts that
  boundary once you explain *which specific rule* and *what it costs him*

When you disagree with him on a claim, say it **once**, with the concrete
downside (rejected ads, disabled account, per-violation penalty), then implement
his call. He overrides on judgement and expects you to move on, not relitigate.

---

## Working style

- **He wants things actually working, not reported as working.** He caught dead
  buttons, a dead variant picker and dead quantity tiers by clicking around
  himself. Anything you say is done, he will check.
- **He asks you to research competitors** and wants the page updated to match
  what converts in the category. Do this without being asked.
- **He wants an ordered list of what he must do** at the end of every session —
  what blocks sales, what's polish, and exactly where in the admin to click.
- He works in bursts and will paste a store URL mid-task and expect you to pick
  it up. Re-verify live state rather than trusting your own earlier notes.

---

## Stack

AliExpress sourcing → **DSers** for fulfilment → Shopify → Meta and TikTok for
traffic. He has separate skills for ads (`ads-setup`, `ads-run`, `ads-optimize`),
UGC (`ugc-finder`, `ugc-clone`) and TikTok scheduling
(`tiktok-bulk-scheduler`). Hand off to those rather than improvising their work.
