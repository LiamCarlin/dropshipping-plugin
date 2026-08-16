---
name: hq-refresh
description: Refresh the Dropship HQ dashboard — pull live Meta insights, read the latest Shopify sales sync, recompute break-even and decision thresholds, regenerate the decision queue, and rewrite the dashboard data file. Use when the user says "refresh HQ", "update the dashboard", "refresh the dashboard", "what needs my attention", "run the check-in", when they paste /hq-refresh, or when a scheduled HQ check-in fires.
---

# HQ Refresh

Regenerate everything the dashboard shows. Bound to the Refresh button and to a twice-daily schedule.

Rewrites `ui/data.js` and nothing else. **Never touch `ui/index.html`** — that's the dashboard itself, and a refresh that rebuilds the UI will drift it out of sync with what the operator expects.

## Step 1 — Read current state

Stage the HQ tree. Read every store, every product, the vault, and the last snapshot.

## Step 2 — Pull live ads data

For each store with an ad account, pull via the Facebook Ads connector: spend, purchases, CPA, ROAS, CTR, CPC, CPM, frequency, per campaign / ad set / ad, for today, 7d and 30d. Notes and gotchas in `../ads-optimize/references/api-notes.md`.

If the connector isn't available, say the numbers are stale rather than guessing them.

## Step 3 — Pull sales

Run `/sales-sync` for each store, or read its most recent output if it ran within the hour.

## Step 4 — Recompute

For every live product, recompute against `config/thresholds.md`: break-even CPA and ROAS from current economics, target CPA, blueprint, and every kill/hold/scale gate. Use current price if a discount is running.

## Step 5 — Build the decision queue

Walk every ad set and ad against the decision table in `config/thresholds.md`. Emit a decision for anything actionable:

| Severity | Trigger |
|---|---|
| `critical` | Past kill spend and above break-even CPA, or zero purchases past 7× BE |
| `good` | Under target CPA at proper spend, stable — ready to scale |
| `warning` | Frequency over 3, CTR decay, creative fatigue, an empty posting queue, a stale sync |
| `info` | Research finished, sourcing done, a stage ready to advance |

**Sort by money at risk, not by severity label.** A $600 loser outranks a $40 one.

Every decision carries the skill call that resolves it — `/ads-optimize kill --adset <id>`, `/social-post --store <s> --days 7`. That string is what the dashboard button copies, so it must be exact and runnable.

## Step 6 — Snapshot and write

Write `data/snapshots/<today>.json` for the trend charts. Write `data/decisions/queue.json`. Regenerate `ui/data.js` as `window.HQ = {...}`.

Use `Bash date` for today. Never guess it.

## Step 7 — Report

Say what changed since the last refresh and lead with the single most expensive open decision.

**Do not send notifications.** The operator checks the dashboard themselves. A scheduled run updates the data and stops.

---

## The schedule

Two scheduled runs a day, plus on demand whenever the operator pastes `/hq-refresh` or hits the dashboard's Refresh button.

| Run | Eastern | Why |
|---|---|---|
| Morning | **7:00 AM** | Decisions are waiting before the day starts |
| Afternoon | **2:00 PM** | A bad day gets caught before it spends through the evening |

Set these up with the scheduled-task tools, **not** local cron — local cron dies with the session and the task silently never runs.

Cron is evaluated in UTC, so during EDT (Mar–Nov) that's `0 11 * * *` and `0 18 * * *`. During EST it becomes `0 12 * * *` and `0 19 * * *` — **the tasks need updating at the DST switch**, or they drift an hour.

**Each firing starts a fresh session with no memory of any prior conversation.** The scheduled prompt has to be completely self-contained. Use this:

```
Run /hq-refresh for Dropship HQ at ~/Documents/DropshipHQ.

Pull live Meta insights for every active campaign, run the Shopify sales sync,
recompute break-even against current economics, regenerate the decision queue
sorted by money at risk, write today's snapshot, and rewrite ui/data.js.

Remember: Meta is the source of truth for spend, Shopify for revenue. Ignore
Meta's attributed revenue for P&L. Do not modify ui/index.html. Do not send
notifications — just update the data and report what changed.
```

## Step 8 — Write to memory

Append a dated line to each affected product's `MEMORY.md` when a refresh changes a stage or surfaces a new critical decision. Routine refreshes that change nothing don't need an entry — the snapshot already records them.

## Hard rules

- Never write `ui/index.html`.
- Never invent a metric. A missing number is missing.
- Every decision carries a runnable skill call.
- Sort by money, not by label.
