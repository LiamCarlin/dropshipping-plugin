---
name: hq-setup
description: Install Dropship HQ from scratch — create the folder structure on the operator's computer, seed the data files, install the dashboard, check every dependency, and set up the twice-daily refresh. Run this once before anything else. Use when the user says "set up dropship HQ", "install the dashboard", "get me started", "initialise HQ", "set up the plugin", "first time setup", "build the dashboard", or has just installed this plugin and doesn't know where to begin.
---

# HQ Setup

The first thing anyone runs. Creates the state store, installs the dashboard, checks what's connected, and tells the operator what to do next.

Idempotent — safe to re-run. It repairs a partial install and refreshes the dashboard file without touching data.

## Step 1 — Find a home for it

Default: **`~/Documents/DropshipHQ`**.

Check whether it already exists with `device_list_dir`. Three cases:

- **Exists with data** — this is a re-run. Skip to Step 4, repair anything missing, refresh the dashboard, and say what was already there
- **Exists but empty** — carry on and populate it
- **Doesn't exist** — the parent folder needs to be connected first

If no folder is connected, call `device_request_folder_access` on `~/Documents` **once**, explaining that HQ needs a home. Do not ask twice, and do not ask for a folder-by-folder grant — one request, then proceed.

If the operator wants a different location, take it and remember it. Every other skill in this plugin resolves the root the same way, so record it in the settings file.

## Step 2 — Build the tree

```
DropshipHQ/
├── config/settings.json
├── data/
│   ├── vault.json
│   ├── stores/          products/       watchlist/
│   ├── hunt/index.json   decisions/queue.json   snapshots/
├── media/
└── ui/
    ├── index.html
    └── data.js
```

Create every directory, including the empty ones. Empty folders that exist are self-documenting; folders that appear later look like something went wrong.

## Step 3 — Seed the data files

Copy from `assets/seed/`:

| Asset | Goes to |
|---|---|
| `settings.json` | `config/settings.json` |
| `vault.json` | `data/vault.json` |
| `hunt-index.json` | `data/hunt/index.json` |
| `queue.json` | `data/decisions/queue.json` |

Set `createdAt` in settings from `Bash date` — never guess it. If the operator named a non-default root, record it there too.

## Step 4 — Install the dashboard

Copy `assets/dashboard.html` → `ui/index.html`, and `assets/data.empty.js` → `ui/data.js` **only if `data.js` doesn't already exist.** Never overwrite live data on a re-run.

`index.html` is safe to overwrite every time — it holds no state. `data.js` holds everything.

The two are separate on purpose: a `file://` page cannot `fetch()` local JSON, but it can load a `<script>` that assigns `window.HQ`. That's why refreshes rewrite one small file and never touch the UI.

## Step 5 — Check the dependencies

Report as a table — what's ready, what's missing, and what each gap blocks. Don't fix them all now; just make the gaps visible.

| Check | Blocks if missing |
|---|---|
| **Meta Ads connector** (`mcp__Facebook_Ads__*`) | ads-run, ads-optimize, hq-refresh. Setup in `../ads-setup/references/meta-mcp-setup.md` |
| **Claude in Chrome** | almost everything — store, social, sourcing, sales |
| `ffmpeg` + `ffprobe` | creative-video, creative-find |
| `yt-dlp` | creative-find downloads |
| Shopify admin login | store-setup, store-build, sales-sync |
| TikTok / Instagram / Facebook logins | social-connect, social-post |

The Meta connector is the one worth setting up now — it's one-time, and it makes every later ads run faster and far more verifiable than driving Ads Manager in a browser.

## Step 6 — Offer the schedule

`/hq-refresh` is designed to run **7:00 AM and 2:00 PM Eastern**, plus on demand.

Ask whether to set those up now. If there are no live products yet, say plainly that the runs will find nothing until a store is live — some operators want them armed anyway, others would rather wait.

If yes, create them with the **scheduled-task tools, not local cron** — local cron dies with the session and the task silently never fires. Use the self-contained prompt in `../hq-refresh/SKILL.md`, since each firing starts a fresh session with no memory of this conversation.

## Step 7 — Open it and hand over

`SendUserFile` the dashboard so the operator can open it immediately, and tell them the path on their own machine.

Then give them the actual first move. If HQ is empty, that's:

```
/product-hunt
```

Then name the sequence so the shape of the thing is obvious:

```
/product-hunt → /product-check → /product-source → /brand-kit → /image-bank
→ /store-setup → /store-build → /social-connect → /creative-find
→ /social-post → /ads-setup → /ads-run → /ads-optimize
```

Point out the **Workflow** tab — it documents what every skill does and copies the call on click, so they never have to remember any of this.

## Hard rules

- Ask for folder access **once**. Never repeatedly.
- Never overwrite an existing `data.js`. That's the operator's entire history.
- `index.html` is safe to overwrite. `data.js` is not.
- Create every directory, including empty ones.
- Get the date from `Bash date`.
- Use the scheduled-task tools, never local cron.
- Report missing dependencies as visible gaps, not silent omissions.
- Finish with one concrete next command, not a list of options.
