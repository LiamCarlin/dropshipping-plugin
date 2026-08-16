# Custom Theme — build it in code, hand over a .zip

The second build path. `shopify-build.md` covers configuring a stock theme
through the admin. This file covers authoring a theme from scratch and
delivering it as an importable archive.

> **This file replaces only the theme-authoring part of the build.** Everything
> else in `shopify-build.md` still applies on this path: Basic plan + Shopify
> Payments, getting the product into the store, the app set (Search & Discovery,
> Forms, a review widget), checkout settings, and the browser-automation traps.
> Read both. `code-snippets.md` is written for the stock-theme path — its Custom
> CSS caps and "this disables theme updates" warnings don't apply here, but its
> markup patterns do.

---

## When to take this path

**Take it whenever you are driving Shopify through browser automation.**

Not a stylistic preference. The theme editor is a cross-origin React app with a
preview iframe, and through a remote browser it degrades to unusable: 30–60s
section loads, panels that render blank, native `<select>` elements that ignore
synthetic keyboard input, a sidebar that blocks injected JS on origin grounds,
and a code editor that 404s at both documented URL patterns. You can lose an
entire session to it and ship nothing.

Authoring files locally and handing over one `.zip` sidesteps all of it. The
operator uploads it in about fifteen seconds.

Also take this path when the look has to read as *designed* rather than
*configured*, when the same build must repeat across several stores, or when
the operator wants the source under version control.

**Stay with the stock-theme path** when the operator is at their own keyboard,
the design is within what presets and settings can express, and nobody needs the
source. A custom theme is a maintenance liability the operator now owns — don't
hand one over just because you can. If both conditions point different ways,
**browser automation wins**: a theme nobody can maintain still beats a store
that never got built.

---

## Minimum viable structure

```
assets/          theme.css, theme.js
config/          settings_schema.json, settings_data.json
layout/          theme.liquid, password.liquid
locales/         en.default.json
sections/        one .liquid per section + the section-group JSONs
snippets/        shared partials
templates/       index/product/cart/collection/page/404/search .json
                 + gift_card.liquid
```

### `theme.liquid` has two mandatory objects

This is the one that will actually hurt you:

```liquid
<head>
  {{ content_for_header }}   {# REQUIRED #}
</head>
<body>
  {{ content_for_layout }}   {# REQUIRED #}
</body>
```

`content_for_header` is what injects Shopify analytics, **web pixels — including
the Meta pixel**, app embeds (so: the review widget), Shop Pay, and hCaptcha.
Omit it and the theme still uploads, still renders, and still looks fine — while
tracking nothing. On a store whose entire premise is paid social, that is the
most expensive possible silent failure. Shopify's own docs note you can't even
save `theme.liquid` through the code editor or CLI without both objects present.

Two more, softer:

- **Include the `theme_info` object at the top of `settings_schema.json`.**
  Shopify documents it as metadata rather than a hard requirement, but a
  malformed or absent block is a known source of customizer trouble. Cheap
  insurance.
- **Ship `locales/en.default.json`.** Shopify requires a file designated
  `*.default.json`. Missing translations surface as blank strings on the
  storefront rather than an upload error, so this passes your import test and
  fails in front of customers.

---

## The defects that actually bite

Every item below was a real failure in a shipped build. Four of them make the
store look broken on first load, which is the worst possible moment.

### 1. `presets` do not populate blocks in JSON templates ⚠️ highest impact

A section's `presets` array only applies when a **merchant adds that section
through the editor**. When you place a section inside `templates/*.json`
yourself, presets are ignored entirely.

Symptom: sections render as empty shells on the freshly-imported theme. The
operator's first impression of your work is a blank page.

**Fix — write blocks explicitly into the template JSON:**

```json
{
  "sections": {
    "steps": {
      "type": "steps",
      "blocks": {
        "s1": { "type": "step", "settings": { "heading": "Wrap it" } },
        "s2": { "type": "step", "settings": { "heading": "Set your warmth" } }
      },
      "block_order": ["s1", "s2"]
    }
  },
  "order": ["steps"]
}
```

Keep the `presets` too — they're what makes the section reusable later. But
never rely on them for the initial render. **Grep every section that declares
`blocks` and confirm each one is populated in whichever template uses it.**

### 2. A pipe terminates the previous filter's argument list

The nastiest Liquid trap, because it fails silently.

