---
name: ads-run
description: Take a Shopify product from a folder of creative to fully built, verified, published-paused Meta ad campaigns in one autonomous run. Asks once for creative folder, product URL, ad account, budget and unit economics, then builds everything without further questions — store preflight, break-even maths, creative prep and slotting, competitor-modelled copy, campaign and ad set and every ad, placement crops, extensions, publish, and verification. Use when the user says "launch the ads", "run the ad build", "set up my Facebook ads", "take this product live on Meta", "build the campaigns", "zero to launch", or invokes /ads-run.
metadata:
  version: "0.2.0"
---

# Ads Run — one command, zero questions

The user calls this once. You ask for five inputs in a single message. Then you
build the entire thing and report. **You do not ask anything else.**

## The autonomy contract

This skill exists because the manual version takes hours of back-and-forth. Every
decision that a person would normally be asked about has a documented default
below. When you hit one, **apply the default, note it, and keep going.** List every
default you applied in the final report so the user can override anything they
disagree with in one pass at the end rather than fifty times during.

You stop for exactly three things:

1. **A credential prompt** — login, password, 2FA, captcha, security checkpoint.
   Never type credentials. Screenshot, say which screen, wait.
2. **A payment method.** Navigate to billing, screenshot, hand over.
3. **A hard blocker you cannot route around.** Finish everything downstream of it
   that you can, publish paused, and report the blocker with the exact fix.

Everything else: decide and proceed.

If invoked as `ads-run --review`, insert two approval gates — after copy (Step 5)
and before publish (Step 8). Otherwise there are no gates.

---

## Step 0 — Read HQ, then ask one question

**Read the HQ state store first.** Almost everything this skill used to ask for is
already there, written by an earlier skill:

| Input | Read from |
|---|---|
| **Creative folder** | `media/<product>/ads/` — the shortlist `/creative-find` flagged as ad candidates |
| **Product page URL** | the store record |
| **Ad account** | `vault.json` |
| **Price / COGS / shipping** | `economics`, written by `/product-source` |
| **Break-even CPA and ROAS** | `economics` — computed once at sourcing. **Do not re-derive and never re-ask** |

Then ask **one** question: **the daily budget**, defaulting to **$50/day** per
`config/thresholds.md`. Confirm the run length alongside it if it isn't 3 days.

If a specific value genuinely isn't in HQ, ask for **that one thing** — don't fall
back to the whole five-question intake. And never guess COGS: a wrong COGS poisons
every decision `/ads-optimize` will ever make.

Everything else is derived:

| Derived | From |
|---|---|
| Campaign structure | budget ÷ break-even CPA × 7 vs. the 50-conversion learning threshold |
| Creative count | assets available, capped at 12, hard max 15 |
| Target ROAS | 2.0× |
| Countries | US |
| Age / gender / interests | 18–65+, all, none |
| Placements | Advantage+ (all) |
| Conversion event | Purchase |
| Attribution | 7-day click, 1-day view |
| CTA | Shop now |
| Copy | 5 primary texts + 5 headlines, modelled on the longest-running competitor ads |
| Ad names | `{image\|video}_{descriptor}_{nn}` |
| Offer | whatever discount code exists on the store; if none and margin ≥ 60%, create a 15% first-order code and use it |

---

## Step 1 — Store preflight (do this before anything else)

```
python3 scripts/preflight_store.py --url <product page URL>
```

It fetches the product's `.js` endpoint and reports, per variant, whether it can
actually be added to a cart. Exit code 1 means nothing is purchasable.

If the machine can't reach the storefront (sandboxed network, allowlist,
password-protected store), fetch it in the browser instead and pipe it in:

```
javascript_tool → await fetch(location.origin + '/products/<handle>.js').then(r=>r.json())
save that to product.json, then:
python3 scripts/preflight_store.py --from-json product.json
```

