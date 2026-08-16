# Exact settings — the source of truth

Read this while building. Do not build from memory; Meta silently defaults several
of these wrong, and four of them will quietly ruin an otherwise good account.

## Campaign level

| Field | Value | Note |
|---|---|---|
| Objective | **Sales** | Never Traffic, Engagement, Awareness, or Leads |
| Buying type | Auction | — |
| Campaign name | `{Product} — {Lane}` | e.g. `Ceramic Mug — Prospecting` |
| Budget type | **CBO** (Advantage campaign budget) | Exception: **ABO** for the Scale campaign |
| Daily budget | from intake, split per blueprint | CBO minimum $50/day to deliver meaningfully |
| Bid strategy | **Highest volume** | Not cost cap, not bid cap — until $1,000/day+ |
| Campaign spending limit | none | — |
| Budget scheduling | off | — |
| A/B test toggle | off | — |
| Advantage+ catalog ads | **OFF** | Defaults ON and grabs the wrong catalog |
| Campaign toggle at publish | **OFF** | This is the safety rail |

**Why CBO for testing:** Meta reallocates spend to the winning ad set on its own,
faster and better than manual distribution. Under ABO, a $20 ad set spends its $20
whether it's winning or losing.

**Why ABO for Scale:** the entire purpose is to force a known budget onto a known
winner. CBO would redistribute it away.

## Ad set level

| Field | Value | Note |
|---|---|---|
| Ad set name | `{Countries} — {Audience}` | e.g. `US — Broad` |
| Conversion location | **Website** | "Website and shop" only if the IG shop is real and stocked |
| Performance goal | **Maximize number of conversions** | Not value — value optimization needs volume you don't have |
| Dataset | the store's pixel — **verify the ID digit by digit** | Wrong pixel = silent total failure |
| Conversions API indicator | must be **green** | If not, stop and fix before building further |
| Conversion event | **Purchase** | See below |
| Conversion count | All conversions | — |
| Cost per result goal | **blank** | Until cost-cap scaling |
| Attribution setting | **7-day click, 1-day view** | 7d click / 1d view / 1d engaged is fine on video |
| Budget & schedule | blank (under CBO) | — |
| Start time | now, or 6:00 AM local in target market | Low stakes |
| Locations | from intake, **Country/region** match type | One market to start |
| Age | **18 – 65+** | Do not narrow |
| Gender | **All** | Do not narrow |
| Detailed targeting | **empty** | Except Blueprint L interest ad sets |
| Languages | blank | — |
| Placements | **Advantage+ / all** | See below |
| Ad set toggle | **ON** | The campaign toggle is the one you leave off |

### Conversion event: always Purchase

Purchase is a **standard event** — Meta has trained on it across every advertiser
that has ever driven a sale, so it knows the behavioural signature of a buyer.
Optimizing to Add to Cart or Initiate Checkout tells Meta to find people who *add
to cart*, and it will find them, and they will not buy.

On a brand-new pixel the Purchase event shows **grey, under an "Inactive events"
heading, below the fold of the picker.** Scroll inside the popover to reach it.
Select it anyway. Grey is expected on a new pixel and is not an error.

Verify afterwards: the ads table's Results column should read **"Website Purchase"**.
If it reads anything else, the event is wrong.

### Placements: leave them all on

Of 100+ brands run by a large agency, roughly three or four use placement
exclusions. Only exclude a placement if the creative genuinely doesn't exist for
it — and even then, prefer making the creative.

### Audience setup and the exclusions trick

For a **broad prospecting ad set that needs exclusions** (Blueprints M and L):

1. Click **"Further limit the reach of your ads"**
2. Click **"Switch setup"**
3. The audience is still 100% broad — but you can now add exclusions, which the
   recommended setup does not allow.
4. Custom audiences → **Add exclusions** → purchasers 180d, site visitors 90d

For a **retargeting or retention ad set**:

1. Same "Further limit the reach" → "Switch setup"
2. Add the custom audience as an **inclusion**
3. **UNTICK "Use as a suggestion."**

That checkbox is ticked by default and it keeps the audience **Broad** — meaning
your retargeting ad set is not retargeting anyone. After unticking, the audience
definition indicator must read **Narrow** and the campaign score will drop. Both
are correct. If a retargeting ad set reads "Broad," it is built wrong.

A narrow audience of 500–1,000 people is fine and expected. It should not be
20,000. It should certainly not be a million.

