# After Launch: Integrations and Diagnosis

Two situations bring you back to a finished store: a fulfillment app has synced, or the operator is asking why nobody is buying. Both have the same first move — verify the mechanics before theorising.

## Dropshipping app syncs will break things

DSers, CJ, Zendrop and friends push product data into Shopify and can quietly do any of the following:

- **Rewrite the URL handle** to the supplier's raw marketing title. A clean `/products/brand-one` becomes `/products/led-phototherapy-massage-belt-...-weight-loss-...`, which both looks like dropshipping in the address bar and can smuggle a health claim into the URL.
- **Create a duplicate product** rather than updating the existing one, leaving two products with the same title.
- **Leave the original archived**, still holding the clean handle — so the handle can't be reused until it's freed.
- **Overwrite the description** with supplier HTML.
- **Add variants** the copy doesn't mention.

Any of these silently 404s hardcoded CTAs. A store can look completely fine while half its buy buttons are dead.

### The post-sync check

Run this after any product-level integration:

```js
// enumerate every product link on the homepage
Array.from(document.querySelectorAll('main a[href*="/products/"]'))
  .map(a => a.textContent.trim() + ' -> ' + a.getAttribute('href'))
```

Then confirm each URL returns a real page rather than the 404 template. Also check the product list for duplicates and for anything unexpectedly archived.

### Repairing a hijacked handle

The clean handle is usually held hostage by an archived duplicate. Free it first — rename the archived product's handle to `<handle>-backup` and decline the offered redirect, which would otherwise capture the URL you're trying to reclaim. Then set the live product's handle to the clean value and *accept* that redirect, so the ugly URL forwards. Archive rather than delete; the old product is a useful backup of the original description and media.

### Auto-fulfillment prerequisites

Mapping a product to a supplier requires the supplier account to be linked inside the fulfillment app — mapping silently fails to persist without it. That link is an OAuth login, which means the operator has to do it. Check it early rather than debugging a mapping that can never save.

Also confirm the app is pointed at the right store; these tools hold multiple stores and default to whichever was connected first.

## "We're getting traffic but no sales"

Work through this in order. Stop at the first thing that's broken — it's usually sufficient.

### 1. Do the buy buttons resolve?

Crawl the links as above. A 404'd closing CTA — the button someone clicks *after* being convinced — is invisible in analytics and fatal to conversion.

### 2. Can checkout actually complete?

Check that a payment provider is active and accepting. A store on a trial with no provider, or still password-protected, will show sessions and add-to-carts and zero orders forever.

### 3. How much of that traffic is real?

Sessions concentrated in a data-center location are bots, not shoppers. Boardman, Oregon is the clearest example — it's a large AWS region, and crawlers, uptime monitors, link-preview fetchers, and scrapers all originate there. Ashburn VA, Council Bluffs IA, and The Dalles OR behave similarly.

Supporting signals: no referrer data, an unusually high desktop share for a consumer impulse product (real paid-social traffic runs heavily mobile), and sessions arriving in flat regular intervals.

### 4. Is the sample big enough to mean anything?

It usually isn't. A healthy store at 2–3% expects roughly two orders per 83 sessions; observing zero is ordinary variance, not a signal. Strip bot traffic and the real sample is often half the reported number.

Somewhere north of 500 genuine, intent-matched sessions is where conversion rate starts carrying information. Below that, tell the operator plainly that they have a traffic problem rather than a conversion problem — optimising against noise produces confident changes with no basis.

### 5. Only now, look at the page

If mechanics are sound and the traffic is real and sufficient, then examine the funnel: is the buy box above the fold, is there social proof, does the delivery promise appear before checkout, does the mobile layout hold up. Note that cart-to-checkout completing at 100% — even on tiny numbers — is evidence the store itself isn't the blocker.

## Structural fix: put the buy box on the homepage

For a single-product store, making people click from homepage to product page is pure friction. Because the buy-box section takes a product setting (see `theme-architecture.md`), the homepage can lead with it and stack every persuasion section below, with a sticky Add to Cart following the scroll and the closing CTA anchoring back up to it.

Worth offering — but note honestly that it removes friction rather than creating demand. It won't fix a traffic problem.
