#!/usr/bin/env python3
"""Build a TikTok posting grid.

Spreads N posts/day evenly inside a daily window, biases toward
higher-engagement hours when there's slack, skips slots too close to now,
and refuses anything past TikTok's 10-day native scheduling ceiling.

    python3 schedule_grid.py --days 7 --per-day 2 --start 07:00 --end 22:00
"""

import argparse
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

MAX_DAYS_AHEAD = 10          # TikTok native scheduler hard limit
MIN_LEAD_MINUTES = 20        # TikTok rejects slots too close to now
SNAP_MINUTES = 5             # the time picker snaps to 5-minute increments

# Rough general-audience engagement peaks, local time. Used only to nudge
# slot placement when the window is wide enough to allow it.
PEAK_HOURS = [8, 12, 15, 19, 21]


def snap(dt):
    m = (dt.minute // SNAP_MINUTES) * SNAP_MINUTES
    return dt.replace(minute=m, second=0, microsecond=0)


def day_slots(day, per_day, start_h, start_m, end_h, end_m, tz):
    """Evenly spaced slots inside the window, nudged toward peak hours."""
    open_t = datetime.combine(day, datetime.min.time(), tzinfo=tz).replace(
        hour=start_h, minute=start_m)
    close_t = datetime.combine(day, datetime.min.time(), tzinfo=tz).replace(
        hour=end_h, minute=end_m)
    span = (close_t - open_t).total_seconds() / 60.0
    if span <= 0:
        raise SystemExit("End of window must be after the start.")

    slots = []
    for i in range(per_day):
        # centre of the i-th equal division, so nothing lands exactly on the edge
        offset = span * (i + 0.5) / per_day
        t = open_t + timedelta(minutes=offset)

        # nudge to the nearest peak hour if that keeps it inside its division
        lo = open_t + timedelta(minutes=span * i / per_day)
        hi = open_t + timedelta(minutes=span * (i + 1) / per_day)
        best = None
        for h in PEAK_HOURS:
            cand = t.replace(hour=h, minute=0)
            if lo <= cand <= hi:
                if best is None or abs((cand - t).total_seconds()) < abs((best - t).total_seconds()):
                    best = cand
        if best:
            t = best

        # stagger the minutes so a multi-day queue isn't all on the hour
        t = t + timedelta(minutes=(i * 7 + day.toordinal()) % 15)
        slots.append(snap(t))
    return slots


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--days", type=int, required=True)
    p.add_argument("--per-day", type=int, required=True)
    p.add_argument("--start", default="07:00", help="window opens, HH:MM local")
    p.add_argument("--end", default="22:00", help="window closes, HH:MM local")
    p.add_argument("--tz", default="America/New_York")
    p.add_argument("--start-date", default=None,
                   help="YYYY-MM-DD; defaults to today")
    args = p.parse_args()

    tz = ZoneInfo(args.tz)
    now = datetime.now(tz)
    start_h, start_m = (int(x) for x in args.start.split(":"))
    end_h, end_m = (int(x) for x in args.end.split(":"))

    first_day = (datetime.strptime(args.start_date, "%Y-%m-%d").date()
                 if args.start_date else now.date())
    cutoff = now + timedelta(minutes=MIN_LEAD_MINUTES)
    ceiling = now + timedelta(days=MAX_DAYS_AHEAD)

    usable, skipped, overflow = [], [], []
    for d in range(args.days):
        day = first_day + timedelta(days=d)
        for t in day_slots(day, args.per_day, start_h, start_m, end_h, end_m, tz):
            if t < cutoff:
                skipped.append(t)
            elif t > ceiling:
                overflow.append(t)
            else:
                usable.append(t)

    print(f"Timezone: {args.tz}   Window: {args.start}-{args.end}   "
          f"{args.per_day}/day x {args.days} days\n")
    print(f"SCHEDULABLE ({len(usable)} slots) — assign one video each, in order:")
    for i, t in enumerate(usable, 1):
        print(f"  {i:>3}. {t.strftime('%a %b %d, %Y')}  {t.strftime('%I:%M %p').lstrip('0')}")

    if skipped:
        print(f"\nSKIPPED — already past or under the {MIN_LEAD_MINUTES}-min lead time ({len(skipped)}):")
        for t in skipped:
            print(f"       {t.strftime('%a %b %d  %I:%M %p')}")

    if overflow:
        print(f"\nPAST THE 10-DAY CEILING ({len(overflow)}) — TikTok will not accept these dates.")
        print("       These videos need to be saved as drafts with a written posting calendar,")
        print("       or scheduled in a second run about a week from now.")
        for t in overflow:
            print(f"       {t.strftime('%a %b %d  %I:%M %p')}")

    print(f"\nVideos needed for the schedulable slots: {len(usable)}")


if __name__ == "__main__":
    main()
