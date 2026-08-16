# Data shapes

## `candidates.json`

The one file everything else reads. `build_gallery.py` renders it, `ugc_tool.py download` resolves IDs against it.

```json
{
  "product": {
    "name": "Fellow Carter Move Mug 12oz",
    "brand": "Fellow",
    "source": "https://fellowproducts.com/products/carter-move-mug",
    "query_terms": ["carter move mug", "fellow carter mug review", "#fellowproducts"]
  },
  "candidates": [
    {
      "id": "tt-004",
      "platform": "tiktok",
      "url": "https://www.tiktok.com/@maya.brews/video/7412345678901234567",
      "creator": "@maya.brews",
      "creator_url": "https://www.tiktok.com/@maya.brews",
      "caption": "the only travel mug that survived my commute ☕️ #fellowproducts",
      "thumbnail": "https://p16-sign.tiktokcdn.com/...",
      "duration_s": 23,
      "views": 184000,
      "likes": 12400,
      "posted": "2026-05-12",
      "tier": "exact",
      "account_type": "creator",
      "why": "clean product hero shot at 0:03, no watermark, no burned-in text"
    }
  ]
}
```

**Field notes**

| Field | Why it matters |
|---|---|
| `id` | `<platform-prefix>-<seq>`: `tt-`, `ig-`, `yt-`. This is what the user copies out of the gallery, so keep them short and stable once shown. |
| `thumbnail` | A URL, a local file path, or a `data:` URL. `build_gallery.py` inlines whatever it can reach and falls back to a placeholder card. |
| `tier` | `exact` \| `similar` \| `category`. Drives sort order and the filter buttons. |
| `account_type` | `creator` \| `brand` \| `retailer`. Anything other than `creator` gets a badge so the user can tell real UGC apart at a glance. |
| `why` | One line about *reusability* — product visibility, watermarks, on-screen text, aspect ratio. This is the field that makes the gallery scannable. |
| `views` / `likes` | Numbers, not strings. Missing is fine; the card just omits the stat. |

Only `id`, `platform`, and `url` are strictly required. Everything else degrades gracefully.

## `ugc-selection.json`

What the gallery's "Download selection file" button produces.

```json
{ "selected": ["tt-004", "ig-011", "yt-002"], "count": 3 }
```

`ugc_tool.py download --selection ugc-selection.json` reads it directly. A bare JSON array of IDs is also accepted.

## `manifest.csv`

Written next to the downloaded videos. Columns: `file, id, platform, creator, creator_url, url, posted, views, duration_s, caption, size_mb`.

This is the attribution record. Keep it with the videos — a filename alone won't tell anyone who to credit or DM three weeks later.

## `failed.json`

Written only when something didn't download: `[{"id", "url", "reason"}]`. Surface these to the user by ID rather than letting a short delivery pass unmentioned.
