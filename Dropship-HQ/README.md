# Dropship HQ

A Claude plugin that runs a dropshipping operation end to end — finding products, validating them, sourcing and pricing them, branding them, generating creative, building the store, scheduling content, launching and optimising Meta ads, and keeping every decision in one place.

**21 skills across eight stages**, plus a local dashboard that shows you what needs deciding today.

---

## Install

```
/plugin marketplace add liamzcarlin/dropship-hq
/plugin install dropship-hq@dropship-tools
```

Then, once:

```
/hq-setup
```

That creates the state store on your machine, installs the dashboard, checks your dependencies and tells you what to run first.

To pull updates later:

```
/plugin marketplace update
```

---

## What it does

```
FIND     /product-hunt → /product-check → /product-deep-dive
SOURCE   /product-source
BRAND    /brand-kit
IMAGES   /image-bank
STORE    /store-setup → /store-build          (/store-fix, /shopify-admin)
SOCIAL   /social-connect → /creative-find → /social-post   (/creative-video)
ADS      /ads-setup → /ads-run → /ads-optimize
RUN      /hq-setup   /hq-refresh   /sales-sync   /hq-new-store
```

| Stage | What happens |
|---|---|
| **Find** | Sweeps TikTok, AliExpress, Amazon, the Meta Ad Library, the seasonal calendar and competitor stores in parallel. Drops 200–400 candidates into a browsable page, bucketed by *why* each one surfaced. Filters only for liability — the picking is yours |
| **Source** | Finds 8–15 listings including close variants, vets them on sold count, stock, ship time and rating, researches the real competitor price band, sets your retail price and quantity tiers, and writes the unit economics that every later ads decision reads |
| **Brand** | Three thorough, genuinely different brand directions — names, palette, type, voice, a written hero headline and a logo prompt each. You pick one, or mix |
| **Images** | Three test images to confirm the brand lands, then a ~50-shot plan shaped by your feedback, generated in parallel. People using the product is the largest group |
| **Store** | Gets checkout actually working first — markets, currency, DSers import, shipping, taxes, policies — then builds the *entire site* in one pass and ships it as a theme zip |
| **Social** | You create the accounts; it builds out the profiles. Then it finds 50–80 clips that genuinely feature your product and schedules them four times a day at randomised times |
| **Ads** | Meta foundation with a **verified Purchase event** before anything launches, campaigns published paused for review, and an optimiser that explains *why* winners win rather than just which to kill |
| **Run** | A dashboard of what needs deciding today, refreshed twice daily |

---

## Two rules the whole plugin runs on

**Money.** Meta is the source of truth for **spend**. Shopify is the source of truth for **revenue**. Meta's attributed revenue is ignored for profit — it lags and over-attributes. True ROAS is Shopify revenue ÷ Meta spend. Meta's per-ad numbers stay useful for *ranking* ads against each other, never for stating profit.

**Memory.** Every skill appends a dated section to a per-product `MEMORY.md` recording what it decided and why. That's what stops the ads optimiser asking you for product cost on every single run, and it's why the logo prompt written during branding gets used unchanged during image generation.

---

## What you need

| | For |
|---|---|
| **Meta Ads connector** — `https://mcp.facebook.com/ads`, write scope | ads-setup, ads-run, ads-optimize, hq-refresh |
| **Claude in Chrome** | most skills |
| `ffmpeg`, `yt-dlp` | video creative |
| Logins | Shopify admin, DSers, TikTok, Instagram, Facebook, Google Flow, ChatGPT |

`/ads-setup` walks the Meta connector setup. It's one-time.

---

## Things it deliberately does not do

- **Create social accounts.** Automated signup violates every platform's terms. You create and name them; the plugin builds out the profiles
- **Upload themes to Shopify.** The Themes page sits behind cross-origin iframes with no reachable file input. The plugin produces a zip; you upload it. Budget around ten rounds
- **Enter banking or identity information.** Payments, 2FA and OAuth stay with you. The plugin tells you exactly what to click and verifies the result afterwards

---

## Status

**v1.0.0.** Structurally validated, with battle-tested material ported from real builds — but the newer skills have not yet been run end to end. Treat your first pass as a shakedown. See [CHANGELOG.md](CHANGELOG.md) for known gaps.

The ads stage publishes **paused** by design. Review in Ads Manager before unpausing.

---

## License

MIT — see [LICENSE](LICENSE).
