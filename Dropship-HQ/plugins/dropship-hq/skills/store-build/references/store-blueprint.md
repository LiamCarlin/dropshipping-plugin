# Store Blueprint — exact page specs

Derived from 50 Shopify-featured storefronts. Build in the order given.

---

# 1. PRODUCT PAGE (build this first)

This is the page paid traffic lands on. For a one-product store the PDP *is*
the site. Made In, Bruvi, and LastObject all build a full landing page here.

## Above the fold — mobile viewport, non-negotiable

Everything below must be reachable without meaningful scroll:

1. **Gallery** — 6–10 images (see image spec below)
2. **H1 product title**
3. **Price**, with compare-at only if the original price is real
4. **Star rating + review count**, anchor-linked down to reviews
5. **Variant selector** (skip entirely if there's one variant — never ship a
   "Default Title" dropdown; four teardown stores did and it reads amateur)
6. **Add to Cart**
7. **Dated delivery estimate**

### The image spec — 6–10, in this order

| # | Type | Notes |
|---|---|---|
| 1 | Studio hero | Clean consistent background, your own lighting |
| 2 | **In-scale / in-hand** | Highest-requested type. Kills "is it tiny?" Non-optional. |
| 3 | Lifestyle in context | Real environment |
| 4 | Detail macro | Texture, stitching, material |
| 5 | Infographic | Labelled callouts, dimensions, what's in the box |
| 6 | UGC | Customer photos, ideally pulled from the review widget |
| 7 | Video | 15–30s demo |

Rothy's shot outsole and insole. Hiut shot selvedge and rivets. Construction
close-ups, not just on-model, are what separate real brands from resellers.

## The under-ATC strip — the single highest-leverage element

Every strong PDP used it. Package Free, Lunchskins, and Tofino left it empty and
have the weakest PDPs in the study. Put a three-item risk-reversal triad here:

> **Free shipping over $X** · **30-day returns, no questions asked** ·
> **1-year guarantee**

Proven variants from the teardown:
- Made In: "Free Shipping Over $99 / 60-Day Risk Free Trial / Lifetime Warranty"
- LastObject: "Designed in Denmark / 30-day returns, no questions asked / Local US and EU shipping"
- Bruvi: "Free Shipping / No Questions Asked Returns / 1 Year Warranty"
- Pela: 4 badges + a customer quote
- Fresh Heritage: "100% NO-RISK MONEY BACK GUARANTEE"

Directly below the triad, the **dated delivery line**:

> Order today → arrives **Aug 12 – Aug 19**. Duties prepaid — no customs fees at delivery.

Drop the duties clause if it isn't true. Repeat this same date in the cart
drawer and the confirmation email.

## Below the fold — section order

| Order | Section | Spec |
|---|---|---|
| 1 | Benefit bullets | 3–5. Benefit first, feature in parentheses as proof |
| 2 | Full description | Prose, benefit-led, written by you — never supplier copy |
| 3 | Problem/solution block | Quantified stat if one exists (Cocofloss: "Toothbrushes can't reach 35% of the surfaces on your teeth") |
| 4 | **Comparison table** | Mandatory for one-product stores. See below. |
| 5 | How it works | 3 numbered steps, one image each |
| 6 | Spec table | Real dimensions, weight, materials, what's in the box, care. Scam stores never have accurate specs. |
| 7 | Accordions | 3–5, see naming below |
| 8 | Reviews | Full widget, photo reviews, star histogram |
| 9 | FAQ | 5–9 questions, the real objections |
| 10 | Cross-sell / add-on | Named, never "You may also like" |
| 11 | Closing CTA | Restate the guarantee |

### Comparison table — the highest-converting single block

When there's one product, the buyer's real question is "versus what?" Answer it
on the page. Bruvi built a 16-row table naming Keurig and Nespresso outright.
LastObject compared LastSwab vs bamboo swabs vs cotton swabs. Cowboy compared
its own models.

Build 6–10 rows. Compare against **the incumbent category solution**, not a
named competitor brand, unless every claim is verifiable. Your column bolded.
This block does the work a discount would otherwise do.

### Accordion naming — brand them, never label them generically

Base set: Details · Materials/Ingredients · Shipping & Returns · Care

Then insert one that carries the brand:
- Maguire: "TRANSPARENT PRICE" (cost breakdown as persuasion)
- Hiut: "The fit / The denim / The details"
- Cheekbone: "Our Inspiration" — brand story *inside* the buying module
- Troubadour: "Awards"
- Meow Meow Tweet: "The Breakdown" (per-component disposal guide)
- Verve: "Behind the Cup"

Quote exact numbers inside Shipping & Returns so nobody has to leave the page.

### AOV levers, in order of leverage

1. **Free-shipping threshold at ~1.3× your modal order value** — use the most
   common order value, not the mean. Show a progress bar in the cart drawer.
2. **Quantity breaks** — buy 2 save 10%, buy 3 save 20%. "Save" must reference
   your real single-unit price.
3. **Itemized bundle** with per-component value so the discount is arithmetically
   legible (Bruvi: "Free Variety Pack (20 B-Pods, '$29 value')", ~~$398~~ → $338)
4. **Add-on inside the buy box** — Made In and LastObject put "+ Add" in the buy
   box where it lifts AOV; everyone else buried it at page bottom where it doesn't
5. **~$20 low-value upsell** on a $50–$100 order
6. **Post-purchase offer** — after checkout, zero conversion friction

