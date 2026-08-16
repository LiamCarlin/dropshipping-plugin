---
name: ads-setup
description: Build the Meta advertising foundation for a Shopify store from nothing — Business Manager portfolio, Facebook Page, ad account, pixel/dataset, Conversions API via the Shopify Facebook & Instagram channel, and the reusable audience segments. Use when the user says "set up my Facebook ads account", "connect my pixel", "wire up Meta to Shopify", "I have a brand new ad account", "set up Business Manager", "connect Conversions API", or when ads-run reports the foundation is missing. Run once per store, not per campaign.
metadata:
  version: "0.2.0"
---

# Ads Setup — the foundation

Build the account plumbing every campaign sits on. Run once per store. If it has
already been run, `ads-run` detects the assets and skips straight to the build.

## Why this is a separate skill

Broken tracking is the most expensive silent failure in paid social. An account
with a mis-assigned pixel, browser-only tracking, or an unassigned ad account will
spend for days and report fiction. Every step below ends in a **verification**, not
just an action. Do not mark a step complete because a button was clicked — confirm
the resulting state on screen.

## Autonomy

Same contract as `ads-run`: decide and proceed, note the defaults, report at the
end. Stop only for credentials, payment details, and terms acceptance.

Ask once, in one call:

| Question | Notes |
|---|---|
| **Store URL** | Shopify domain. Needed for the Page, pixel install, and ad destinations. |
| **Brand name** | Used for portfolio, Page, ad account, and pixel names. |
| **Primary selling market** | Sets ad account **currency and time zone — both permanent, cannot be changed after creation.** Flag this explicitly before creating. |

Whether a Business Manager already exists is not a question — check
`business.facebook.com` yourself and act on what you find.

## What you cannot do — hand these over

1. **Any password, 2FA code, or login prompt.** Never type credentials. Say what
   screen you're on and wait.
2. **Adding the payment method.** Never enter card numbers, bank details, or billing
   addresses. Navigate, screenshot, say exactly what to fill in, wait for confirmation.
3. **Accepting Meta's or Shopify's terms, and business verification submissions.**
   Surface them; let the user click.

Everything else is yours. Do not ask permission for ordinary navigation and
form-filling.

## Workflow

Load the Chrome tools in one call:

```
select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__find,mcp__claude-in-chrome__form_input,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__tabs_close_mcp
```

Use `browser_batch` whenever two or more steps are predictable. Screenshot after
every state change you need to verify.

### 0. The Meta Ads connector — check this first, every run

Before touching anything else, check whether the **Meta Ads MCP connector** is
available in this session (tools named `mcp__Facebook_Ads__*`, or similar).

**If it isn't connected, stop and walk the operator through it now.** Full
procedure in `references/meta-mcp-setup.md`. The short version: Claude → Settings →
Connectors → Add custom connector → `https://mcp.facebook.com/ads` → authorise via
Meta OAuth → select the right Business Manager and ad account → enable it in a new
chat from the `+` menu.

**Grant the write scope (`ads_management`).** Read-only leaves `/ads-run` unable to
build campaigns and `/ads-optimize` unable to pause or rescale them — both
half-functional in a way that isn't obvious until they fail.

This is a one-time setup per operator, not per store. Do it once and every later
ads run is faster and far more verifiable than driving Ads Manager in a browser.

If the connector genuinely isn't available — Meta shipped it in phases, so
`is_ads_mcp_enabled: false` is a real possibility — everything below still works
through browser automation. **Say which mode you're in**, because it changes how
much can actually be verified.

### 1. Business portfolio

`business.facebook.com` → Create a business portfolio. Name it the brand name.

**Verify:** the portfolio appears in the account switcher and Settings loads.

> **If a non-dismissible "Verification needed" modal blocks Business Settings**, note
> it and route around: Ads Manager and Events Manager remain reachable and are
> enough for most of what follows. Record it as a blocker in the final report —
> several later fixes (WhatsApp reconnection, some asset assignment) need Business
> Settings and will be stuck until the user clears it.

### 2. Facebook Page

Business settings → Accounts → Pages → Add → Create a new Page. Name = brand.
Category is low-stakes; pick the closest match. Grant the portfolio access during
creation.

**Verify:** the Page is listed under the portfolio, not just under the personal profile.

### 3. Instagram account

Create or connect one **before** building ads. An ad with no IG account loses
placements, and assigning an IG account later can fail with error #1815199 if
Business Settings is blocked.

### 4. Ad account

Accounts → Ad accounts → Add → Create a new ad account.

- Name: `{Brand} — Ad Account 1`
- **Time zone and currency: from intake. State clearly that these are permanent.**
- Assign to the business portfolio.

Then **Assign people → the user → Manage ad account → Full control → Assign.**

**Verify:** the user shows as having full control. This step gets skipped constantly
and is painful to repair later.

Open Payment settings, screenshot, **hand off to the user to add the card.** Wait
for their confirmation before continuing.

### 5. Pixel / dataset

Data sources → Datasets → Add. Name `{Brand} Pixel`. Assign it to the ad account
from §4. Assign people → the user → **Conversions API system admin** + Full control.

**Verify:** capture the dataset ID and put it in the final report. Later skills
reference it, and a wrong pixel ID is a silent account-killer.

> If the ad account has ever been used for another store, **an existing pixel from
> that store will be offered as the default.** Do not accept it.

**Naming:** derive the pixel name from the brand being set up right now, read from
`MEMORY.md` or the store record. Never carry a name, a pixel, an audience or an ID
across from a store set up previously — each brand gets its own clean set. Cross-store
reuse poisons the data for both stores and is not recoverable after the fact.

