# Driving the Shopify Admin

Hard-won operational knowledge about automating the admin through a browser. Read this before delegating admin work.

## The constraint that shapes everything

**The Themes list, the theme editor ("Customize"), and Edit code are rendered inside a cross-origin iframe (`online-store-web.shopifyapps.com`). Browser automation cannot drive them.** Clicks and keystrokes don't land, JavaScript can't reach in, and the accessibility tree exposes nothing.

Three consequences:

1. **All copy ships as defaults inside the theme zip.** Never plan to type content into the customizer.
2. **Publishing a theme is a human step.** Ask the operator to click Publish; don't burn attempts on it.
3. **App blocks are a human step too**, and must be re-added after every theme upload since uploading replaces template JSON.

Everything else in the admin *is* drivable: Products, Pages, Navigation, Settings → Policies, Settings → Shipping, Settings → Payments (read), Apps, and app dashboards that render outside that iframe.

## Timing and reliability

The admin is a slow React SPA. Expect:

- Screenshots failing with "Script injection timed out" for 10–30 seconds after any navigation. Wait 8–10s and retry, up to about four times, before treating it as a real error.
- Blank white pages mid-load that resolve on their own.
- `wait` capped at 10 seconds per call — chain several rather than asking for 20.

Batch predictable steps into a single `browser_batch` call; it's dramatically faster than one call per click.

## Interaction gotchas

**Scrolling often doesn't work on the product edit page.** The scroll container isn't the window. Use `find` to get a ref then `scroll_to` it, or `document.querySelector(...).scrollIntoView()` via JS.

**Product media upload:** the file input lives in shadow DOM and has no accessibility ref. Either reparent it into the light DOM via JS so it becomes targetable, or fall back to "Add media from URL" against the theme's own CDN assets.

**Modals appear unbidden** — trial banners, domain upsells, "connect existing domain" dialogs left over from previous sessions. Dismiss with Cancel or the X. Never click through a purchase or subscribe button.

**Reading the page:** `get_page_text` is cheaper than a screenshot when you only need to confirm content, and `javascript_tool` is by far the most reliable way to enumerate links, check handles, or verify DOM state.

## Delegating to subagents

Cluster the work so each agent owns a coherent slice and finishes in one session. They share a single browser, so run them **sequentially**:

1. **Product** — create, description via the editor's `<>` code view, media in gallery order, price, status, URL handle
2. **Content** — About / Contact / FAQ pages, template assignment
3. **Structure** — main menu, footer menu, the four policies
4. **Commerce** — shipping rates, apps, final storefront QA

Every agent prompt should carry: reuse the existing tab (don't spawn new ones), the SPA-timing guidance, the iframe constraint, the ground rules below, and an instruction to return structured findings rather than prose.

## Ground rules for any admin agent

- Never touch Payments setup, billing, or plan selection
- Never enter passwords, card numbers, or identity documents
- Never delete anything — archive or rename instead
- Never solve a captcha
- Stop and report on a login wall rather than attempting to authenticate
- Don't retry a failing interaction more than two or three times; report the blocker

## Things that reliably work

- Rich-text fields: click the `<>` code-view toggle and paste raw HTML, then toggle back to confirm it rendered
- Page template assignment via the right sidebar (custom templates only appear once the theme carrying them is published)
- Menus: edit items in place rather than deleting and recreating
- Policies: the privacy policy may need "Use automated policy" switched off before custom text is accepted
- URL handles: under "Edit website SEO" at the bottom of the product page; Shopify offers to create a redirect, which you usually want

## Free apps worth installing, and where to stop

Search & Discovery, Forms, and one review app cover a new store. Every storefront-facing app costs interaction latency, so treat four to six as the ceiling and prefer first-party where it exists.

Decline the review app's supplier-import feature — see `claim-integrity.md`.
