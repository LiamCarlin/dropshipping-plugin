export const meta = {
  name: 'product-trend-analysis',
  description: 'Run multi-source free-tool trend & demand research on one product candidate, score it against the 5-factor winnable-product rubric',
  phases: [
    { title: 'Research', detail: 'One agent per free data source' },
    { title: 'Score', detail: 'Synthesize all research into a final rubric score and verdict' },
  ],
}

const product = args.product
// product = { productName, description, category, priceObserved, imageUrl, sourceUrl, sourcePlatform }

const AREA_SCHEMA = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['completed', 'partial', 'unavailable'] },
    summary: { type: 'string' },
    keyDataPoints: { type: 'array', items: { type: 'string' } },
    score: { type: 'number' },
    sourceLinks: { type: 'array', items: { type: 'string' } },
  },
  required: ['status', 'summary', 'keyDataPoints', 'score', 'sourceLinks'],
}

const productBrief = `Product name: ${product.productName}
Description: ${product.description}
Category: ${product.category}
Observed price: ${product.priceObserved || 'unknown'}
Source URL: ${product.sourceUrl || 'none provided'}
Source platform: ${product.sourcePlatform || 'unknown'}`

const COMMON_INSTRUCTIONS = `Return a JSON object with: status ("completed" if you found real, specific
data; "partial" if you found some relevant signal but it was thin/indirect; "unavailable" if you
genuinely could not find anything relevant — do not guess or invent numbers to avoid "unavailable"),
summary (2-4 sentences, plain English), keyDataPoints (an array of short specific findings — real
numbers, dates, names where possible, not vague statements), score (0-10, how strong this specific
signal is for this product), and sourceLinks (URLs you actually consulted).`

const AREAS = [
  {
    key: 'googleTrends',
    label: 'Google Trends',
    prompt: `${productBrief}

Research this product's Google Trends signal. Use web search to find or infer Google Trends data
(trends.google.com) for this product and its close category terms. Determine whether search interest
looks like it's rising, stable, declining, or seasonal, and note specific timeframes/numbers where
you can find them. Note any related or breakout queries that came up. ${COMMON_INSTRUCTIONS}`,
  },
  {
    key: 'tiktokSignal',
    label: 'TikTok Trend Signal',
    prompt: `${productBrief}

Research whether this product (or very close variants) is showing up in TikTok trend/ad activity —
search for it in the context of TikTok Creative Center trends, TikTok Shop bestseller signals, and
general "TikTok made me buy it"-style creator/press coverage. Note any evidence of real viral
momentum vs. no meaningful TikTok presence at all. ${COMMON_INSTRUCTIONS}`,
  },
  {
    key: 'metaAdsLibrary',
    label: 'Meta/Facebook Ads Library',
    prompt: `${productBrief}

Research the Meta Ad Library (facebook.com/ads/library) and general web search for brands/pages
currently running ads for this product or close variants. Try to determine roughly how many
competitors appear to be actively advertising it, how long their ads seem to have been running if
determinable, and whether the market looks freshly-validated, oversaturated (one dominant page
running hundreds of ads), or essentially untested (no ad presence found at all). ${COMMON_INSTRUCTIONS}`,
  },
  {
    key: 'pinterestTrends',
    label: 'Pinterest Trends',
    prompt: `${productBrief}

Research Pinterest Trends (trends.pinterest.com) and general web search for whether this product's
category is trending or predicted to trend on Pinterest. Note seasonality if relevant — many
Pinterest trends are seasonal or gift-occasion driven. ${COMMON_INSTRUCTIONS}`,
  },
  {
    key: 'amazonValidation',
    label: 'Amazon Marketplace Validation',
    prompt: `${productBrief}

Research this product or close equivalents on Amazon via web search. Report the approximate price
range found, star ratings, review counts, any "bought in past month"-style demand signals, and
whether it appears connected to Amazon Movers & Shakers or other bestseller signals. Summarize
common themes in negative reviews if visible, since those indicate real product-improvement angles.
${COMMON_INSTRUCTIONS}`,
  },
  {
    key: 'competitorStores',
    label: 'Competitor Store Check',
    prompt: `${productBrief}

Search the web for existing Shopify/dropshipping stores or brands already selling this product or
very close variants. For any found, note the store/brand name, approximate scale/polish (does it
look like a small tester or an established, heavily-scaled operation?), and the pricing they're
using. This estimates market saturation: several small/testing competitors is a good sign, one or
two dominant heavily-scaled competitors with no differentiation angle is a caution sign.
${COMMON_INSTRUCTIONS}`,
  },
]

