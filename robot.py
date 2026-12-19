"""RE-001. Annual budget in constant USD for one machine."""

import argparse
import json
import math


def budget(*, cost=35000, fixed=7250, price=6, hours=3600, life=4, fee=0):
    inputs = dict(cost=cost, fixed=fixed, price=price, hours=hours, life=life, fee=fee)
    if any(not math.isfinite(x) or x < 0 for x in inputs.values()):
        raise ValueError("Inputs must be finite and nonnegative")
    if life == 0 or hours > 8760:
        raise ValueError("Life must be positive and annual hours cannot exceed 8760")
    revenue = price * hours
    platform = fee * hours
    operating = revenue - fixed - platform
    reserve = cost / life
    outputs = dict(
        revenue=revenue,
        platform_charge=platform,
        operating_cash=operating,
        renewal=reserve,
        surplus=operating - reserve,
        break_even=fee + (fixed + reserve) / hours if hours else None,
    )
    if any(x is not None and not math.isfinite(x) for x in outputs.values()):
        raise ValueError("Calculation exceeds numeric range")
    return {"model": "RE-001", "inputs": inputs, "outputs": outputs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    units = ["installed USD", "USD/year", "USD/hour", "billed hours/year",
             "years", "extra USD/hour"]
    for (name, default), unit in zip(budget()["inputs"].items(), units, strict=True):
        parser.add_argument("--" + name, type=float, default=default,
                            help=f"{unit} (default {default})")
    try:
        print(json.dumps(budget(**vars(parser.parse_args())), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
