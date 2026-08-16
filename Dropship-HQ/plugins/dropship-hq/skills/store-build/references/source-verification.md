# Source verification — mine the listing before you position the product

The supplier listing is garbage as *copy* and gold as *evidence*. The existing
rule ("read it once for specifications, then discard every adjective") is right
but incomplete: it treats the listing as a spec sheet when it is also the only
customer-experience data you have before your first order.

**Do this before Step 3. Positioning derived from assumption is a rebuild.**

## What went wrong once

A seamless bodysuit was positioned as "wear it with your own bra" because the
spec table said *Cupless / Wire Free* and that was read as "no support at all."
The listing title said *Tummy Control Butt Lifting Slimmer Body Shaper* — i.e.
a compression garment — and a verified-purchase review said:

> "It holds them up but doesn't do anything else if you don't have a bra on...
> not recommended if you have anything over a C cup."

The product was a braless garment with a bust-size ceiling. The site said the
opposite of that, on every page, because nobody read past the spec table.

## The three passes

### 1. Spec table — what it is

Pull every attribute row verbatim. These are the only numbers you're allowed to
publish, and they're the ones the operator can defend if challenged. Note which
rows are **absent** — a missing fabric composition is a question for the
operator, not a gap to fill from imagination.

### 2. Title and category tags — what it's sold as

Supplier titles are keyword soup, but the keywords reveal the **product class**.
"Body Shaper" means compression. "Lounge" means it isn't. This single signal
sets the entire claim register, and it frequently contradicts the naive reading
of the spec table — as above.

Strip the adjectives, keep the nouns.

### 3. Reviews — what actually happens when it arrives

Search the review text for the questions your PDP will have to answer. This is
the highest-value ten minutes in the whole build.

Search terms that pay, by category:

- **Apparel / intimates** — bra, cup, support, size down, runs small, sheer,
  see through, squeeze, roll, dig
- **Anything worn** — itch, rash, smell, hot, sweat
- **Electronics** — battery, charge, DOA, loud, heat
- **Anything shipped** — packaging, crushed, missing, wrong colour
- **Universal** — return, refund, "wish I'd known", "second one"

Pull the **specific, physical, repeated** complaints. Ignore star ratings and
one-line raves; they carry no information.

## What the passes are for

| Finding | Use |
|---|---|
| Spec attributes | The verified spec list — the only numbers on the site |
| Product class from the title | Sets the claim tier ceiling in `claim-calibration.md` |
| Repeated fit complaints | Sizing guidance, and the top return driver to answer above the fold |
| Repeated quality complaints | Whether to sell this product at all — tell the operator |
| The "wish I'd known" line | Usually your best FAQ question, written by a customer |

## Two things to say out loud

**Contradictions get surfaced, not resolved silently.** If the spec table and
the title disagree, put both in front of the operator with your reading and let
them settle it. They may have handled the product; you haven't.

**Reviews are evidence, not content.** They inform what you write. They never
get copied onto the store — importing marketplace reviews is exactly the conduct
16 CFR Part 465 was written for. Quote them to the operator in chat and in the
handover doc; never in a theme file.

## Access note

AliExpress blocks server-side fetching (`ROBOTS_DISALLOWED`). Read the listing
through browser automation and extract with JavaScript against the rendered
page. Pull the spec table and the review block in one pass — the page is heavy
and reloading it is slow.
