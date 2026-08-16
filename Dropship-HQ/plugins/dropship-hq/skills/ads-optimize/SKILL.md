---
name: ads-optimize
description: Read a live Meta ad account and make the kill / hold / graduate calls — pulls performance against the break-even numbers from the launch record, kills losers past their spend threshold, swaps in fresh creative, graduates winners into the scale campaign, and steps budgets up at a safe rate. Use when the user says "check my ads", "how are the ads doing", "optimize my campaigns", "should I kill this", "scale the winners", "what should I turn off", "run the check-in", or when a scheduled ads check-in fires. Re-run every 2-3 days.
metadata:
  version: "0.3.0"
---

# Ads Optimize

The recurring loop. Launch is the easy part — this is where money is made or lost.

**v0.3.0 change:** this skill now reads and acts on the account through the
**Facebook Ads MCP connector** instead of driving Claude-in-Chrome against Ads
Manager. The decision logic below is unchanged from v0.2.0 — only how data is read
and how actions are executed changed. Read `references/api-notes.md` before Step 2;
it documents field names, units, and gaps that will otherwise cost you a failed call
or a silently wrong action.

## Step 0 — Load the tools

Load every Facebook Ads MCP tool this skill needs in one call:

```
select:mcp__Facebook_Ads__ads_get_ad_accounts,mcp__Facebook_Ads__ads_get_ad_entities,mcp__Facebook_Ads__ads_insights_performance_trend,mcp__Facebook_Ads__ads_get_opportunity_score,mcp__Facebook_Ads__ads_update_entity,mcp__Facebook_Ads__ads_activate_entity,mcp__Facebook_Ads__ads_account_get_activity_logs,mcp__Facebook_Ads__ads_get_errors
```

Generate one 20-character `client_conversation_id` for this optimize run and reuse
the identical value on **every** Facebook Ads MCP call you make during it — this is
a required field on every tool in the connector, and it's what lets the calls be
traced as one session. See `references/api-notes.md` for the exact format.

## Step 1 — Load the ground truth

Read the launch record from the project (`project_search` for the product name).
Pull: **break-even CPA, target CPA, kill and scale thresholds, blueprint, launch
date, creative list with slot numbers, open blockers, and the ad account ID.**

If no record exists, ask for price / COGS / shipping and re-run `breakeven.py`.
**Never make a kill or scale call without a break-even number** — without it you are
guessing, and the guess will be wrong in the direction of spending more.

**Check the open blockers first.** If the launch record says the store couldn't take
an order, verify that before analysing anything — spend against a broken checkout
produces numbers that mean nothing, and the correct action is to pause, not to
optimize. A live campaign with real clicks and **zero add-to-cart across every ad**
is the signature of this — treat it as a blocker check failing, not as an ad
performance problem, and pause the campaign (`ads_update_entity`, campaign,
`{"status":"PAUSED"}`) before doing anything else.

## Step 2 — Read the account

Confirm the ad account with `ads_get_ad_accounts` if you don't already have a
verified ID from the launch record — never guess an account ID.

Pull performance with `ads_get_ad_entities` at **all three levels** — campaign, ad
set, ad — most decisions happen at the ad level:

- `date_preset` (or `time_range`) set to **since launch** for the primary read, and
  a separate call with `last_3d` for trend.
- Fields: `amount_spent`, `impressions`, `clicks`, `ctr`, `omni_add_to_cart`,
  `omni_initiated_checkout`, `results`, `cost_per_result`, `effective_status`. Add
  `frequency` for retargeting ad sets. Check `references/api-notes.md` for the
  exact field list the tool accepts at each level — it's stricter than the metric
  names in Ads Manager and rejects unsupported fields outright rather than dropping
  them.
- For a longer trend read (is CTR declining, is CPC drifting), use
  `ads_insights_performance_trend` instead of hand-diffing two `ads_get_ad_entities`
  calls — it's built for exactly this.
- Pull `ads_get_opportunity_score` once per run. It's account-level, not a
  substitute for the break-even decision table below, but its recommendations
  (placements, budget consolidation, creative count) are a useful cross-check —
  mention anything it flags that the manual read didn't catch.
- If something looks broken — sudden zero delivery, an ad stuck in review — call
  `ads_get_errors` before guessing. It's faster and more precise than eyeballing
  Account Quality.