## Ad level

| Field | Value | Note |
|---|---|---|
| Ad name | `{video\|image}_{descriptor}_{nn}` | matches the staged asset slot |
| Facebook Page | **this brand's Page** | Defaults to whatever Page it finds — check |
| Instagram account | connect it | A missing IG account costs you placements |
| Threads profile | Use Instagram account | — |
| Partnership ad | Off | — |
| Multi-advertiser ads | **OFF** for prospecting, ON for catalog | — |
| Ad setup | Create ad → manual upload | — |
| Format | Single image or video | Carousel for catalog ads |
| Media | all three placement crops | 1080×1920 / 1080×1080 / 1200×628 |
| **Flexible media** | **OFF** | Critical — see below |
| Video crop, Vertical | Original | source is already 9:16 |
| Video crop, Square | **1:1 (recommended)** | Original makes the ad ineligible for IG Feed |
| Video crop, Horizontal | Original | 16:9 auto-crop lands badly on tight UGC framing |
| Primary text | **5 variants** | Max the field out |
| Headline | **5 variants**, 30–60 chars | — |
| Description | optional | Skip if primary text is dense |
| Call to action | **Shop now** | — |
| Website URL | the **product page** | Not the homepage, ~95% of the time |
| Display link | shortened, readable | `brand.com` |
| Promo code | Promotions ON, code attached | Drops off on duplication — re-check |
| Site links | 4+ or none | Fewer than 4 won't render |
| Personalized destinations | **all four OFF** | Shop and Product browsing default ON, at the wrong catalog |
| Website summaries (AI) | OFF in claim-restricted categories | It writes claims from the landing page |
| Website events | on | — |
| Ad toggle | ON | — |

### Flexible media must be OFF

With it on, Meta re-crops your asset per placement based on what it predicts will
perform — and routinely cuts off headline text, the product itself, or the CTA
burned into the video. Upload three correctly-sized versions instead. This is the
single most common quiet creative killer.

### Advantage+ creative enhancements

| Enhancement | Standard ads | Catalog ads |
|---|---|---|
| Show products | **ON** | ON |
| Text improvements | **ON** | — |
| Enhanced CTA | **ON** | ON |
| Add details to ad layout | ON | — |
| Website summaries | OFF in claim-restricted categories | — |
| Video touch-ups | **OFF** | — |
| Adapt multi-image for placements | **OFF** | — |
| Show highlights | OFF | — |
| Add product tags | OFF | — |
| Translate text | OFF | OFF |
| 3D animation | OFF | OFF |
| Overlays | OFF | OFF |
| Visual touch-up | OFF | OFF |
| Image animation | OFF | OFF |
| Expand image | — | ON |
| Dynamic description | — | ON |
| Generate backgrounds | — | OFF |
| Hide price | — | ON |
| Add standard labels | — | ON |

The principle: allow enhancements that add information (products, labels, better
CTA, the promo code). Block enhancements that alter your art direction (overlays,
touch-ups, animation, generated backgrounds) or write your claims for you.

"Add animation" sometimes will not stay off. If it re-enables and Meta's own note
says the image isn't eligible for animation, the toggle is inert — leave it and
move on rather than clicking it a fifth time.

## Creative specs

| Placement | Ratio | Pixels | Notes |
|---|---|---|---|
| Reels / Stories | 9:16 | 1080 × 1920 | The one that matters most |
| Feed | 1:1 | 1080 × 1080 | Required for Instagram Feed eligibility |
| Right column / some desktop | 1.91:1 | 1200 × 628 | ~2–3% of impressions |

- Video: MP4/MOV, H.264, hook inside the **first 2–3 seconds**.
- Keep text and product inside the centre-safe area — Reels overlays the bottom
  ~250px and top ~150px with UI.
- **Compress to ≤ 9 MB.** Meta's browser upload caps near 10 MB, and the machine-to
  machine transfer path caps at 20 MB per file.

## The five settings that silently ruin accounts

1. **Wrong pixel selected.** Verify the ID digit by digit.
2. **"Use as a suggestion" left ticked** on a retargeting audience. The lane targets
   nobody specific.
3. **Flexible media left on.** Your creative gets cropped to pieces.
4. **Conversion event set to Add to Cart.** Meta finds you cart-abandoners, exactly
   as instructed.
5. **Personalized destinations left on.** Your ad's carousel shows another
   advertiser's catalog.
