# Live QA — prove it works on the published store

`references/qa-checklist.md` covers content and compliance. This file covers
**behaviour**, and it exists because a build passed content QA while the size
picker, the colour picker, the price display and the quantity tiers were all
dead at once. The operator found it by clicking.

Everything here runs against the **published storefront URL**, not a preview and
not your local files.

## The one-bug-four-symptoms lesson

All four dead features had a single cause: a variant-data lookup scoped to the
wrong element, returning `null`, throwing before anything initialised. It
produced **no console error the operator would ever see** and no visual
difference until you clicked.

So: when several interactive features are dead at once, look for one shared
dependency before debugging them separately. And guard every lookup that can
return null with an explicit, logged failure rather than an exception.

## The scripted pass

Run this first — it's seconds and catches most of it.

**Every internal link resolves.** Broken nav is the fastest way to look fake,
and JSON-template routing bugs produce silent 404s.

```js
const hrefs = [...new Set([...document.querySelectorAll('a[href^="/"]')]
  .map(a => a.getAttribute('href')))];
const bad = [];
for (const h of hrefs) { const r = await fetch(h); if (r.status !== 200) bad.push([h, r.status]); }
bad;
```

**No link goes to a collection** (one-product stores).

```js
hrefs.filter(h => h.includes('/collections'));   // must be empty
```

**The cart honours what the page promises.** Test the real endpoint at every
tier you advertise:

```js
const p = await (await fetch('/products/HANDLE.js')).json();
const v = p.variants.find(x => x.available);
for (const q of [1, 2, 3]) {
  await fetch('/cart/clear.js', {method:'POST'});
  await fetch('/cart/add.js', {method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify({id: v.id, quantity: q})});
  const c = await (await fetch('/cart.js')).json();
  console.log(q, c.original_total_price/100, '→', c.total_price/100);
}
await fetch('/cart/clear.js', {method:'POST'});
```

Every number must match the buy box exactly. **A tier promised on the page and
missing in Discounts is a broken promise at checkout** — the single worst defect
class, because it fails at the moment of payment.

Where two automatic discounts overlap, confirm Shopify picks the better one for
the customer at each quantity. Don't assume; the loop above tells you.

## The manual pass

Scripted checks can't see these. Click them.

- [ ] **Every size / colour / variant option** — selection registers visually,
      price updates, the gallery reacts
- [ ] **Add to cart** with a variant selected, and with none selected
- [ ] **Sticky ATC** appears on scroll and adds the *selected* variant
- [ ] **Every accordion** opens and closes
- [ ] **Size-guide modal** opens, closes on overlay click and on Escape
- [ ] **Every button that looks like a link** — a button styled invisible is
      still "broken" to the operator
- [ ] **Mobile viewport**, on a phone-sized window, not a resized desktop

### Buttons that render invisible

A link-style button inheriting a filled button's `color` renders as
near-white-on-cream. It's present, clickable and completely invisible — and it
reads to the operator as "the buttons don't work."

Screenshot the page and *look at it*. Contrast bugs are invisible to link
checkers and obvious to eyes.

## Variant form correctness

`/cart/add.js` has no concept of `options[...]`. The form must post a real
variant `id`:

```html
<select name="id" hidden>
  {% for v in product.variants %}
    <option value="{{ v.id }}" {% unless v.available %}disabled{% endunless %}>
      {{ v.title }}
    </option>
  {% endfor %}
</select>
```

Swatches and size buttons drive that select. If they don't, the picker is
decorative and add-to-cart silently posts the wrong variant.

## Verify writes, always

Admin UIs report success and change nothing. This is the normal failure mode,
not an edge case — a product description saved cleanly in the editor, the save
bar disappeared, and the storefront still served the old text.

After any admin write, **read it back off the storefront**:

```js
const d = await (await fetch('/products/HANDLE.js', {cache:'reload'})).json();
/new phrase/i.test(d.description);
```

If a "Leave site?" dialog blocks navigation afterwards, the save didn't land.
Click Save again and re-verify.

## Sign-off

Don't say "it's working." Say what you tested and what it returned — the cart
totals at each tier, the count of links checked, the variants clicked. The
operator is going to check anyway; showing the evidence is what makes the next
report believable.
