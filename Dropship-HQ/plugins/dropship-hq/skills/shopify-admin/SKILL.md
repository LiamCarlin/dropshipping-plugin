---
name: shopify-admin
description: Drive the Shopify admin through browser automation — create discounts, upload product media, edit rich-text descriptions and pages, configure shipping, and verify every write actually landed. Use whenever you are operating admin.shopify.com through Claude in Chrome or any browser tool, including when a store build, ads setup, or product import needs a change made in the admin rather than in theme code. Also use when an admin page renders blank, a dropdown ignores clicks, a file upload has no reachable input, or a save reports success but the storefront still shows the old value.
---

# Shopify Admin Driver

The Shopify admin is a hostile automation target. Much of it is web components
with closed-ish shadow roots, some of it renders in cross-origin iframes, and it
will cheerfully report a successful save that never happened.

This is the map: what works, what doesn't, and the exact techniques for the
parts that resist. All of it is from live sessions, not documentation.

## Before anything else

**Verify writes against the storefront, never the admin form.** The admin editor
shows you your own unsaved text. The storefront shows what Shopify stored.

```js
const d = await (await fetch('/products/HANDLE.js', {cache:'reload'})).json();
/expected phrase/i.test(d.description);
```

**A blocked navigation is a failed save.** If your browser tool reports a
"Leave site? — unsaved changes" dialog after you clicked Save, the save did not
land. Click Save again and re-verify. This happens often enough to assume it.

**Don't batch navigate + click + type in one call.** Forms reset between the
navigation settling and the input landing. One action per call, verify, proceed.

## What is genuinely unreachable

Stop early on these rather than burning a session. Three attempts, then hand off
with precise instructions.

| Surface | Why | Hand to the operator |
|---|---|---|
| **Themes page / theme upload** | Renders in cross-origin iframes; no reachable file input | "Online Store → Themes → Add theme → Upload zip → Publish" |
| **Theme editor**, sometimes | Loads blank through a remote browser; occasionally recovers after a wait | Retry once with a 5s wait, then hand off |
| Anything requiring banking or identity | Prohibited regardless of reachability | Shopify Payments setup is always theirs |

**Settings pages often need a second load.** A blank Settings panel is usually
not fatal — navigate to it again before concluding it's blocked. This recovers
Payments, Shipping and most others.

## Technique 1 — Dropdowns that ignore clicks and keystrokes

Shopify's newer admin uses `<s-internal-select>` web components. Clicking opens
nothing, arrow keys do nothing, and `document.querySelectorAll('select')`
returns an empty list. This blocks discount creation, among other things.

**There is a real `<select>` inside the shadow root.** Drive it with the native
value setter so the framework's change handler fires:

```js
const set = (label, val) => {
  const host = [...document.querySelectorAll('s-internal-select')]
    .find(x => x.getAttribute('label') === label);
  const sel = host.shadowRoot.querySelector('select');
  Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value')
    .set.call(sel, val);
  sel.dispatchEvent(new Event('input',  {bubbles:true, composed:true}));
  sel.dispatchEvent(new Event('change', {bubbles:true, composed:true}));
  return sel.value;
};
set('Discount value', 'FIXED_AMOUNT');
set('Applies to',     'PRODUCTS');
```

Read the options first — the values are enum strings, not the visible labels:

```js
[...document.querySelectorAll('s-internal-select')].map(e => ({
  label: e.getAttribute('label'),
  opts: [...e.shadowRoot.querySelector('select').options].map(o => [o.value, o.textContent])
}));
```

`composed: true` matters. Without it the event doesn't cross the shadow
boundary and nothing updates.

## Technique 2 — File inputs with no visible input

Product media, and other drop zones, hide their `<input type="file">` inside
`<s-internal-drop-zone>` shadow roots. `find`-style element lookups won't see
them. Never click a file input — it opens a native dialog you can't touch.

Walk the shadow roots to locate it:

