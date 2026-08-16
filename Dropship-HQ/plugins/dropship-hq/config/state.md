# The HQ state store

The shared memory every skill in this plugin reads and writes. This is what stops `/ads-optimize` from re-asking for COGS every run.

**Root:** `~/Documents/DropshipHQ`

## The contract

**Write if present.** Every skill checks for the root on completion. If it exists, the skill writes its result there. If it doesn't, the skill runs normally and reports normally — it never blocks on HQ existing.

**Never ask for folder access more than once.** If a skill needs the root and it isn't reachable, request it once via `device_request_folder_access`, then remember the answer. Three skills asking three times reads badly.

**Store is top-level. Products nest inside stores.**

## Layout

```
~/Documents/DropshipHQ/
├── config/
│   └── settings.json           # HQ-level: default margins, currency, timezone
├── data/
│   ├── vault.json              # IDs and references only — NO secrets
│   ├── stores/<store-id>.json  # store record; products[] by id
│   ├── products/<id>.json      # the full lifecycle record
│   ├── watchlist/<id>.json     # researched, not yet promoted to a store
│   ├── decisions/queue.json    # regenerated on every /hq-refresh
│   └── snapshots/<date>.json   # daily metric roll-up, powers trend charts
├── media/<product-id>/
│   ├── images/                 # the /image-bank output
│   ├── found/                  # /creative-find downloads
│   ├── generated/              # /creative-video output
│   └── ads/                    # the 10–12 selected ad videos
└── ui/
    ├── index.html              # the dashboard — never rewritten by a skill
    └── data.js                 # window.HQ = {...} — rewritten by /hq-refresh only
```

`ui/index.html` is off limits to every skill except a deliberate dashboard rebuild. `/hq-refresh` touches `data.js` and nothing else.

## Product record

```jsonc
{
  "id": "lumea-led-mask",
  "productKey": "lumea-led-mask",     // stable across re-analysis
  "store": "aurelia",
  "stage": "testing",   // researching|sourcing|store_built|creative|testing|scaling|killed
  "product": { "name", "description", "category", "imageUrl", "sourceUrl", "sourcePlatform" },
  "research": { /* /product-check output — 6 areas, rubric, score, verdict */ },
  "sourcing": {
    "supplierUrl", "unitsSold", "sellerRating", "shipDays",
    "cogs", "shippingCost", "price",
    "dsersImported": true, "shopifyProductId"
  },
  "economics": {
    "fees", "contribution", "breakEvenCPA", "breakEvenROAS",
    "targetCPA", "targetROAS", "blueprint"      // computed once, read by every ads skill
  },
  "brand": { "name", "domain", "positioning", "palette", "typePairing", "voice" },
  "creative": [
    { "id", "kind": "image|video", "source": "found|generated|shot",
      "path", "sourceUrl", "aiGenerated": false,
      "slot": "ad04", "status": "unused|scheduled|live|retired", "performance": {} }
  ],
  "social": [ { "platform", "handle", "url", "postsScheduled" } ],
  "campaigns": [ { "campaignId", "adSetId", "adIds": [], "budget", "launchedAt" } ],
  "history": [ { "at", "skill", "action", "reason", "result" } ]
}
```

`history[]` is append-only and is the reason this compounds. Every kill, every budget step, every creative swap, with the reason. Right now every optimize run starts from amnesia.

## Vault

IDs and references only. No tokens, no passwords, nothing that hurts if the file leaks.

```jsonc
{
  "stores": { "aurelia": {
    "shopifyUrl", "shopifyAdminUrl", "themeId", "domain",
    "businessManagerId", "adAccountId", "pixelId", "pageId",
    "instagramHandle", "tiktokHandle", "catalogId",
    "dsersLinked": true
  } }
}
```

## The memory file

Alongside the JSON, every product carries **`media/<product-id>/MEMORY.md`** — a human-readable running record of what each step decided.

**Every skill appends its section when it finishes.** The whole build normally runs across one long Cowork session, and this file is what keeps a decision made at step 3 available at step 14 without the operator re-explaining it.

One section per skill, in pipeline order, each stamped with the date:

```markdown
## Sourcing — 2026-08-16
Chosen supplier: <url> · unit cost $8.40 · ship 9 days
Retail $29 · tiers 2/$52 3/$72 · BE CPA $17.20 · BE ROAS 1.69
CONTRADICTED claims: "full coverage" — reviews say otherwise above a C cup

## Brand — 2026-08-16
Direction B (premium/restrained). Name: Aurélle
Ground #FCFCFB · ink #0B0B0B · accent from photography only
Voice: [40-word sample]
Claim tier: middle, led without caveat
LOGO PROMPT:
  System: [...]
  Image: [...]
```

Rules:

- **Append, never rewrite.** A superseded decision gets a new dated entry, not an edit
- **Record the decision and the reason**, not the process
- **Anything a later skill needs verbatim goes in verbatim** — the logo prompt is the clearest case: `/brand-kit` writes it, `/image-bank` pulls it without re-deriving it
- Read `MEMORY.md` at the start of any skill running mid-pipeline before asking the operator anything

`MEMORY.md` is the narrative; the JSON is the structured contract. Both get written — they serve different readers.

## Writing safely

1. Stage the current file with `device_stage_files` before editing — never write blind.
2. Merge, don't replace. A skill owns its own keys and leaves the rest untouched.
3. Append to `history[]`, never rewrite it.
4. `device_commit_files` back with the mtime guard. On drift, re-stage rather than forcing.