**If no variant is purchasable, the entire launch is worthless.** Say so
immediately, in the first message after intake — do not bury it in the final
report. Then keep building anyway (the campaign publishes paused, so it costs
nothing) so the user only has one thing left to fix.

Also capture from the product page: price, variant names, and the full description
text. You will need the description in Step 5 for claims discipline — the ads must
not out-claim the landing page, and Meta reviews the landing page too.

## Step 2 — Foundation check

Open Ads Manager on the given ad account. Verify:

- Ad account is active and has a payment method
- A dataset is attached, and it is **this store's** dataset
- Events Manager shows the dataset connection method as `Both` or `Server`

Missing any of it → invoke **`ads-setup`**, then come back. Do not build campaigns
on unverified tracking.

## Step 3 — The numbers

```
python3 scripts/breakeven.py --price <p> --cogs <c> --shipping <s> \
    --budget <b> --days <d> --target-roas 2.0
```

If a discount code is going in the ads, run it **twice** — once at list price and
once at the discounted price — and use the discounted numbers as the thresholds,
because that is what people will actually pay.

Record: break-even CPA, target CPA, don't-touch spend floor, kill threshold, scale
threshold, sales needed to break even over the run. Print the table. Do not wait
for confirmation.

`supportable_ad_sets` from the script picks the blueprint. Under 50
conversions/week → Blueprint S, one ad set, no argument.

## Step 4 — Creative prep and slotting

```
python3 scripts/prep_creatives.py --in <folder> --out <folder>/prepped
python3 scripts/stage_assets.py --in <folder>/prepped --out <folder>/staged \
    --count 12 --images 4 --images-first
```

Set the mix deliberately with `--images` / `--videos`. Without them the script takes
whatever the folder happened to contain, in order, which usually over-weights
whichever type there's more of. A sane default for a first test is **4 images + 8
video** — video carries most of the delivery, images are cheap insurance and build
fast. Meta's own recommendation panel will nag you if an ad set is all one type, and
it's right: they reach different people.

`prep_creatives.py` renders every asset at 1080×1920 / 1080×1080 / 1200×628, scaled
to fit with a blurred fill so nothing is cropped, and compresses video under the
upload ceiling.

`stage_assets.py` then assigns each creative a numbered slot and renames it
`ad01_image_…`, `ad05_video_…` and so on. **This naming is load-bearing.** In Meta's
media picker you will type `ad05` and need exactly one result. Filenames like
`snaptik_7380045353254538539_v3__vertical_1080x1920.mp4` are unsearchable and you
will pick the wrong file.

It also emits `transfer_plan.json`, which matters because of a real limit:

- `SendUserFile` caps at **30 MiB per call**
- `device_commit_files` caps at **20 MB per file, 100 MB per call**
- Zipping video does not compress it

So **never bundle videos into a zip to get them to the user's machine.** Send each
video individually. A 137 MB zip silently fails both transfer paths and you will
not find out until the user reports that the media library is empty — which is
exactly what happened on the run this runbook was written from.

Read `references/build-runbook.md` §1 for the full asset-delivery sequence.

### The creative-relevance check — do not skip this

Before anything gets uploaded, **look at every asset** and answer one question:
*does this show the product the ad copy is selling?*

UGC folders routinely contain clips of adjacent products — a different colour, a
different garment, a competitor's item. An ad whose video shows red briefs and
whose caption sells a black seamless bodysuit will not convert, and Meta may reject
it as misleading. Also scan for burned-in on-screen text that makes a claim the
copy deliberately avoids.

Drop anything that fails. Report what you dropped and why. Do not ask — dropping an
off-message creative is always the right call, and the user can add it back.

## Step 5 — Copy

Read `references/copy-formulas.md`.

Open the Meta Ad Library, find 2–3 competitors in the category (search the product
type if the user named none), filter to active, sort by longest running. Model the
*structure* of the three longest-running ads. Write 5 primary texts and 5 headlines.
Offer in at least two texts and one headline.

