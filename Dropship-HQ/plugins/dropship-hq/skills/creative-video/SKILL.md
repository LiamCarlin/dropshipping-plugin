---
name: creative-video
description: Turn reference videos the operator uploads into AI-generated UGC ads for their product — tears the reference down, rewrites the script, generates the clips in Google Flow on Veo 3.1 through the browser, and stitches a post-ready 9:16 video with burned-in captions. Use when the user says "make AI UGC", "generate videos from these", "make me a UGC video", "turn these into ads", "clone this video", "make this but for my product", or uploads reference footage and asks for ad creative.
---

# Creative Video

Generate AI UGC from reference footage.

**On-demand, not part of the standard build.** The main creative path is `/creative-find` — real clips, found and reposted. Reach for this one when there's nothing good to find, when a specific angle needs to exist and doesn't, or when the operator has footage they want AI versions built around.

## Prerequisite

**The operator must be logged into Google Flow at `labs.google` with Veo credits available**, in a browser this session can drive. That's the whole setup. Confirm it before doing anything else — everything downstream depends on it and finding out late wastes the teardown work.

Also needed locally: `ffmpeg` and `ffprobe` for assembly.

## Step 1 — Take the input

**Primary path — uploaded video.** The operator hands over one or more reference clips. For each:

```
bash scripts/extract_frames.sh reference.mp4 frames/ 12
```

Even-spaced frames plus scene-cut frames and the cut timestamps.

**Alternative — a URL.** A TikTok, Reel or Short. Open it in the operator's Chrome, `get_page_text` for caption, hashtags, sound and engagement, then ~8–12 `computer` screenshots across one loop to reconstruct the script from burned-in captions.

Also take: the product, its differentiator, and the claims the operator can actually substantiate.

## Step 2 — Intake and cost

Confirm in one exchange: target length (default 24s = 3 clips), platform (TikTok 9:16), and whether the persona in the reference should carry over or change.

**State the cost before generating** — roughly one Veo generation per 8-second clip plus one for the reference image. A 24-second ad is four generations minimum before retries. Get a go-ahead.

## Step 3 — Tear the reference down

Per `references/teardown-framework.md`: hook type and hook line, timestamped beat map, shot list, persona, audio bed, sentence-by-sentence script architecture, why it worked, and a do-not-copy list.

The do-not-copy list matters — copying a competitor's specific claims, their brand marks or their exact wording is how this becomes a legal problem rather than an inspiration.

## Step 4 — Transplant

Rewrite to the same beat map for this product. State the swap explicitly and flag what doesn't transfer.

**≤18 spoken words per 8-second clip**, 14–16 is the sweet spot. Banned-word list applies. Write three alternate hooks.

Run the claims check against `../store-build/references/regulated-claims.md` and the operator's claim tier from `MEMORY.md`.

**Show the script to the operator before generating anything.** This is the cheap moment to change direction.

## Step 5 — Build the Veo assets

Per `references/veo-prompting.md`:

- A **40–60 word Character Bible**, pasted byte-identical into every clip prompt. This is the only thing keeping the same person across clips
- A Gemini 2.5 Flash Image prompt for the reference still, approved by the operator before clip generation
- One self-contained prompt per 8-second clip, with a separate negative-prompt line
- A "shoot this for real" list for any shot where product label text must be legible — Veo garbles letterforms and no amount of prompting fixes it

## Step 6 — Generate in Flow

`labs.google/flow`, Veo 3.1, 9:16. Reference image first, approved by the operator. Then Ingredients-to-Video per clip: `form_input` the prompt, poll ~15s, download as `clip01.mp4`, `clip02.mp4`…

Regenerate a bad clip **once**, then check in rather than burning credits on retries.

Flow's UI changes often — treat `references/browser-automation.md` as intent, not coordinates.

## Step 7 — Assemble

Stage the clips into the sandbox, write `edit.json`, run:

```
python3 scripts/assemble.py edit.json
```

Normalises each clip to 1080×1920 with constant fps and 48k stereo, concatenates, generates word-weighted ASS captions, burns them in, and optionally mixes a music bed.

**Font check:** the script wants Poppins, Montserrat or Inter and silently falls back to DejaVu Sans, which looks nothing like TikTok captions. Verify a real font resolved before shipping — this is the most common way the output looks subtly wrong.

## Step 8 — QC and deliver

Check: hook lands in the first 2 seconds, mouth sync is acceptable, no garbled on-screen text, captions clear of TikTok's UI overlay, audio levels consistent, no dead air.

**Send the finished video to the operator** with `SendUserFile`, along with the three alternate hooks and one suggested test.

Save to `media/<product>/generated/` and append to `creative[]` per `config/state.md` with `source: "generated"`, `aiGenerated: true`, and the reference it came from.

## Hard rules

- Confirm Veo access before starting. Everything depends on it.
- State the credit cost and get a go-ahead before generating.
- Show the script before generating.
- Character Bible byte-identical in every clip prompt.
- One regeneration per bad clip, then check in.
- Verify the caption font actually resolved.
- Never copy a competitor's claims, brand marks or exact wording.
- Never make a claim the operator can't substantiate.

*Per the operator's standing decision, output from this skill is not flagged for AI disclosure when scheduled by `/social-post`. Recorded in `config/state.md` and the README as deliberate.*
