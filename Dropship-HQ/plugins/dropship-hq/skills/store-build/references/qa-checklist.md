# QA Checklist

Run in full before telling the user a store is done. Check on a **real phone**,
not a resized desktop window.

---

## A0. Claims audit — do this before anything else

A failure here doesn't cost you a conversion, it costs the operator the
business. Full reasoning in `regulated-claims.md`.

- [ ] Every claim on the site is either a **fact about the object** or backed by
      evidence the operator actually holds
- [ ] No supplier copy survives anywhere — title, description, bullets, specs
- [ ] No banned vocabulary: burns fat, weight loss, slims, body shaping,
      cellulite, relieves pain, treats, cures, heals, reduces inflammation,
      clinically proven, doctor recommended, FDA approved/cleared, detoxifies
      *(one exception: a banned term inside an **explicit denial** — "this will
      not burn fat" — is permitted. Read every instance individually; don't
      wave the pattern through, and expect literal automated ad review to flag
      it sometimes.)*
- [ ] No unqualified "hypoallergenic", "non-toxic", "eco-friendly",
      "sustainable" — each carries its own substantiation standard
- [ ] No second-person health framing ("your back pain", "your stretch marks")
- [ ] No before/after body imagery, no pinching or grabbing at the body, no
      framing a body as a problem
- [ ] No white-coat imagery, no fake-editorial or advertorial layout
- [ ] **Every spec on the page is confirmed** — no unverified number shipped as
      live text, in any form
- [ ] Certifications named on the site are ones the unit actually carries
- [ ] Operator questionnaire written and handed over, listing every gap
- [ ] Allowed/banned vocabulary list handed over for their ad copy
- [ ] Any supplied video with claims **burned into the frame** flagged as
      unusable for paid social

---

## A. Legitimacy audit

If any box here is unchecked, nothing else matters.

- [ ] Brand name matches the domain
- [ ] Domain has no hyphens, numbers, or a TLD that fights the logotype
- [ ] Physical mailing address published in the footer and on Contact
- [ ] Branded email on the store's own domain — **not gmail**
- [ ] Stated support response time
- [ ] All six pages exist and are linked in the footer: Shipping, Refund/Return,
      Privacy, Terms, Contact, FAQ
- [ ] **Zero `[INSERT]` placeholders anywhere** — search every policy page
- [ ] About page has a real founder photo and a first-person story
- [ ] No fabricated press logos, awards, certifications, founding dates, or
      customer counts
- [ ] No countdown timers, "X people viewing", or fake scarcity
- [ ] No imported AliExpress or Amazon reviews
- [ ] Every review on the site is from a real person who received the product,
      with material connections disclosed
- [ ] Not a perfect 5.0 with a tiny review count
- [ ] Grammar clean on policy pages specifically — that's where suspicious
      shoppers go
- [ ] Compare-at prices are real, not invented anchors
- [ ] Prices don't end in arbitrage cents ($29.97, $23.45)

---

## B. Images

- [ ] 6–10 images on the PDP
- [ ] **In-scale / in-hand shot present** — the single biggest visual tell if missing
- [ ] Consistent aspect ratio and lighting across the whole gallery
- [ ] No foreign text, watermarks, or watermark ghosts
- [ ] Model/variant shots actually match the variant selected
- [ ] Hero is not a reverse-image-searchable stock photo
- [ ] Detail/macro shot showing material or construction
- [ ] Source resolution sensible — no 6000px heroes
- [ ] Every image has alt text

---

## C. Product page

- [ ] Above the fold on a phone: gallery, title, price, rating, variants, ATC,
      dated delivery estimate
- [ ] No "Default Title" variant dropdown on a single-variant product
- [ ] **Under-ATC strip populated** — shipping, returns window, guarantee
- [ ] Delivery shown as a **date range**, not "7–14 business days"
- [ ] Delivery estimate is padded, not optimistic
- [ ] Duty handling stated explicitly
- [ ] Same delivery date appears in the cart drawer and confirmation email
- [ ] 3–5 benefit bullets, benefit first with the feature as proof
- [ ] Description written by you, not supplier copy
- [ ] Comparison table present (one-product stores)
- [ ] Spec table with real dimensions, weight, materials, what's in the box, care
- [ ] 3–5 accordions, at least one branded rather than generic
- [ ] Exact shipping and returns numbers quoted inside the accordion
- [ ] Review section with photo reviews and filtering
- [ ] FAQ answering real objections
- [ ] Cross-sell renamed — never "You may also like"
- [ ] Out-of-stock state is a "Notify me" capture, not a dead button
- [ ] Star rating anchor-links down to reviews when tapped

---

## D. Homepage

- [ ] Announcement bar rotates 3–4 messages, each removing a different objection
- [ ] Free-shipping threshold stated as an exact number and matches the PDP,
      the cart, and the shipping policy
- [ ] Hero headline is short and category-defining; subhead does the explaining
- [ ] CTA label is not a bare "Shop Now"
- [ ] Stat bar under the hero contains **only verifiable facts**
- [ ] Proof block present — press quotes, real reviews, or a true number
- [ ] Founder/brand story with a real photo
- [ ] UGC section uses real customer content
- [ ] Email capture has a written incentive, not a bare "Subscribe" field
- [ ] Hero is not promoting a sold-out product

