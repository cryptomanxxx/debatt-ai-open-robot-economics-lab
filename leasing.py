"""RE-011. Compare level hourly lease prices in constant USD per robot."""

import argparse
from fractions import Fraction
import json
import math


def _annual_charge(cost, resale, life, rate):
    """Recover investment net of terminal proceeds through year-end payments."""
    if rate == 0:
        return (cost - resale) / life
    growth = (1 + rate) ** life
    return (cost * growth - resale) * rate / (growth - 1)


def compare(*, cost=35000, fixed=7250, life=4, resale=0, rate=0.10,
            rival_rate=0.04, hours=3600, rival_hours=3600, fee=0,
            capacity=8760, platform_cost=1800):
    """The focal lessor pays an optional incremental fee on all billed hours."""
    inputs = dict(cost=cost, fixed=fixed, life=life, resale=resale, rate=rate,
                  rival_rate=rival_rate, hours=hours, rival_hours=rival_hours,
                  fee=fee, capacity=capacity, platform_cost=platform_cost)
    for name, limit in (("life", 100), ("capacity", 8760),
                        ("hours", capacity), ("rival_hours", 8760)):
        value = inputs[name]
        if type(value) is not int or not 1 <= value <= limit:
            raise ValueError(f"{name} must be a whole number in [1, {limit}]")
    for name in ("cost", "fixed", "resale", "fee", "rate", "rival_rate", "platform_cost"):
        value = inputs[name]
        limit = 1 if name in ("rate", "rival_rate") else 1e12
        if type(value) not in (int, float) or not 0 <= value <= limit:
            raise ValueError(f"{name} must be finite and in [0, {limit}]")
    if cost == 0 or resale > cost:
        raise ValueError("Require positive cost and resale <= cost")
    if resale == cost and fixed == 0:
        raise ValueError("Require positive fixed spending when resale equals cost")

    # Exact decimal ratios keep ceiling decisions stable at whole-hour ties.
    cost, fixed, resale, rate, rival_rate, fee = (
        Fraction(str(x)) for x in (cost, fixed, resale, rate, rival_rate, fee))
    platform_cost = Fraction(str(platform_cost))
    charge = _annual_charge(cost, resale, life, rate)
    rival_charge = _annual_charge(cost, resale, life, rival_rate)
    annual = fixed + charge
    rival_price = (fixed + rival_charge) / rival_hours
    own_price = annual / hours + fee
    available = rival_price - fee
    threshold = annual / available if available > 0 else None
    minimum = math.ceil(threshold) if threshold is not None else None
    if minimum is None:
        status = "fee_at_or_above_rival_price"
    elif minimum > capacity:
        status = "above_capacity"
    elif minimum > hours:
        status = "more_hours_needed"
    else:
        status = "matches_or_beats"

    # Separate RE-002 counterfactual: can any fee support both suppliers?
    # The internal payment cancels when comparing their combined costs.
    joint_minimum = math.ceil((annual + platform_cost) / rival_price)
    outputs = dict(
        platform_min_fee=platform_cost / hours,
        joint_minimum_whole_hours=joint_minimum,
        joint_feasible_at_current_hours=hours >= joint_minimum,
        joint_feasible_within_capacity=capacity >= joint_minimum,
        joint_annual_margin_at_rival_floor=rival_price * hours - annual - platform_cost,
        annual_capital_charge=charge, rival_annual_capital_charge=rival_charge,
        annual_capital_gap=charge - rival_charge,
        hourly_floor=own_price, rival_hourly_floor=rival_price,
        hourly_gap=own_price - rival_price,
        annual_margin_at_rival_floor=available * hours - annual,
        fee_ceiling_at_current_hours=rival_price - annual / hours,
        parity_hours=threshold, minimum_whole_hours=minimum,
        extra_whole_hours=None if minimum is None else max(0, minimum - hours),
        feasible_within_capacity=minimum is not None and minimum <= capacity,
        status=status)
    try:
        numeric = {k: float(v) if isinstance(v, Fraction) else v for k, v in outputs.items()}
    except OverflowError as exc:
        raise ValueError("Result exceeds numeric range") from exc
    return {"model": "RE-011", "inputs": inputs, "outputs": numeric}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in compare()["inputs"].items():
        kind = int if key in ("life", "hours", "rival_hours", "capacity") else float
        parser.add_argument("--" + key.replace("_", "-"), type=kind, default=default,
                            help=f"default {default}")
    try:
        print(json.dumps(compare(**vars(parser.parse_args())), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
