"""RE-003. One-year incumbent bargaining with optional rival bids (USD/robot)."""

import argparse
import json
import math

from hardware_software import compare


def bargain(*, bids=(), switching=0, weight=0.5, hours=3600,
            assisted_hours=4200, price=6, platform_cost=1800):
    """Bids are binding annual totals before the fleet's one-time switching cost."""
    bids = list(bids)
    if any(not math.isfinite(x) or x < 0 for x in [switching, weight, *bids]) or weight > 1:
        raise ValueError("Use finite nonnegative costs and bids and weight in [0, 1]")
    case = compare(hours=hours, assisted_hours=assisted_hours, price=price,
                   platform_cost=platform_cost, fee=0)
    gross = case["outputs"]["fleet_change"]
    rival = min(bids) + switching if bids else None
    if rival is not None and not math.isfinite(rival):
        raise ValueError("Rival cost exceeds numeric range")
    ceiling = gross if rival is None else min(gross, rival)
    fallback = "rival" if rival is not None and rival < gross else "unassisted"
    outside = max(0, gross - ceiling)
    room = ceiling - platform_cost
    if not math.isfinite(room):
        raise ValueError("Bargaining range exceeds numeric range")
    deal = assisted_hours > 0 and room >= 0
    profit = weight * room if deal else 0
    payment = platform_cost + profit if deal else None
    fee = payment / assisted_hours if deal else None
    if fee is not None and not math.isfinite(fee):
        raise ValueError("Hourly fee exceeds numeric range")
    return {
        "model": "RE-003",
        "inputs": dict(bids=bids, switching=switching, weight=weight, hours=hours,
                       assisted_hours=assisted_hours, price=price, platform_cost=platform_cost),
        "outputs": dict(choice="incumbent" if deal else fallback, fallback=fallback,
                        fleet_outside_gain=outside, incumbent_payment=payment,
                        incumbent_hourly_fee=fee, incumbent_profit=profit,
                        fleet_change=gross - payment if deal else outside),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bid", dest="bids", action="append", type=float, default=[],
                        help="Annual USD for an equivalent rival service. Repeat for more bids.")
    for key, default in bargain()["inputs"].items():
        if key != "bids":
            parser.add_argument("--" + key.replace("_", "-"), type=float,
                                default=default, help=f"default {default}")
    try:
        print(json.dumps(bargain(**vars(parser.parse_args())), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
