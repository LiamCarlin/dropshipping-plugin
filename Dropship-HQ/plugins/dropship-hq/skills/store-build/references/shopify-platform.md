# Shopify Build — theme, admin settings, apps, plan limits

Verified against shopify.com/help, shopify.dev and the Shopify changelog,
July 2026. Re-verify anything marked ⚠️ before relying on it.

---

## Theme: use Horizon, not Dawn

Shopify released the **Horizon** family in May 2025 — 10 free themes on a third
architecture tier called **Blocks**, above Online Store 2.0. Shopify's own
Help Center documents the three tiers (Vintage → OS 2.0 → Blocks) and its
performance guidance names "Horizon family themes" first.

**Why it matters here:** theme blocks are standalone, reusable, and nestable up
to 8 levels. That means you can compose a landing-page-style product page — icon
rows, comparison strips, guarantee bars, testimonial stacks — by drag-and-drop,
with no page builder app and no code. This is exactly the "simple, not fidgety"
requirement.

Dawn is still free, listed and actively updated, but has **no `blocks/`
directory** (verified against the Shopify/dawn repo). You get strictly fewer
editor capabilities for the same $0 and you hit the needs-code wall much sooner.

**How to tell a theme's tier:** look for a `blocks/` directory in the code editor.

> **Before you commit to configuring a stock theme, decide the build path.**
> If you are driving Shopify through browser automation, the theme editor is
> effectively unusable and you should author a custom theme and hand over a
> `.zip` instead. See `custom-theme.md` — that decision comes first and changes
> everything below.

### Preset selection

Install Horizon, then switch preset. All ten verified live in the Theme Store.

| Preset | Best for |
|---|---|
| Horizon (base) | General purpose, apparel, accessories |
| Pitch | Health, beauty, food & drink — bold visuals |
| Vessel | Home décor, wellness, handmade — minimalist |
| Dwell | Home décor, lifestyle, pet — warm |
| Fabric | Fashion, medium catalogs |
| Ritual | High-end fashion |
| Tinker | Tools, gadgets, novelty |
| Heritage | Artisan, craftsmanship stories |
| Savor | Food, beverage, gourmet |
| Atelier | Jewelry, arts & crafts |

**Non-Horizon fallbacks if a specific native feature is needed:**
- **Origin** — Shopify tags it for single-product stores; native product tabs + slideshow
- **Refresh** — native promo banners and ingredients lists; good for supplements/skincare
- **Colorblock** — the only free theme with a **native size chart**
- **Trade** — the only free theme with native volume pricing (B2B-oriented)

There are **23 free themes** live as of July 2026 — the 10 Horizon presets plus
Dawn, Spotlight, Crave, Trade, Refresh, Craft, Publisher, Origin, Ride, Studio,
Colorblock, Sense and Taste. Dawn is still actively updated (v15.5.0, June 2026);
it simply lacks the Blocks tier.

---

## Global settings — all no-code, in the theme editor

| Setting | Value | Where |
|---|---|---|
| Logo | ≤300px wide, alt text set | Theme settings → Logo |
| Favicon | 32×32 | Theme settings → Logo |
| Color schemes | Up to 21 available; use 3 | Theme settings → Colors |
| Typography | Heading + body picker; size scale 100–150% in 5% steps | Theme settings → Typography |
| Page width | 1000–1600px | Theme settings → Layout |
| Section spacing | up to 100px vertical | Theme settings → Layout |
| **Cart type** | **Drawer** | Theme settings → Cart |
| Sticky header | On | Header section |
| Quick add | On | Theme settings → Cards |
| Search suggestions | On | Theme settings → Search |
| Animations | Fade-in on scroll; skip 3D hover | Theme settings → Animations |
| Badges | Sale / Sold out position + style | Theme settings → Badges |

### Fonts — the exact situation

The Shopify font library is system fonts plus a curated set of Google Fonts,
served free on every plan. **You cannot upload a custom font through the font
picker on any plan** — that's a platform limit, not a Basic limit.

