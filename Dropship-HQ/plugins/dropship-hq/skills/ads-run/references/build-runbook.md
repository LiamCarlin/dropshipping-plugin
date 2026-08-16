# Build runbook — the actual click path

Written from a full live build (12 ads, 4 image + 8 video, Aug 2026). Every trap in
here cost real time. Read it before opening Ads Manager, not after.

Meta's ad editor is slow and stateful. Two rules underneath everything else:

- **Wait after every action that saves.** 5–9 seconds. The footer shows
  "Verifying your edits…" then "All edits saved". Acting before that lands silently
  discards the change.
- **Screenshot after any state change you need to be true.** A click that appears to
  land often does not. Toggles in this UI re-enable themselves.

---

## 1. Getting assets onto the machine that runs the browser

The browser runs on the user's computer. The prepped files are in your workspace.
There are hard caps on the bridge between them:

| Path | Cap |
|---|---|
| `SendUserFile` | 30 MiB per call |
| `device_commit_files` | 20 MB per file, 100 MB per call, 50 files per call |
| Meta's own browser upload | ~10 MB per file |

**Zipping video does not help — MP4 is already compressed.** A 137 MB bundle of six
zips fails both transfer paths, and the failure is silent from the user's side: they
see no files, drag nothing in, and report "the library is empty."

Correct sequence:

1. `prep_creatives.py` with `--max-mb 9` so every output clears every cap.
2. `stage_assets.py` to rename into `adNN_` slots.
3. `SendUserFile` in batches under 30 MiB — typically 3 videos or all the images.
4. `device_commit_files` each file individually to one clean folder on their
   machine, e.g. `<creative folder>/staged/`.
5. Tell them: **drag that one folder into Meta's media picker.** Once. The files
   then live in the ad account library permanently.

**Media upload cannot be automated.** Meta's picker has no drop zone and no HTML
`input[type=file]`; its Upload button opens a native OS dialog you cannot see.
Injecting an input and synthesising a `drop` event does nothing — there is no drop
handler. A human drags files in exactly once per account. Plan around it; don't
burn twenty minutes rediscovering it.

---

## 2. THE TRAP: video is invisible in the media picker

**Symptom.** You open an ad's media picker to swap in a video. Every section reads
"Account **images**". Your search for the filename returns *"No images match your
search."* The filter dropdown offers only aspect ratio, height, width — no media
type. You conclude the videos never uploaded. They did.

**Cause.** While the ad's current media is an image, the picker filters to images
only. It will not show you video, and it will not tell you why.

**Fix.** Delete the current media first.

```
Ad creative → Media → 🗑 (trash icon, right of the Edit button)
→ Media section now reads "Add media ▾"
→ Add media ▾ → Add video          ← this entry does not exist until media is empty
→ the full video library appears
```

Confirm the library really is empty only after doing this. Diagnosing the library
any other way is unreliable: the Business tab is a different library, and the
business asset library at `business.facebook.com/asset_library/…` demands a 2FA
reauth you must not complete.

---

## 3. Campaign and ad set

Standard, and covered field-by-field in `ad-settings.md`. Three notes:

- **Conversion event picker scrolls.** `Purchase` sits below the fold, under an
  "Inactive events" heading, on a new pixel. Scroll inside the popover. Do not
  guess coordinates — a mis-landed click silently selects "Add payment info".
- **Advantage+ catalog ads defaults ON** and points at whatever catalog it finds
  first. Turn it off unless you are deliberately building catalog ads.
- Set the ad set's own toggle ON. The campaign toggle is what you turn off at
  publish time.

---

## 4. The first ad, then duplication

Build **ad 01 completely** — page, IG account, destination, URL, display link,
5 primary texts, 5 headlines, CTA, promo code, all three placement crops,
enhancements, personalized destinations. Verify its preview renders.

Then duplicate it to the full count **in one operation**:

```
select ad 01 → Duplicate → "Number of copies": {n-1} → Duplicate
```

Enhancement settings, copy, and destination carry through duplication correctly.
Two things do not:

- **The Promotions extension drops off** on copies and on any ad you later edit via
  the `Edit ▾ → Edit media` shortcut. See §5.
- **Personalized destinations re-enable themselves.** See §5.

### Entering 5 primary texts without merging them

Typing a second primary text without moving focus appends it to the first field.
After each text: click the next empty field explicitly, verify the cursor is in it,
then type. If you find two texts merged: `cmd+a`, `Delete`, retype field 1, then
click the new empty field.

---

## 5. The two settings that will not stay set

### Promotions / promo code