```liquid
{# BROKEN — data-gallery-main is an argument to `default`, not to `image_tag` #}
{{ img | image_url: width: 900 | image_tag: alt: product.title | default: 'Product', data-gallery-main: '' }}
```

`|` ends the argument list. Everything after it belongs to the *next* filter.
`default`'s signature accepts an options hash, so it swallows `data-gallery-main`
without complaint. The attribute never reaches the tag, the gallery JS finds
nothing to bind to, and thumbnails stop working — with no error anywhere.

```liquid
{# CORRECT — resolve the fallback first, then pass one clean argument list #}
{%- assign img_alt = product.title | default: 'Product' -%}
{{ img | image_url: width: 900 | image_tag: alt: img_alt, data-gallery-main: '' }}
```

Rule: **never nest a filter call inside another filter's arguments.** Compute
with `assign` on the line above, every time.

*(No `| escape` on `img_alt` — see defect #10.)*

### 3. Variant selection must post a real `id`

`/cart/add.js` accepts `items`, `id`, `quantity`, `properties`, `selling_plan`,
`sections` and `sections_url`. It has **no concept of `options[...]`**. Dawn's
option-button markup posts `options[Size]` and relies on JavaScript to translate
that into a hidden variant `id`; copy the markup without the JS and the request
either posts the wrong variant or fails outright with a 422 "Cannot find
variant" — a dead Add to Cart button either way.

```liquid
{%- assign variant = product.selected_or_first_available_variant -%}

{% form 'product', product %}
  {%- if product.has_only_default_variant -%}
    <input type="hidden" name="id" value="{{ variant.id }}">
  {%- else -%}
    <select id="VariantSelect" name="id" data-variant-select>
      {%- for v in product.variants -%}
        <option value="{{ v.id }}"
                data-price="{{ v.price | money }}"
                {% if v.id == variant.id %}selected{% endif %}
                {% unless v.available %}disabled{% endunless %}>
          {{ v.title }} &mdash; {{ v.price | money }}
        </option>
      {%- endfor -%}
    </select>
  {%- endif -%}

  <button type="submit" name="add">Add to cart</button>
{% endform %}
```

A `<select name="id">` is unglamorous and always correct. Build option buttons
later, once there's revenue to justify the JS.

> `sections` / `sections_url` are how you re-render the cart drawer after an
> Ajax add without a page reload. Worth knowing they exist before you write your
> own drawer-refresh logic.

### 4. Price goes stale on multi-variant products

`product.price` is the *from* price and does not follow the variant selector.
Render from the selected variant:

```liquid
{%- assign variant = product.selected_or_first_available_variant -%}
<span data-price>{{ variant.price | money }}</span>
```

**And ship the handler** — without it, selecting a $79 variant leaves $49 on
screen, which is a pricing-accuracy problem, not a polish one:

```js
var sel = document.querySelector('[data-variant-select]');
if (sel) {
  sel.addEventListener('change', function () {
    var price = sel.options[sel.selectedIndex].dataset.price;
    document.querySelectorAll('[data-price]').forEach(function (el) {
      el.textContent = price;
    });
  });
}
```

Give the sticky-bar price a `data-price` attribute too, so one handler updates
both. On single-variant products none of this is visible — which is exactly why
it ships broken.

### 5. A hero with `overlay: true` and no image collapses to zero height

The height was coming from the image. Ship the theme before the operator uploads
a hero and the homepage opens on nothing.

Give every image-backed section a `min-height` in CSS and a solid background
fallback. Never let a section's height depend solely on an asset that may not
exist yet.

### 6. The sticky add-to-cart bar shows on page load

`!entry.isIntersecting` is already true before the user has scrolled anywhere,
because the target starts below the viewport.

```js
new IntersectionObserver(function (entries) {
  var e = entries[entries.length - 1];
  var show = !e.isIntersecting && e.boundingClientRect.top < 0;
  bar.classList.toggle('is-visible', show);
}, { threshold: 0 }).observe(target);
```

`boundingClientRect.top < 0` is what distinguishes *scrolled past* from *not yet
reached*. If you use the `is-visible` class rather than `code-snippets.md`'s
`bar.hidden` approach, **make sure the CSS for both states exists** — a class
nothing styles is a bar that never appears.

### 7. `template contains 'product'` matches pages it shouldn't

It returns true for `page.product-care`, `page.product-comparison`, and any
other page handle containing the string.

Use `request.page_type == 'product'` — that's the form `code-snippets.md` uses,
so staying consistent avoids two idioms for one trap. `template.name ==
'product'` also works.

### 8. `rgba(var(--token), .9)` against a Horizon color token

Horizon's scheme variables hold **complete colors** (`rgb(255, 255, 255)`), not
the bare triplet `rgba()` needs. The declaration is invalid, the browser drops
it, and your sticky bar is fully transparent.

Horizon ships a triplet alongside it — use that:

```css
background: rgba(var(--color-background-rgb), .9);
/* or, without needing a triplet at all: */
background: color-mix(in srgb, var(--color-background) 90%, transparent);
```

**Also check which token names your base theme actually uses.**
`--color-button` / `--color-button-text` are **Dawn** names. Horizon uses
`--color-primary-button-background` / `--color-primary-button-text`. Referencing
Dawn's names in a Horizon-derived theme silently falls through to your fallback
value, so the button renders in the hardcoded color forever and never picks up
the merchant's scheme.

### 9. Cast before date arithmetic (defensive)

`'now' | date: '%s'` returns a string. Liquid coerces numeric strings in
`plus`/`times`/`minus`, so this usually works — but the cast is free and makes
the intent obvious:

```liquid
{%- assign now_s = 'now' | date: '%s' | times: 1 -%}
```

Full dated-delivery snippet in `code-snippets.md` §2. Use that one rather than
rewriting it.

### 10. Escape hand-authored attributes — but not `image_tag` arguments

`image_tag`, `link_to` and friends **already HTML-encode** the values you pass
them. Adding `| escape` produces double-encoded output, so a screen reader
announces `Bob&#39;s Belt` literally.

- `<div title="{{ product.title }}">` — hand-authored, needs `| escape`
- `image_tag: alt: img_alt` — filter escapes it for you, don't

---

## Validate before you zip

Never hand over an archive you haven't run these against. The last build had
**sixteen** defects on first pass; every one was caught here rather than by the
operator.

1. **`theme.liquid` contains `{{ content_for_header }}` and
   `{{ content_for_layout }}`.** Grep for both. Nothing else on this list
   matters if tracking is dead.
2. **JSON parses.** Every file in `config/` and `templates/` through a real
   parser. A trailing comma in one template kills the whole import.
3. **Schema/usage agreement.** Every `section.settings.*` and `block.settings.*`
   referenced in Liquid has a matching `id` in that file's `{% schema %}`.
   Typos here render as blanks, not errors.
4. **Every `{% render %}` and `{% section %}` target exists.**
5. **Every section declaring `blocks` is populated** in the templates that use
   it — defect #1.
6. **No nested filter calls in filter arguments** — grep `image_tag:` lines
   containing a second `|` and read each one.
7. **Every CSS custom property you reference exists in the base theme.** Grep
   your CSS for `var(--` and check the names against the theme you derived from.
8. **Empty-state pass.** Render mentally with no hero image, no reviews, no
   product images, one variant. That is the operator's first load.
9. **`shopify theme check`** if the CLI is available. Not a substitute for 1–8 —
   it won't catch the pipe trap or the presets trap.

## Packaging

`layout/theme.liquid` must sit at the **archive root**. The most common upload
failure is a wrapping folder that pushes everything one level down.

```bash
cd <theme-dir>
rm -f ../my-theme.zip
zip -r ../my-theme.zip . \
  -x '*.DS_Store' -x '__MACOSX/*' -x '.git/*' -x '.gitignore' -x '.env'
```

**The `rm` is not optional.** `zip` *updates* an existing archive rather than
replacing it, so on a second pass every file you deleted during validation is
still in there alongside the corrected one.

Zip the *contents* from inside the directory, not the directory itself.

## Handover

Send the `.zip` with instructions this short:

> Online Store → Themes → Add theme → Upload zip file → Publish.
>
> Theme settings to set: brand colors, announcement bar messages, hero image.

You cannot verify the import yourself on this path — file upload in Shopify
admin is usually unreachable to automation (shadow DOM). So:

- **Your gate** is `shopify theme check` plus the validation list above.
- **The operator's gate** is confirming the theme imported and published.

Ask them to confirm, and list explicitly every setting still needing a real
value and every placeholder currently visible on the storefront. See
`regulated-claims.md` on why unverified specs must never ship as live text.
