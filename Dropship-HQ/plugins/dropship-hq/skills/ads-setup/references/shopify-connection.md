# Shopify ↔ Meta connection, step by step

The Facebook & Instagram sales channel is the only no-code path to Conversions API
on Shopify. Use it. Do not hand-install pixel code in `theme.liquid` — it duplicates
events and gives you double-counted conversions.

## The flow

1. Shopify admin → **Apps** → search `Meta` or `Facebook` → install
   **Facebook & Instagram** (published by Meta, not a third party).
2. **Connect account** → opens a Facebook OAuth window.
   - If it asks for a password or 2FA, **stop and hand off.**
3. **Business portfolio** → select the portfolio from §1 of the setup skill.
4. **Facebook Page** → select the Page from §2. If the Page doesn't appear, the
   portfolio doesn't have access — go back and grant it.
5. **Data sharing** → **Maximum**. Save.
6. **Pixel / dataset** → select the dataset from §5. If a *new* pixel is offered by
   default, do not accept it — pick the existing one, or you end up with two pixels
   and split data. If a pixel from a **different store** is offered, definitely do
   not accept it.
7. **Business details** → contact email, address.
8. Agree to terms → **hand to the user to click.**
9. Submit for review. Usually minutes, sometimes up to 24h.

## Data sharing levels — why Maximum

| Level | What it sends | Verdict |
|---|---|---|
| Standard | Browser pixel only | Not enough. iOS/ITP/adblockers eat a large share of events. |
| Enhanced | Browser + some hashed customer data | Better, still browser-dependent. |
| **Maximum** | Browser **+ server-side Conversions API** | The only setting that survives browser restrictions. |

Maximum still respects the store's cookie-consent settings — it does not override
the user's banner choices.

## Verifying CAPI is live

Events Manager → dataset → **Overview**. Each event row shows a **Connection method**:

- `Browser` — pixel only. CAPI is not working.
- `Server` — CAPI only.
- `Both` / `Browser and Server` — correct.

Also check **Event Match Quality** per event. At or above ~6.0 is healthy for a new
store. Below 5 usually means customer parameters aren't being passed — check that
Maximum is set and that checkout isn't on a heavily customized theme.

Deduplication between browser and server events is handled automatically by the
Shopify channel via `event_id`. Do not configure it manually.

## Common failure states

| Symptom | Cause | Fix |
|---|---|---|
| Page not in the dropdown | Portfolio lacks Page access | Business settings → Pages → assign portfolio |
| Two pixels appear | A new pixel was auto-created during connect | Pick the intended one; confirm the campaign uses the right ID |
| A pixel from another store is preselected | Meta pre-fills from account history | Change it. Verify the ID digit by digit. |
| Events show `Browser` only | Data sharing not set to Maximum | Change it, wait ~15 min, re-check |
| "Pending review" over 24h | Business verification incomplete | User completes it in Business settings → Security Center |
| No events at all | Store is password-protected | Remove the storefront password, or test from a preview link |
| AddToCart never fires | Nothing is purchasable | Run `preflight_store.py`. This is a store problem, not a tracking problem. |

## Checkout Extensibility note

Stores on Checkout Extensibility (all Plus, and increasingly Basic) will not fire
pixel events from `additional_scripts` — that field is deprecated. The Facebook &
Instagram channel handles this natively, which is another reason not to
hand-install. If there is legacy pixel code in `additional_scripts` or
`theme.liquid`, **remove it** or events double-count and inflate reported ROAS.
