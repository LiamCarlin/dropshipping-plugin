---
name: social-post
description: Schedule a folder of clips out across a week on one named platform — TikTok, Instagram or Facebook — four posts a day at randomised times, with a different high-converting caption and real clickable hashtag entities on every post, all pointing back to the product. Use when the user says "post these on TikTok", "schedule these to Instagram", "post to Facebook", "schedule my clips", "queue up a week of posts", "fill my TikTok calendar", or uploads videos and names a platform.
---

# Social Post

Take a folder of clips and fill a posting calendar on **one platform per run**.

The operator names the platform. "Post on TikTok" means TikTok only — do not helpfully also post to Instagram. One run, one platform, so a failure on one never half-completes another.

## Arguments

- `--platform tiktok|instagram|facebook` — **required**
- `--days <n>` — default 7
- `--per-day <n>` — default **4**
- `--clips <folder>` — defaults to the product's media folder

## Step 1 — Preflight the platform

### TikTok

Logged into TikTok Studio in the operator's browser. **Read the account handle off the screen and confirm it matches** the one registered in HQ by `/social-connect`. Never use TikTok's account switcher on your own initiative — if the wrong account is loaded, stop and say so.

TikTok's native scheduler has a **10-day ceiling**. Anything beyond it cannot be scheduled and goes to an explicit overflow list.

### Instagram and Facebook

Both go through **Meta Business Suite**, not the apps.

**Business Suite is only connected after `/ads-setup` has run** — that's what links the Facebook Page and Instagram account into the business. So check first:

- Business Suite loads and shows this brand's Page and Instagram account
- Both are actually connected, not just present

**If it isn't connected, stop and ping the operator:** ads setup has to run first, because that's what wires the Page and Instagram into Business Suite. Do not attempt to post around it — posting from the Instagram app instead produces a different, unschedulable result.

## Step 2 — Inventory the clips

Read every clip: duration, dimensions, file size. Flag anything outside the platform's accepted formats or limits.

**Count the maths out loud.** Ten clips across 7 days at 4 a day is 28 slots — so each clip runs roughly three times. That's expected and fine, but it drives the reuse rules below, so state it rather than silently repeating content.

## Step 3 — Build the schedule

`scripts/schedule_grid.py` produces the base grid. Then make it look human.

**Randomise, deliberately.** Four posts a day at 09:00, 13:00, 17:00, 21:00 every day for a week is a bot signature. Instead:

- Spread across the operator's waking window (default 7:00 AM – 10:00 PM Eastern)
- Random minutes, never on the hour or half hour
- Vary the gaps between posts — not four evenly spaced slots
- Vary the pattern day to day. Today's first post at 8:14, tomorrow's at 10:47
- Lean the distribution toward higher-engagement hours without landing exactly on them

**Clip assignment, with reuse:**

- Never the same clip twice in one day
- At least 5–6 posts between repeats of the same clip
- Rotate so every clip runs a similar number of times — no clip runs twice before another has run once
- Randomise the order rather than cycling the folder

TikTok's picker snaps to 5-minute increments — account for that so a randomised 8:14 doesn't silently become 8:15 and collide with another slot.

## Step 4 — Write the captions

**A different caption every time, including for repeats of the same clip.** The same clip with the same caption three times is the clearest automation tell there is.

Sample frames from each clip so the caption matches what's actually on screen. Then per `references/captions.md`:

- Hook line, ≤150 chars, front-loaded
- A CTA pointing at the product — link in bio for TikTok and Instagram, the actual link for Facebook
- 3–5 hashtags, broad → niche

**No two captions in a batch share a hook formula or a CTA line.** Rotate through the formulas rather than reaching for the best one every time.

Every post points back to a sale. That's the job — engagement that doesn't route to the product is wasted reach.

## Step 5 — Write the plan and stop

Full schedule as markdown: date, time, clip, caption, hashtags, per slot. `SendUserFile` it.

**Wait for approval before uploading anything.**

## Step 6 — Post

### TikTok

Per video at `tiktok.com/tiktokstudio/upload`:

1. `file_upload` into the drop zone's input, wait for the preview to render
2. Clear the filename TikTok pre-fills into the caption
3. **Type** the caption body — never paste
4. **Insert each hashtag as a real entity:** type `#`, wait ~700ms for the debounced panel, click the exact match. Pasted hashtags are always dead plain text. Type-then-space is unreliable. Panel-click is the only method that works
5. Verify with the `javascript_tool` DOM check returning `{typedHashtags, liveEntities, dead}` — screenshot colour alone is not proof
6. Leave cover, privacy, duet/stitch and **both disclosure toggles at their defaults**
7. Switch "When to post" from Now to Schedule, set date and time, then **re-read both fields** — the picker snaps to 5 minutes and reverts dates across month boundaries
8. Click Schedule, screenshot the success state

`references/hashtag-entities.md` has the full procedure and the repair path.

### Instagram and Facebook

Through Business Suite's planner. Upload, set the caption, choose the placement (Reels for Instagram video), set date and time, schedule.

Business Suite's own scheduling limits differ from TikTok's — read what it accepts rather than assuming the 10-day rule applies.

## Step 7 — Verify

Read back every scheduled post from the platform's own scheduled-content view — TikTok Studio's content tab, or Business Suite's planner. Check video, date, time and first caption line against the plan.

Report: the account handle, the full date/time table, where to delete a post, and anything that didn't schedule.

## Step 8 — Write to HQ

Update `social[]` per `config/state.md` with the scheduled count and dates, and mark each clip's `status` as `scheduled`. Append the **Posting** section to `MEMORY.md`.

## Hard rules

- One platform per run. The named one only.
- Instagram and Facebook require Business Suite, which requires `/ads-setup` to have run. Stop and ping if it hasn't.
- Confirm the right account before uploading anything.
- Never paste a caption or a hashtag. Type them.
- Verify hashtag entities via the DOM, not by screenshot colour.
- Re-read date and time after setting them.
- A different caption on every post, including repeats.
- Randomise times and clip order. Even spacing is a bot signature.
- Wait for plan approval before uploading.
- Stop entirely on a captcha, login wall or "suspicious activity" notice.

*Per the operator's standing decision, the AI-generated-content disclosure toggle is left at its default and not enabled, including for clips produced by `/creative-video`. Recorded as deliberate — do not change this without the operator asking.*
