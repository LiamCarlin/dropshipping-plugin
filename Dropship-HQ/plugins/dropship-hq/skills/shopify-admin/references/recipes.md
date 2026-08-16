# Recipes — admin sequences that come up every build

Each of these has been run end to end. Follow the order; the failure notes are
where a run actually broke.

---

## Multi-buy automatic discounts (2 for $X, 3 for $Y)

Shopify has no native quantity-break discount. Two automatic "amount off
products" discounts, each with a minimum quantity, gets there — Shopify applies
whichever is better for the customer.

Worked example: unit $29, page promises 2 for $52 and 3 for $72.
So tier one is **$6 off at qty 2** and tier two is **$15 off at qty 3**.

1. Go straight to the creation URL — it skips the type picker:
   `/discounts/new?discountClass=PRODUCT&discountMethod=AUTOMATIC`
2. Click **Automatic discount**. The Sidekick panel may open and shift the
   layout — re-screenshot before the next click rather than reusing coordinates.
3. Title — customers see it in cart and at checkout, so write it as a benefit
   ("Two for $52"), not an internal code.
4. **Discount value → Fixed amount** and **Applies to → Specific products** via
   the shadow-DOM select technique in SKILL.md. Values are `FIXED_AMOUNT` and
   `PRODUCTS`.
5. Amount → the *total* off the order, because **"Only apply discount once per
   order" is checked by default.** Leave it checked; that's what makes the
   arithmetic match a bundle price.
6. Browse → tick the **parent product row** to select all variants at once.
7. **Minimum purchase requirements → Minimum quantity of items** → 2.
8. Save.
9. **Duplicate** for the second tier, then change title, amount and quantity.
   The title field frequently doesn't take on the first attempt after a
   duplicate — re-click and retype, and confirm it in the summary card on the
   right before saving.

**Verify with a real cart**, never by reading the discount page:

```js
const p = await (await fetch('/products/HANDLE.js')).json();
const v = p.variants.find(x => x.available);
for (const q of [1,2,3]) {
  await fetch('/cart/clear.js', {method:'POST'});
  await fetch('/cart/add.js', {method:'POST',
    headers:{'Content-Type':'application/json'},
    body: JSON.stringify({id: v.id, quantity: q})});
  const c = await (await fetch('/cart.js')).json();
  console.log(q, c.original_total_price/100, '→', c.total_price/100);
}
await fetch('/cart/clear.js', {method:'POST'});
```

Expect exactly the prices printed on the page. Anything else is a broken promise
at checkout.

---

## Free-shipping threshold

Settings → Shipping and delivery → the profile row → the rate's **⋯ → Edit
shipping option** → *Offer free shipping* → minimum order amount.

Failure notes:

- Triple-clicking near the field can select the **label** instead of the input.
  Click inside the input itself, then verify the value before moving on.
- The modal's **Done** button only commits the modal. There is a separate
  page-level **Save** in the top bar, and skipping it is silent. If navigation
  is then blocked by an unsaved-changes dialog, that's the tell.
- Cross-check against the number promised on the storefront. A page saying
  "free over $50" against a rate set to $70 overcharges every customer in
  between, and nothing in the admin will warn you.

---

## CSV product import

Fastest way to create a product with many variants, options and ordered images.

Columns that matter: `Handle`, `Title`, `Body (HTML)`, `Option1 Name/Value`,
`Option2 Name/Value`, `Variant Price`, `Variant Inventory Policy`, `Image Src`,
`Image Position`, `Image Alt Text`, `Variant Image`.

- Tick **"Overwrite products with matching handles"** to re-run the same import
  while iterating.
- The file input on the import dialog **is** in the main document — reachable
  with a normal file-upload tool, unlike the theme upload.
- **`Image Src` by URL can land a downscaled master.** Check afterwards with
  `product.js` and look for a constant pixel area across differently-shaped
  images. If you see it, upload full-resolution files directly to product media
  instead (Technique 2 in SKILL.md).
- Alt text is the fragile place to encode meaning — it doesn't survive
  re-uploading an image. Encode colourways in the **filename** and have the
  theme read that.

---

## Replacing product media

1. Open the product edit page directly by ID
   (`/products/<id>`) — clicking a row from the index is unreliable.
2. Locate the multiple-file input in the `s-internal-drop-zone` shadow root
   (Technique 2). The media zone is the one whose `accept` includes `video/mp4`;
   the others are single-image pickers for different fields.
3. Attach with `DataTransfer`, fire **`change` only**.
4. Watch the media count. `+2` becoming `+20` means the batch queued twice —
   **Discard** and redo with a single event.
5. Save, then confirm dimensions from the storefront:

```js
const d = await (await fetch('/products/HANDLE.js', {cache:'reload'})).json();
d.media.map(m => [m.src.split('/').pop().split('?')[0], m.width + 'x' + m.height]);
```

6. Delete the superseded media only after the new files are confirmed stored at
   full size.

---

## Editing pages and product descriptions

Content → Pages → the page, or Products → the product.

1. Screenshot and find the target paragraph visually.
2. `triple_click` it, screenshot to confirm the whole block is selected.
3. `type` the replacement.
4. For a heading, repeat separately — it stays a heading.
5. Save. If navigation is later blocked by an unsaved-changes dialog, the save
   failed: click Save again.
6. Verify on the storefront, with `{cache:'reload'}`.

Storefront pages are also the fastest way to audit copy across the whole site:

```js
for (const p of ['/pages/faq','/pages/about','/policies/refund-policy']) {
  const h = await (await fetch(p)).text();
  const d = new DOMParser().parseFromString(h, 'text/html');
  const hits = (d.querySelector('main') || d.body).innerText
    .split('\n').filter(l => /SEARCH_TERM/i.test(l));
  console.log(p, hits);
}
```

Use it after any positioning change — copy contradicting the new angle hides in
pages nobody thinks to re-read.
