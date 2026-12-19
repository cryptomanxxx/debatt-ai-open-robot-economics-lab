"""RE-002. Compare a fleet with and without an incremental software service."""

import argparse
import json
import math

from robot import budget


def compare(*, hours=3600, assisted_hours=4200, price=6, fee=1,
            platform_cost=1800, cost=35000, fixed=7250, life=4):
    """Annual USD per machine. Both cases use the same hardware and price."""
    if not math.isfinite(platform_cost) or platform_cost < 0:
        raise ValueError("Platform cost must be finite and nonnegative")
    common = dict(cost=cost, fixed=fixed, life=life, price=price)
    before = budget(hours=hours, **common)
    after = budget(hours=assisted_hours, fee=fee, **common)
    base = before["outputs"]["surplus"]
    new = after["outputs"]
    charge = new["platform_charge"]
    benefit = (assisted_hours - hours) * price
    outputs = dict(
        baseline_fleet_surplus=base,
        assisted_fleet_surplus=new["surplus"],
        fleet_change=benefit - charge,
        platform_revenue=charge,
        platform_surplus=charge - platform_cost,
        combined_surplus=new["revenue"] - fixed - new["renewal"] - platform_cost,
        combined_change=benefit - platform_cost,
        platform_min_fee=platform_cost / assisted_hours if assisted_hours else None,
        fleet_max_fee=benefit / assisted_hours if assisted_hours else None,
    )
    if any(x is not None and not math.isfinite(x) for x in outputs.values()):
        raise ValueError("Calculation exceeds numeric range")
    return {"model": "RE-002", "inputs": dict(**common, hours=hours,
            assisted_hours=assisted_hours, fee=fee, platform_cost=platform_cost),
            "outputs": outputs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in compare()["inputs"].items():
        parser.add_argument("--" + key.replace("_", "-"), type=float,
                            default=default, help=f"default {default}")
    try:
        print(json.dumps(compare(**vars(parser.parse_args())), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
