# Changelog

## 1.0.0 — 2026-08-16

First complete release. 21 skills across eight stages.

- **Find** — `product-hunt` harvests 200–400 candidates in six buckets, filtered only for liability. `product-check` runs always-deep six-source research on a shortlist. `product-deep-dive` (placeholder) covers the committed product
- **Source** — `product-source` vets 8–15 listings, sets the retail price and tiers, and writes the economics every ads decision later reads
- **Brand** — `brand-kit` produces three thorough directions to choose from, each with a logo prompt
- **Images** — `image-bank` gates on three test images, then generates a ~50-shot plan in parallel
- **Store** — `store-setup` (commerce first, with 61KB of researched Shopify setup), `store-build` (whole site in one pass, behind a six-check Self-QA gate), `store-fix` (conversion), `shopify-admin` (technique library)
- **Social** — `social-connect`, `creative-find`, `creative-video`, `social-post`
- **Ads** — `ads-setup` (Meta connector + verified Purchase event), `ads-run` (one question), `ads-optimize` (kill/hold/graduate plus the *why* analysis)
- **Run** — `hq-setup`, `hq-refresh`, `sales-sync`, `hq-new-store`

Established two rules that govern the whole plugin: Meta owns spend and Shopify owns revenue, and every skill appends its decisions to a per-product `MEMORY.md`.

### Known gaps
- `product-deep-dive` is a marked placeholder
- `product-check`'s ported research script still calls the Workflow tool while the skill body specifies plain subagents
- `social-post` Instagram and Facebook paths run through Business Suite and are unproven
- `creative-find` references a `Control_Chrome` tool namespace that no longer exists
