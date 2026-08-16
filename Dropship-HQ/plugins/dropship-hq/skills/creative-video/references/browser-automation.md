# Browser automation playbook

Two browser jobs in this skill: **capturing the reference TikTok** and **driving Veo in
Google Flow**. Both use `mcp__claude-in-chrome__*` tools and both run on the user's own
machine, in their logged-in Chrome.

Load the tools in ONE call before starting:

```
ToolSearch: select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__get_page_text,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__find,mcp__claude-in-chrome__form_input
```

Always call `tabs_context_mcp` first. Never reuse a tab ID from a previous session.

---

## Job 1 — Capture the reference TikTok

TikTok is not reachable from the cloud sandbox (the network proxy blocks it), so the
reference has to come through the user's browser or as an attached file.

1. `tabs_create_mcp` → `navigate` to the TikTok URL.
2. `get_page_text` — pull the post caption, hashtags, sound name, like/comment counts.
   Engagement numbers are useful context for the teardown.
3. Screenshot the frame at intervals with `computer`. The video autoplays and loops;
   take a screenshot roughly every 2 seconds through one full loop. Aim for 8–12 frames.
   If the video is paused, click once on the player to resume.
4. **Read the burned-in captions from those screenshots.** Most UGC TikToks caption
   themselves, so the frames usually reconstruct the script. Where captions are missing
   or unreadable, ask the user to paste the transcript rather than guessing at dialogue.
5. If the page won't load, is age-gated, or the account is private — stop and ask the
   user to either download the mp4 and attach it, or paste the transcript plus a few
   screenshots. Don't burn turns retrying.

**Fallback path (attached mp4):** run `scripts/extract_frames.sh video.mp4 frames/ 12`
in the sandbox, then read the frames. This also gives scene-cut timestamps, which makes
the beat map more accurate than browser screenshots do.

---

## Job 2 — Generate clips in Google Flow

Flow lives at `labs.google/flow` (Veo is also reachable through the Gemini app). The UI
changes often, so treat the steps below as intent, not as fixed coordinates — read the
page and adapt.

**Before starting, confirm with the user:** that they're signed in, and which plan they
have. Veo generation consumes credits, and this skill will spend several per clip. Show
the clip count and get a go-ahead before the first generation.

1. Navigate to Flow. Verify signed-in state from the page text before proceeding.
2. Create a new project. Set output to **9:16 vertical**, model **Veo 3.1**, and enable
   audio if it's a separate toggle.
3. **Character reference first.** Generate the reference still (Gemini 2.5 Flash Image /
   Nano Banana, or Flow's own image step) using the reference-image prompt from Step 3.
   Download it. Show it to the user and get approval before generating any video — a bad
   reference face wastes every downstream credit.
4. For each clip, in order:
   - Select the "Ingredients to Video" mode (or the frames/reference input).
   - Upload the approved reference image (plus the product image if there is one).
   - Paste the clip prompt into the prompt field with `form_input`, not keystroke-by-keystroke.
   - Paste the negative prompt into its field if one is exposed.
   - Submit, then poll the page every ~15 seconds. Generation typically takes 1–3 minutes.
   - When it finishes, download the mp4. Name it `clip01.mp4`, `clip02.mp4`, … in order.
5. Show the user each clip as it lands. If a generation is bad (wrong face, mouth desync,
   garbled product), regenerate that clip once with a tightened prompt, then ask the user
   before spending more credits on it.

**Do not** click anything that triggers a browser confirm/alert dialog — it freezes the
extension. If the extension stops responding, tell the user to dismiss the dialog manually.

**Stop and ask** after 2–3 consecutive failures, a login wall, a credit-exhausted
message, or any unexpected UI. Do not keep retrying.

---

## Getting clips into the sandbox

Flow downloads land in the user's Downloads folder, on their machine. To edit them:

- If a folder is connected: `device_list_dir` to find them → `device_stage_files` to copy
  into the sandbox → assemble → `device_commit_files` to write the final mp4 back.
- If no folder is connected: `device_request_folder_access` on their Downloads folder,
  explaining why. If they decline, ask them to attach the clips to the chat instead.
- The final mp4 always goes back via `SendUserFile` regardless, so they can post from
  their phone.