- If a number looks wrong for the window (a CPA spike, a sudden frequency jump),
  `ads_account_get_activity_logs` (scoped to the campaign or ad set `object_id`)
  shows exactly what changed and when — this replaces "check edit history" from the
  old browser-based version, which had no reliable way to do this at all.

Attribution caveat, state it every time: Meta under-reports. Cross-check total
purchases against Shopify for the same window. If Shopify shows materially more
orders than Meta claims, Meta's CPA is overstated and its ROAS understated — factor
that in before killing something marginal.

## Step 2a — Which numbers you are allowed to trust

Meta and Shopify will disagree on revenue. That is expected — the pixel lags and
Meta over-attributes. The rule from `../sales-sync/SKILL.md` applies here:

- **Spend** — Meta. Always
- **Revenue and orders** — Shopify, via `/sales-sync`. Meta's attributed revenue is
  **not** a profit input
- **True ROAS** — Shopify revenue ÷ Meta spend. This is the number that decides
  whether the product is working
- **Per ad set and per ad** — Meta is the only source, because Shopify cannot
  attribute an order to an ad set. Use it as **relative signal**: ad A beating ad B
  is trustworthy, ad A's stated 3.2 ROAS is not

Practically: rank and compare ads on Meta's numbers, but decide whether the
*product* is profitable on Shopify's. An account where every ad looks fine on Meta
and the Shopify till disagrees is a real and common situation — believe the till.

## Step 3 — Apply the decision rules

Read `references/decision-rules.md` — unchanged from v0.2.0. The core table, per ad:

| Condition | Action |
|---|---|
| Spend < kill-threshold spend | **Do not touch.** Not enough data. |
| Spend ≥ threshold, CPA > break-even | **Kill.** Replace the creative. |
| Spend ≥ threshold, CPA between target and break-even | **Hold.** Profitable, not scalable yet. |
| Spend ≥ threshold, CPA < target CPA | **Graduate.** Duplicate into Scale. |
| High spend, zero purchases, CTR < 1% | **Kill on the hook.** Creative never landed. |
| Good CTR, high spend, no purchases | Creative works, **landing page or offer doesn't.** Flag it — don't just kill the ad. |

Present every proposed action as a table with the supporting numbers **before
executing.** Get approval. Never kill or scale silently — this is the one place the
skill does gate, because the actions cost money and are hard to reverse.

**When the account is genuinely bad** — nothing at or under break-even, everything
past its spend threshold — say so plainly and offer a single **kill-everything**
action rather than presenting eleven separate rows. Losing money slowly across a
dozen ad sets is the expensive failure mode, and a long table makes it feel like a
decision to study rather than one to make. Give the operator one button.

## Step 3a — Why is it working? (the important step)

**This is the highest-value part of the run.** Killing and scaling is arithmetic —
the rules do it. Understanding *why* the winners win is what tells the operator what
to make next, and it's the only thing here that compounds.

Take the top performers and the bottom performers and compare them on attributes,
not just numbers:

| Attribute | What to compare |
|---|---|
| **Hook type** | Problem callout, POV, result-first, question, contrarian, mid-sentence entry |
| **First 2 seconds** | What is literally on screen. Face? Product? Text? Motion? |
| **Format** | Talking-head UGC, silent demo, before/after, unboxing, listicle, static, carousel |
| **Length** | Cluster the winners. Is there a band that works? |
| **Source** | Creator-shot, brand-shot, AI-generated, static image |
| **On-screen text** | Present or not, how much, style, whether it carries the message alone |
| **Pacing** | Cuts per second. Fast-cut vs single-take |
| **Audio** | Voiceover, trending sound, music only, silent-with-captions |
| **Angle** | Which benefit it leads with |
| **Product reveal** | How many seconds before the product is clearly visible |

Then answer three questions in plain language:

1. **What do the winners share that the losers don't?** Name the specific attribute,
   not "better creative"
2. **What has been tested and failed?** So it doesn't get remade by accident
3. **What hasn't been tested at all?** The untested angle is usually the cheapest
   next win

Be honest about sample size. Two winning ads sharing a trait might be coincidence —
say "worth testing" rather than "the winning formula" at low volume. `config/thresholds.md`
§ Spend gates governs when a read is real.