```js
let target = null;
const walk = root => root.querySelectorAll('*').forEach(el => {
  if (el.tagName === 'INPUT' && el.type === 'file' && el.multiple
      && (el.accept || '').includes('video/mp4')) target = target || el;   // media zone
  if (el.shadowRoot) walk(el.shadowRoot);
});
walk(document);
```

Then attach files. If the assets are already in Shopify Files, fetch them from
the CDN in-page and build `File` objects — no upload tool required:

```js
const dt = new DataTransfer();
for (const name of names) {
  const blob = await (await fetch(CDN_BASE + name)).blob();
  dt.items.add(new File([blob], name, {type: 'image/jpeg'}));
}
target.files = dt.files;
target.dispatchEvent(new Event('change', {bubbles:true, composed:true}));
```

**Fire `change` only.** Firing `input` and `change` both queued the batch twice
on a real run — 9 files became 18 pending uploads. If the media count jumps by
double, discard and redo with one event.

## Technique 3 — Rich text editors

Product descriptions and page content use a ProseMirror-style editor with no
reachable textarea and a "Show HTML" toggle that doesn't reliably expose one.
Direct DOM mutation is ignored.

**Triple-click selects the whole paragraph node.** Then type the replacement.

1. Screenshot, locate the paragraph by eye
2. `triple_click` on it — screenshot to confirm the selection covers the block
3. `type` the replacement
4. Repeat per paragraph; headings are separate nodes and keep their level
5. Save, then verify against the storefront

Editing one paragraph at a time is more reliable than replacing the whole body,
and it preserves surrounding formatting for free.

## Technique 4 — Reading state without the UI

The storefront JSON endpoints are faster and more truthful than scraping the
admin. Use them constantly.

```js
await (await fetch('/products/HANDLE.js')).json()   // variants, media, description
await (await fetch('/cart.js')).json()              // totals, discounts applied
await (await fetch('/products/HANDLE')).status      // route health
```

To enumerate admin resource IDs, read the links rather than clicking through:

```js
[...document.querySelectorAll('a[href*="/products/"]')]
  .map(a => a.getAttribute('href')).filter(h => /\/products\/\d+/.test(h));
```

Note: some browser tools refuse to return strings containing query parameters.
Strip or summarise URLs before returning them from injected JS.

## Technique 5 — Caches lie

A tab holds old CDN responses. `img.naturalWidth` reported 504px while the
server was serving 1122px, which sent a whole debugging session in the wrong
direction.

Diagnose from a fresh fetch, never from a rendered element:

```js
const b = await fetch(url.split('?')[0] + '?width=1600', {cache:'no-store'})
  .then(r => r.blob()).then(createImageBitmap);
({w: b.width, h: b.height});
```

Adding an unknown query parameter to a Shopify CDN URL returns an undecodable
response — don't cache-bust that way. Use `{cache:'no-store'}`.

Tell the operator to hard-refresh after any asset fix, or they'll see the cached
version and conclude you didn't do it.

## Recipes

`references/recipes.md` has step-by-step sequences for the tasks that come up
every build: multi-buy automatic discounts, CSV product import, free-shipping
thresholds, and product media replacement.

## Permission boundary

These stay with the operator no matter how reachable they look:

- Shopify Payments setup, banking, identity verification
- Anything that spends money or places an order
- Changing account-level or security settings
- Accepting terms or granting app permissions

Configuration in service of a build the operator asked for — discounts, shipping
rates, product content, theme settings — is in scope. When in doubt, do the
reversible thing and tell them what you changed.

---

## Plugin contract

Read `config/thresholds.md` for every number (break-even, kill/scale gates, creative counts, transfer caps). Never hardcode a threshold in this file.

Read `config/operator.md` for standing preferences. Do not re-ask questions that file already answers.

On completion, follow the write-if-present contract in `config/state.md`: if `~/Documents/DropshipHQ` exists, write this run's result into the product record and append one entry to `history[]`. If it doesn't exist, run and report normally — never block on it.