Workaround that needs no theme-code edit: upload the `.woff2` to
**Settings → Files**, copy its `cdn.shopify.com` URL, and write an `@font-face`
rule in the theme-level **Custom CSS** box. Custom CSS permits `@font-face`, and
URLs must be on `cdn.shopify.com` — which is where Files uploads live. `@import`
is banned, so you cannot pull Google Fonts that way.

Weigh it against speed: every webfont is an extra download. If you spend on one,
spend it on headings.

### Custom CSS box — real, but tightly capped

Two locations: **Theme settings → Custom CSS** (site-wide except checkout) and
at the bottom of **any section's settings panel** (scoped to that section).

- **Limits: 1,500 characters theme-wide, 500 per section.** It's a polish tool,
  not a stylesheet.
- Banned: `@import`, `@charset`, `@namespace`. In sections only `@media`,
  `@container`, `@layer`, `@supports` are allowed.
- Cannot target the `shopify-section` wrapper class. The `content` property is
  unavailable — no CSS-generated text or icons.
- URLs must be `cdn.shopify.com`.
- Stored as a setting, so it survives theme updates — but Shopify warns that a
  theme update can change class names and silently break your selectors.

### Metafields + dynamic sources — use these

The editor's "Connect dynamic source" (database icon) binds a text/image/rich-text
block to a product metafield or metaobject. This is the correct no-code way to
do per-product spec tables, care instructions, shipping-time text, or ingredient
lists across a catalog. It's how you avoid hand-editing 40 product descriptions.

---

## Editor limits

- 25 sections per template
- 1,250 blocks per template across all sections
- 8 levels of block nesting

---

## Theme updates — how customizations survive

- **All theme-editor customizations are always preserved.** Settings, section and
  block config, layout order, custom templates, app embeds — these live in
  `config/settings_data.json` and JSON templates, not Liquid.
- **Code edits are conditionally preserved** — kept if they don't conflict with
  the update; you get an explicit success/failure message and re-apply by hand on
  failure.
- **Automatic updates (bug/security) stop entirely once you edit theme code.**
  This is the real cost of going to code.

**The ladder — always work top-down:**

1. Theme blocks / sections in the editor → zero risk
2. Custom CSS box → survives updates
3. A **brand-new file** (`sections/custom-trust-bar.liquid`) → cannot conflict
   with an upstream diff, so it survives the merge. Prefix everything you create
   with `custom-`.
4. **Duplicate** a vendor section rather than edit it — copy
   `sections/main-product.liquid` → `sections/custom.main-product.liquid`, edit
   the copy, repoint the JSON template
5. One controlled global hook only: a single `{% render 'custom-globals' %}` line
   in `layout/theme.liquid`, everything else in the snippet + `assets/custom.css`
6. Prefer **app embeds** over pasting third-party scripts into `theme.liquid`

Never paste into vendor CSS/JS bundles or `main-*.liquid` directly.

---

## Apps — install these five, stop there

**Shopify first-party, free, zero storefront weight:**

| App | What it gives you |
|---|---|
| **Search & Discovery** | Filters, synonyms, search boosts, **related + complementary product recommendations** (your free upsell), search analytics. Day one. ⚠️ Currently 3.2★ with 2026 complaints about SKU search reliability. |
| **Shopify Forms** | Popups + inline forms, discount-on-signup, triggers, targeting. Replaces a paid popup app. |
| **Shopify Messaging** (was Shopify Email) | **10,000 free emails/month** on Basic, then $1/1,000. **Abandoned-checkout automations are always free and never count against the 10k.** |
| **Shopify Bundles** | Free. Fixed bundles and multipacks only — no mix-and-match, no quantity breaks. Don't mix digital + physical; a `/` in a product title breaks saving. |

**Reviews — Judge.me.** Free plan is genuinely unlimited: unlimited product and
store reviews, unlimited photo/video reviews, widget + star badge, carousels,
Google rich snippets. Paid tier $15/mo adds Q&A and CSS customization.
5.0★ / 42,000+ reviews. Junip is the alternative if you want the lightest
possible JS. Loox now has a free tier but its paid step-up is $49.99/mo.

⚠️ Judge.me's free plan includes AliExpress review sync. **Do not use it** — see
`trust-compliance.md`. It is an FTC violation, not a shortcut.

