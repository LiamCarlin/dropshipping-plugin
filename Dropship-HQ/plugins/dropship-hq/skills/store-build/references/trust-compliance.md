# Trust & Compliance

The stuff that decides whether a store converts or gets flagged. Read before
building, not after.

---

## The numbers that justify all of this

Baymard, 50 studies, updated Sept 2025. Average cart abandonment **70.22%**.
Stated reasons among people who intended to buy:

| Reason | Share |
|---|---|
| Extra costs too high (shipping/tax/fees) | 40% |
| Delivery too slow | 20% |
| **Didn't trust the site with card info** | **19%** |
| Forced account creation | 18% |
| Checkout too long | 17% |
| Website errors / crashes | 17% |
| **Returns policy unsatisfactory** | **13%** |
| Couldn't see total cost upfront | 12% |

Three of the top seven are trust and policy problems, not price problems.

Baymard's qualitative work found users read **visual glitches and layout bugs as
evidence the site is hacked or fake** — abandoning even on Amazon and Walmart.
A janky theme is read as a security signal, not an aesthetic one. This is why
"looks legitimate" beats "looks impressive."

Route survey, 1,000 US shoppers, March 2026: **93% check the return policy at
least occasionally before buying, and 4 in 5 say easy returns affect whether they
buy from a *new* brand at all.** That last clause is your exact situation.

---

## The scam-tell checklist — audit every store against this

**Hard tells, fix first:**

- [ ] No physical address, no phone, no named human anywhere
- [ ] Policy pages missing, or Shopify templates with `[INSERT]` placeholders left in
- [ ] Supplier imagery — white-background studio shots with foreign text baked in,
      inconsistent lighting or aspect ratios across the gallery, watermark ghosts,
      model shots that don't match the variant
- [ ] Brand name doesn't match the domain
- [ ] Domain has hyphens, numbers, or a TLD that doesn't match the logotype
- [ ] Reverse-image-searchable stock photo as the hero
- [ ] Non-native grammar in policy pages (this is where suspicious shoppers go)
- [ ] Prices ending in odd cents ($29.97, $23.45) — reads as arbitrage output
- [ ] Compare-at price at an implausible multiple (was $199.99, now $34.99)

**Fake-urgency tells — now legal exposure, not just credibility:**

- [ ] Countdown timer that resets on refresh
- [ ] "17 people are viewing this"
- [ ] "Only 3 left" on an unlimited-inventory dropship SKU
- [ ] "Rated 4.9 by 10,000 customers" with 6 actual reviews
- [ ] Fabricated "As seen in" press logos

Delete all of these. They are the loudest scam tell you can install, and they
now carry FTC and Meta ad-account risk.

---

## FTC Consumer Reviews and Testimonials Rule — 16 CFR Part 465

Effective **October 21, 2024**. On **December 22, 2025** the FTC issued warning
letters to **10 companies**, demanding written confirmation of corrective steps
within five business days. The FTC framed these as warnings and explicitly *not*
a determination that any violation occurred, and there has been no civil-penalty
action under Part 465 to date — so treat this as a live enforcement posture
rather than a settled body of case law. **The exposure is $53,088 per violation**
(still current in July 2026; the government-wide inflation adjustment was
canceled in April 2026, so the January 2025 amount carries forward).

Banned:

1. Fake or **AI-generated** reviews, and reviews by anyone with no actual
   experience of **the product being reviewed**
2. Compensation **conditioned on sentiment**
3. Undisclosed insider reviews — officers, employees, managers, certain relatives
4. Company-controlled sites presented as independent review platforms
5. **Review suppression** — including displaying a curated subset while implying
   it's all the reviews you received
6. Fake social metrics — bought followers or engagement

**What this kills:** AliExpress/Amazon review importing (including the import
feature built into review apps), "leave a 5-star review for a discount," filtering
out negatives, "10,000 happy customers" badges without substantiation.

### How to get reviews legally on a store with zero sales

1. **Buy your own product from the supplier and ship real units to 10–25 people.**
   You may give the product free. You may **not** condition compensation on
   positive sentiment. Any material connection must be disclosed — a "Received
   free product" badge on the review is the compliant pattern (the Amazon Vine model).
2. **Don't gate.** Publish the negatives. Reply to them.
3. **Target 5–20 per SKU, not 500.** Spiegel Research Center: the first five
   reviews carry the biggest incremental impact; displaying reviews lifts purchase
   likelihood up to 190% for low-priced and 380% for higher-priced products.
4. **Don't run a perfect 5.0.** A spotless 5.0 at small n reads fake.
5. **Build for interaction.** PowerReviews (1.5M product pages): +108.6%
   conversion among visitors who interact with reviews, +103.9% for UGC
   photo/video, +177.2% for Q&A. Correlational — high-intent shoppers read
   reviews — but the direction is consistent everywhere. Install photo reviews,
   filtering, helpful votes, and a Q&A block.

---

## De minimis is gone — the biggest structural change to dropshipping

The $800 duty-free threshold ended for China/Hong Kong on **May 2, 2025** and
**globally on August 29, 2025** (still in force, renewed February 2026). Duty-free
low-value shipments had grown from ~134M packages in 2015 to over **1.36 billion**
in 2024, with China and Hong Kong accounting for the majority.

Consequences: standard duties apply, margins thin, landed costs rise, transit
times extend through customs — and where shipments go DDU, **customers get
surprise duty bills at the door.** That is a chargeback and 1-star-review machine.