Run the claims check in `copy-formulas.md` §5 against both your copy **and** the
product description you captured in Step 1. If the landing page makes a claim your
ads avoid, say so in the final report — Meta reviews the page.

No approval gate unless `--review`.

## Step 6 — Build

Read `references/build-runbook.md` end to end **before touching Ads Manager.** It is
the click path, written from a real build, and it contains four traps that will
each cost you an hour if you meet them cold.

Read `references/ad-settings.md` for the value of every field, and
`references/campaign-blueprints.md` for the structure.

Build order:

1. Campaign → ad set → **ad 01 complete and verified**
2. Duplicate ad 01 to the full creative count in **one** operation (the duplicate
   dialog has a "Number of copies" field — use it)
3. Swap media on each copy, rename each copy
4. Fix the extensions that duplication drops

Load the Chrome tools in one call:

```
select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__find,mcp__claude-in-chrome__form_input,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__browser_batch,mcp__claude-in-chrome__tabs_close_mcp
```

Use `browser_batch` for every predictable run of two or more actions. Meta's editor
is slow — put a 5–9 second wait after any action that saves, and 8–10 after
anything that opens a wizard step.

If a step fails **twice**, stop that ad, leave it OFF, and continue with the rest.
Report it at the end. Do not loop.

## Step 7 — Verify before publishing

Walk the checklist in `references/build-runbook.md` §7 and report pass/fail per
line. Any fail → fix, re-verify.

## Step 8 — Publish paused

1. **Turn the campaign toggle OFF first.** Campaigns tab → the campaign's Off/On
   toggle → it must read "Campaign is off". Ads and the ad set stay ON.
2. `Review and publish (N)` → read the error column.
3. **Yellow = warning, publishes fine. Red = blocking.** If some ads carry red
   errors, uncheck those rows and publish the rest, then handle the red ones
   separately. Do not let two broken ads hold ten good ones hostage.
4. Wait for the publish progress toast to finish.
5. Re-read the ads table and confirm: every intended ad ON, campaign Off, amount
   spent $0.00.

## Step 9 — Report and record

Give the user, in this order:

1. **Blockers first.** Anything stopping this from making money — a store that
   can't take an order goes at the top, above everything else.
2. What was built: campaign, ad set, ad count, which ads are ON.
3. The numbers table.
4. **Every default you applied** without asking, in one list, so the user can
   override in a single pass.
5. Anything you dropped and why (off-message creative, failed assets).
6. Anything needing their hand: activating the campaign, payment method, a fix
   that requires Business Settings.
7. The check-in date.

Write a run record to the project with `project_write`: product, ad account,
campaign/ad set/ad ids, blueprint, budget, thresholds, creative list with slot
numbers, launch date, defaults applied, open blockers. `ads-optimize` reads this
and cannot function without it.

Offer to schedule the check-in with `create_trigger`. Create it only if they say yes.

## Hard rules

- **The campaign publishes with its toggle OFF. Always. No override.**
- Never type a password, 2FA code, card number, or billing address.
- Never build on unverified tracking.
- Never build without a real COGS.
- Never exceed 15 creatives in one ad set.
- Never use Add to Cart or Initiate Checkout as the conversion event.
- Never narrow age, gender, or interests on a prospecting ad set.
- Never ship a creative that shows a different product from the one the copy sells.
- Never re-run the media wizard on an ad that is already correctly built — see
  `build-runbook.md` §6, it triggers a blocking error that cannot be cleared from
  Ads Manager.
- If Meta shows a captcha, checkpoint, or account restriction, stop and hand over.

---

## Plugin contract

Read `config/thresholds.md` for every number (break-even, kill/scale gates, creative counts, transfer caps). Never hardcode a threshold in this file.

Read `config/operator.md` for standing preferences. Do not re-ask questions that file already answers.

On completion, follow the write-if-present contract in `config/state.md`: if `~/Documents/DropshipHQ` exists, write this run's result into the product record and append one entry to `history[]`. If it doesn't exist, run and report normally — never block on it.