`Edit ▾ → Edit media` skips the Creative setup step, and the promo extension comes
off. The ad summary changes from `Turned on: Products, Promotions` to
`Turned on: Products`.

**Fix, image ad:** `Ad creative → Creative setup → Edit`. This opens a small modal
with a real **Save** button. Tick the promo code. Save. Verify the summary line.

**Fix, video ad:** the code is re-ticked inside the video wizard's own Creative
setup step — `Promo codes` → `Automatically source codes` → the code appears.

Do **not** try to fix it inside the full multi-step wizard by ticking and clicking
Next; the checkbox state does not survive that path.

### Personalized destinations

Defaults to `Shop: On` and `Product browsing: On`, and **product browsing points at
whatever catalog Meta finds** — on the reference build that was
`21srwq-ub.myshopify.com`, an entirely different store. The result is an ad whose
carousel shows another advertiser's products.

```
Website URL section → Personalized destinations → Edit
→ modal opens with 4 rows on the left
→ click a row to expose its toggle on the right
→ turn off: Optimize website destination · Shop · Product browsing · Browser add-ons
→ Done
```

The modal reopens on whichever row you last touched, so the click order varies.
Read the row states each time rather than replaying coordinates. Verify the summary
line ends up as `Turned off: Optimize website destination, Shop, Product browsing,
Browser add-ons`.

---

## 6. Video ads

### Adding a video to an ad that currently holds an image

```
🗑 delete media
→ Add media ▾ → Add video
→ wizard opens: Creative setup · Media · Trim · Crop · Text · Image generation · Enhancements · Translation
```

Step by step:

| Step | Do |
|---|---|
| **Creative setup** | Tick **Promo codes** → auto-source → confirm the code shows. Next. |
| **Media** | Search the slot name (`ad07`) → exactly one result → click it → Next. This is why `stage_assets.py` renames files. |
| **Trim** | **Skip and continue.** Trimming blind cuts mid-sentence. Meta will warn that >15s is long; ignore it for UGC. |
| **Crop** | See below. This one matters. |
| **Text** | Verify the 5 texts and 5 headlines survived. Next. |
| **Image generation** | Leave everything unselected — these are AI stills of a different product. Next. |
| **Enhancements** | Video touch-ups **OFF**, Adapt multi-image **OFF**, product tags **OFF**, Show highlights **OFF**. "Add details to ad layout" can stay on — it renders the promo code. Done. |

Meta remembers the enhancement toggles between ads in a session, so after the first
video ad this step is usually already correct — check, don't assume.

### The Crop step, and the Instagram Feed error

The Crop step groups placements as **Vertical / Square / Horizontal**, each with
`Original` or a recommended ratio.

A 9:16 source with Square left on `Original` produces this at publish:

> The video you uploaded is only eligible for Instagram Stories. To be eligible for
> Instagram Feed, videos must have an aspect ratio ranging from 4:5 to 1.91:1.

It is a **yellow warning, not a blocker** — the ad publishes and runs everywhere
except Instagram Feed. To clear it, set **Square = 1:1 (recommended)**. Do that on
the first pass, in the wizard, while the ad is being built.

Horizontal: `Original` letterboxes and costs you right-column and search
placements; `16:9` crops. On tightly-framed UGC a 16:9 auto-crop lands on the
subject's chest, which is both off-message and an adult-content review risk in
apparel. **Default to `Original` for Horizontal, `1:1` for Square.**

### ⚠️ Do not re-open the media wizard on a finished video ad

`Edit media ▾ → Change Video` on an ad that is already correctly built triggers:

> **#2446880 — WhatsApp number required: Reconnect your WhatsApp number to your
> Facebook Page or Instagram account to run this ad.**

This is a **red, blocking** error. It cannot be cleared from Ads Manager — it needs
Business Settings, which on a new account is often behind a verification checkpoint.
On the reference build this permanently cost two of twelve ads.

**Get the crop right on the first pass.** If you must change a finished video ad,
delete it and rebuild it from a duplicate rather than re-entering the wizard.

Also avoid the advanced **"Editing N placements"** editor (reached via `Edit video`
or the "Change video" link inside a warning box). It applies one crop across every
listed placement, re-encodes the file into a new `cropped_1X1_…` asset, and its
scope depends on which warning you entered from. The wizard's Crop step is the only
tool that edits per placement group.

---

## 7. Pre-publish verification

Report pass/fail per line.

**Campaign**
- [ ] Objective Sales, Auction, correct daily budget, CBO (or ABO for a Scale lane)
- [ ] Highest volume, no spending limit, no budget scheduling, A/B test off
- [ ] Advantage+ catalog ads OFF