**Quantity breaks (fills the gap Shopify Bundles leaves):** Pumper Bundles —
free up to $300 of app-generated revenue, then $9.99. Bundler, Kaching, and
SMART Bundles are equivalent. Pick exactly one.

**Do not install:** page-speed apps (no app makes a Horizon store faster than not
installing the app), image optimizers (the CDN already does this), countdown
timers, trust-badge apps, currency converters you don't need.

**App budget:** Shopify publishes no number and any "5 apps max" figure you see
quoted is folklore. The defensible rule: apps that only run in admin (Bundles,
Search & Discovery config, Forms setup) cost nothing on the storefront; every app
injecting storefront JS costs INP. **4–6 storefront-facing apps is the ceiling.**
Uninstalling often leaves orphaned code — audit `theme.liquid` and app embeds
after removing anything.

---

## Basic plan — what's actually limited (July 2026)

| | Basic |
|---|---|
| Price | **$39/mo** ($29 annual) |
| Online card rate (US) | 2.9% + 30¢ |
| Third-party gateway fee | 2% — **0% if you use Shopify Payments** |
| **Staff accounts** | **0** |
| Inventory locations | 10 |
| B2B catalogs | 3 |
| Analytics | Full — all reports + custom data explorations |
| Markets | Unlimited |

**Commonly misreported, corrected:**

- **Staff accounts = 0**, but **collaborator accounts (freelancers/partners) are
  unlimited and don't count.** You can still give a developer or agency access on
  Basic — via a collaborator request, not a staff invite. This is the single most
  misreported Basic limitation.
- **Analytics is no longer gated.** The old "Basic = basic reports" tiering is gone.
- **Markets have no plan limit.** What *is* gated: contextual storefront/checkout
  experiences per market need Advanced or Plus.
- **B2B works on Basic** (3 catalogs). Used to be Plus-only.
- **Third-party carrier-calculated shipping rates are NOT available on Basic.**
- **Checkout — more available on Basic than commonly claimed.** Basic gets the
  checkout/accounts editor and can install: UI extensions on the **Thank You and
  Order Status** pages, **UI extensions on all customer-account pages**, **web
  pixel** app extensions, **post-purchase** app extensions, public apps built on
  **Shopify Functions**, and the free **Checkout Blocks** app (feature-limited).
  What Basic *cannot* do: customize the Information / Shipping / Payment steps,
  or use the Checkout Branding API (Plus only). Don't reject an app on the
  assumption that Basic is Thank-You-page-only.
- **`checkout.liquid` is dead** — shut off even for Plus in Aug 2025. Nobody edits
  checkout Liquid in 2026.

**Verdict: start on Basic.** The only limits that bite are the 2% third-party
gateway fee (avoid it with Shopify Payments) and 0 staff accounts. Neither
justifies Grow.

### Checkout actions available on Basic

- Enable **Shop Pay** and accelerated checkout buttons — Shopify reports Shop Pay
  converts up to 50% better than guest checkout, and merely *displaying* it drives
  ~5% lower-funnel lift (their numbers, self-interested but directionally consistent)
- Guest checkout as default — 18% of abandoners cite forced account creation
- Address autocomplete on
- All costs visible before the final step — 12% abandon over hidden totals

---

## Speed — what Shopify actually measures

The old Lighthouse 0–100 "speed score" is gone. **Web Performance reports** use
Real User Monitoring field data at the **75th percentile**. The summary evaluates
the **last 30 days** (selectable Today / 7 days / 30 days); 90 days is the data
*retention* limit, not the reporting window. Expect up to 36 hours of lag.

| Metric | Good | Poor |
|---|---|---|
| LCP | ≤ 2,500 ms | > 4,000 ms |
| INP | ≤ 200 ms | > 500 ms |
| CLS | ≤ 0.1 | ≥ 0.25 |

Because it's real-user field data: you need traffic before it says anything,
fixes take days to weeks to show, and visitor devices and countries affect it.
Don't chase it daily.

**Images — the CDN handles format for you.** Shopify inspects each request and
serves AVIF, WebP or JPEG automatically per image, plus gzip, HTTP/2,
minification and up to one year of browser caching. Your only job: upload at a
sensible source resolution (not 6000px heroes), JPG for photos, PNG only for
transparency. Don't install an image optimizer.