Two-tier offer trick (Then I Met You): free shipping at $60 **and** a free gift
at $50. The lower gift threshold pulls carts toward the higher shipping one.

### PDP extras worth stealing

- **Price inside the button**: "Add to Cart — $10.99" (The Honey Pot)
- **Sticky ATC** on scroll (Bruvi, Then I Met You)
- **Anchor tab nav** for long PDPs: Overview / Performance / Design / Specs (Cowboy)
- **Star histogram above the fold** — full distribution, not just an average (Kirrin Finch, Made In)
- **Category-native explainer** — heat meter (Fly By Jing), grind-by-brew-method
  (Verve), "What Fits Inside" (Troubadour), foot-measuring guide (Manitobah).
  Invent the equivalent for your category. This is what separates the best PDPs.
- **Two-tier CTA** — high-intent primary + zero-risk secondary ("Get Bruvi" +
  "How it Works"; "Configure yours" + "Book a free test ride")

---

# 2. HOMEPAGE

The skeleton below appeared in every store studied. The only real variation is
which proof block sits in slot 6.

| Order | Section | Spec |
|---|---|---|
| 1 | Announcement bar | 3–4 rotating messages. Formulas in `copy-system.md` |
| 2 | Header / nav | See below |
| 3 | Hero | One headline, one subhead, 1–2 CTAs. Video or carousel beats a static image |
| 4 | **Stat bar** | 3–4 tiles directly under the hero. Fastest credibility transfer available, costs one section (Fresh Heritage) |
| 5 | Product / benefit blocks | One product or benefit per section, each with a verb-benefit headline (Then I Met You ran six in a row) |
| 6 | Proof block | Press quotes, reviews, or a scale number — pick per `evidence.md` |
| 7 | How it works | 3 steps |
| 8 | Comparison or objection handler | "Safe to reuse? Yes. Here is why." (LastObject) |
| 9 | Founder / brand story | Real photo, first person |
| 10 | UGC / Instagram | Real customer photos only |
| 11 | FAQ | 5–9 |
| 12 | Email capture | See incentive rules |
| 13 | Footer | See below |

**Hero rules.** CTA labels are almost never bare "Shop Now" on the best sites —
use "Shop Best Sellers", "See What's New", "Get [Product]", "Start your routine".
Two CTAs only when the second splits an audience or answers an objection. Where
a real third-party award exists, put it in the **subhead** (Troubadour: "Wirecutter's
'Best Laptop Backpack'").

**Stat bar.** Only true numbers. For a brand-new store, use verifiable product
facts instead of fake customer counts — "30-Day Returns · Ships in 24 Hours ·
Duties Prepaid · Designed in [place]". Adding fake counts here is the fastest way
to destroy the whole page.

---

# 3. NAVIGATION

**Median across all 50 stores: 5 top-level items. Build 4–6.** Troubadour runs 2,
Camille Brinch 3, Package Free 3. The wide-nav stores were consistently the
messier sites.

For a one-product store:
`Shop` · `How It Works` · `Reviews` · `About` · `FAQ`

Two structural moves worth copying:
- **Promote a reassurance page into top-level nav.** Hiut put Shipping, Returns
  and FAQ up there. Beefcake put Fit Guide at position 2. Fresh Heritage put
  Reviews in the nav. On a new store this signals confidence.
- **Name categories as jobs, not taxonomies** — "Shop By Need", "Find your fit",
  "By routine" beat "Products".

Centered logo pairs with a minimal nav; left logo pairs with a wide nav. With a
4–6 item nav, either works. Sticky header on. Cart as a **drawer**, with the
delivery date, free-shipping progress bar, and guarantee inside it.

---

# 4. FOOTER

Three or four columns:

| Support | Company | Legal | Connect |
|---|---|---|---|
| Contact | About | Shipping Policy | Email capture |
| FAQ | Our Story | Refund Policy | Social icons |
| Shipping | Reviews | Privacy Policy | Payment icons |
| Returns | Blog | Terms of Service | |

Also in the footer: **physical mailing address** and a **branded email on your
own domain** (never gmail). A virtual business address is fine and normal — *no*
address is the tell.

**Email capture incentive — pick one lane:**
- Discount: 10–15% off first order (Beauty Bakerie, Flourist, Fly By Jing 20%)
- Access: "first access before anyone else" — premium brands consistently chose
  this over a discount (Troubadour, Verve, Cheekbone)
- Content: a free guide or e-book (Yeung Man Cooking)

Write it with voice. The two best lines in the whole study:
> "Emails suck. Ours don't. We deliver the 5 best things from around the internet every Saturday morning before brunch." — Pela
> "Sign up and get 10% off your first order. (Plus special promos and cat GIFs.)" — Meow Meow Tweet

Never ship a bare "Subscribe" field with no incentive copy.

---

# 5. TYPOGRAPHY & COLOR

**Sans-serif headings.** Not one store in the 50 led with serif — including the
vintage-romantic and craft brands.

**White or cream background.** Universal. 2–3 chrome colors maximum: a neutral
ground, near-black text, one brand accent pulled from the product photography.
Maguire and Beefcake run essentially zero chrome color and let the product
supply all of it — a strong default when the product is photogenic.

Custom fonts cost a download and Shopify's own perf guidance prefers system
fonts. If you spend on one webfont, spend it on headings only.