**Ad set**
- [ ] Conversion location Website, performance goal Maximize conversions
- [ ] **Dataset is this store's pixel — verify the ID digit by digit**
- [ ] Conversion event **Purchase** (the results column should read "Website Purchase")
- [ ] 7-day click / 1-day view, cost per result goal blank
- [ ] Correct countries, 18–65+, all genders, detailed targeting empty
- [ ] Placements Advantage+ / all

**Every ad**
- [ ] **Facebook Page is this brand's Page**
- [ ] Instagram account connected
- [ ] Destination = product page URL, display link set, CTA Shop now
- [ ] 5 primary texts, 5 headlines
- [ ] All three placement crops present; video ads: Square = 1:1
- [ ] Flexible media OFF
- [ ] Promotions ON with the code / Site links off (they need 4+ to render)
- [ ] Personalized destinations: all four OFF
- [ ] Enhancement toggles match `ad-settings.md`
- [ ] Ad toggle ON

**Account**
- [ ] Campaign toggle **OFF**
- [ ] Amount spent $0.00

---

## 8. Publishing, and reading the error column

`Review and publish (N)` opens a dialog with a per-item **Errors** column.

| Marker | Meaning | Do |
|---|---|---|
| `—` | clean | publish |
| 🟡 yellow "Fix error" | **warning** — publishes and runs | hover to read it, note it, publish |
| 🔴 red "Fix error" | **blocking** | uncheck that row, publish the rest, handle separately |

The dialog says *"items with errors may not be published"* even when the errors are
yellow. Hover each one and read the text before believing it.

Unchecking a row leaves that ad in its **last published state** — so an ad you were
mid-way through editing reverts to its previous media and name. That's usually the
right outcome; know that it happens.

`Discard drafts` discards every unpublished edit in the whole ad account. It is the
clean way to clear a stuck "Setup error" badge, and it is not undoable.

---

## 9. Meta substitutes other advertisers' assets — check four places

On an account that has ever touched another store, Meta pre-fills from the wrong
one. All four of these were wrong on the reference build:

1. **Advantage+ catalog ads** defaulted ON → the other store's catalog
2. **Dataset** defaulted to the other store's pixel
3. **Facebook Page** on the ad defaulted to the other brand
4. **Product browsing** under Personalized destinations → the other store's catalog

Verify all four on every ad set and on ad 01. They carry correctly through
duplication, so checking ad 01 covers the copies — but re-check after any wizard
re-entry.

---

## 10. Claims discipline at build time

Meta's **AI "Website summaries"** extension turns itself on in the Creative setup
step and writes ad copy from the product page. On the reference build it produced
*"Get a smooth look with The Foundation Body…"* — a body-shaping claim the human
copy had deliberately avoided.

If the category has claim restrictions (shapewear, supplements, skincare, anything
health-adjacent), **turn Website summaries off** and say so in the report. The ads
are only as compliant as the weakest thing on them, and Meta reviews the landing
page too.

---

## 11. Useful coordinates and idioms

Not stable across window sizes — re-screenshot rather than replaying blind. Recorded
because the *sequence* is stable even when the pixels aren't.

| Thing | Where |
|---|---|
| Ad on/off toggle | top right of the ad editor, left of the `⋯` menu; tooltip reads "Ad is on/off" |
| Ad name field | very top of the editor; `triple_click` → `cmd+a` → `Delete` → type |
| Media Edit dropdown | `Ad creative → * Media` row, right side |
| Wizard step tabs | top of the modal; a later step is only clickable once earlier ones are complete |
| Publish footer | `Close` / `All edits saved` / `Discard draft` / `Publish` |
| Campaign toggle | Campaigns tab, Off/On column, first cell of the row |

**Getting a stable ads table:** the standalone editor's left tree reorders as you
rename. Navigate by re-reading the tree each time rather than by remembered index.
For the table view, filter with
`…/manage/ads?act=<id>&selected_campaign_ids=<campaign id>` — the in-page search box
does not accept typed text reliably.

**`browser_batch` pattern that works** for one ad:

```
select ad in tree            wait 8-9
scroll up 10                 wait 3
rename                       wait 3
scroll down 8                wait 4
personalized destinations    wait 7 → toggles → Done → wait 9
delete media                 wait 7
Add media ▾ → Add video      wait 9
wizard steps                 wait 8-9 between each
toggle ad ON                 wait 6
```

Anything longer than ~12 actions in one batch tends to time out. Break on wizard
boundaries, and screenshot at each boundary.
