# Failure modes — recognise these fast

Every entry below was hit on a real build. The point of this file is that you
recognise the symptom in ten seconds instead of diagnosing it for an hour.

## Media and creative

| Symptom | Cause | Fix |
|---|---|---|
| Media picker shows only images; searching a video filename returns *"No images match your search"* | The ad's current media is an image, so the picker filters to images | Delete the media first (🗑), then `Add media ▾ → Add video` |
| User says they uploaded videos, library shows none | The files never reached their machine — zipped video exceeds the transfer caps | Send each video individually, ≤ 9 MB, then `device_commit_files` one at a time |
| Media picker search returns several files, none obviously right | Source filenames are opaque hashes | `stage_assets.py` — rename to `adNN_` slots before uploading |
| Upload button does nothing you can see | It opens a native OS dialog | Not automatable. Human drags files in once. |
| Media Library page demands a 2FA reauth | Business asset library is a different surface | Don't. Diagnose from inside the ad's media picker. |
| `cropped_1X1_…` appears as the media filename | The advanced "Editing N placements" editor re-encoded and replaced the asset across all placements | Cancel out; use the wizard's Crop step instead |

## Publish errors

| Error | Colour | Meaning | Fix |
|---|---|---|---|
| *"only eligible for Instagram Stories… aspect ratio 4:5 to 1.91:1"* | 🟡 warning | 9:16 video with Square crop on `Original` | Set Square = 1:1 in the wizard's Crop step, on the first pass |
| **#2446880** *"WhatsApp number required: Reconnect your WhatsApp number to your Facebook Page or Instagram account"* | 🔴 blocking | Triggered by re-entering the media wizard on an already-built video ad | Not fixable in Ads Manager. Needs Business Settings. **Prevent it: get the crop right the first time.** |
| *"Your ad won't deliver to 1 placement"* | 🟡 warning | A placement has no eligible asset ratio | Usually fine. Check which placement before caring. |
| Dialog says *"items with errors may not be published"* but errors are yellow | — | The banner doesn't distinguish severity | Hover each row; publish the yellow ones |

**Triage rule:** uncheck red rows, publish everything else, handle red separately.
Two broken ads should never hold ten good ones.

## Wrong-account contamination

Meta pre-fills from whatever advertiser it saw last. On an account that has touched
another store, expect all four of these to be wrong:

| Field | Wrong default |
|---|---|
| Advantage+ catalog ads | ON, pointed at another store's catalog |
| Dataset / pixel | the other store's pixel |
| Facebook Page (ad level) | the other brand's Page |
| Personalized destinations → Product browsing | the other store's catalog |

Check all four. The symptom if you don't: your ad's carousel shows products you
don't sell, or the campaign reports zero conversions forever.

## Settings that revert

| Setting | Behaviour | Fix |
|---|---|---|
| Promotions / promo code | Drops off on duplication and on `Edit ▾ → Edit media` | Re-tick in `Creative setup → Edit` (small modal, real Save button) or in the video wizard's Creative setup step |
| Personalized destinations | Shop + Product browsing re-enable | Their own modal with a Done button; verify the summary line after |
| "Add animation" | Won't stay off | If Meta's note says the image isn't eligible, the toggle is inert. Leave it. |
| Primary text fields | Second text appends to the first | Click the next empty field explicitly before typing |

## Tracking

| Symptom | Cause | Fix |
|---|---|---|
| Conversion event shows grey | New pixel, no purchase has fired | Expected. Select it anyway. |
| Conversion event silently set to "Add payment info" | Mis-landed click in the scrolling popover | Scroll inside the popover; `Purchase` is under "Inactive events" |
| Events show `Browser` only | Shopify data sharing not set to Maximum | Change it, wait ~15 min, re-check |
| Results column reads something other than "Website Purchase" | Wrong conversion event | Fix at ad set level before publishing |
| Purchases in Shopify but not in Meta | Attribution gap — normal | Trust Shopify for absolute truth, Meta for relative comparison |

## The one that makes everything else pointless

| Symptom | Cause | Fix |
|---|---|---|
| Every product variant reads `available: false` | Variant-level market availability is unset, or inventory is tracked with zero stock | `preflight_store.py` catches it. In Shopify: `⋯ → Manage publishing`, or set Track quantity ON + "Continue selling when out of stock" |

Run `preflight_store.py` **before** the build, and say it loudly if it fails. A
perfect campaign pointed at a store that cannot take an order is a perfect waste.

## Browser automation

| Symptom | Fix |
|---|---|
| `browser_batch` times out | Too many actions. Break on wizard boundaries, ~10 actions max. |
| A click "worked" but nothing changed | Meta hadn't finished saving. Wait for "All edits saved" before the next action. |
| Left tree indices shifted | Renaming reorders it. Re-read the tree, don't replay indices. |
| The in-page search box won't accept typed text | Filter by URL instead: `…/manage/ads?act=<id>&selected_campaign_ids=<id>` |
| Extension disconnects | Retry twice, then report and wait. Don't loop. |
