"""RE-014. Compare fleet size, service staffing and demand in real USD."""

import argparse
from fractions import Fraction
import json
import math

from leasing import _annual_charge


def simulate(*, robots=1000, limit=2000, reference=100, demand=3430000,
             hours=3600, life=4, cost=35000, rate=.10, rival_rate=.04,
             discount=.10, threshold=100, base=5000, shared=150000,
             team_cost=75000, team_size=100, price=5):
    """Compare mutually exclusive fleet designs under a common sales ceiling."""
    inputs = dict(robots=robots, limit=limit, reference=reference, demand=demand,
                  hours=hours, life=life, cost=cost, rate=rate, rival_rate=rival_rate,
                  discount=discount, threshold=threshold, base=base, shared=shared,
                  team_cost=team_cost, team_size=team_size, price=price)
    for name, low, high in (("limit", 1, 20000), ("robots", 1, limit),
                            ("reference", 1, 20000), ("demand", 0, 10**12),
                            ("hours", 1, 8760), ("life", 1, 100),
                            ("threshold", 0, 20000), ("team_size", 1, 20000)):
        if type(inputs[name]) is not int or not low <= inputs[name] <= high:
            raise ValueError(f"{name} must be a whole number in [{low}, {high}]")

    def value(key, maximum=10**12):
        x = inputs[key]
        if type(x) not in (int, float) or not 0 <= x <= maximum:
            raise ValueError(f"{key} must be finite and in [0, {maximum}]")
        result = Fraction(str(x))
        if result.denominator > 10**12:
            raise ValueError(f"{key} requires a denominator <= 10^12")
        return result

    rate, rival_rate, discount = (value(key, 1) for key in ("rate", "rival_rate", "discount"))
    cost, base, shared, team_cost, price = (
        value(key) for key in ("cost", "base", "shared", "team_cost", "price"))
    if cost < 1 or discount == 1:
        raise ValueError("Require cost >= 1 USD and discount < 1")

    charge = _annual_charge(cost, 0, life, rate)
    rival_charge = _annual_charge(cost, 0, life, rival_rate)

    def teams(n):
        return (n + team_size - 1) // team_size

    def equipment(n):
        # Discount applies to incremental units only.
        return n - discount * max(0, n - threshold)

    def annual(n, unit_charge):
        return unit_charge * equipment(n) + base * n + shared + team_cost * teams(n)

    def billed(n):
        return min(n * hours, demand)

    def row(n, unit_charge=charge):
        if n is None:
            return None
        sold = billed(n)
        total = annual(n, unit_charge)
        return dict(robots=n, teams=teams(n), installed_capital=float(cost * equipment(n)),
                    annual_capital_charge=float(unit_charge * equipment(n)),
                    annual_operations=float(base * n + shared + team_cost * teams(n)),
                    billed_hours=sold, unserved_hours=demand - sold,
                    utilisation=sold / (hours * n), annual_cost=float(total),
                    hourly_floor=float(total / sold) if sold else None,
                    annual_surplus=float(sold * price - total))

    rival = annual(reference, rival_charge) / billed(reference) if demand else None
    least = best = full = None
    ranges = []
    # Ascending enumeration handles staffing discontinuities and breaks
    # exact ties in favour of fewer robots. Staying out earns zero.
    best_margin = 0
    best_floor = None
    if demand:
        for n in range(1, limit + 1):
            sold = billed(n)
            total = annual(n, charge)
            floor = total / sold
            margin = sold * price - total
            if best_floor is None or floor < best_floor:
                least, best_floor = n, floor
            if margin > best_margin:
                best, best_margin = n, margin
            if floor <= rival:
                if ranges and ranges[-1][1] == n - 1:
                    ranges[-1][1] = n
                else:
                    ranges.append([n, n])
            if sold == demand and full is None:
                full = n

    # Bridge from the reference rival to the selected fleet at actual hours.
    # Measure size effects at full utilisation, then apply the change in idle cost.
    def idle(n, unit_charge):
        total = annual(n, unit_charge)
        return total / billed(n) - total / (n * hours)

    bridge = None
    if demand:
        n, r = robots, reference
        bridge = dict(
            financing=float((charge - rival_charge) * equipment(r) / (r * hours)),
            procurement=float(charge * (equipment(n) / n - equipment(r) / r) / hours),
            shared_overhead=float((shared / n - shared / r) / hours),
            staffing=float(team_cost * (Fraction(teams(n), n) - Fraction(teams(r), r)) / hours),
            idle_capacity=float(idle(n, charge) - idle(r, rival_charge)))
    required = math.ceil(annual(robots, charge) / rival) if demand else None
    outputs = dict(selected=row(robots), rival_reference=row(reference, rival_charge),
                   rival_same_size=row(robots, rival_charge), floor_gap_components=bridge,
                   minimum_hours_to_match=required,
                   matches_reference=required is not None and required <= billed(robots),
                   competitive_size_ranges=ranges, minimum_hourly_cost=row(least),
                   full_demand_minimum_cost=row(full), profitable_choice=row(best),
                   best_surplus_including_no_launch=float(best_margin))
    return dict(model="RE-014", inputs=inputs, outputs=outputs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in simulate()["inputs"].items():
        kind = int if key in ("robots", "limit", "reference", "demand", "hours",
                              "life", "threshold", "team_size") else float
        parser.add_argument("--" + key.replace("_", "-"), type=kind, default=default,
                            help=f"default {default}")
    try:
        print(json.dumps(simulate(**vars(parser.parse_args())), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