Write this analysis to `MEMORY.md` every run. Across runs it becomes the only real
record of what works for this product — and across products, for this operator.

## Step 4 — Execute

All actions below go through `ads_update_entity` / `ads_activate_entity`, not
browser clicks. Read `references/api-notes.md` first — the field names, units, and
entity-type strings are unforgiving and a wrong one is rejected outright (good) or,
worse, silently targets the wrong object if you pass the wrong `ad_account_id`.

**Killing:** `ads_update_entity` on the ad, `{"status": "PAUSED"}`. Don't delete —
the history is useful. Note which creative slot opened up.

**Graduating a winner:**

The connector has no "hard duplicate" call. Two ways to get a proven ad into the
Scale ad set:

1. **Preferred, untested at scale — verify on one ad first:** ad creatives are
   objects independent of the ad that uses them. Read the winning ad's `creative_id`
   (`ads_get_ad_entities`, field `creative_id`), then `ads_create_ad` in the Scale
   ad set pointing at that **same `creative_id`**. If the connector accepts a
   creative_id created under a different ad set, this avoids re-uploading media
   entirely — confirm it works once before relying on it.
   `ads_activate_entity` for the new ad only after the user confirms.
2. **Fallback if creative reuse doesn't hold:** duplicate through the browser as
   before (`ads-run`'s `build-runbook.md` §4) — hard Duplicate, retarget to the
   Scale ad set, since the connector's `ads_create_ad` still needs *a* creative_id
   and won't fabricate one from nothing if the reuse path is blocked.

Either way: **leave the original running** in prospecting — do not pause it. If the
blueprint has interest ad sets, graduate into those too, graduated ads only.

**Raising budget:** `ads_update_entity` on the campaign or ad set,
`{"daily_budget": <cents>}` — **integer, minor currency unit.** A $62 budget is
`6200`, not `62`. +20–25% every 2–3 days, only while CPA holds: $50 → $62 → $78 →
$97. Never jump more than ~25% in one move — it resets the learning phase and can
crater a working campaign. If performance breaks after an increase, step back down
to the last working level rather than killing.

**Retargeting budget is set by frequency, not CPA.** Check 14-day frequency: below
5 → raise; 7–10 → lower; above 10 → cut hard, the audience is burnt.

**Activating anything (turning a paused campaign/ad set/ad back on) requires the
user's explicit confirmation in that turn — `ads_activate_entity` will not accept a
standing "yes, always" from an earlier message.** Re-ask each time budget is about
to start flowing again.

## Step 5 — Refill the creative pipeline

Every killed ad leaves a slot. The account degrades if slots stay empty — this is
the step people skip and then wonder why performance decays.

- Keep the test ad set at 8–12 live creatives.
- Sustained scaling wants **new creative weekly**, not one winner ridden to death.
- Watch **frequency** and **CTR trend** on prospecting: rising frequency plus falling
  CTR is fatigue. Refresh before CPA moves — by the time CPA moves you've already
  paid for the lesson.
- New creative goes through `prep_creatives.py` → `stage_assets.py` with
  `--count` set to the next free slot number, so filenames stay searchable.
- Media upload itself is still the `ads-run` skill's job — this skill doesn't
  re-litigate whether that's browser-driven or connector-driven (`ads_creative_upload_image`
  / `ads_creative_upload_video` exist on the connector but are unverified as of this
  version; see that skill's own notes before assuming they work end to end).
- **Adding an ad to an existing ad set does not reset the learning phase.** Refill
  freely.

**Turn Step 3a into an actual shopping list.** Don't tell the operator to "get more
creative" — tell them what to get, in a form the next skill can consume:

- **For `/creative-find`** — concrete search terms and hashtags aimed at the winning
  attributes. If single-take talking-head clips under 15s with the product visible
  in the first second are winning, say exactly that and give the terms
- **For `/image-bank`** — specific shot prompts for the static slots that worked
- **For `/creative-video`** — the reference video and the hook to rebuild around,
  when there's nothing findable in the direction the data points at

End with one line the operator can act on immediately, e.g. *"Go find 15 more
single-take UGC clips under 15s — `/creative-find` with these terms."*

## Step 5a — Grow the structure

A single ad set with ads is where a product **starts**, not where it stays. As spend
and evidence grow, the account should grow with them — but only when the numbers
support it, because splitting budget across ad sets that can't each reach the
learning threshold makes everything worse.

The gate is in `config/thresholds.md`:

```
supportable_ad_sets = max(1, floor((daily_budget × 7 ÷ BE_CPA) ÷ 50))
```

Roughly **50 conversions per ad set per week**. If the budget can't support another
ad set at that rate, don't add one — raise budget first.

| Stage | Structure | Move on when |
|---|---|---|
| **1 · Test** | One campaign, one broad prospecting ad set, 8–12 ads | A creative clears target CPA at proper spend |
| **2 · Scale** | Add a Scale ad set for graduated winners. Original keeps running | Scale holds target CPA for ~5 days |
| **3 · Expand** | Add ad sets — a second broad, lookalikes off purchasers, or a tested interest angle. One variable at a time | Store traffic supports retargeting |
| **4 · Retarget** | Add the retargeting lane. Budget driven by 14-day frequency, not CPA | 1,000+ customers exist |
| **5 · Retain** | Retention lane per the L blueprint | — |

Each step is **one change**. Adding an ad set and raising budget and swapping
creative in the same run means learning nothing from any of them.

Say which stage the account is at, and name the single condition that unlocks the
next one. That turns "the ads are running" into a plan.

## Step 6 — Report and re-arm

Give the user:

1. Performance since launch — spend, purchases, CPA vs break-even, ROAS.
2. Actions taken: killed / held / graduated / budget changes, each with its number.
3. Anything `ads_get_opportunity_score` or `ads_get_errors` flagged.
4. Creative slots open and what's queued to fill them.
5. Anything needing their decision.
6. **Next check-in date.**

Update the project record with the new state, including the ad account ID and the
`client_conversation_id` pattern isn't needed in the record — that's per-run, not
persistent. Offer to re-arm the scheduled check-in if it isn't already running.

## Diagnosing the common failures

| Symptom | Likely cause | Move |
|---|---|---|
| High CPM, low delivery | Creative isn't engaging; the algorithm has nothing to learn from | New creative, new angle |
| Good CTR, no purchases | Landing page, price, or offer mismatch | Fix the page before more spend |
| CPA spiked suddenly | Learning phase reset from an edit, or auction seasonality | `ads_account_get_activity_logs` on the object; wait 2–3 days |
| Everything "Learning limited" | Budget spread across too many ad sets | Consolidate — see blueprint capacity maths |
| Frequency climbing, CTR falling | Ad fatigue | Refresh creative now |
| Purchases in Shopify, not in Meta | Attribution gap | Trust Shopify for truth, Meta for relative comparison |
| Sudden zero delivery | Ad rejected or account flagged | `ads_get_errors` on the account/entity |
| One ad delivers nowhere on Instagram Feed | 9:16 video with Square crop on Original | Known warning — rebuild the ad with Square = 1:1, don't re-enter the wizard on the live one |
| Real clicks, zero add-to-cart across every ad | Store/checkout is broken, not the ads | Pause the campaign, run `preflight_store.py`, fix the store before resuming |

## Hard rules

- Never kill an ad below its spend threshold. Early cuts on noise are the most
  common way to kill a winner.
- Never raise a budget more than ~25% in one move.
- Never scale an ad that hasn't cleared the scale threshold on real spend.
- Never make changes without showing the numbers and getting approval first.
- Never pause the original when graduating a winner.
- Never optimize on Meta's numbers alone — cross-check Shopify.
- Never call `ads_activate_entity` without the user's explicit, same-turn
  confirmation — it starts spending immediately.
- Never guess an `ad_account_id`. Verify with `ads_get_ad_accounts` or the launch
  record before the first write call of a run.
- If the account shows a policy restriction or the pixel stopped firing, stop
  optimizing and fix that first.
- If every ad shows clicks with zero add-to-cart, treat it as a store problem and
  pause — don't start killing individual ads on it.

---

## Plugin contract

Read `config/thresholds.md` for every number (break-even, kill/scale gates, creative counts, transfer caps). Never hardcode a threshold in this file.

Read `config/operator.md` for standing preferences. Do not re-ask questions that file already answers.

On completion, follow the write-if-present contract in `config/state.md`: if `~/Documents/DropshipHQ` exists, write this run's result into the product record and append one entry to `history[]`. If it doesn't exist, run and report normally — never block on it.
