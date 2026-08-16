# Campaign blueprints

Pick by daily budget. Build exactly what the blueprint specifies — do not add lanes
"for completeness." Every extra ad set divides the conversion signal, and an ad set
needs roughly **50 conversions per week** to exit the learning phase and stabilize.

Sanity check before choosing: `daily budget ÷ break-even CPA × 7` = conversions per
week the account can theoretically buy. Under ~50 → you can support **one** ad set.
`breakeven.py` prints this as `supportable_ad_sets`. That maths is why Blueprint S
exists and why it is correct far more often than people want it to be.

---

## Blueprint S — Test (under $150/day)

```
Campaign: "{Product} — Test"          Sales · CBO · $X/day · Highest volume · TOGGLE OFF
└── Ad set: "{Countries} — Broad"     Purchase · 7d click/1d view · broad · all placements · ON
    ├── Ad 01  (creative 1)  ON
    ├── Ad 02  (creative 2)  ON
    └── ...    up to 15
```

- One campaign, one ad set, every creative competing inside it.
- No exclusions — there is nothing to exclude on a new store.
- CBO so Meta shifts spend to the winning creative automatically.
- **Minimum $50/day.** Below that, delivery is too thin to learn from.
- Mix formats: images and video in the same ad set. Meta's own recommendation
  panel will nag you about this if you ship one or the other, and it's right —
  they reach different people.

This is the correct structure for any new product regardless of how much money is
available on day one. Complexity is earned with data, not bought with budget.

---

## Blueprint M — Test + Retarget + Scale ($150–$500/day)

```
1. "{Product} — Prospecting"     Sales · CBO · ~75% of budget
   └── Ad set: "Broad"           broad, EXCLUDE: purchasers 180d, site visitors 90d
       └── all test creatives

2. "{Product} — Retargeting"     Sales · CBO · ~15% of budget
   └── Ad set: "ATC+IC 90"       custom audience: add-to-cart OR initiate-checkout, 90d
       └── wide creative variety (all decent ads, not just top 2)

3. "{Product} — Scale"           Sales · ABO · ~10% of budget
   └── Ad set: "Scale"           broad, EXCLUDE: ATC+IC 90d, purchasers 180d
       └── EMPTY at launch — only graduated winners go here
```

- Build the Scale campaign at launch but leave the ad set **empty**. `ads-optimize`
  populates it once an ad proves out.
- Retargeting budget is managed by **frequency**, not a fixed number. Start low.
  Target 14-day frequency of **5–7**; raise below 5, cut above 7, never past 10.
- **Only build the retargeting lane if the store already has traffic.** No traffic
  = no audience = an ad set that can't deliver. On a brand-new store build lanes 1
  and 3 only, and note that retargeting gets added later.

---

## Blueprint L — Full swim lanes (over $500/day, established store)

```
1. "Prospecting CBO"          ~70–80% · broad
   ├── Ad set "Pack 1"        broad, EXCLUDE: purchasers 180d, site visitors 90d
   └── Ad set "Interest_{X}"  adjacent interest, same exclusions, graduated ads only

2. "Retargeting"              managed by frequency
   ├── Ad set "ATC+IC 90"     no exclusions
   └── Ad set "SiteVisitors 30"  EXCLUDE: ATC+IC 90d

3. "Catalog Retargeting"      Advantage+ Catalog
   └── Ad set "Viewed+ATC 14" catalog audience 14d, EXCLUDE: purchasers 14d
                              carousel + slideshow variants, multi-advertiser ON

4. "Retention"                only if 1,000+ existing customers
   ├── Ad set "Purchasers 180"
   └── Ad set "Purchasers all-time"  EXCLUDE: purchasers 180d

5. "Scale"                    ABO · ~10–25%
   ├── Ad set "Scale"         broad, EXCLUDE retargeting + retention audiences
   └── Ad set "{Product}_AOV:{n}"  cost cap — only past $1,000/day
```

### Swim lanes — the whole point

Every campaign excludes the audiences the other campaigns target. Without that, a
budget increase on prospecting may just re-serve people who already added to cart,
and you have no idea what you actually bought.

Keep exclusions **loose, not surgical**: purchasers 180d and site visitors 90d out
of prospecting, and stop. Over-tight exclusions miss genuinely high-intent buyers.

### Interest ad sets

Only in Blueprint L, and only seeded with **already-graduated winning ads** — never
fresh creative.

- A handful, not 20. Twenty interests approximates broad with extra overhead.
- Pick **adjacent and aspirational**, not direct competitors.
- Same exclusions as the prospecting pack.
- Campaign score drops to ~70. Ignore it; it is not a performance metric.

### Catalog retargeting

The custom audience lives under an old UI: Audiences → Create → Custom audience →
**Catalog** (not Website).

- Source: the product catalog — **verify it is this store's catalog.**
- Event: **viewed products**, 14 days. Then include more people → **added to cart**,
  14 days.
- **Exclude purchasers, 14 days.** Mandatory.
- Untick "use as a suggestion" so the audience reads Narrow.
- Ads: one carousel + one slideshow, multi-advertiser ON, 5 primary texts.

### Cost cap ad sets — $1,000/day and up only

Group proven ads by **similar average order value**. Name with the AOV:
`PremiumTee_AOV:100`. Cost cap = `AOV ÷ target ROAS`. At $100 AOV and 2.0× target,
the cap is **$50**.

Set the daily budget deliberately high — often 25% of account spend. The cap
self-throttles: it only spends if it believes it can hit the target. A cap set
unrealistically low simply will not deliver. Set it at the true target or a dollar
under, never at a wish. Only proven ads go in.

---

## Budget allocation reference

| Lane | Share | Purpose |
|---|---|---|
| Prospecting | 60–80% | net new customers — the only lane that grows the business |
| Retargeting | 15–30% | closing people already in the funnel |
| Retention | 10–15% | repeat purchase, CLV |
| Scale | 10–25% | forcing budget onto proven winners |

Retargeting always looks like the cheapest lane. It is also the one that plateaus
first — its ceiling is the size of the audience prospecting builds. Do not let it
eat prospecting's share because the ROAS column looks better.