const researchResults = await parallel(AREAS.map(area => () =>
  agent(area.prompt, { label: area.key, phase: 'Research', schema: AREA_SCHEMA })
    .then(result => result && { key: area.key, label: area.label, ...result })
))

const researchByKey = {}
researchResults.filter(Boolean).forEach(r => {
  researchByKey[r.key] = {
    label: r.label,
    status: r.status,
    summary: r.summary,
    keyDataPoints: r.keyDataPoints,
    score: r.score,
    sourceLinks: r.sourceLinks,
  }
})

const SCORE_SCHEMA = {
  type: 'object',
  properties: {
    scoringRubric: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          factor: { type: 'string' },
          score: { type: 'number' },
          rationale: { type: 'string' },
        },
        required: ['factor', 'score', 'rationale'],
      },
    },
    redFlags: { type: 'array', items: { type: 'string' } },
    overallScore: { type: 'number' },
    verdict: { type: 'string', enum: ['Strong Candidate', 'Worth Testing', 'Weak Candidate', 'Avoid'] },
    narrativeSummary: { type: 'string' },
  },
  required: ['scoringRubric', 'redFlags', 'overallScore', 'verdict', 'narrativeSummary'],
}

const scorePrompt = `You are scoring a dropshipping product candidate against this 5-factor rubric.
Score each factor 0-10:

1. Trending & Validated — is there real evidence of current, sustained demand (not a one-off blip)?
   Sustained ad activity over 2+ weeks with rising ad counts is the gold-standard signal.
2. Novel or Recombined Angle — is this differentiated from what's already saturated in the market,
   even if only by repositioning for a new audience or adding one new twist?
3. Solves a Real Pain Point — does it fall into looks, health, or money (or a close equivalent like
   pets/family wellbeing), or is it a low-value novelty/gimmick with no real problem behind it?
4. Wow Factor — would this stop a scroll or demo well in a 3-second video clip (ideally with a
   visible before/after or clear problem-then-solution moment)?
5. Margin Potential — based on observed sourcing/retail pricing, is there realistic room for at
   least a 2.5-3x markup?

Also flag any applicable red flags from this list: licensed/branded IP, supplements or ingestible
items, sold everywhere at normal retail already (kills online urgency), sexual content, generic
undifferentiated commodity with no angle, oversaturated niche (one dominant competitor running
500+ ads with no visible room to differentiate).

Product: ${product.productName}
Description: ${product.description}

Research findings from 6 independent sources:
${JSON.stringify(researchByKey, null, 2)}

Score the product on all 5 factors, compute overallScore as an integer 0-100 (a weighted synthesis
of the 5 factors — do not just average blindly, use judgment about which factors matter most for
this specific product), assign a verdict ("Strong Candidate" / "Worth Testing" / "Weak Candidate" /
"Avoid"), and write a narrativeSummary (3-5 sentences, plain English, written for someone who has
to decide today whether to spend money testing this product). If several research areas came back
"unavailable", say so plainly in the narrative rather than scoring around the gap silently.`

const scoreResult = await agent(scorePrompt, { phase: 'Score', schema: SCORE_SCHEMA })

return {
  product,
  research: researchByKey,
  scoringRubric: scoreResult.scoringRubric,
  redFlags: scoreResult.redFlags,
  overallScore: scoreResult.overallScore,
  verdict: scoreResult.verdict,
  narrativeSummary: scoreResult.narrativeSummary,
}