---

## E. Navigation & footer

- [ ] 4–6 top-level nav items
- [ ] At least one reassurance page promoted into top-level nav
- [ ] Sticky header on
- [ ] Cart is a drawer, with delivery date, free-shipping progress and guarantee inside
- [ ] Footer has 3–4 columns plus address, email, payment icons
- [ ] Every nav promise is honored by the page it points to
- [ ] PayPal and a security mark near the ATC and in the footer — not a bare
      Visa/Mastercard strip

---

## F. Consistency sweep

Read every claim across the whole site and confirm they agree:

- [ ] Free-shipping threshold identical everywhere
- [ ] Returns window identical everywhere
- [ ] Guarantee terms identical everywhere
- [ ] Delivery estimate identical everywhere
- [ ] Duty statement identical everywhere
- [ ] Price identical between the ad, the homepage and the PDP
- [ ] No headline guarantee with contradicting conditions in fine print

---

## G. Mobile & performance

- [ ] Tested on a real phone, portrait
- [ ] ATC reachable without hunting
- [ ] Tap targets ≥44px
- [ ] Nothing above the fold is lazy-loaded
- [ ] No horizontal scroll at 375px width
- [ ] Text legible without zoom
- [ ] **≤6 storefront-facing apps**
- [ ] No page-speed app, no image optimizer app (both duplicate platform behavior)
- [ ] Sections per page kept modest
- [ ] No orphaned code left behind from uninstalled apps — audit `theme.liquid`
      and app embeds
- [ ] Targets: LCP ≤2.5s, INP ≤200ms, CLS ≤0.1 at p75 field data (needs traffic
      first — check Web Performance reports after a week of real visitors)

---

## H. Checkout

- [ ] Shop Pay and accelerated buttons enabled
- [ ] Guest checkout is the default
- [ ] Address autocomplete on
- [ ] All costs visible before the final step
- [ ] Full test purchase completed end to end
- [ ] Confirmation email received, and it repeats the delivery date

---

## I. Ad-platform readiness

- [ ] Store not password protected
- [ ] Domain verified
- [ ] Products purchasable at the verified domain
- [ ] Valid sender email configured
- [ ] Business Page published, business portfolio and ad account connected
- [ ] **Ad creative and the landing page tell the same story** — same claims,
      same price, same offer, same guarantee. Mismatch is the top rejection
      reason and now an account-level risk.

---

## J. If you built a custom theme

Run before zipping, not after the operator reports a broken store.
Detail in `custom-theme.md`.

**Blocks the build — your gate:**

- [ ] **`theme.liquid` contains `{{ content_for_header }}`** — without it there
      is no Meta pixel, no analytics, no app embeds, no Shop Pay. Silent.
- [ ] **`theme.liquid` contains `{{ content_for_layout }}`**
- [ ] Every file in `config/` and `templates/` parses as valid JSON
- [ ] `locales/en.default.json` exists
- [ ] `settings_schema.json` opens with a well-formed `theme_info` object
- [ ] Every `section.settings.*` / `block.settings.*` used in Liquid has a
      matching `id` in that file's `{% schema %}`
- [ ] Every `{% render %}` and `{% section %}` target file exists
- [ ] **Every section that declares `blocks` is explicitly populated** in the
      templates that use it — `presets` do not apply to JSON templates
- [ ] No filter call nested inside another filter's argument list
- [ ] Variant selection posts a real `id` — not `options[...]` — inside a
      `{% form 'product', product %}` with a submit button
- [ ] Price reads from `selected_or_first_available_variant`
- [ ] **Price actually updates when the variant changes** — the handler exists
      and is wired to every `[data-price]`
- [ ] Sticky ATC checks `boundingClientRect.top < 0`, not just `isIntersecting`
- [ ] CSS exists for both states of the sticky bar's visibility toggle
- [ ] Template checks use `request.page_type ==`, not `template contains`
- [ ] Hand-authored HTML attributes use `| escape`; `image_tag`/`link_to`
      arguments do **not** (they escape internally — double-encoding is a bug)
- [ ] Every `var(--…)` you reference exists in the base theme you derived from
      (Dawn and Horizon use different token names)
- [ ] **Empty-state pass** — renders correctly with no hero image, no reviews,
      no product images, one variant
- [ ] `shopify theme check` clean, if the CLI is available
- [ ] `layout/theme.liquid` sits at the **archive root**, no wrapping folder
- [ ] Old archive deleted before re-zipping — `zip` updates rather than
      replaces, so deleted files otherwise survive into the handover
- [ ] No `.DS_Store`, `__MACOSX/`, `.git/`, `.gitignore` or `.env` in the zip

**Handover gate — the operator confirms, not you.** On this path you usually
can't upload the file yourself (Shopify's file inputs sit in shadow DOM), so
this one is requested and reported, never self-certified:

- [ ] Operator confirms the archive imported and published successfully

---

## K. Final read-through

Open the store cold, on a phone, and ask: *would I give this site my card?*

If any part of the answer is "probably", find the reason and fix it before launch.
