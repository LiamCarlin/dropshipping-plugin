# Facebook Ads MCP connector — notes from the first live run

Written after the first real optimize pass on Aurélle (14 Aug 2026), which turned up
several traps the tool descriptions don't make obvious until you hit them. Read this
before Step 2 of `SKILL.md`, not after a failed call.

## `client_conversation_id` is mandatory, on every call

Every `Facebook_Ads` tool requires a 20-character `client_conversation_id`:
uppercase + lowercase letters + digits, exactly 20 characters, no other characters.
Generate one at the start of an optimize run and reuse the **identical** value on
every call in that run, including read-only ones. Don't reuse a value across
separate runs or separate users' conversations, and don't reuse a value from a
different MCP server.

## `advertiser_request` — quote, don't paraphrase

Most tools also take `advertiser_request`. Fill it with the user's own words for
what they're asking, quoted as closely as possible — not a restatement in tool
vocabulary, not the name of the action you're about to take. If the turn is pure
"yes, do it" confirming an earlier ask, use the earlier message's wording, not the
bare confirmation. Leave it empty only for pure acknowledgments with no request in
them.

## Field names are level-specific and stricter than Ads Manager

`ads_get_ad_entities` rejects unsupported fields outright rather than silently
dropping them — a wrong field name is a hard error, which is actually better than
Ads Manager's UI (which just shows a blank column). But it means you cannot assume a
metric name from one level works at another. Concretely, at the **ad** level,
`actions` is NOT a valid field — use the specific `actions:*` / `omni_*` fields
instead (`omni_add_to_cart`, `omni_purchase_values`, `omni_initiated_checkout`,
`onsite_conversion_purchase`, etc.). Call `ads_get_field_context` if a field you
expect to exist gets rejected, rather than guessing at alternate spellings.

`results` and `cost_per_result` return an **indicator** object naming which action
type they're tracking (e.g. `actions:offsite_conversion.fb_pixel_purchase`) — on a
brand-new campaign with no purchases yet, expect the numeric value to be absent even
though the field call succeeds. That's the same "grey Purchase event" situation
`ads-run` already documents for a new pixel; it is not a broken call.

## `ads_update_entity` vs `ads_create_*` vs `ads_activate_entity` — don't mix argument names

`ads_update_entity`'s `fields` object uses **Ads API field names**, which are not
the same as the argument names the `ads_create_*` tools take:

| Entity | Update field | NOT |
|---|---|---|
| Campaign | `name`, `daily_budget`, `lifetime_budget`, `bid_strategy`, `spend_cap`, `start_time`, `stop_time` | `campaign_name`, `campaign_daily_budget`, etc. |
| Ad set | `name` | `ad_set_name` |
| Ad | `name` | `ad_name` |

Budget fields are **integers in the account currency's minor unit** — cents for
USD. `$50.00/day` is `5000`, not `50` and not `50.00`. This is the single easiest
mistake to make and it fails loud (rejected) rather than quiet, but double-check it
before every budget call anyway.

`ads_update_entity` **cannot** edit an ad's creative content (media, primary text,
headline, CTA) — creatives are immutable. To change what an ad shows, create a new
creative with `ads_create_creative` and a new ad with `ads_create_ad` referencing
the new `creative_id`; don't try to patch an existing one.

Campaign objective, if you ever touch it, must be a current ODAX outcome
(`OUTCOME_SALES` etc.) — legacy objective strings (`CONVERSIONS`, `LINK_CLICKS`) are
rejected. You should essentially never be setting objective in `ads-optimize` — it's
a launch-time decision — but if a future version needs to, use the ODAX value.

`ads_activate_entity` only flips **PAUSED → ACTIVE**. Pausing is `ads_update_entity`
with `{"status": "PAUSED"}` on any of the three entity types — there's no separate
"deactivate" tool. Activating a campaign does not cascade to its ad sets or ads;
each level needs its own `ads_activate_entity` call, campaign first, then ad set,
then ad, or a fully-active-looking campaign will still deliver nothing because one
level underneath it is paused.

**Always pass the `ad_account_id` that actually owns the entity.** A mismatch is
rejected, which is good — but on an account that has ever touched more than one
store (the exact "wrong pixel / wrong Page / wrong catalog" contamination
`ads-run`'s build-runbook warns about), it's worth double-checking the ID against
the launch record before the first write call of a run rather than trusting
whatever ID is already in context from a previous conversation turn.

## No "hard duplicate" primitive

Ads Manager's Duplicate button — which carries over enhancement settings, copy, and
placement crops in one action — has no direct equivalent in the connector.
`ads_create_ad` needs a `creative_id`; whether a `creative_id` originally attached to
a prospecting ad can be reused directly on a new ad in the Scale ad set (skipping
re-upload entirely) is the open question flagged in `SKILL.md` Step 4. If it works,
graduating a winner becomes a single `ads_create_ad` call. If it doesn't, fall back
to the browser Duplicate path documented in `ads-run/references/build-runbook.md`
§4 — same rule as always: **leave the original running**, never pause it while
setting up the copy.

## `ads_get_ad_entities` has a result cap

The tool can return only a subset of matching entities on a large account. If you
need both the best and worst performer by some metric, that's **two calls with
opposite sort directions**, not one large pull filtered client-side.

## Account-level calls don't support filtering or sorting

`level: "ad_account"` (or `"account"`) ignores `filtering` and `sort` — pull
unfiltered account totals only at that level. Anything that needs a filter or a
sort has to be a `campaign`/`adset`/`ad`-level call.

## What this connector does NOT reach

- Business Settings, verification checkpoints, WhatsApp reconnection, the Shopify
  Facebook & Instagram channel install — all still browser-only, still `ads-setup`'s
  job.
- Confirmed media upload behavior end-to-end — `ads_creative_upload_image` /
  `ads_creative_upload_video` exist but are unverified by this skill as of v0.3.0.
  Treat `ads-run`'s browser-based build path as the trusted default until that's
  proven out separately.
