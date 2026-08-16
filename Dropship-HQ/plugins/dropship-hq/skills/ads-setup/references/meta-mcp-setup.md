# The Meta Ads connector — one-time setup

Meta publishes an official MCP server that gives Claude direct API access to ad accounts. **Set this up once, before the first ads run.** Without it, every read and write has to go through the Ads Manager UI in a browser, which is slower, more brittle, and the source of most "the Facebook portal is buggy" pain.

## The endpoint

```
https://mcp.facebook.com/ads
```

Meta's official Ads AI Connectors endpoint, live since 29 April 2026. Paste it exactly — no trailing slash, no extra path.

## Setup

1. Claude → **Settings → Connectors**
2. **Add custom connector**
3. Name it `Meta Ads` (or `Facebook Ads`)
4. Paste `https://mcp.facebook.com/ads`
5. **Add**, then authorise through Meta OAuth
6. **Select the Business Manager and the ad account** — this is the step people get wrong when they have more than one business under one login
7. In a new chat, enable the connector from the `+` menu
8. Test: *"Show me my Meta ad accounts"*

## Prerequisites

- An active Meta ad account with an **advertiser or admin** role in Business Manager. Analyst is not enough for writes
- The feature rolled out to the account — Meta shipped it in phases

## Scopes

- **Read** is the default — insights, campaign structure, catalogue and dataset diagnostics
- **`ads_management`** must be granted for writes — creating campaigns and ad sets, editing budgets, activating and pausing entities

This plugin needs **write**. `/ads-run` builds campaigns; `/ads-optimize` pauses and rescales them. Read-only leaves both half-functional.

## Verifying it works

Ask for active campaigns. A working connection returns live campaign names, status, daily budget, objective and spend. If names and spend figures come back, auth succeeded.

Blank results almost always mean permissions or rollout — not a broken setup.

## Known failures

| Symptom | Cause | Fix |
|---|---|---|
| `is_ads_mcp_enabled: false` | Rollout hasn't reached this account | Wait. No workaround. Fall back to browser automation meanwhile |
| OAuth redirect loop | Blocked cookies, or logged into the wrong Meta profile | Clear cookies, confirm the right profile, retry |
| Empty results | Token expired — roughly 60 days | Reconnect the connector |
| Writes rejected, reads fine | `ads_management` was never granted | Reconnect and accept the write scope |
| Wrong account's data | Multiple businesses under one login | Reselect the Business Manager during OAuth |

## If it isn't available

Everything in `/ads-setup`, `/ads-run` and `/ads-optimize` still works through browser automation against Ads Manager — slower, and more prone to UI drift. Say which mode is in use rather than leaving it ambiguous, because it changes how much can be verified.

## Sources

- [Official Meta Ads MCP for Claude — all 29 tools](https://pasqualepillitteri.it/en/news/1707/official-meta-ads-mcp-claude-29-tools-2026)
- [mcp.facebook.com/ads: Set Up the Official Meta MCP (2026)](https://adadvisor.ai/blog/mcp-facebook-com-ads-official-meta-setup)
