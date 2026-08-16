# Theme Architecture

How to build a bespoke Online Store 2.0 theme from nothing. Structure only — every colour, font, and word comes from the operator's direction.

## Build order

Dependencies run downhill; building out of order means rewriting.

1. `layout/theme.liquid` — document shell, `content_for_header`, section groups, CSS/JS includes
2. `assets/base.css` — design tokens first, then components
3. `assets/theme.js` — vanilla, no framework
4. `snippets/` — icons, price, meta tags, delivery estimate, product card
5. `sections/` — buy box **first**, then the rest
6. `templates/*.json` — presets filled with the real copy
7. `config/settings_schema.json` + `settings_data.json`
8. `locales/en.default.json`

## File inventory

A one-product store needs roughly this. Names are conventional; the structure is what matters.

```
layout/          theme.liquid, password.liquid
assets/          base.css, theme.js, <product images>
snippets/        icon, price, meta-tags, delivery-estimate, product-card, flex-image
sections/        header, footer, announcement-bar, cart-drawer,
                 header-group.json, footer-group.json,
                 main-product, main-collection, main-cart, main-page,
                 main-search, main-404, main-blog, main-article, main-password,
                 contact-form,
                 hero, trust-bar, feature-media, statement, how-it-works,
                 comparison-table, faq, newsletter, closing-cta, apps
templates/       index, product, collection, cart, page, page.contact,
                 page.faq, search, 404, blog, article, password (all .json)
                 gift_card.liquid, customers/*.liquid
config/          settings_schema.json, settings_data.json
locales/         en.default.json
```

## Structural decisions worth repeating

These are the ones that paid for themselves.

### The buy box takes an optional product setting

Give the buy-box section a `product` setting and fall back to the global `product` object:

```liquid
{%- liquid
  assign pdp = product
  if section.settings.product != blank
    assign pdp = section.settings.product
  endif
-%}
{%- if pdp != blank -%}
  ...render using pdp...
{%- endif -%}
```

One component then powers the product template *and* a homepage that leads with the buy box — no duplicated markup, no drift. Guard on blank so it degrades quietly rather than erroring when nothing is picked.

### Accept `@app` blocks

Add `{ "type": "@app" }` to the buy box's blocks, and ship a generic `apps` section for full-width widgets:

```liquid
{%- for block in section.blocks -%}
  {%- if block.type == '@app' -%}
    <div {{ block.shopify_attributes }}>{% render block %}</div>
  {%- endif -%}
{%- endfor -%}
```

Without this there is nowhere to put a review widget, and the operator discovers it only after installing the app. Have the standalone `apps` section render nothing when it has no blocks, so an unfilled slot doesn't leave an orphan heading on the live site.

### Bundle fallback images

```liquid
{%- if image != blank -%}
  {{ image | image_url: width: 2400 | image_tag: ... }}
{%- elsif fallback != blank -%}
  <img src="{{ fallback | asset_url }}" alt="{{ alt | escape }}" loading="{{ loading }}">
{%- endif -%}
```

The theme then looks finished the moment it's published, instead of showing placeholder boxes until someone uploads to every section.

### Compute the delivery date in Liquid

```liquid
{%- liquid
  assign now_seconds = 'now' | date: '%s' | plus: 0
  assign min_date = now_seconds | plus: min_offset | date: '%b %-d'
  assign max_date = now_seconds | plus: max_offset | date: '%b %-d'
-%}
```

Driven by two theme settings for min/max days. It recomputes every day with no maintenance, and the same snippet can be reused in the cart drawer and cart page so the promise is identical everywhere.

### Put operational truth in theme settings

Shipping window, free-shipping threshold, guarantee line, support email, business address, and any category disclaimer belong in `settings_schema.json`, not hardcoded in twenty sections. When a promise changes — and it will — it changes in one place.

## The buy box, top to bottom

Order matters; this sequence tests well and generalizes.

1. Eyebrow / vendor
2. `<h1>` title (allow a heading override for landing-page use)
3. Optional subheading
4. Price, with compare-at only if the higher price was ever real
5. App block slot (star rating lands here)
6. Benefit bullets — benefit first, the proving feature in parentheses
7. Variant selector as pills; render nothing when there's a single default variant
8. Add to Cart with the live price in the label
9. Trust triad directly beneath the button
10. Dated delivery estimate
11. Accordions: what's in the box, specs, a brand-carrying one, shipping & returns

Below the fold: comparison table, how-it-works, reviews, FAQ, closing CTA.

The strip immediately under Add to Cart is the highest-value space on the page. Leave it empty and the page reads unfinished.

## JavaScript

Keep it vanilla and small — roughly 16KB minified is plenty for: announcement rotation, nav and cart drawers, AJAX add-to-cart with section re-render, variant → price/availability/URL sync, gallery scroll-snap with thumbnails, sticky ATC via IntersectionObserver, and scroll reveal.

Two details that cause real bugs:

- Re-render the cart drawer from `?sections=cart-drawer` after every mutation rather than hand-patching the DOM.
- Read the money format from `shop.money_format` into a JS global; hardcoding `$` breaks every non-USD store.

## CSS

Tokens at the top (`:root`), components below, mobile-first with `min-width` queries.

Provide a `px`/`vh` fallback before any `svh`/`dvh` value — unsupported units silently collapse a full-height hero to nothing:

```css
min-height: min(92vh, 860px);
min-height: min(92svh, 860px);
```

## Validation

```bash
shopify theme check --path <theme>
python3 -c "import json,glob; [json.load(open(f)) for f in glob.glob('<theme>/templates/*.json')]"
```

Both clean before packaging.

## Versioning

Bump `theme_version` in `settings_schema.json` on every rebuild and name the zip to match. Uploading a theme **replaces template JSON**, so anything added through the customizer — app blocks especially — must be re-added after each publish. Say this every time you hand over a new version; it is the most common post-delivery surprise.