**Theme rules:** lazy-load below the fold, **never lazy-load above-the-fold
content** (the most common self-inflicted LCP wound), keep JS ≤16KB minified,
no React/Vue/jQuery in a theme, preload at most two critical resources per
template, and keep section count modest.

Why it's worth caring: +8.4% retail conversion and +9.2% AOV per **0.1 second**
of mobile speed improvement; product-detail → add-to-basket alone was +9.1%
(Deloitte / 55 for Google, 37 brands, ~20.5M sessions, data collected Oct–Nov
**2019**). Treat the magnitude as an upper bound — mobile hardware and networks
have improved since — but the direction is not in dispute.

---

## Build order

0. **Pick the build path** — stock theme via the editor, or a custom theme
   shipped as a `.zip` (`custom-theme.md`). Say which and why.
1. Basic plan + **Shopify Payments** (kills the 2% fee)
2. Install **Horizon**, pick the preset closest to the vertical
3. Change only colors, fonts, spacing — resist restyling everything
4. Cart = drawer, quick add on, sticky header on, announcement bar configured
5. Build the **product page** out of nested theme blocks. Metafields + dynamic
   sources for anything that repeats per product
6. Homepage, then nav and footer
7. Policy / About / Contact / FAQ pages
8. Install Search & Discovery, Forms, Judge.me. Stop.
9. Section-level Custom CSS for polish. Hitting 500/1,500 characters is the
   signal to write one `custom-globals` snippet instead
10. Add a quantity-break app only once traffic justifies it

---

## Getting the product into the store

The operator owns fulfilment, but you usually have to create the product record
before you can build a page against it. Two routes.

### Route A — a fulfilment app (DSers and equivalents)

Preferred when the operator has already connected one, because the supplier
link, variant mapping and order routing come with it.

Three failure modes, all seen live:

- **Regional supplier URLs don't resolve.** An `aliexpress.us` link is often
  rejected by the importer. Pull the canonical `.com` item ID out of the URL's
  `orig_sl_item_id` query parameter and import by ID instead. That works when
  the pasted URL doesn't.
- **The app may be bound to a different store.** A DSers account already linked
  to another Shopify store will import fine and then fail to push, or push
  somewhere else entirely. Check which store the app is bound to *before*
  importing, not after.
- **Pushing can silently do nothing.** Confirm the product actually appears in
  Shopify admin before building anything on top of it.

### Route B — create the product directly in Shopify

The reliable fallback, and often faster. Title, description, images, variants,
price and inventory policy entered by hand; the operator connects fulfilment
afterwards. Take this route as soon as Route A costs more than one retry —
you're building a storefront, not debugging someone's app connection.

Either way: **rewrite the title and description before saving.** Never let
supplier text land in the product record — see `regulated-claims.md`.

---

## Driving the admin through a browser

If you're operating Shopify admin via browser automation rather than handing
over instructions, these will cost you a session each.

**The theme editor is the main hazard.** 30–60s section loads, panels that
render blank, native `<select>` elements that ignore synthetic keyboard input,
a cross-origin sidebar that blocks injected JS, and a code editor that 404s at
both documented URL patterns. Don't plan a build around it — take the custom
theme path (`custom-theme.md`).

**File upload is frequently unreachable.** Shopify's file inputs sit inside
shadow DOM, so file-upload tooling often can't find them. Have the operator
upload images themselves, and build with placeholder-free markup that degrades
cleanly until they do.

**Rich-text editors will eat your work.** `Shift+Up` in a Shopify rich-text
field selects by *wrapped visual line*, not logical line. On a long policy page
this silently selects far more than intended — one keystroke deleted a complete
25-section terms of service. Select by clicking at the start of the target text
and shift-clicking at the end, and never use keyboard range-selection in these
fields. If you do destroy a policy page, the **Insert template** button
regenerates Shopify's default text; recover from there.

**Screenshot between every click in date and time pickers.** Opening a picker
reflows the page, so a coordinate read from the previous screenshot can land on
a different control. Anything that "didn't take" is usually this.

**Verify after every write.** Read the value back from the page. A click that
returned success and changed nothing is the normal failure here, not the
exception.
