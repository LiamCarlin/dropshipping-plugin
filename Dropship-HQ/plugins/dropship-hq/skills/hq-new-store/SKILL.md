---
name: hq-new-store
description: Create a new store section in Dropship HQ — the store record, media folders, brand slot and vault entry — so a new brand starts clean without contaminating an existing one. Use when the user says "new store", "start a new brand", "add a store to HQ", "set up a second store", or is beginning a fresh build.
---

# HQ New Store

Open a clean section so a second or third brand doesn't inherit the first one's pixel, catalogue, media or thresholds. Cross-store contamination is a real and recurring failure — `/ads-setup` documents it happening with pixels specifically.

## Step 1 — Take the basics

Ask once, in one batched question: store name, Shopify URL if it exists yet, one-line concept, and whether this is one-product or multi-product. Per `config/operator.md` the default is a one-product store.

## Step 2 — Check for collision

Read existing stores. If the slug or the Shopify URL already exists, stop and ask whether they meant to add a product to that store instead. Silently creating a duplicate store is worse than asking.

## Step 3 — Scaffold

Per `config/state.md`, create:

```
data/stores/<slug>.json          # record with empty products[], brand, social[]
data/products/                   # (shared)
media/<slug>/
  images/  found/  generated/  ads/
```

Add a `vault.json` entry with every ID slot present and null — Shopify, BM, ad account, pixel, Page, IG, TikTok, catalogue. Nulls make the gaps visible in the dashboard instead of invisible.

## Step 4 — Report the path forward

Name the next skills in order for this store and what each needs:

`/product-hunt` or a product they already have → `/product-check` → `/product-source` → `/brand-kit` → `/image-bank` → `/store-setup` → `/store-build` → `/social-connect` → `/creative-find` → `/social-post` → `/ads-setup` → `/ads-run` → `/ads-optimize`

## Hard rules

- Never reuse a pixel, ad account, catalogue or media folder from another store.
- Never overwrite an existing store record. Collision means stop and ask.
- Every vault slot exists from day one, even when null.
