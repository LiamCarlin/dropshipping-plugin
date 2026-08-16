---
name: store-setup
description: Take a freshly purchased Shopify plan to a store that can accept a real first sale — markets, currency, DSers product import and variant mapping, shipping rates, taxes, policy pages, notifications, and verification tests that prove money actually moves. Use when the user says "set up my Shopify", "configure the store backend", "get the store ready", "here's my store link", "import the product", "my store isn't taking orders", "set up shipping", or hands over a Shopify URL before a build.
---

# Store Setup

From a bought Shopify plan to a store that can take money. Driven through the browser end to end.

Split from `/store-build` deliberately: a beautiful store that can't complete checkout is worth nothing, and these two fail differently. This runs first.

**`references/shopify-setup.md` is the authority for every step here** — current as of August 2026, with a source link on every claim, every documented DSers failure mode, and the exact settings that silently block a sale. Read it before touching the admin. This body is the runbook; that file is the detail.

Browser technique — shadow-DOM dropdowns, buried file inputs, verify-off-the-storefront — is in `../shopify-admin/SKILL.md`.

## The operator boundary

Some steps legally cannot be automated: identity verification, banking, 2FA, OAuth consent, DNS at an external registrar.

**When you hit one, stop and ping the chat.** Say exactly what's needed, why it can't be done for them, and what to click. Wait, then verify the result yourself. Never attempt to enter personal, banking or identity information.

The full `[H]` / `[A]` split is tabulated at the end of `references/shopify-setup.md`.

## Order of operations

Follow this sequence. Several steps are irreversible or expensive to undo later.

### 1 · Store details, currency, markets

**Currency must be right before the first sale.** Changing it later is a numeric relabel, not a conversion — a $20 product becomes 20 of the new currency, shipping rates don't update, and gift cards with balances break. Owner-only, so it's `[H]`.

**Markets is the single most common silent checkout blocker.** Customers in an inactive market can browse and then fail at checkout. Confirm the US market is Active. Any market being advertised into must be active **and** have a matching shipping zone — activating a market without a zone still fails.

### 2 · Payments `[H]`

Ping the operator. Shopify Payments needs SSN/ITIN or EIN, bank details, and a Proof of Liveness selfie plus photo ID that only the store owner can complete. Two-step authentication enrolment is also theirs.

Tell them what's needed up front so it's one interruption, not four. Then verify activation yourself.

Watch for PayPal quietly enabling itself as a second gateway — see §2.6 of the reference.

### 3 · DSers — connect, import, map, price, push

App install and the AliExpress account link are `[H]` (OAuth). Everything after is automatable.

Order matters: **edit, price, map, then push.** Pushing before mapping is the most common way to end up with a product that looks right and can't fulfil.

Known failure modes, all documented with fixes in §5.4:

| Symptom | Cause |
|---|---|
| Push rejected | Over 100 variants — Shopify's hard limit |
| "Token error" | Stale session. Re-open DSers from the installed apps list, retry |
| Mapping won't save | Incomplete Basic mapping — at least one variant must be mapped in Basic |
| Nothing happens at all | Store was removed from DSers. Re-add it |

**Verify the import landed by reading the storefront, not the DSers UI.** Fetch `/products/<handle>.js` and confirm the variants, prices and images are actually there. §5.6 has the procedure.

Set prices from the `economics` block written by `/product-source` — retail price and the quantity tiers. Do not re-derive them.

### 4 · Publish and inventory

Product published to the Online Store channel. Inventory settings such that it's purchasable — for dropshipping that normally means "continue selling when out of stock", since you hold no stock. §1.3.

### 5 · Shipping

Profiles, zones and rates for every market being advertised into. A market with no rate cannot check out — this is the second-most-common silent blocker, and §3.2 lists every documented cause of a missing rate.

§3.4 has the rate-model recommendation for a one-product dropshipping store. Set delivery estimates honestly against the supplier's real ship time from `/product-source` — per `../store-build/references/store-blueprint.md`, dated delivery beats durations and lifts conversion.

### 6 · Taxes

State registration decision is `[H]`. Configuration after that is automatable. §4 covers what Shopify handles automatically and what nexus means practically for a small dropshipper, including the 2025/26 changes.

### 7 · Policy pages

Generate, then **rewrite in brand voice** — the generators produce adequate skeletons, not finished pages, and they don't cover what a dropshipper specifically must disclose about overseas shipping times and returns. §6, plus `../store-build/references/trust-compliance.md`.

No `[INSERT]` placeholders survive to publish.

### 8 · Notifications and sender domain

Edit the order-confirmation and shipping templates so a long ship time doesn't read as a problem — set the expectation in the email the customer actually opens. §7.3.

Sender-domain authentication needs DNS records; `[H]` if the domain is external.

### 9 · Facebook & Instagram channel — **not here**

**Do not install the Facebook & Instagram sales channel in this skill.** It belongs to `/ads-setup`, which owns the whole Meta foundation — Business Manager, Page, ad account, pixel, dataset and Conversions API.

The reason is not tidiness. The channel is the mechanism that wires the pixel and CAPI, it is the documented buggy step (§8.4), and connecting it from two places is itself a failure mode. One skill owns it, end to end.

If the operator asks for it here, point them at `/ads-setup` and move on.

### 10 · Verify

Three tiers, per §9:

1. **Checkout mechanics** in test mode — add to cart, reach checkout, complete, for every active market
2. **A real card transaction** `[H]` — the only test that proves money moves. Ping the operator to run one, then refund it
3. **Tracking and legal** — pixel fires, policy pages resolve, notifications send

Then run `../ads-run/scripts/preflight_store.py`. Exit 1 means nothing is purchasable — report that immediately and plainly, because it blocks the entire pipeline.

Remove the store password last.

## Write to HQ and hand over

Write store IDs, the Shopify product ID, handle and variant IDs into `vault.json` per `config/state.md`. Append the **Store setup** section to `MEMORY.md`: what's live, what's pending, and anything the operator still owns.

Per `config/operator.md`, finish with **an ordered list of what the operator must do** — what blocks sales, what's polish, and exactly where in the admin to click.

## Hard rules

- Never enter personal, banking, identity or payment information. Ping and wait.
- Verify every write against the storefront, never the admin form.
- Verify the DSers import against `/products/<handle>.js`, never the DSers UI.
- Currency and markets before anything else.
- Never report shipping as working without reaching checkout in each active market.
- Never claim the store can take money until a real transaction has been run.
- Never delete — archive.