**Build response:** state duty handling explicitly in the shipping policy and on
the PDP. If you can arrange DDP, "Duties and taxes prepaid — no surprise fees at
delivery" is a genuine differentiator worth a headline. If you can't, say so
plainly and up front, not buried in a policy page — that mismatch is exactly what
Meta's landing-page review flags.

---

## Meta ads — the landing page is now reviewed as part of the ad

⚠️ Sourced from agency summaries, not Meta primary docs — verify against Meta's
Advertising Standards. Meta's enforcement reportedly now includes landing-page
review as part of multimodal ad assessment, checking:

- **Semantic consistency between the ad and the landing page** — "landing page
  mismatch" is a persistent dropshipping rejection reason
- Dark patterns and misleading checkout flows
- **Implied** meaning of ad copy, not just literal phrasing
- Retroactive auditing of active campaigns

**Practical read:** the ad and the page must tell the same story with the same
claims, price, offer and guarantee. The old play — aggressive ad, different offer
on the page — is now an account risk. Countdown timers and fake scarcity on the
landing page are now an *ad account* liability.

**Meta sales-channel prerequisites** (Shopify docs, first-party): store not
password-protected, **verified domain** where products are purchasable, valid
sender email, published business Page, connected business portfolio and ad
account, Commerce Policy compliance. Products go through Facebook review.
Merchants handle sales tax collection as of Aug 26, 2025.

---

## EU Digital Fairness Act — trajectory to be aware of

Commission preparation phase; consultation ran July–October 2025; indicative
proposal Q4 2026. Targets dark patterns, addictive design, misleading influencer
marketing, unfair personalization and pricing, and subscription traps. If you sell
into the EU or UK, fake urgency, fake scarcity and inflated reference pricing are
on a clear regulatory path. Build without them now.

**FTC Click-to-Cancel / Negative Option Rule:** vacated by the Eighth Circuit but
rulemaking restarted in early 2026, with ROSCA enforcement continuing meanwhile.
Only relevant if you run subscriptions or free-trial-to-paid — if so, cancellation
must be as easy as signup.

---

## Required pages — all six, all complete

Shopify auto-generates templates for the first four in **Settings → Policies**.
The templates ship with `[INSERT]` placeholders. **Unfilled placeholders are a
catastrophic tell.** Fill every one.

| Page | Must contain |
|---|---|
| **Shipping Policy** | Processing time, transit time as a date range, carrier, tracking, **duty handling**, which countries you ship to, what happens if it's late |
| **Refund / Return Policy** | Window in days, who pays return shipping, condition requirements, refund timeline, how to start a return, exceptions |
| **Privacy Policy** | Standard template, filled |
| **Terms of Service** | Standard template, filled |
| **Contact** | See below |
| **FAQ** | 8–12 real objections, not filler |

Link all six in the footer. Never bury them.

### Contact page — minimum viable legitimacy

- A **branded email on your own domain** (never gmail)
- A stated response SLA — "we reply within 24 hours, Mon–Fri"
- A **physical mailing address**. A registered-agent or virtual business address
  is fine and completely normal. *No* address is the tell.
- A contact form with only necessary fields
- Links to FAQ, Shipping and Returns

A phone number is optional if you state clearly that support is email-first —
plenty of real DTC brands have no phone. But note how many teardown stores
published one anyway (suta, BLK & Bold, Bruvi, Fresh Heritage): it is a
disproportionate trust signal in a category people are suspicious of.

### About page — the highest-leverage page you'll write

Shopify's own guidance: origin story, value proposition, credibility signals,
**founder/team photos and bios**, clear CTAs, social proof, mixed media.

For a store with no history, the honest version:
- A **real founder photo**
- A real first-person story about the specific problem the product solves
- Behind-the-scenes imagery of you actually using and testing the product
- Concrete, true numbers only

**Do not fabricate press logos, founding dates, or customer counts.** That's
exactly what the FTC's fake-social-proof provisions and Meta's misleading-claims
enforcement target.

Note what the craft brands in the teardown do when they have no reviews: they
substitute **provenance**. Hiut names the mill ("Woven at Kuroki Denim Mill in
Japan") and offers free repairs for life. Maguire runs a "TRANSPARENT PRICE"
accordion showing cost breakdown. Flourist names the individual farmer and the
extraction rate. UPPERCASE says "I'm Janine, the publisher, editor, designer (and
customer service, too!) of this one-woman operation." Craft receipts replace star
ratings — and they're available to a brand-new store in a way fake reviews are not.

---

## Trust badges — what the research actually says

**Baymard (2023):** the Norton SSL seal dominates perceived trust; a Google-related
seal, BBB Accredited and TRUSTe follow. The finding that matters: a **homemade
fabricated seal substantially outperformed real SSL certificate seals** from
vendors like Comodo — users respond to visual familiarity, not verification.
Baymard also found visually encapsulating credit card fields (border, tinted
background) measurably raises perceived security despite being technically meaningless.

**CXL (n=2,100):** PayPal ranked #1 at **25%** for trust, Norton second, Google
Trusted Store 15%, BBB ~7–8%. The counterintuitive result: **Visa/Mastercard
logos ranked highest for familiarity but lowest for perceived security** — the
most-used badge strip on dropship stores is the least persuasive one.

**So:** put **PayPal** and a security mark near the ATC and in the footer.
A bare Visa/Mastercard logo strip is nearly worthless. Do not fabricate a
certification you don't hold.
