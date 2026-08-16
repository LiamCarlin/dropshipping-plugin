#!/usr/bin/env python3
"""
Store preflight — can anyone actually buy this?

Run this BEFORE building a single campaign. A perfect campaign pointed at a store
that cannot take an order is a perfect waste, and the failure is invisible from
Ads Manager. It is also invisible from a casual look at the product page, because
Shopify happily renders a sold-out variant with a normal-looking button.

Hits Shopify's public `<product-url>.js` endpoint, which needs no auth, and reports
per-variant purchasability plus the things that most often cause it to be false.

If the machine running this script cannot reach the storefront (sandboxed network,
allowlist, password-protected store), fetch the JSON in the browser instead and
feed it in with --from-json:

    javascript_tool:  await fetch(location.origin + '/products/<handle>.js').then(r=>r.json())
    then:             python3 preflight_store.py --from-json product.json

Usage:
  python3 preflight_store.py --url https://store.com/products/the-thing
  python3 preflight_store.py --url https://store.com/products/the-thing --json
  python3 preflight_store.py --from-json ./product.json
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 " \
     "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def fetch_json(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def normalise(url):
    """Accept a product URL with or without .js / query string / trailing slash."""
    url = url.strip().split("?")[0].split("#")[0].rstrip("/")
    if url.endswith(".js"):
        return url
    if "/products/" not in url:
        raise ValueError(
            "That doesn't look like a Shopify product URL. "
            "Expected something containing /products/<handle>."
        )
    return url + ".js"


CLAIM_PATTERNS = [
    r"\bslim(?:ming|mer)?\b", r"\bsnatch(?:ed|ing)?\b", r"\btummy control\b",
    r"\bshaping\b", r"\bshapewear\b", r"\bbutt[- ]lift(?:ing)?\b", r"\blift(?:ing)?\b",
    r"\bcompression\b", r"\bweight[- ]loss\b", r"\bcures?\b", r"\btreats?\b",
    r"\bclinically proven\b", r"\bfda[- ]approved\b", r"\bdetox\b", r"\banti[- ]aging\b",
]


def scan_claims(text):
    found = []
    low = (text or "").lower()
    for pat in CLAIM_PATTERNS:
        m = re.search(pat, low)
        if m:
            found.append(m.group(0))
    return sorted(set(found))


def strip_html(s):
    return re.sub(r"<[^>]+>", " ", s or "").replace("&nbsp;", " ")


def analyse(url, from_json=None):
    if from_json:
        js_url = f"(local file: {from_json})"
        with open(from_json) as fh:
            p = json.load(fh)
        url = url or p.get("url") or p.get("handle") or from_json
    else:
        js_url = normalise(url)
        try:
            p = fetch_json(js_url)
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"HTTP {e.code} fetching {js_url} — is the product published?")
        except urllib.error.URLError as e:
            raise RuntimeError(
                f"Could not reach {js_url}: {e.reason}. "
                "If this machine is network-restricted, fetch the JSON in the browser "
                "(fetch('/products/<handle>.js')) and re-run with --from-json."
            )

    variants = p.get("variants") or []
    rows = []
    for v in variants:
        rows.append({
            "title": v.get("title"),
            "sku": v.get("sku") or None,
            "price": round((v.get("price") or 0) / 100.0, 2),
            "compare_at": round((v.get("compare_at_price") or 0) / 100.0, 2) or None,
            "available": bool(v.get("available")),
            "inventory_management": v.get("inventory_management"),
            "inventory_policy": v.get("inventory_policy"),
            "inventory_quantity": v.get("inventory_quantity"),
        })

    avail = [r for r in rows if r["available"]]
    prices = sorted({r["price"] for r in rows if r["price"]})

    body = strip_html(p.get("description") or p.get("body_html") or "")
    body = re.sub(r"\s+", " ", body).strip()

    diagnosis = []
    if not rows:
        diagnosis.append("Product has no variants at all — it is not a sellable product object.")
    elif not avail:
        mgmt = {r["inventory_management"] for r in rows}
        pol = {r["inventory_policy"] for r in rows}
        diagnosis.append("EVERY variant is unpurchasable. Ads pointed here cannot convert.")
        if mgmt == {None}:
            diagnosis.append(
                "inventory_management is null on every variant — stock is untracked, so "
                "this is NOT an out-of-stock problem. The usual cause is variant-level "
                "market/publishing availability. In Shopify: the product's ... menu -> "
                "Manage publishing, and confirm the variant is available in the market "
                "you're advertising to."
            )
        elif "shopify" in mgmt:
            zero = [r["title"] for r in rows if (r["inventory_quantity"] or 0) <= 0]
            diagnosis.append(
                f"Inventory is tracked by Shopify and {len(zero)} variant(s) are at or below "
                "zero. Either add stock, or set 'Continue selling when out of stock' "
                "(inventory_policy = continue) on each variant."
            )
        if pol == {"deny"}:
            diagnosis.append(
                "inventory_policy is 'deny' everywhere — Shopify will refuse the add-to-cart "
                "regardless of what the page looks like."
            )
    elif len(avail) < len(rows):
        diagnosis.append(
            f"{len(rows) - len(avail)} of {len(rows)} variants unpurchasable. "
            "Fine to launch, but expect some ad clicks to land on a dead size/colour."
        )
    else:
        diagnosis.append("All variants purchasable.")

    claims = scan_claims(body)
    if claims:
        diagnosis.append(
            "Landing-page claim language found: " + ", ".join(claims) +
            ". Meta reviews the landing page, not just the ad. If the ad copy avoids "
            "these, the mismatch is still a risk — flag it to the user."
        )

    return {
        "url": url,
        "endpoint": js_url,
        "title": p.get("title"),
        "vendor": p.get("vendor"),
        "product_id": p.get("id"),
        "price_range": {"min": prices[0], "max": prices[-1]} if prices else None,
        "variant_count": len(rows),
        "available_count": len(avail),
        "launch_ready": bool(avail),
        "variants": rows,
        "landing_page_claim_flags": claims,
        "diagnosis": diagnosis,
        "description_chars": len(body),
    }


def render(r):
    ok = r["launch_ready"]
    banner = "  LAUNCH READY" if ok else "  ** NOT LAUNCH READY **"
    out = [
        "",
        banner,
        "",
        f"    Product        {r['title']}",
        f"    Variants       {r['available_count']} of {r['variant_count']} purchasable",
    ]
    if r["price_range"]:
        pr = r["price_range"]
        span = f"${pr['min']:.2f}" if pr["min"] == pr["max"] else f"${pr['min']:.2f}-${pr['max']:.2f}"
        out.append(f"    Price          {span}")
    out.append("")
    out.append("    VARIANTS")
    for v in r["variants"][:40]:
        mark = "ok " if v["available"] else "XX "
        mgmt = v["inventory_management"] or "untracked"
        out.append(
            f"      {mark} {str(v['title'])[:28]:<28} ${v['price']:>7.2f}  "
            f"{mgmt:<10} policy={v['inventory_policy'] or '-'}"
        )
    if len(r["variants"]) > 40:
        out.append(f"      ... and {len(r['variants']) - 40} more")
    out.append("")
    out.append("    DIAGNOSIS")
    for d in r["diagnosis"]:
        out.append(f"      - {d}")
    out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Shopify product purchasability preflight")
    ap.add_argument("--url", help="product page URL")
    ap.add_argument("--from-json", dest="from_json",
                    help="a saved <product>.js payload, for network-restricted machines")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if not a.url and not a.from_json:
        ap.error("one of --url or --from-json is required")

    try:
        r = analyse(a.url, a.from_json)
    except (ValueError, RuntimeError, OSError, json.JSONDecodeError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2

    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print(render(r))
        print(json.dumps(r, indent=2))

    # Exit 1 when nothing can be bought, so a caller can branch on it.
    return 0 if r["launch_ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