### 6. Shopify connection + Conversions API

Read `references/shopify-connection.md`. Summary:

Shopify admin → Apps → install **Facebook & Instagram** → Connect account → confirm
Facebook login (hand off if it prompts for a password) → select the Page from §2 →
**Data sharing: Maximum** → select the pixel from §5 → business details → agree →
submit for review.

**"Maximum" is what enables Conversions API.** Standard or Enhanced is not enough.

### 7. Verify the pixel actually fires

This separates a working account from one that looks working.

1. Confirm the **Meta Pixel Helper** Chrome extension is installed.
2. Open the storefront. Trigger in order: **PageView**, **ViewContent**,
   **AddToCart**, **InitiateCheckout** (do not complete a purchase).
3. Screenshot the Pixel Helper after each.
4. Cross-check in **Events Manager → dataset → Overview**: server events should
   appear with connection method `Conversions API` or `Both` within minutes.

**A purchase event will not exist yet on a new store.** Expected. It means the
Purchase conversion event shows grey at launch — note it so nobody thinks it's broken.

> **If nothing can be added to a cart, AddToCart and InitiateCheckout cannot be
> verified.** That is not a tracking failure — it's a store failure. Run
> `../ads-run/scripts/preflight_store.py` against a product URL, and report the
> store problem rather than the tracking problem.

If PageView or ViewContent fails to fire, **stop.** A campaign on broken tracking is
worse than no campaign.

### 7a. One pixel, and only one

A hand-installed pixel in `theme.liquid` alongside the sales channel produces
**double-counted conversions** — which inflates reported ROAS and makes every
kill/scale decision downstream wrong in the optimistic direction.

Check **Shopify admin → Settings → Customer events**. There should be exactly one
Meta pixel, installed by the Facebook & Instagram channel as an app pixel. If a
second one exists as a custom pixel or in theme code, remove it and re-verify.

Then confirm in **Events Manager → dataset → Settings** that this dataset is
assigned to **the ad account from §4** — not merely created and not assigned to a
different account. A pixel that fires perfectly into an ad account you aren't
advertising from optimises nothing.

### 7b. Verify Purchase — the event everything depends on

**Every campaign this plugin builds is a Sales objective optimising for Purchase.**
If Purchase never arrives, Meta has nothing to optimise toward, the algorithm never
leaves the learning phase, and the failure is invisible until real money has been
spent. This step is not optional.

`/store-setup` already requires a real test transaction as its Tier 2 check.
**Do that transaction with Meta's Test Events open** and get both jobs done at once:

1. Events Manager → dataset → **Test Events**. Copy the test event code
2. Ask the operator to place one real order on the storefront — they own the card
3. Watch Purchase arrive in Test Events, and confirm three things:
   - **Connection method** is `Both` or includes `Server` — browser-only means CAPI
     isn't carrying the event and iOS traffic will go unattributed
   - **`value`** matches the actual order total. A Purchase arriving with value `0`
     or missing breaks ROAS reporting everywhere downstream, including
     `/ads-optimize`'s kill and scale calls
   - **`currency`** is set and correct
4. Have the operator refund the test order

If Purchase does not arrive, or arrives without a correct value, **stop and fix it
before any campaign is built.** Report it as a blocker, not a warning.

Record the confirmed Purchase event, its value and its connection method in the
final report and in `MEMORY.md`. `/ads-run` should be able to read that Purchase
was verified rather than assuming it.

### 8. Audience segments

Ads Manager → Advertiser settings → **Audience segments**:

- **Engaged audience:** site visitors + add-to-cart, last 30 days (90 on a new store).
- **Existing customers:** all-time purchasers, plus the CRM list if one exists.

New stores will have empty or tiny audiences. Create them anyway — they fill as
traffic arrives, and creating them later means retrofitting exclusions across live
campaigns.

## Final report

Write a setup record to the project (`project_write`) and hand the user:

| Asset | Value |
|---|---|
| Business portfolio | name |
| Facebook Page | name + ID |
| Instagram account | handle |
| Ad account | name + ID + currency + time zone |
| Dataset / pixel | name + **ID** |
| CAPI status | Maximum sharing confirmed / not |
| Events verified | PageView, ViewContent, AddToCart, InitiateCheckout — pass/fail |
| Audience segments | engaged (window), existing customers (source) |
| Blockers | verification checkpoint, payment method, unpurchasable product |

State plainly whether the account is **launch-ready** or **blocked**, and on what.

## Hard rules

- Never type a password, 2FA code, card number, or billing address.
- Never complete a real purchase to test the Purchase event. Use Shopify's Bogus
  Gateway or leave Purchase unverified.
- Never accept Meta or Shopify terms on the user's behalf.
- Never mark tracking verified without a Pixel Helper screenshot and an Events
  Manager cross-check.
- Never accept a pre-filled pixel, Page, or catalog that belongs to another store.
- If Meta shows a captcha, security checkpoint, or account-restriction interstitial,
  stop and hand it over.
- Currency and time zone are permanent. Confirm out loud before creating the account.

---

## Plugin contract

Read `config/thresholds.md` for every number (break-even, kill/scale gates, creative counts, transfer caps). Never hardcode a threshold in this file.

Read `config/operator.md` for standing preferences. Do not re-ask questions that file already answers.

On completion, follow the write-if-present contract in `config/state.md`: if `~/Documents/DropshipHQ` exists, write this run's result into the product record and append one entry to `history[]`. If it doesn't exist, run and report normally — never block on it.
