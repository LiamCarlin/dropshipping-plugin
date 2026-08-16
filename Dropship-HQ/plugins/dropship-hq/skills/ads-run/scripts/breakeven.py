#!/usr/bin/env python3
"""
Break-even and threshold calculator for an ads launch.

Every kill/keep/scale decision the optimize skill makes is measured against these
numbers, so compute them once, explicitly, and write them into the run record.

If a discount code is going into the ads, run this TWICE — once at list price and
once at the discounted price — and use the discounted numbers as the live
thresholds, because that is what people will actually pay.

Usage:
  python3 breakeven.py --price 49 --cogs 14 --shipping 4 \
      --budget 100 --days 3 --target-roas 2.0
  python3 breakeven.py --price 29 --discount-pct 15 --cogs 5.38 --shipping 1.99 \
      --budget 50 --days 3
"""

import argparse
import json
import sys

# Shopify Payments online rate, US. Override with --fee-pct / --fee-flat.
DEFAULT_FEE_PCT = 2.9
DEFAULT_FEE_FLAT = 0.30


def compute(price, cogs, shipping, fee_pct, fee_flat, target_roas, budget, days, aov=None):
    if price <= 0:
        raise ValueError("price must be greater than 0")
    if target_roas <= 0:
        raise ValueError("target-roas must be greater than 0")

    fees = price * (fee_pct / 100.0) + fee_flat
    contribution = price - cogs - shipping - fees          # break-even CPA
    margin_pct = (contribution / price) * 100.0

    if contribution <= 0:
        raise ValueError(
            f"Contribution margin is ${contribution:.2f} — the product loses money "
            "before any ad spend. Fix pricing or COGS before launching."
        )

    aov = aov if aov else price
    target_cpa = aov / target_roas
    breakeven_roas = price / contribution

    total_budget = budget * days
    # Meta needs ~50 conversions/week/ad set to exit the learning phase.
    weekly_conversions_at_breakeven = (budget * 7) / contribution

    return {
        "inputs": {
            "price": round(price, 2),
            "cogs": round(cogs, 2),
            "shipping": round(shipping, 2),
            "payment_fees": round(fees, 2),
            "target_roas": target_roas,
            "daily_budget": round(budget, 2),
            "run_days": days,
        },
        "breakeven_cpa": round(contribution, 2),
        "contribution_margin_pct": round(margin_pct, 1),
        "breakeven_roas": round(breakeven_roas, 2),
        "target_cpa": round(target_cpa, 2),
        "profit_per_sale_at_target": round(contribution - target_cpa, 2),
        "thresholds": {
            "dont_touch_below_spend": round(min(150.0, contribution * 5), 2),
            "kill_if_cpa_above_after_spend": {
                "cpa": round(contribution, 2),
                "spend": round(max(200.0, contribution * 7), 2),
            },
            "scale_if_cpa_below_after_spend": {
                "cpa": round(target_cpa, 2),
                "spend": round(max(150.0, contribution * 5), 2),
            },
            "cost_cap_value": round(target_cpa, 2),
        },
        "budget": {
            "total_over_run": round(total_budget, 2),
            "max_loss_if_zero_sales": round(total_budget, 2),
            "sales_needed_to_break_even_over_run": round(total_budget / contribution, 1),
        },
        "learning_phase": {
            "conversions_per_week_at_breakeven_cpa": round(weekly_conversions_at_breakeven, 1),
            "target": 50,
            "supportable_ad_sets": max(1, int(weekly_conversions_at_breakeven // 50)),
            "blueprint": (
                "S" if weekly_conversions_at_breakeven < 50
                else "M" if weekly_conversions_at_breakeven < 150 else "L"
            ),
            "note": (
                "Under 50 conversions/week an ad set cannot exit the learning phase. "
                "Build only as many ad sets as this budget can feed."
            ),
        },
    }


def render(r):
    i = r["inputs"]
    t = r["thresholds"]
    lines = [
        "",
        "  UNIT ECONOMICS",
        f"    Selling price                    ${i['price']:.2f}",
        f"    COGS                            -${i['cogs']:.2f}",
        f"    Shipping                        -${i['shipping']:.2f}",
        f"    Payment fees                    -${i['payment_fees']:.2f}",
        "    " + "-" * 40,
        f"    BREAK-EVEN CPA                   ${r['breakeven_cpa']:.2f}   <- the number that matters",
        f"    Contribution margin              {r['contribution_margin_pct']:.1f}%",
        f"    Break-even ROAS                  {r['breakeven_roas']:.2f}x",
        "",
        "  TARGETS",
        f"    Target ROAS                      {i['target_roas']:.2f}x",
        f"    Target CPA                       ${r['target_cpa']:.2f}",
        f"    Profit per sale at target        ${r['profit_per_sale_at_target']:.2f}",
        "",
        "  DECISION THRESHOLDS",
        f"    Don't touch an ad below          ${t['dont_touch_below_spend']:.2f} spend",
        f"    Kill if CPA > ${t['kill_if_cpa_above_after_spend']['cpa']:.2f} after ${t['kill_if_cpa_above_after_spend']['spend']:.2f} spend",
        f"    Scale if CPA < ${t['scale_if_cpa_below_after_spend']['cpa']:.2f} after ${t['scale_if_cpa_below_after_spend']['spend']:.2f} spend",
        f"    Cost cap value (later)           ${t['cost_cap_value']:.2f}",
        "",
        "  BUDGET OVER THE RUN",
        f"    {i['run_days']} days x ${i['daily_budget']:.2f}/day    = ${r['budget']['total_over_run']:.2f}",
        f"    Worst case (zero sales)          -${r['budget']['max_loss_if_zero_sales']:.2f}",
        f"    Sales needed to break even       {r['budget']['sales_needed_to_break_even_over_run']:.1f}",
        "",
        "  STRUCTURE",
        f"    Conversions/week at break-even   {r['learning_phase']['conversions_per_week_at_breakeven_cpa']:.1f}  (need 50 per ad set)",
        f"    Ad sets this budget can feed     {r['learning_phase']['supportable_ad_sets']}",
        f"    Blueprint                        {r['learning_phase']['blueprint']}",
        "",
    ]
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description="Break-even and threshold calculator")
    p.add_argument("--price", type=float, required=True)
    p.add_argument("--discount-pct", type=float, default=0.0,
                   help="apply a discount code %% to the price before computing")
    p.add_argument("--cogs", type=float, required=True)
    p.add_argument("--shipping", type=float, default=0.0)
    p.add_argument("--fee-pct", type=float, default=DEFAULT_FEE_PCT)
    p.add_argument("--fee-flat", type=float, default=DEFAULT_FEE_FLAT)
    p.add_argument("--target-roas", type=float, default=2.0)
    p.add_argument("--budget", type=float, required=True, help="daily ad budget")
    p.add_argument("--days", type=int, default=3, help="days before first decision")
    p.add_argument("--aov", type=float, default=None, help="override AOV if different from price")
    p.add_argument("--json", action="store_true", help="emit JSON only")
    a = p.parse_args()

    price = a.price * (1 - a.discount_pct / 100.0) if a.discount_pct else a.price

    try:
        r = compute(price, a.cogs, a.shipping, a.fee_pct, a.fee_flat,
                    a.target_roas, a.budget, a.days, a.aov)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    if a.discount_pct:
        r["inputs"]["list_price"] = round(a.price, 2)
        r["inputs"]["discount_pct"] = a.discount_pct

    if a.json:
        print(json.dumps(r, indent=2))
    else:
        if a.discount_pct:
            print(f"\n  (list ${a.price:.2f} less {a.discount_pct:g}% = ${price:.2f} effective)")
        print(render(r))
        print(json.dumps(r, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
