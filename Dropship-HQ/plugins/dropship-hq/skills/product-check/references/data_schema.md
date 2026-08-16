# Data Contract — Product Trend Analyzer

This is the exact JSON contract shared between this skill (the writer) and the local
dashboard UI (the reader, built separately via Claude Code). Both sides MUST stay in sync
with this file. If either side changes, update this file and flag the mismatch to the user.

All data lives under one local project folder (default: `~/ProductTrendAnalyzer/`):

```
~/ProductTrendAnalyzer/
├── data/
│   ├── index.json                # summary list, powers the dashboard's home/list view
│   └── products/
│       ├── <id>.json             # one full detailed record per analyzed product
│       └── ...
└── ui/                           # built separately by Claude Code — reads data/, never writes it
```

## `data/index.json`

A single JSON object with one array. The skill appends a new entry each run (or replaces
the matching entry if the user explicitly re-analyzes the same product). Newest-first is
the dashboard's job to sort, not required here.

```json
{
  "products": [
    {
      "id": "neck-shoulder-massager-2026-07-31",
      "productName": "Neck & Shoulder Massager",
      "thumbnailUrl": "https://example.com/image.jpg",
      "dateAnalyzed": "2026-07-31T18:00:00Z",
      "overallScore": 78,
      "verdict": "Strong Candidate",
      "sourceUrl": "https://www.aliexpress.com/item/..."
    }
  ]
}
```

- `verdict` is always one of: `"Strong Candidate"`, `"Worth Testing"`, `"Weak Candidate"`, `"Avoid"`.
- `overallScore` is always an integer 0-100.
- `thumbnailUrl` may be `null` if no product image could be found.

## `data/products/<id>.json`

The full detailed record for one product. `<id>` is a URL-safe slug (product name +
analysis date, e.g. `neck-shoulder-massager-2026-07-31`; append `-2`, `-3`, etc. if the
same slug already exists from a different analysis).

```json
{
  "id": "neck-shoulder-massager-2026-07-31",
  "productName": "Neck & Shoulder Massager",
  "productUrl": "https://www.aliexpress.com/item/...",
  "dateAnalyzed": "2026-07-31T18:00:00Z",

  "productProfile": {
    "description": "Plain-English one-line description of what the product actually is",
    "category": "Health & Wellness",
    "priceObserved": "$24.99",
    "imageUrl": "https://example.com/image.jpg",
    "sourcePlatform": "AliExpress"
  },

  "research": {
    "googleTrends":     { "label": "Google Trends",              "status": "completed", "summary": "...", "keyDataPoints": ["..."], "score": 7, "sourceLinks": ["https://trends.google.com/..."] },
    "tiktokSignal":      { "label": "TikTok Trend Signal",         "status": "completed", "summary": "...", "keyDataPoints": ["..."], "score": 8, "sourceLinks": ["..."] },
    "metaAdsLibrary":    { "label": "Meta/Facebook Ads Library",   "status": "completed", "summary": "...", "keyDataPoints": ["..."], "score": 6, "sourceLinks": ["..."] },
    "pinterestTrends":   { "label": "Pinterest Trends",            "status": "partial",   "summary": "...", "keyDataPoints": ["..."], "score": 4, "sourceLinks": ["..."] },
    "amazonValidation":  { "label": "Amazon Marketplace Validation","status": "completed", "summary": "...", "keyDataPoints": ["..."], "score": 8, "sourceLinks": ["..."] },
    "competitorStores":  { "label": "Competitor Store Check",      "status": "completed", "summary": "...", "keyDataPoints": ["..."], "score": 5, "sourceLinks": ["..."] }
  },

  "scoringRubric": [
    { "factor": "Trending & Validated",      "score": 7, "rationale": "..." },
    { "factor": "Novel or Recombined Angle",  "score": 6, "rationale": "..." },
    { "factor": "Solves a Real Pain Point",   "score": 8, "rationale": "...", "category": "health" },
    { "factor": "Wow Factor",                 "score": 6, "rationale": "..." },
    { "factor": "Margin Potential",           "score": 8, "rationale": "...", "estimatedMultiple": "~3.5x" }
  ],

  "redFlags": [],
  "overallScore": 78,
  "verdict": "Strong Candidate",
  "narrativeSummary": "3-5 plain-English sentences synthesizing everything above, written for someone deciding whether to test this product.",
  "sourcesConsulted": ["https://trends.google.com/...", "https://www.facebook.com/ads/library/..."]
}
```

Notes for whoever renders this (Claude Code / the UI):
- Every key inside `research` follows the exact same shape (`label`, `status`, `summary`,
  `keyDataPoints`, `score` 0-10, `sourceLinks`) — so the UI can render all 6 research areas
  with one reusable card component instead of 6 bespoke ones.
- `status` is one of `"completed"`, `"partial"`, `"unavailable"` — render these differently
  (e.g. grayed out / "data not available" badge for `unavailable`) rather than pretending
  every source always returns a clean result.
- `scoringRubric` is always exactly 5 factors in this fixed order — good for a radar chart
  or 5 horizontal bars.
- `redFlags` is often an empty array — render nothing (not an empty box) when empty.
