# Ad copy — research, then write

Don't invent copy structure. Find what is already spending money in the category,
take the *structure*, and write original words inside it.

## 1. Mine the Meta Ad Library

`facebook.com/ads/library` → All ads → country → search the competitor's Page name.

**Sort by how long the ad has been running.** The "Started running on" date is the
signal. Nobody funds a losing ad for a month.

| Runtime | Read |
|---|---|
| Under 1 week | Unproven — ignore |
| 2–3 weeks | Probably working |
| 4+ weeks | Proven winner — model this |
| Many near-identical variants live at once | They're scaling it hard — strongest signal available |

Capture from the 3 longest-running ads: primary text (full), headline, description,
CTA button, format, and whether the offer is discount / bundle / free shipping /
guarantee.

If the user named no competitors, find them yourself: search the product category,
or search a known competitor and follow the visually similar advertisers. Note in
the final report which three you modelled on and their runtimes — don't ask first.

## 2. Structural patterns that recur

**Problem → Agitate → Solve**
> Still [problem]? / It only gets worse when [agitation]. / [Product] fixes it in [time]. → [offer]

**Before / After**
> I used to [old painful state]. Now I [new state]. The difference was [product].

**Objection-first**
> "[Common objection]" — that's what I thought too. Then [reframe]. [Proof].

**Social proof lead**
> [N]+ people switched to [product] this month. Here's why: [1–3 benefits]

**Mechanism**
> Most [category] fail because [reason]. [Product] uses [mechanism] instead. [Result].

## 3. Writing rules

**Primary text — write 5.**

- Hook lands in the **first line**, before the "See more" cut (~125 characters on mobile).
- Lead with the customer's problem or outcome, never with the brand name.
- Specific beats clever. "Dry in 8 minutes" outperforms "Revolutionary drying technology."
- **Put the offer in at least two of the five variants.** Never hide value.
- Emojis as line-structure (✓ / ❌ / →) work in DTC. Decorative emoji spam does not.
- Vary *angle* across the five, not just wording. Five phrasings of one idea is one
  test, not five.

**Headlines — write 5, 30–60 characters.**

- Must render without truncation on mobile.
- Benefit or offer, not a product name.
- Mirror the primary text's angle so the pair reads as one thought.
- Good: `The last t-shirt you'll ever buy` · `Dry hair in 8 minutes flat` · `15% off your first — code SAVE15`
- Bad: `Premium Quality Cotton T-Shirt` (feature, no benefit, no urgency)

**Description — optional.** Skip it when primary text is dense. Never repeat the headline.

## 4. Why 5 of each

Meta tests combinations of primary text and headline against each creative and
converges on the best pairing on its own. Shipping one primary text throws that
away. Max the fields out.

Meta's **"Generate variations"** button will produce ~4 more from yours. Use it, but
read every output — it occasionally generates claims the product cannot support.

## 5. Claims discipline — read before shipping

Delete or rewrite anything the user cannot substantiate:

- Health, medical, weight-loss, or "cures/treats" claims
- Body-shaping and body-transformation claims in apparel — *slimming, snatching,
  tummy control, lifting, "sucked my belly in"*. Frame the product as
  **construction** ("knitted as one piece, no side seam") rather than as an effect
  on the body.
- Before/after body imagery (restricted by Meta policy)
- Fabricated review counts, ratings, or testimonials. Inventing a review is
  16 CFR Part 465 — **$53,088 per violation.** Never do it, even as a placeholder.
- Fake urgency — countdowns and "only 3 left" that aren't true
- Superlatives with no basis: "#1", "clinically proven", "FDA approved"
- Personal-attribute targeting language: "Are you overweight?", "Struggling with
  debt?" — Meta rejects these outright

### Three places claims leak in that aren't your copy

1. **The landing page.** Meta reviews it. If the PDP says "tummy control" and your
   ads don't, you still carry the risk. Read the description in Step 1 and flag any
   mismatch in the final report.
2. **Meta's AI "Website summaries" extension.** It writes ad text from the landing
   page and will happily reproduce the claim you avoided. Turn it off in
   claim-restricted categories.
3. **Burned-in text in UGC video.** A caption on the clip is ad copy. Watch the
   videos before uploading; drop any whose on-screen text makes a claim your
   written copy avoids.

## 6. Report, don't gate

Include in the final report (no approval gate unless `--review`):

- The 3 competitor ads used as models, with their runtimes
- The 5 primary texts and 5 headlines
- Which variants carry the offer
- Anything flagged, rewritten, or dropped for claims — including creative
