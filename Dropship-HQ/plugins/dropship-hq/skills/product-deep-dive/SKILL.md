---
name: product-deep-dive
description: Exhaustive research on the one product the operator has committed to — competitor teardown, audience and angle mapping, pricing and offer construction, supplier landscape, seasonality and risk. Use when the user says "deep dive this product", "full research on this", "I picked this one", "go deep on this product", "everything about this product", or has chosen a winner from product-check and is about to spend money on it.
---

# Product Deep Dive

> **PLACEHOLDER — v0.1.0.** The shape is right and the skill runs, but the research depth here is deliberately unfinished. Revise this before relying on it for a real launch.

Runs once, on one product, after the decision is made. `/product-check` compares a shortlist; this commits to a single product and learns everything that changes how it gets sold.

This is the last cheap moment. Everything after it — branding, images, store, creative, ads — costs real time and real money and assumes this research was right.

## Arguments

- `--product <id>` — the HQ watchlist ID
- A product name or URL also works

## Step 1 — Confirm the commitment

State plainly what's being committed to and what it will cost downstream: brand, 50-image bank, store build, creative, ad spend. Give the operator one clean chance to change their mind before the work starts.

## Step 2 — Research

Spawn agents in parallel via the Agent tool. Never the Workflow tool.

| Area | What it produces |
|---|---|
| **Competitor teardown** | The 5–10 stores selling this now. Their price, offer, page structure, hooks, proof, guarantee, apps. What converts in this category |
| **Ad teardown** | Meta Ad Library for this product and near-neighbours. Which creatives have run longest — longevity is the only public proof of profitability. Hooks, formats, angles, on-screen copy |
| **Audience and angle** | Who buys this and why. The distinct angles it can be sold on, and which are already crowded |
| **Pricing and offer** | Real price band across competitors. Where to sit. Bundle and quantity-tier structure — per `config/operator.md` the operator prices low and pairs it with tiers rather than raising the single-unit price |
| **Supplier landscape** | Every viable supplier, not just the first. Price breaks, ship times, variant coverage, MOQ. Feeds `/product-source` |
| **Objections and returns** | What reviews complain about across every platform. What people ask before buying. What drives returns in this category |
| **Seasonality and runway** | Is there a window, and how long. When does this stop selling |
| **Risk** | Claims that cannot be made, regulatory exposure per `../store-build/references/regulated-claims.md`, IP concerns, platform policy traps |

## Step 3 — Synthesise

Produce a launch brief covering:

- The one-sentence positioning
- The primary angle and two alternates worth testing
- Target price, offer structure and quantity tiers
- The three claims worth leading with, and the claim tier they sit in
- The three objections the store must answer
- Creative direction — the formats and hooks with the most evidence behind them
- The honest read on what could go wrong

## Step 4 — Write to HQ

Write into the product record per `config/state.md` under `deepDive`. Set `stage` to ready-for-sourcing. Append to `history[]`.

Everything downstream reads this: `/brand-kit` takes the positioning, `/image-bank` takes the creative direction, `/store-build` takes the objections and proof, `/ads-run` takes the angles and hooks.

## Hard rules

- One product only. Comparison is `/product-check`'s job.
- Never invent a competitor, a price or an ad. Cite every source.
- Ad longevity is evidence. Ad existence is not.
- Never use the Workflow tool.

## TODO before this is production-ready

- Specify the competitor teardown output shape so `/store-build` can consume it directly
- Define how many competitor stores is enough
- Decide whether ad teardown should download reference creatives for `/creative-video`
- Add a worked example
