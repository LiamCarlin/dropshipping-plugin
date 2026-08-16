# Shopify One-Product Dropshipping Store: Zero → First Real Sale

**Compiled 16 Aug 2026.** Every substantive claim is linked. Items marked ⚠️ are where sources disagree, are unverifiable, or look stale.

**Legend:** `[H]` = requires the human operator (identity, banking, 2FA, OAuth consent). `[A]` = safely automatable via browser automation. `[H/A]` = automatable but a human must approve/complete a step mid-flow.

---

## 0. Order of operations (do it in this sequence)

1. Store details + currency + markets `[A]` — currency must be right **before the first sale**
2. Shopify Payments application `[H]`
3. DSers connect → import → map → price → push `[H/A]`
4. Publish product to Online Store channel + inventory settings `[A]`
5. Shipping profile + rates + delivery estimates `[A]`
6. Taxes `[A]` (after `[H]` state registration decision)
7. Policy pages `[A]`
8. Notifications + sender-domain auth `[A]` (DNS `[H]` if domain is external)
9. Facebook & Instagram channel `[H]` (OAuth)
10. Test transactions `[A]`, then remove password `[A]`

---

## 1. Store settings that silently block a sale

These are the ones that let the storefront look perfect while checkout dead-ends.

### 1.1 Currency — set it before the first sale
- Set store currency in **Settings → Store details**. Shopify explicitly says to set store currency **before your first sale** ([account setup](https://help.shopify.com/en/manual/payments/shopify-payments/onboarding/account-setup)).
- Only the **store owner** can change it. Changing it later does a *numeric relabel*, not a conversion — "a product that was listed as 20 USD is now listed as 20 CAD." Shipping rates are **not** updated automatically, gift cards with balances stop working, and refunds processed after the change are affected ([changing store currency](https://help.shopify.com/en/manual/payments/shopify-payments/store-currency/changing-your-store-currency)). `[H]` (owner-only)

### 1.2 Markets — the #1 silent checkout blocker
- **Customers in an inactive market cannot complete a purchase.** They are not blocked from browsing; they get the "backup region" experience and then fail at checkout ([managing markets](https://help.shopify.com/en/manual/markets/getting-started/managing-markets)).
- This is confirmed independently in the shipping-rates doc: "Customers in inactive markets cannot checkout, even with available rates" ([setting up shipping zones and rates](https://help.shopify.com/en/manual/fulfillment/setup/shipping-rates/setting-up-shipping-rates)).
- **Action:** Settings → Markets. Confirm the US market is **Active**. If you plan to run ads to CA/UK/AU, activate those markets *and* add matching shipping zones. Activating a market without a shipping zone still fails. `[A]`

### 1.3 Inventory — "Continue selling when out of stock"
- Default is **off**: "By default, customers can't purchase an item until you adjust the inventory levels to add more stock" ([selling out of stock products](https://help.shopify.com/en/manual/products/inventory/setup/selling-when-out-of-stock)).
- DSers-imported products routinely arrive with tracked inventory and low/zero quantity, and merchants report products showing **sold out on Shopify while available in DSers** ([Shopify Community](https://community.shopify.com/t/product-showing-as-sold-out-on-shopify-but-available-in-dsers/414711)).
- **Action for a dropshipper:** either untrack inventory on the variant, or track it and tick **Continue selling when out of stock** on **every variant**. This is per-variant; there is no documented bulk toggle in that help page, so use the bulk editor. `[A]`

### 1.4 Product publishing
- Products pushed by DSers can land **unpublished to the Online Store sales channel** — the single most common "my product doesn't exist" report ([Shopify Community: products from DSers not showing](https://community.shopify.com/t/products-from-dsers-not-showing-on-my-online-store/250334)).
- **Action:** Product page → Publishing → confirm **Online Store** is checked. `[A]`

### 1.5 Customer accounts / forced login
- **Legacy customer accounts are deprecated.** New stores cannot use them and get current customer accounts by default (email + one-time code, passwordless). A final sunset date is to be announced later in 2026 ([Shopify Changelog](https://changelog.shopify.com/posts/legacy-customer-accounts-are-now-deprecated)).
- Checkout has a **sign-in requirement** setting that can "mandate customer account login before checkout" ([checkout form options](https://help.shopify.com/en/manual/checkout-settings/checkout-form-options)). For a cold-traffic one-product store this destroys conversion.
- **Action:** Settings → Checkout → Customer accounts = **Optional / guest checkout allowed**. Never "Required." `[A]`
- Separately, Settings → Customer accounts has a **Show sign-in links** toggle; disabling it hides the account menu but is not documented as affecting guest checkout ([manage customer accounts](https://help.shopify.com/en/manual/customers/customer-accounts/manage)). ⚠️ Shopify's own doc does not clarify the interaction — verify by test order rather than by reading.

### 1.6 Checkout form fields
- Configurable: contact method (phone-or-email vs email-only), full name (last-only vs first+last), company name, VAT, address line 2, shipping phone. Changes take "up to 30 seconds" to appear on checkout ([checkout form options](https://help.shopify.com/en/manual/checkout-settings/checkout-form-options)).
- **New (13 Aug 2026):** Shopify now surfaces *recommended* checkout field settings — email-only contact, require first and last name, optionally collect shipping phone. **New stores use these by default**; existing stores are unchanged unless the merchant applies them ([Shopify Changelog, 13 Aug 2026](https://changelog.shopify.com/posts/recommended-changes-to-checkout-field-settings-are-now-available)). This is three days old — treat as the current default for a store bought this week.
- **Dropshipping note:** set **shipping phone = Required**. Chinese carriers and AliExpress order placement frequently need it, and DSers lists "Incorrect or missing Customer Detail" as an order failure reason ([DSers order failures](https://help.dsers.com/orders-issues-orders-failure-reasons/)).

### 1.7 Order processing
- Settings → Checkout → Order processing offers **automatic fulfillment** and **automatic archiving** ([order processing and archiving](https://help.shopify.com/en/manual/checkout-settings/order-processing)).
- ⚠️ **Sources disagree.** Shopify's doc frames auto-fulfill as appropriate when using fulfillment software. But with DSers you want orders to arrive **unfulfilled** so DSers can place the AliExpress order and then push the tracking number back; auto-fulfilling marks them fulfilled with no tracking and DSers-related "order status not updating after fulfillment" complaints follow ([Shopify Community](https://community.shopify.com/t/why-isnt-my-order-status-updating-after-fulfillment-on-dsers/56693)). **Recommendation: automatic fulfillment OFF, automatic archiving ON.**

### 1.8 Password page
- Remove store password before launch — Online Store → Preferences, or the Themes page ([prepare for launch](https://help.shopify.com/en/manual/intro-to-shopify/initial-setup/setup-prepare-for-launch)). Also a hard requirement for the Facebook & Instagram channel (§8). `[A]`

### 1.9 ⚠️ Time-sensitive: checkout extensibility deadline
- **August 26, 2026** (10 days from today) is the deadline for **non-Plus** stores: `checkout.liquid`, Additional Scripts, and script tags on Thank You / Order Status pages stop being supported ([Shopify Help Center — Non-Plus upgrade guide](https://help.shopify.com/en/manual/checkout-settings/customize-checkout-configurations/upgrade-thank-you-order-status/upgrade-guide)). Additional Scripts has been read-only since 28 Aug 2025.
- A brand-new store has no legacy code, so **nothing to migrate** — but do not install any app or tracking snippet that depends on Additional Scripts. What breaks for stores that miss it is the invisible layer: Google Ads conversions, Meta pixel purchase events, affiliate postbacks, post-purchase upsells ([Flatline Agency, updated 30 Jul 2026](https://www.flatlineagency.com/blog/shopify-checkout-extensibility-2026/)).

---

## 2. Payments

### 2.1 What a US operator must supply `[H]`
From [Bank account and personal information requirements — United States](https://help.shopify.com/en/manual/payments/shopify-payments/supported-countries/united-states/requirements):

**Personal (account representative):** full legal name matching government ID, DOB, valid email, US phone, home address matching documentation, and **SSN or ITIN** (or passport if non-US resident).

**Critical gotcha:** "Even if you sign up as a registered legal entity using an EIN, Shopify requires the SSN or ITIN of the people on file." Forming an LLC does not let you avoid personal identity verification.

**By structure:**
- Individual / sole proprietor: must be US-based; business name, EIN, business phone, business address
- LLC: designate owner or executive; multi-member entities must list **all owners with ≥25% equity**
- Partnership/corp: designated representative + all ≥25% beneficial owners

**Banking — narrow and strict:**
- Must be "a full **checking** account with a bank in the United States in **USD**"
- Must be **ACH-eligible**
- **Not supported:** savings accounts, wire-transfer-only accounts, flex-currency accounts, money-transfer services, certain virtual accounts

> Practical translation: Mercury/Relay/Chase business checking = fine. Wise/Payoneer/Revolut-style balances and most neobank "virtual" accounts = rejection risk.

**Documents:** identity — unexpired passport, driver's license, or state ID. Business — IRS SS-4 confirmation letter, IRS Notice CP575, or IRS Letter 147c. Address — utility bill, bank statement, or insurance statement issued within 6 months.

**Document formatting rules that cause avoidable rejections:** PNG/JPEG/PDF, "photographed instead of scanned, copied, or screenshotted," full color, **all four borders visible**, details matching the account exactly. Review happens within 24 hours ([account setup](https://help.shopify.com/en/manual/payments/shopify-payments/onboarding/account-setup)).

### 2.2 Proof of Liveness `[H]` — cannot be automated
- Webcam or phone selfie plus photo-ID verification. **"Only the account owner can complete a Liveness check and photo ID verification"** ([Proof of Liveness](https://help.shopify.com/en/manual/payments/shopify-payments/onboarding/proof-of-liveness)).
- Requirements: unobstructed face (no sunglasses/mask), good lighting, ID shot against a dark background. Failures are usually camera permissions — fix with cache clear or a different device.

### 2.3 Two-step authentication `[H]`
- "Your Shopify Payments payouts might be placed on hold until two-step authentication is activated on your store" ([account setup](https://help.shopify.com/en/manual/payments/shopify-payments/onboarding/account-setup)). Do this **before** applying, not after the first order.
- Only the store owner can activate or switch to Shopify Payments.

### 2.4 Eligibility and prohibited categories
[Shopify Payments eligibility](https://help.shopify.com/en/manual/payments/shopify-payments/onboarding/eligibility): supported country, legal business type, non-prohibited products, 18+. Prohibited includes regulated/illegal goods, financial services and crypto, adult content, **products with unverified health claims**, gambling, counterfeits.

**Dropshipping itself is not prohibited** — the eligibility page doesn't mention it. Risk comes from *what* you sell and *how you describe it*. Shopify's own 2026 guidance stresses that "customers and regulators may direct claims at the business that markets and sells the product, even when a supplier fulfills the order," and flags IP infringement from supplier-supplied images/logos as a live risk ([Is Dropshipping Legal?, 18 Jun 2026](https://www.shopify.com/blog/is-dropshipping-legal)).

### 2.5 What causes holds, reviews, and reserves
**Shopify's own documented hold triggers** ([account holds](https://help.shopify.com/en/manual/payments/shopify-payments/payouts/account-holds)): missing/incomplete business information, incorrect banking information, restricted products, unsupported business model, sanctions/location, creditor disputes or litigation. You can still *operate the store* during a hold — only payouts stop. **Only the store owner can resolve a hold**, and the fastest path is replying directly to Shopify's email (check spam).

**Reserves** ([overview of reserves](https://help.shopify.com/en/manual/payments/shopify-payments/payouts/reserves)): a temporary hold on part or all of processed volume. Triggered by elevated chargebacks, high refund rates, extended billing cycles, **industries with long delivery timelines**, and sudden volume surges. Two forms: fixed amount, or percentage-based (e.g. 10% for 120 days). **Long AliExpress lead times sit exactly in the documented risk profile** — merchants report 20% reserves attributed to dropshipping ([Shopify Community](https://community.shopify.com/t/20-reserve-on-payouts-because-of-dropshipping/347340/3)).

⚠️ **Unverified numbers.** A practitioner source dated 3 May 2026 gives specific thresholds — chargebacks >1% of 30-day volume, refund rate +5pp over trailing 90-day average, daily volume >5× the 30-day average — and a document pack (government ID, business registration, utility bill/lease within 90 days, bank statement, proof of shipment with tracking on 10 recent orders, supplier agreements, refund/shipping policies, helpdesk logs) that resolves reviews in ~48h ([Witscode](https://witscode.com/blogs/shopify-payments-account-hold)). **Shopify publishes none of these thresholds.** Treat the numbers as folklore; treat the document pack as sound preparation.

### 2.6 PayPal — the accidental second gateway
- "When you create your Shopify store, a PayPal Express Checkout account is **automatically generated** using the email address that you use to sign in" ([set up PayPal Express](https://help.shopify.com/en/manual/payments/paypal/set-up-paypal)).
- If you never claim/verify it, customers can pay and the payment sits **pending** — "the payment was sent to an unverified PayPal account." Processing can take up to two business days after verification. `[H]`
- **Action:** either complete PayPal setup properly, or **deactivate PayPal** before launch. Do not leave it half-configured.

### 2.7 Testing payments — three methods
From [placing a test order](https://help.shopify.com/en/manual/checkout-settings/test-orders):

| Method | Cost | Tests real money movement? |
|---|---|---|
| **Shopify Payments test mode** | Free | No |
| **Bogus / Test payment gateway** | Free | No |
| **Real card + immediate refund** | Processor fees | **Yes** |

**Shopify Payments test mode** ([testing Shopify Payments](https://help.shopify.com/en/manual/payments/shopify-payments/testing-shopify-payments)): Settings → Payments → Manage under Shopify Payments → **Enable test mode** → Save. "While test mode is activated, no real payments are captured."
- Success cards: Visa `4242424242424242`, Mastercard `5555555555554444`, Amex `378282246310005`
- Failure simulation: `4000000000009995` (insufficient funds), `4000000000000069` (expired), etc.
- Minimum test purchase must exceed **$1 USD**
- **Does not work with:** POS card readers, Shop Pay Installments, PayPal Wallet
- **Do not fulfill test orders** — you are charged for any shipping labels purchased

**Two hard rules:**
1. **"Customers can't place live orders during the time that your payment providers are in test mode."** Leaving test mode on is a total, silent sales blocker. Verify it's off after every payment change.
2. Test orders **do not appear in payouts or reports**, so a passing test mode order proves *checkout logic*, not *money movement*.

**Only the real-card-then-refund test proves the store can take money.** Run it (§9).

---

## 3. Shipping

### 3.1 What the customer sees when there's no rate
"Your order cannot be shipped to the selected address. Enter a different address" / "Shipping not available." ([troubleshooting and testing shipping rates](https://help.shopify.com/en/manual/fulfillment/setup/shipping-rates/troubleshooting)). There is no fallback rate. No rate = no sale.

### 3.2 Every documented cause of a missing rate
Same source, verbatim causes:
1. Products not in the appropriate shipping profile
2. Fulfillment location lacks a valid physical address
3. No rate assigned for the zone containing the customer's address
4. Product incorrectly marked as digital/service (cannot generate rates)
5. No rate configured for the cart's total **weight or price range**
6. Product out of stock at the fulfillment location
7. **Customer's country lacks rates within their market**
8. Carrier dimensional/weight limits exceeded
9. Origin or destination address invalid for carrier services
10. Third-party rate app failed with no backup
11. **Store currency changed but shipping rates weren't updated**

Note #5 and #11 — the two that bite dropshippers. Price-based tiers with a filled-in maximum leave a gap above it; leave the max **blank** on the top tier ([setting up shipping zones and rates](https://help.shopify.com/en/manual/fulfillment/setup/shipping-rates/setting-up-shipping-rates)).

### 3.3 Profiles
- **General profile** applies to all products; custom profiles target specific products. A product belongs to **exactly one profile** — adding it to a second removes it from the first ([shipping profiles](https://help.shopify.com/en/manual/fulfillment/setup/shipping-profiles/setting-up-shipping-profiles)).
- A country can belong to only one zone per profile.
- For a **one-product store: use the general profile only.** Custom profiles exist to solve a problem you don't have, and multi-profile carts combine rates in ways that surprise you.

### 3.4 Which rate model — recommendation
Shopify presents five options without ranking them: free shipping, single flat rate, tiered flat rates, per-item, and pass-through supplier cost ([shipping strategies for dropshipping](https://help.shopify.com/en/manual/products/dropshipping/shipping-strategies-for-dropshipping)).

**For a one-product store: flat free shipping, cost baked into the product price.**

Rationale, tied to the failure list above:
- **Weight-based is actively dangerous here.** It requires accurate weights on every variant; DSers/AliExpress imports frequently carry 0 or wrong weights, which triggers cause #5 — a silent no-rate.
- **Price-based** introduces tier gaps (cause #5 again) unless the top tier's max is blank.
- **Free shipping** is a single rate row that can never fail on weight or price, and it is the standard offer shape for a one-product cold-traffic funnel.

**But:** free shipping is still a *rate*. You must create a "Free shipping — $0.00" rate **in every zone you sell to**. An empty zone is the same as no zone.

**Minimum viable config:** General profile → Zone "United States" → rate "Free Shipping · $0.00". Add a second zone per additional country only if that country's market is also **Active** (§1.2).

### 3.5 Honest delivery estimates
Two layers, both configurable:

**Transit time on flat rates** ([transit time](https://help.shopify.com/en/manual/fulfillment/setup/shipping-rates/transit-time)): displays under the rate name at checkout, e.g. "Express (1 to 2 business days)."
- Only available for fulfillment locations in US, CA, FR, DE, IT, ES, AU, UK
- Flat rates only; you pick from predefined options (Standard/Express/Economy) — **custom transit times are limited**
- "Transit time doesn't account for order processing time"
- When rates combine across profiles, the **slowest** transit time shows

**Fulfillment/processing time + delivery dates** ([fulfillment time and delivery dates](https://help.shopify.com/en/manual/fulfillment/setup/delivery-expectations)): fulfillment time is order placement → carrier handoff. **Automated delivery dates** compute from your actual shipping performance ("Estimated delivery Mon, Jun 30"); **manual delivery dates** use fulfillment + transit values you set and show a range.

**For AliExpress lead times, use manual delivery dates.** Automated dates need shipping history a new store doesn't have, and will mislead. Set processing time to your realistic DSers order-placement window (1–3 business days) and transit to the honest AliExpress standard window.

⚠️ Shopify's transit-time picker may not offer a long-enough predefined option for 15–30 day AliExpress delivery. If it doesn't, carry the honest window in: (a) the rate **name** itself ("Free Shipping — 12–24 business days"), (b) the product page, (c) the shipping policy, (d) the order confirmation email. This is not cosmetic — see §6 on the FTC 30-day rule.

---

## 4. Taxes

### 4.1 The actual sequence
[Setting up US taxes](https://help.shopify.com/en/manual/taxes/us/us-tax-setup) is explicit that registration comes **before** configuration:
1. Determine whether you have a collection obligation ("consult with US state tax authorities or a tax professional") `[H]`
2. Register with each state's tax authority where you have nexus `[H]`
3. Obtain a sales tax ID per state `[H]`
4. Settings → Taxes and duties → United States → add each registered state + its sales tax ID → activate collection `[A]`
5. Optionally configure shipping tax treatment for states with special rules `[A]`

### 4.2 What Shopify does automatically
Once configured, Shopify calculates rates from customer location, product type, and applicable state/local rates, and handles special shipping tax rules — "automatic tax settings" cover county/city/state variation. Shopify also surfaces **US tax liability insights** flagging where you may be approaching nexus ([review your US tax liability insights](https://help.shopify.com/en/manual/taxes/us/us-tax-liability)).

Shopify does **not** file or remit for you.

### 4.3 Nexus, practically, for a small dropshipper
- **Physical nexus:** your home state, always. If you operate from Massachusetts, you have MA nexus on day one.
- **Economic nexus:** thresholds (commonly $100k in sales or 200 transactions, varying by state) trigger obligations in states where you have no presence. A brand-new one-product store crosses none of these on day one.
- **Practical position at launch:** register in your home state, configure that one state in Shopify, enable tax liability insights, and revisit when insights flag a state. ⚠️ Not legal advice — Shopify's own docs decline to give it and repeatedly redirect to a tax professional.

### 4.4 2025/2026 changes that matter
- **Meta is no longer a marketplace tax facilitator.** As of **26 Aug 2025**, merchants are responsible for collecting sales tax and filing on Facebook/Instagram-originated orders ([FB/IG requirements and considerations](https://help.shopify.com/en/manual/online-sales-channels/social-commerce/facebook-instagram-by-meta/requirements-and-considerations)).
- **De minimis is gone.** The $800 duty-free exemption ended for China/Hong Kong in May 2025 and for **all countries on 29 Aug 2025**. "Most U.S.-bound shipments valued at $800 or less will incur applicable duties, taxes, fees, and other charges" ([Practical Ecommerce](https://www.practicalecommerce.com/ecommerce-after-de-minimis-tariff-exemption)). This is an **import duty** question, not a sales tax question, but it is the single biggest structural change to AliExpress dropshipping economics — see §6.4.

---

## 5. DSers

### 5.1 Connect `[H/A]`
Per [DSers' own connection guide](https://www.dsers.com/blog/how-to-connect-your-store-and-aliexpress-account-to-dsers/):
1. Shopify Admin → Apps → Shopify App Store → search "DSers" → Install `[H]` (OAuth consent)
2. Create/log in to DSers account, pick a plan (Free is fine to start)
3. **Verify binding: DSers → Settings → Store Management.** Status must be **Active**, with the **correct currency and timezone**. Do not skip this.
4. DSers → Settings → AliExpress Account → Connect → authorize with your **AliExpress buyer account** `[H]` → confirm status **Active**
5. Install the **DSers Chrome extension** for one-click imports `[H]`

**Wrong-store binding — how it actually happens.** One DSers account can manage multiple Shopify stores; you add each by reinstalling the app from that store. The failure mode is pushing to the wrong store because more than one is bound and the push target defaults to the wrong one. **Mitigation:** in Store Management, keep exactly one store bound during the build, and read the store selector on the push dialog every single time.

DSers documents "Store has been deleted" as a distinct push failure — "your store was removed from DSers; reconnect it using the add-a-store process" ([why I can't push my product](https://help.dsers.com/products-issues-cant-push-my-product-from-dsers-to-my-store/)). If a push silently does nothing, check the binding before anything else.

### 5.2 Import `[A]`
[Import products from AliExpress](https://help.dsers.com/import-products-from-aliexpress-temu/) — two methods:
- **URL:** copy AliExpress product URL → DSers → Import List → "Import or Search" → paste → OK
- **Extension:** click the add-to-DSers button on the product card/detail page; bulk-select up to **10** at a time

Product lands in **Import List** (staging), not yet in your store.

### 5.3 Edit, price, map, push — in that order

**Pricing rules — the biggest silent trap.** [Pricing rules](https://help.dsers.com/set-pricing-rules/) come in Basic (fixed markup or multiplier), Standard (tiered by cost range), and Advanced (formula including shipping fees; Advanced plan only).

> **"Pricing rules only apply when pushing products to stores."** If you change a rule afterwards, "please manually change store products price" — already-pushed products do **not** re-price.

**So: set the pricing rule before you push, not after.** Also note the "Assign cents" rounding step ($10.43 → $10.99), and that with real-time currency exchange on, your margin floats with FX.

**Mapping.** Three modes:
- **Basic** — one supplier for the product ([basic mapping](https://help.dsers.com/apply-multiple-suppliers-to-a-product/))
- **Standard** — a specific supplier per variant; 2 suppliers/product on Basic & Standard plans, 5 on Advanced & Pro ([standard mapping](https://help.dsers.com/set-up-suppliers-for-each-variant/)). Flow: My Products → Unmapped tab → hover product card → mapping button → Standard tab → toggle status on → per variant, "Import supplier & Select variant" → paste supplier URL → select option values → Confirm → Save
- **Advanced** — local/country-based suppliers per variant

**Push** to the store from the Import List.

### 5.4 Known failure modes

**Push silently does nothing / errors** ([Shopify-specific causes](https://help.dsers.com/products-issues-cant-push-my-product-from-dsers-to-my-store/)):
| Symptom | Cause | Fix |
|---|---|---|
| Push rejected | **>100 SKUs** — "Shopify doesn't support importing products with more than 100 SKUs (variants)" | Delete excess SKUs, or split the product |
| "Token error" | Temporary Shopify server connection failure | Log into Shopify, open DSers **from the installed apps list** (re-establishing the session), retry push |
| "Not found" | Error on the AliExpress product page | Contact DSers support |
| Nothing happens | **Store deleted from DSers** | Re-add the store |

⚠️ Note the doc's Wix section lists a **50-image** limit and Wix's 6-option/100-value limits. **These are Wix limits, not Shopify limits** — do not apply them to a Shopify build. Shopify's own product limit is 100 variants, matching row 1.

**Mapping won't save** ([why I can't save mapping](https://help.dsers.com/why-i-cant-save-mapping-for-products/)): caused by incomplete Basic mapping (Shopify SKUs changed or supplier updated) or unfinished/duplicate option mappings. Error text: *"In Basic mapping, you need to select the corresponding variant, otherwise the mapping cannot be saved."* Fix: remove the problematic mappings from the Basic tab entirely, map **at least one** variant in Basic, save, then proceed.

**Mapping silently lost** ([why my product mapping was lost](https://help.dsers.com/products-issues-my-product-mapping-lost-in-dsers/)): **changing a product's variant name in Shopify destroys the mapping.** Recovery: My Products → supplier tab → mapping button on the product card → "restore now" in the attention popup.

> This is the one that hurts most in practice. If you rename variants during store design ("Black" → "Midnight Black"), you have silently broken fulfillment and will only find out when the first real order fails. **Rename variants BEFORE mapping, never after.**

**Order-time failures** ([order failure reasons](https://help.dsers.com/orders-issues-orders-failure-reasons/)) — 9 documented:
1. Supplier changed SKUs or SKU info → remap
2. Product unavailable on AliExpress → remap or use a new product URL
3. Out of stock
4. Destination country doesn't accept the product
5. Weight/size shipping restriction → edit shipping method
6. No shipping method selected at checkout
7. AliExpress purchase restriction → contact supplier
8. **AliExpress link expired → re-link DSers to AliExpress** (this one recurs and stops all fulfillment)
9. Incorrect or missing customer detail → verify address meets country requirements

**Images not importing:** reported repeatedly by merchants ([Shopify Community](https://community.shopify.com/t/my-product-images-are-not-loading-from-dsers/251357)) but **not documented as a Shopify-specific cause by DSers** — the only image limit in their doc is the Wix 50-image cap. ⚠️ No authoritative root cause exists. Treat images as always-verify-manually: after push, confirm the image count in Shopify equals what you selected in DSers, and re-upload manually if short.

**Product pushes but doesn't appear on the storefront:** not published to the Online Store sales channel (§1.4).

**Product appears but shows "Sold out":** inventory tracked at 0 with Continue-selling off (§1.3).

### 5.5 ⚠️ "orig_sl_item_id"

**I could not find a single source for this string.** Searched: DSers Help Center, DSers site, Shopify Community, general web, and AliExpress API docs. Zero hits. DSers' own order-failure documentation "does not specifically mention item ID errors or API errors as documented failure reasons."

Best-supported interpretation, flagged as inference not fact: `sl_item_id` is AliExpress-side supplier line-item identifier nomenclature (`sl` = "seller"/"supplier line"), and an `orig_sl_item_id` error would be raised when DSers holds a stored supplier item ID that AliExpress no longer recognises. That corresponds exactly to documented failure reasons **#1 (supplier changed SKUs)** and **#2 (product unavailable on AliExpress)**, whose documented fix is the same: **re-map the product, or re-import from a fresh supplier URL.**

**Recommendation:** if the operator hits this string, treat it as a remap trigger, and ask them to screenshot the exact error — this looks like either a newer error surface than any published doc, or a string they encountered in a specific app/API context worth capturing.

### 5.6 How to verify an import actually landed

Do not trust the DSers success toast. Check both sides:

**In DSers** — My Products page ([what is My Products](https://help.dsers.com/dsers-my-products-page-for-shopify)): product present, in the **Mapped** state, supplier attached.

**In Shopify** — for the pushed product confirm:
- [ ] Product exists in Products list, status **Active**
- [ ] **Published to Online Store** channel
- [ ] Variant count matches DSers (and is ≤100)
- [ ] Image count matches what you selected
- [ ] Prices reflect the pricing rule (not raw AliExpress cost)
- [ ] Each variant: Continue selling when out of stock ON, or tracking off
- [ ] Product weight non-zero **if** you use weight-based rates
- [ ] Storefront product URL loads with an enabled Add to Cart button

**Then place one test order and confirm it lands in DSers' Open Orders.** An import that pushed but didn't map produces a beautiful, buyable, unfulfillable product.

### 5.7 Is DSers still the right choice in 2026?

**Current standing:** [Shopify App Store listing](https://apps.shopify.com/dsers) shows **5.0★ / 5,970 reviews, 98% five-star**. Free plan; Advanced $19.90/mo; Pro $49.90/mo. Now covers AliExpress, 1688, Alibaba, TikTok Shop, Amazon, eBay, and USA suppliers, with AI supplier optimization. It has not been deprecated or replaced.

**Documented 2026 complaints** ([EcomReality, 23 Mar 2026](https://ecomreality.com/dsers-review-2026/)):
- **Billing** is the top grievance — charges after uninstall, and support unable to refund via PayPal
- Mapping has a real learning curve
- Cannot beat AliExpress's 15–30 day standard delivery
- **Total dependency on your AliExpress account** — a suspension there halts DSers regardless of subscription

**Verdict:** ⚠️ **Sources disagree, and one is compromised.** [Alishop.io (24 Mar 2026)](https://alishop.io/dropship/best-aliexpress-dropshipping-apps-shopify-2026/) argues DSers is "no longer the universal default" and is "less ideal for a first-time seller" — but that article's recommended alternative is the vendor's own product. Discount accordingly.

**Recommendation: DSers remains the correct choice for a US one-product AliExpress build in 2026** — free tier, largest install base, best-documented failure modes, official AliExpress integration. The real alternatives (Zendrop, CJdropshipping, Spocket) are worth switching to only for a *different* reason: US/EU warehousing to cut delivery times — which, post-de-minimis (§4.4), is a genuinely stronger 2026 argument than it was in 2024. **Set up on DSers now; plan a supplier-location migration if the product validates.** Also: use a virtual card with a low limit for the DSers subscription given the billing complaints.

---

## 6. Policy pages and legal

### 6.1 What Shopify gives you `[A]`
[Adding store policies](https://help.shopify.com/en/manual/checkout-settings/refund-privacy-tos): six policy types — **return, privacy, terms of service, shipping, legal notice, subscription** — each with an auto-generator, **in English only** (some also FR/IT/ES). Placement is automatic:
- All policies → checkout footer
- Return policy → order review page
- Shipping policy → **product pages and cart**

### 6.2 Required vs recommended
Shopify's doc "doesn't specify which policies are legally required." Practical stance for a US dropshipper:

| Policy | Status | Why |
|---|---|---|
| **Privacy policy** | **Required in practice** | US state privacy laws; also a Meta data-sharing prerequisite (§8) |
| **Refund/return policy** | **Required in practice** | Shown at order review; card networks and Shopify Payments risk review both expect it |
| **Shipping policy** | **Required for a dropshipper** | The FTC disclosure vehicle (§6.3) |
| Terms of service | Recommended | Limits liability |
| Legal notice / subscription | Not applicable | Only for specific models/jurisdictions |

### 6.3 Are the generators adequate?
**As a starting point, yes. As a finished artifact, no.** Shopify's own caveat: **"Although Shopify can generate templates, you're responsible for following your published policies."** The generators produce generic domestic-retail language and know nothing about your supplier, your lead times, or your import posture.

**A dropshipper must specifically add, in the shipping and refund policies:**
1. **Honest delivery windows.** The FTC [Mail, Internet, or Telephone Order Merchandise Rule](https://www.ftc.gov/business-guidance/resources/business-guide-ftcs-mail-internet-or-telephone-order-merchandise-rule) requires a **reasonable basis** for stated shipping times, and defaults to **30 days** if you state nothing. Your advertising "should be unambiguous about when you will ship." A 15–30 day AliExpress window is legal — **omitting it is not.** Stating "fast shipping" with no basis is the actual violation.
2. **Delay procedure.** On discovering a delay you must notify the customer no later than the originally promised ship date and offer: consent to the delay, or **cancel for a full refund**. For a first delay of ≤30 days, silence = acceptance; **subsequent notices require express consent.**
3. **Refund timing.** Non-credit payments: **within 7 working days.** Credit accounts: within one billing cycle. **Store credit or vouchers cannot substitute for a refund.**
4. **Where returns physically go.** Overseas return shipping usually costs more than the item. State plainly whether you require a return, offer a keep-it refund, or supply a domestic return address. Silence here generates chargebacks, and chargebacks generate reserves (§2.5).
5. **Duties and import charges.** See below.

### 6.4 2025/2026 regulatory changes relevant to US ecommerce
- **De minimis repeal — the big one.** The $800 duty-free exemption ended for China/HK in May 2025 and **for all countries on 29 Aug 2025**. Sub-$800 shipments now incur duties, taxes and fees; USPS got a six-month phase-in ([Practical Ecommerce](https://www.practicalecommerce.com/ecommerce-after-de-minimis-tariff-exemption)). **Implication:** every AliExpress parcel to a US customer is now a dutiable import. If shipped DDU, **your customer** can be billed at delivery — a guaranteed chargeback if undisclosed. **Disclose duty treatment explicitly in the shipping policy, and confirm your supplier's DDP/DDU terms before launch.**
- **Meta ended marketplace tax facilitation, 26 Aug 2025** — you now collect and file on FB/IG-originated orders ([Shopify](https://help.shopify.com/en/manual/online-sales-channels/social-commerce/facebook-instagram-by-meta/requirements-and-considerations)).
- **US state privacy laws:** "nearly half of US states have adopted comprehensive consumer privacy laws," starting with CCPA (2020) / CPRA (effective 1 Jan 2023) ([Shopify: US state privacy laws](https://help.shopify.com/en/manual/privacy-and-security/privacy/us-state-privacy-laws)). ⚠️ Shopify's page is introductory and does **not** list current states or thresholds — it declines to give legal guidance. Configure Settings → Customer privacy ([configuring customer privacy settings](https://help.shopify.com/en/manual/privacy-and-security/privacy/customer-privacy-settings/privacy-settings)), enable the cookie banner and data-sale opt-out, and treat the state list as needing separate legal review.
- **Product liability and IP:** Shopify's 2026 guidance is that you bear responsibility for unsafe items and for supplier-supplied copyrighted images, trademarks and designs, and recommends product liability insurance ([Is Dropshipping Legal?, 18 Jun 2026](https://www.shopify.com/blog/is-dropshipping-legal)). **Practical: do not reuse AliExpress listing images that contain another brand's marks.**

---

## 7. Notifications and email

### 7.1 Sender domain authentication — do this or your emails get rewritten `[A]` + `[H]` for DNS
Since **1 Feb 2024** (Gmail/Yahoo bulk-sender rules), an unauthenticated domain means your sender address is rewritten to **`store+123@shopifyemail.com`** ([displaying your store's sending email](https://help.shopify.com/en/manual/intro-to-shopify/initial-setup/email-rewrites)).

Required DNS:
- **CNAME records** — Shopify uses these for **both DKIM and SPF**; no separate SPF record needed
- **DMARC record** — minimum `v=DMARC1; p=none`, and the domain **must have exactly one** DMARC record (multiple records fail validation)

If the domain is bought through Shopify, records are added automatically `[A]`. If external (Namecheap/Cloudflare/GoDaddy), the operator adds them at the registrar `[H]`.

**Why it matters beyond branding:** a valid sender email is a stated **requirement for the Facebook & Instagram channel** (§8), and a `shopifyemail.com` sender on a 20-day-delivery order is a deliverability and trust problem exactly where you can least afford one.

### 7.2 Which notifications you can control
[Customer notifications](https://help.shopify.com/en/manual/fulfillment/setup/notifications/customer-notifications): "Most customer notifications are sent automatically and can't be deactivated." Deactivatable: order canceled, order refund, shipping confirmation (at fulfillment time), shipping update (when adding tracking), **out for delivery** and **delivered** (Settings → Notifications → Customer notifications → Shipping updated). Shop app notifications cannot be deactivated by the merchant.

### 7.3 What to edit for long shipping times `[A]`
Edit templates in Settings → Notifications. Three edits do most of the work:

1. **Order confirmation** — add a delivery expectation block immediately under the order summary: *"Your order is being prepared. Orders ship within 1–3 business days and typically arrive in 12–24 business days. You'll receive tracking as soon as it ships."* This is the highest-leverage anti-chargeback edit; it lands while intent is high and expectation is still malleable.
2. **Shipping confirmation** — set expectations about tracking behaviour: international tracking often shows no movement for 3–7 days after the first scan. Saying so pre-empts the "my tracking hasn't updated" ticket wave.
3. **Out for delivery / Delivered** — keep enabled. They arrive from carrier events and close the loop cheaply.

**Do not** leave the stock templates and rely on the shipping policy page. Nobody reads the policy page; everybody reads the order confirmation.

---

## 8. Facebook & Instagram sales channel

### 8.1 Prerequisites — all must exist before you start `[H]`
Per [setup](https://help.shopify.com/en/manual/online-sales-channels/facebook-instagram-by-meta/setup) and [requirements and considerations](https://help.shopify.com/en/manual/online-sales-channels/social-commerce/facebook-instagram-by-meta/requirements-and-considerations):
- Personal Facebook account
- **Published** Facebook business Page
- **Meta Business Portfolio that owns the Page**
- Instagram professional account linked to the Page
- Ad account linked to the portfolio (if running ads)
- **Shopify store not password-protected**
- **Valid sender email configured in Shopify** (§7)
- Compliance with Meta's Terms, Commercial Terms, Community Standards, and **Commerce Policy**
- Products purchasable from a **verified domain**

**Permissions are the #1 cause of failure:** you need **full control** of both the Page **and** the business portfolio. "Pages and business portfolios have separate account permissions, which means that you need full control for each one." Partial admin rights → the connect flow fails at the business-assets step with a generic error.

### 8.2 Installation `[H]` (OAuth cannot be automated safely)
Settings → Sales channels → Shopify App Store → search "Facebook" → **Add channel** → **Start set up** → **Connect account** → Facebook auth → connect business assets → accept terms.

### 8.3 What it does for pixel and CAPI
Data-sharing level is chosen during setup ([Facebook data sharing](https://help.shopify.com/en/manual/promoting-marketing/analyze-marketing/meta-data-sharing)):

| Level | Pixel | Conversions API | Personal identifiers shared |
|---|---|---|---|
| **Standard** | ✅ | ❌ | ❌ |
| **Enhanced** | ✅ | ✅ | ✅ names, locations, email, phone |
| **Maximum** | ✅ | ✅ + latest Meta ad tech | ✅ |

CAPI "sends the purchase event between Shopify and Facebook servers. Data sent from server to server can't be blocked by browser-based ad blockers."

**Choose Maximum** for a paid-traffic dropshipping store — it's the only configuration that gives the pixel enough signal to optimize on a cold account. **Prerequisite:** you must have an up-to-date privacy policy disclosing the sharing (§6).

**This is also your CAPI answer for the checkout-extensibility deadline (§1.9):** the native channel uses web pixels, not Additional Scripts, so it survives 26 Aug 2026 intact. Third-party CAPI apps relying on script tags do not.

### 8.4 What is known to be buggy — the operator's actual pain point

**The signature failure: "Something went wrong" at the business-assets step.** Merchants report this persisting for **months**, surviving reinstalls, multiple browsers and multiple devices, with both Shopify and Meta support unable to resolve it. Documented threads:
- [Can't Connect to Facebook and Instagram App](https://community.shopify.com/t/cant-connect-to-facebook-and-instagram-app/390667) — ongoing as of Jan 2025; suggested fix (delete the channel, wait 24h, reinstall) **did not work** for the reporter
- ["Something went wrong" under business assets](https://community.shopify.com/c/shopify-discussions/facebook-and-instagram-app/m-p/2943535) — Feb 2025, unresolved through both support channels
- [Facebook Shop Not Working, Can't Connect Catalog](https://community.shopify.com/t/facebook-shop-not-working-cant-connect-catalog/571612)
- [Why can't I install the Facebook and Instagram sales channel?](https://community.shopify.com/t/why-cant-i-install-the-facebook-and-instagram-sales-channel/301135)

**The escalation ladder that has actually worked**, in order (from [community troubleshooting](https://community.shopify.com/c/shopify-discussions/facebook-and-instagram-app/m-p/2943535)):
1. Verify you are **admin with full control** of the business portfolio — not just the Page
2. In **Facebook → Settings → Business Integrations**, **remove Shopify entirely**, then reconnect granting **all** permissions
3. Confirm the Page **and Commerce Account** both exist and are configured in Meta Business Manager
4. Disconnect and reinstall the channel from the Shopify side
5. **Try a different Facebook Business Manager account** — a surprisingly high hit rate; new/unwarmed portfolios fail more often
6. Check for policy violations silently restricting your business assets
7. Escalate to **Facebook Ads Support** — reported as "particularly effective if you have an ad account with active ad spend"

**Practical sequencing implication:** brand-new Meta assets fail this flow far more often than aged ones. If the operator has an existing warmed Business Manager, use it. If everything is new, expect friction and budget a session for it — and note that step 7's leverage requires **live ad spend**, which means the connection problem may need a small running campaign to become solvable.

**Other documented limitations:**
- Meta removed on-platform checkout on **26 Aug 2025**; customers now complete purchase on your Shopify store ("Checkout on seller's website")
- **Partial refunds are unsupported in Shopify admin** for orders placed before 26 Aug 2025 — full refunds only from Shopify admin, partials via Facebook Commerce Manager
- **One catalog** serves Facebook, Instagram and ads simultaneously; products go through Facebook review and can be removed for Commerce Policy violations
- Weak feedback scores reduce ad visibility

**Automation note:** the Meta OAuth handshake requires human consent and often 2FA. `[H]`. Everything post-connection — data-sharing level, product publishing to the channel — is `[A]`.

---

## 9. Pre-launch verification: tests that prove the store takes money

Settings screenshots prove nothing. These are pass/fail behavioural tests.

### Tier 1 — Checkout mechanics (test mode)
Enable Shopify Payments test mode; use `4242424242424242`; cart value > $1.

1. **Storefront reachability** — open the store in an **incognito window**. If a password prompt appears, the store is closed. *(Password page is the most common "why is nobody buying" cause.)*
2. **Product buyable** — product page loads, Add to Cart is **enabled**, not "Sold out."
3. **US checkout completes** — real US street address, all the way to the thank-you page. Failure here = markets, shipping, or product-type issue (§3.2).
4. **Rate appears with the right label** — shipping step shows your rate and its honest transit description.
5. **Guest checkout** — complete a checkout **without creating an account**. If forced to sign in, fix §1.5.
6. **Every advertised country** — repeat step 3 for each market you'll target. This is where "Shipping not available" surfaces. Also use Shopify's rate-calculator tool ([troubleshooting and testing shipping rates](https://help.shopify.com/en/manual/fulfillment/setup/shipping-rates/troubleshooting)).
7. **Decline handling** — run `4000000000009995`. Confirm a clean error, not a white screen or a stuck order.
8. **Tax line** — confirm tax appears (or correctly doesn't) for your registered state.
9. **Order confirmation email arrives**, from your authenticated domain, containing your delivery-expectation copy.
10. **The order appears in DSers Open Orders**, mapped, with a supplier attached. *This is the step that proves the store can fulfill, not just charge.*
11. **Order is NOT auto-fulfilled** (§1.7).

### Tier 2 — The only test that proves money moves `[H]`
Test mode transactions **do not appear in payouts or reports**. So:

12. **Turn OFF test mode.** Settings → Payments → Manage → disable. **Re-verify in incognito that checkout still works** — this is the single most common launch-day catastrophe.
13. **Place a real order with a real personal card** at real price. Confirm:
    - Payment status → **Paid** (not Pending — Pending on PayPal means an unverified PayPal account, §2.6)
    - The order appears under **Payouts** with the expected fee deduction
    - Shopify Payments account status is **active**, not "on hold" or "pending verification"
14. **Refund it immediately** from the Shopify admin and confirm the refund processes. This proves refund capability, which you will need before your first dispute. *(You will pay processing fees — [placing a test order](https://help.shopify.com/en/manual/checkout-settings/test-orders) notes this.)*
15. **Confirm the first real payout is scheduled** — a scheduled payout is the only proof that banking and identity verification actually cleared, as distinct from the application having been submitted.

### Tier 3 — Tracking and legal
16. **Meta Events Manager** shows PageView, ViewContent, AddToCart, InitiateCheckout, **Purchase** — with Purchase arriving via **both** browser and server (CAPI). Server-only or browser-only means the data-sharing level is wrong (§8.3).
17. **All four policy pages** render and are linked in the checkout footer; shipping policy is visible on the product page.
18. **Delivery estimate is consistent** across product page, checkout rate label, shipping policy, and order confirmation email. Inconsistency here is the FTC exposure (§6.3).
19. **Test mode is off** — check once more. Seriously.

---

## Human vs. automation boundary

| Requires the operator `[H]` | Automatable `[A]` |
|---|---|
| Shopify Payments application (SSN/ITIN, EIN, bank details) | Store details, currency, markets, checkout form settings |
| **Proof of Liveness** (selfie + photo ID — owner only, no exceptions) | Shipping profiles, zones, rates, transit times, delivery dates |
| Two-step authentication enrolment | Tax configuration once state IDs are supplied |
| Bank account connection | Policy page generation + custom dropshipping clauses |
| Store currency change (owner-only) | Notification template editing |
| Resolving a Shopify Payments hold (owner-only) | DSers import, mapping, pricing rules, push |
| PayPal account claim/verification | Product publishing, variant settings, inventory toggles |
| DSers app install (OAuth) + AliExpress account link | Meta data-sharing level, product publishing to the channel |
| Chrome extension install | All Tier 1 test-mode verification |
| **Meta OAuth + business asset connection** (the buggy one) | Removing store password |
| DNS records at an external registrar | |
| State tax registration | |
| Tier 2 real-card transaction | |

---

## Sources

**Shopify Help Center:** [US Shopify Payments requirements](https://help.shopify.com/en/manual/payments/shopify-payments/supported-countries/united-states/requirements) · [Setting up Shopify Payments](https://help.shopify.com/en/manual/payments/shopify-payments/setting-up-shopify-payments) · [Shopify Payments account setup](https://help.shopify.com/en/manual/payments/shopify-payments/onboarding/account-setup) · [Shopify Payments eligibility](https://help.shopify.com/en/manual/payments/shopify-payments/onboarding/eligibility) · [Proof of Liveness](https://help.shopify.com/en/manual/payments/shopify-payments/onboarding/proof-of-liveness) · [Account holds](https://help.shopify.com/en/manual/payments/shopify-payments/payouts/account-holds) · [Reserves](https://help.shopify.com/en/manual/payments/shopify-payments/payouts/reserves) · [Testing Shopify Payments](https://help.shopify.com/en/manual/payments/shopify-payments/testing-shopify-payments) · [Placing a test order](https://help.shopify.com/en/manual/checkout-settings/test-orders) · [PayPal Express setup](https://help.shopify.com/en/manual/payments/paypal/set-up-paypal) · [Changing store currency](https://help.shopify.com/en/manual/payments/shopify-payments/store-currency/changing-your-store-currency) · [Managing markets](https://help.shopify.com/en/manual/markets/getting-started/managing-markets) · [Checkout form options](https://help.shopify.com/en/manual/checkout-settings/checkout-form-options) · [Managing customer accounts](https://help.shopify.com/en/manual/customers/customer-accounts/manage) · [Order processing and archiving](https://help.shopify.com/en/manual/checkout-settings/order-processing) · [Selling out of stock products](https://help.shopify.com/en/manual/products/inventory/setup/selling-when-out-of-stock) · [Inventory tracking](https://help.shopify.com/en/manual/products/inventory/setup/set-up-inventory-tracking) · [Shipping profiles](https://help.shopify.com/en/manual/fulfillment/setup/shipping-profiles/setting-up-shipping-profiles) · [Shipping zones and rates](https://help.shopify.com/en/manual/fulfillment/setup/shipping-rates/setting-up-shipping-rates) · [Troubleshooting shipping rates](https://help.shopify.com/en/manual/fulfillment/setup/shipping-rates/troubleshooting) · [Dropshipping shipping strategies](https://help.shopify.com/en/manual/products/dropshipping/shipping-strategies-for-dropshipping) · [Transit time](https://help.shopify.com/en/manual/fulfillment/setup/shipping-rates/transit-time) · [Fulfillment time and delivery dates](https://help.shopify.com/en/manual/fulfillment/setup/delivery-expectations) · [Setting up US taxes](https://help.shopify.com/en/manual/taxes/us/us-tax-setup) · [US tax liability insights](https://help.shopify.com/en/manual/taxes/us/us-tax-liability) · [Adding store policies](https://help.shopify.com/en/manual/checkout-settings/refund-privacy-tos) · [US state privacy laws](https://help.shopify.com/en/manual/privacy-and-security/privacy/us-state-privacy-laws) · [Customer privacy settings](https://help.shopify.com/en/manual/privacy-and-security/privacy/customer-privacy-settings/privacy-settings) · [Sender email rewrites](https://help.shopify.com/en/manual/intro-to-shopify/initial-setup/email-rewrites) · [Customer notifications](https://help.shopify.com/en/manual/fulfillment/setup/notifications/customer-notifications) · [Facebook & Instagram setup](https://help.shopify.com/en/manual/online-sales-channels/facebook-instagram-by-meta/setup) · [FB/IG requirements and considerations](https://help.shopify.com/en/manual/online-sales-channels/social-commerce/facebook-instagram-by-meta/requirements-and-considerations) · [Facebook data sharing](https://help.shopify.com/en/manual/promoting-marketing/analyze-marketing/meta-data-sharing) · [Non-Plus checkout upgrade guide](https://help.shopify.com/en/manual/checkout-settings/customize-checkout-configurations/upgrade-thank-you-order-status/upgrade-guide) · [Prepare for launch](https://help.shopify.com/en/manual/intro-to-shopify/initial-setup/setup-prepare-for-launch)

**Shopify Changelog / blog:** [Legacy customer accounts deprecated](https://changelog.shopify.com/posts/legacy-customer-accounts-are-now-deprecated) · [Recommended checkout field settings, 13 Aug 2026](https://changelog.shopify.com/posts/recommended-changes-to-checkout-field-settings-are-now-available) · [Is Dropshipping Legal? 18 Jun 2026](https://www.shopify.com/blog/is-dropshipping-legal)

**DSers:** [Can't push product to store](https://help.dsers.com/products-issues-cant-push-my-product-from-dsers-to-my-store/) · [Can't save mapping](https://help.dsers.com/why-i-cant-save-mapping-for-products/) · [Mapping lost](https://help.dsers.com/products-issues-my-product-mapping-lost-in-dsers/) · [Standard mapping](https://help.dsers.com/set-up-suppliers-for-each-variant/) · [Basic mapping](https://help.dsers.com/apply-multiple-suppliers-to-a-product/) · [Pricing rules](https://help.dsers.com/set-pricing-rules/) · [Import from AliExpress](https://help.dsers.com/import-products-from-aliexpress-temu/) · [Order failure reasons](https://help.dsers.com/orders-issues-orders-failure-reasons/) · [My Products page](https://help.dsers.com/dsers-my-products-page-for-shopify) · [Connect store and AliExpress](https://www.dsers.com/blog/how-to-connect-your-store-and-aliexpress-account-to-dsers/) · [App Store listing](https://apps.shopify.com/dsers)

**Shopify Community:** [Products from DSers not showing](https://community.shopify.com/t/products-from-dsers-not-showing-on-my-online-store/250334) · [Sold out on Shopify, available in DSers](https://community.shopify.com/t/product-showing-as-sold-out-on-shopify-but-available-in-dsers/414711) · [DSers images not loading](https://community.shopify.com/t/my-product-images-are-not-loading-from-dsers/251357) · [Order status not updating after DSers fulfillment](https://community.shopify.com/t/why-isnt-my-order-status-updating-after-fulfillment-on-dsers/56693) · [Can't connect FB/IG app](https://community.shopify.com/t/cant-connect-to-facebook-and-instagram-app/390667) · [FB/IG business assets error](https://community.shopify.com/c/shopify-discussions/facebook-and-instagram-app/m-p/2943535) · [Facebook Shop can't connect catalog](https://community.shopify.com/t/facebook-shop-not-working-cant-connect-catalog/571612) · [Can't install FB/IG channel](https://community.shopify.com/t/why-cant-i-install-the-facebook-and-instagram-sales-channel/301135) · [20% reserve for dropshipping](https://community.shopify.com/t/20-reserve-on-payouts-because-of-dropshipping/347340/3)

**External:** [FTC Mail, Internet, or Telephone Order Merchandise Rule](https://www.ftc.gov/business-guidance/resources/business-guide-ftcs-mail-internet-or-telephone-order-merchandise-rule) · [Practical Ecommerce — de minimis](https://www.practicalecommerce.com/ecommerce-after-de-minimis-tariff-exemption) · [Flatline Agency — checkout extensibility 2026](https://www.flatlineagency.com/blog/shopify-checkout-extensibility-2026/) · [EcomReality — DSers review 2026](https://ecomreality.com/dsers-review-2026/) · ⚠️ [Alishop.io — app comparison 2026](https://alishop.io/dropship/best-aliexpress-dropshipping-apps-shopify-2026/) *(vendor-authored, self-promotional)* · ⚠️ [Witscode — payment holds](https://witscode.com/blogs/shopify-payments-account-hold) *(thresholds unverified against Shopify docs)*

---

## Summary of flags

1. **`orig_sl_item_id` has no findable source.** Zero results across DSers docs, Shopify Community, and the open web. Best inference: it maps to DSers' documented "supplier changed SKUs" / "product unavailable" failures, whose fix is remapping. Ask the operator for the exact screenshot.
2. **Time-critical:** checkout extensibility deadline is **26 Aug 2026 — 10 days out.** New store = nothing to migrate, but avoid any app using Additional Scripts.
3. **Three days old:** Shopify's recommended checkout field defaults changed 13 Aug 2026 and apply automatically to new stores.
4. **Auto-fulfill conflict:** Shopify's doc implies ON for fulfillment apps; DSers workflow needs it OFF. Recommend OFF.
5. **DSers docs mix Wix and Shopify limits** in the same troubleshooting article — the 50-image and 6-option caps are Wix-only. Don't apply them.
6. **De minimis repeal (29 Aug 2025) is the biggest structural change** to this business model and is not reflected in most dropshipping guides still in circulation. Confirm DDP vs DDU with the supplier before launch.
7. **Facebook channel connection is genuinely broken for some accounts**, with multi-month unresolved threads and no reliable fix. Budget time; prefer an aged Business Manager; the highest-leverage escalation requires active ad spend.
8. **Only the real-card-then-refund test proves the store takes money.** Everything else proves settings.agentId: abaa97280432a242f (use SendMessage with to: 'abaa97280432a242f', summary: '<5-10 word recap>' to continue this agent)
<usage>subagent_tokens: 132496
tool_uses: 99
duration_ms: 624195</usage>