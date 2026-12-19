"""RE-012. A potential institutional lessor evaluates a series of contract tenders."""

import argparse
from fractions import Fraction
import json

from leasing import _annual_charge


def _annuity_factor(rate, term):
    return sum(1 / (1 + rate)**t for t in range(1, term + 1))


def simulate(*, robots=1000, term=4, years=12, delay=0, hours=3600,
             cost=35000, fixed=7250, incumbent_rate=.10, entrant_rate=.04,
             customer_rate=.04, markup=0, entrant_fee=0, pass_through=.50,
             switching=0, setup=1000000, annual_budget=5250000):
    """Compare launch at the first eligible auction with staying out."""
    inputs = dict(robots=robots, term=term, years=years, delay=delay, hours=hours,
                  cost=cost, fixed=fixed, incumbent_rate=incumbent_rate,
                  entrant_rate=entrant_rate, customer_rate=customer_rate,
                  markup=markup, entrant_fee=entrant_fee, pass_through=pass_through,
                  switching=switching, setup=setup, annual_budget=annual_budget)
    for name, low, high in (("robots", 1, 10**7), ("term", 1, 20),
                            ("years", 1, 60), ("delay", 0, 60), ("hours", 1, 8760)):
        value = inputs[name]
        if type(value) is not int or not low <= value <= high:
            raise ValueError(f"{name} must be an integer in [{low}, {high}]")
    if robots % term:
        raise ValueError("robots must be divisible by term for equal renewal cohorts")

    def number(name, limit=10**12):
        value = inputs[name]
        if type(value) not in (int, float) or not 0 <= value <= limit:
            raise ValueError(f"{name} must be finite and in [0, {limit}]")
        return Fraction(str(value))

    ri, re, rc, share = (number(k, 1) for k in
                         ("incumbent_rate", "entrant_rate", "customer_rate", "pass_through"))
    k, f, premium, fee, switch, launch, budget = (number(key) for key in
        ("cost", "fixed", "markup", "entrant_fee", "switching", "setup", "annual_budget"))
    if k < 1:
        raise ValueError("cost must be at least one dollar")
    cohort = robots // term
    slots = min(cohort, budget // k)
    incumbent_floor = (f + _annual_charge(k, 0, term, ri)) / hours
    incumbent_bid = incumbent_floor + premium
    entrant_floor = (f + _annual_charge(k, 0, term, re)) / hours + fee
    gap = incumbent_bid - entrant_floor
    discount = max(0, gap) * share
    bid = incumbent_bid - discount if gap > 0 else None
    saving = discount * hours
    customer_value = gap * hours * _annuity_factor(rc, term)
    switch_gain = customer_value * share - switch
    # Value a complete signed contract at the date of the equipment purchase.
    full_value = gap * hours * _annuity_factor(re, term)
    unit_npv = full_value * (1 - share) if bid is not None else None

    # Could a different constant offer clear both participation tests?
    window = max(0, years - delay)
    weight = slots * sum((1 + re)**(-t) for t in range(window))
    lower = upper = None
    if weight and gap > 0:
        lower = switch / customer_value
        upper = 1 - launch / (weight * full_value)
    possible = lower is not None and lower < upper
    if delay >= years:
        status = "outside_window"
    elif slots == 0:
        status = "insufficient_budget"
    elif gap <= 0:
        status = "no_price_advantage"
    elif switch_gain <= 0:
        status = "customer_stays"
    else:
        status = "eligible"

    # Every annual cohort is the same size. Once served, its slots are
    # renewed using the same purchase budget every term.
    contract_pv = weight * unit_npv if status == "eligible" else 0
    launch_npv = contract_pv - launch if status == "eligible" else None
    if status == "eligible":
        status = "entered" if launch_npv > 0 else "insufficient_surplus"
    entered = status == "entered"

    active = 0
    net_savings = 0
    path = []
    first_majority = None
    for year in range(1, years + 1):
        bought = slots if entered and year > delay else 0
        replacements = bought if year > delay + term else 0
        new = bought - replacements
        active += new
        if first_majority is None and 2 * active > robots:
            first_majority = year
        annual_saving = active * saving - new * switch
        net_savings += annual_saving
        path.append(dict(year=year, new_customers=new, replacements=replacements,
                         entrant_robots=active, incumbent_robots=robots - active,
                         entrant_share=active / robots, purchases_usd=float(bought * k),
                         average_hourly_price=float(incumbent_bid - discount * active / robots),
                         customer_net_savings=float(annual_saving),
                         incumbent_annual_margin=float((robots - active) * hours * premium)))

    outputs = dict(
        status=status, entry_year=delay + 1 if entered else None,
        first_majority_year=first_majority, annual_tenders=cohort,
        affordable_tender_slots=slots, incumbent_floor=float(incumbent_floor),
        incumbent_bid=float(incumbent_bid), entrant_floor=float(entrant_floor),
        potential_bid=float(bid) if bid is not None else None,
        customer_switch_npv=float(switch_gain) if bid is not None else None,
        entrant_contract_npv=float(unit_npv) if unit_npv is not None else None,
        viable_pass_through_exists=possible,
        pass_through_lower_exclusive=float(lower) if possible else None,
        pass_through_upper_exclusive=float(upper) if possible else None,
        setup_break_even=float(contract_pv),
        potential_launch_npv=float(launch_npv) if launch_npv is not None else None,
        realised_decision_npv=float(launch_npv) if entered else 0,
        final_entrant_share=active / robots,
        customer_net_savings_in_window=float(net_savings),
        annual=path)
    return dict(model="RE-012", inputs=inputs, outputs=outputs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in simulate()["inputs"].items():
        kind = int if key in ("robots", "term", "years", "delay", "hours") else float
        parser.add_argument("--" + key.replace("_", "-"), type=kind, default=default,
                            help=f"default {default}")
    try:
        print(json.dumps(simulate(**vars(parser.parse_args())), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
