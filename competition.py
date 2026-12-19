"""RE-013. Compare staggered lease renewals under repeated price competition."""

import argparse
from fractions import Fraction
from typing import NamedTuple
import json

from entry import _annuity_factor
from leasing import _annual_charge


class Tender(NamedTuple):
    incumbent_bid: Fraction
    entrant_bid: Fraction | None
    won: int


def simulate(*, years=12, robots=1000, term=4, hours=3600, cost=35000, fixed=7250,
             incumbent_rate=.10, entrant_rate=.04, customer_rate=.04,
             markup=.60, entrant_fee=0, pass_through=.50, response=.50,
             hold_bid=False, switching=0, setup=1000000, annual_budget=5250000):
    """Run a conditional launch path and apply the entrant's ex ante NPV test."""
    inputs = dict(years=years, robots=robots, term=term, hours=hours, cost=cost,
                  fixed=fixed, incumbent_rate=incumbent_rate, entrant_rate=entrant_rate,
                  customer_rate=customer_rate, markup=markup, entrant_fee=entrant_fee,
                  pass_through=pass_through, response=response, hold_bid=hold_bid,
                  switching=switching, setup=setup, annual_budget=annual_budget)
    for name, high in (("years", 60), ("robots", 10**7), ("term", 20), ("hours", 8760)):
        if type(inputs[name]) is not int or not 1 <= inputs[name] <= high:
            raise ValueError(f"{name} must be a whole number in [1, {high}]")
    if robots % term:
        raise ValueError("robots must be divisible by term")
    if type(hold_bid) is not bool:
        raise ValueError("hold_bid must be boolean")

    def value(name, limit=10**12):
        x = inputs[name]
        if type(x) not in (int, float) or not 0 <= x <= limit:
            raise ValueError(f"{name} must be finite and in [0, {limit}]")
        result = Fraction(str(x))
        if result.denominator > 10**12:
            raise ValueError(f"{name} requires a simpler fraction (denominator <= 10^12)")
        return result

    ri, re, rc, share, defence = (value(key, 1) for key in
        ("incumbent_rate", "entrant_rate", "customer_rate", "pass_through", "response"))
    k, f, premium, fee, switch, launch, budget = (value(key) for key in
        ("cost", "fixed", "markup", "entrant_fee", "switching", "setup", "annual_budget"))
    if k < 1:
        raise ValueError("cost must be at least one dollar")
    cohort = robots // term
    slots = min(cohort, budget // k)
    floor_i = (f + _annual_charge(k, 0, term, ri)) / hours
    floor_e = (f + _annual_charge(k, 0, term, re)) / hours + fee
    initial = floor_i + premium
    customer_factor = hours * _annuity_factor(rc, term)
    contract_factor = hours * _annuity_factor(re, term)

    # First value all tenders conditional on a launch. The same contract
    # positions return every T years. The entrant never quotes above I.
    tenders = []
    previous = initial
    pv = 0
    if slots and initial > floor_e:
        for t in range(years):
            reference = initial if hold_bid else previous
            bid = reference - share * (reference - floor_e)
            price = max(floor_i, previous - defence * (previous - bid))
            renewals = tenders[t-term].won if t >= term else 0
            gain = (price - bid) * customer_factor - switch
            won = slots if gain > 0 else renewals
            pv += won * (bid - floor_e) * contract_factor / (1 + re)**t
            tenders.append(Tender(price, bid, won))
            previous = price
    if not slots:
        status = "insufficient_budget"
    elif initial <= floor_e:
        status = "no_price_advantage"
    elif not any(won for _, _, won in tenders):
        status = "customer_stays"
    elif pv <= launch:
        status = "insufficient_surplus"
    else:
        status = "entered"

    # No launch means no rival bid and no defensive price cut.
    entered = status == "entered"
    if not entered:
        tenders = [Tender(initial, None, 0)] * years

    # Store counts and hourly revenue by vintage so existing leases stay locked.
    book = [(0, cohort * initial, 0)] * term
    annual = []
    total_savings = 0
    total_i = total_e = 0
    first_win = None
    for t, (price, bid, won) in enumerate(tenders):
        renewals = book[t % term][0]
        new = won - renewals
        if new and first_win is None:
            first_win = t + 1
        book[t % term] = (won, (cohort - won) * price, won * bid if won else 0)
        active = sum(row[0] for row in book)
        retained = robots - active
        rev_i = sum(row[1] for row in book)
        rev_e = sum(row[2] for row in book)
        margin_i = rev_i - retained * floor_i
        margin_e = rev_e - active * floor_e
        price_loss = (retained * initial - rev_i) * hours
        volume_loss = active * premium * hours
        saving = (initial * robots - rev_i - rev_e) * hours - new * switch
        total_savings += saving
        total_i += margin_i * hours
        total_e += margin_e * hours
        annual.append(dict(
            year=t+1, incumbent_bid=float(price),
            entrant_bid=float(bid) if bid is not None else None,
            new_customers=new, replacements=renewals, purchases_usd=float(won * k),
            entrant_robots=active, incumbent_robots=retained, entrant_share=active / robots,
            average_hourly_price=float((rev_i + rev_e) / robots),
            customer_net_savings=float(saving),
            incumbent_annual_margin=float(margin_i * hours),
            entrant_annual_margin=float(margin_e * hours),
            incumbent_margin_per_hour=float(margin_i / retained) if retained else None,
            entrant_margin_per_hour=float(margin_e / active) if active else None,
            incumbent_price_loss=float(price_loss), incumbent_volume_loss=float(volume_loss)))

    outputs = dict(status=status, first_win_year=first_win,
                   incumbent_floor=float(floor_i), entrant_floor=float(floor_e),
                   initial_price=float(initial), baseline_incumbent_margin=float(robots * hours * premium),
                   conditional_contract_pv=float(pv),
                   realised_decision_npv=float(pv - launch) if entered else 0,
                   final_entrant_share=annual[-1]["entrant_share"],
                   incumbent_margin_in_window=float(total_i),
                   entrant_margin_before_setup_in_window=float(total_e),
                   customer_net_savings_in_window=float(total_savings), annual=annual)
    return dict(model="RE-013", inputs=inputs, outputs=outputs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in simulate()["inputs"].items():
        if key == "hold_bid":
            parser.add_argument("--hold-bid", action="store_true",
                                help="keep the opening entrant bid in later tenders")
            continue
        kind = int if key in ("years", "robots", "term", "hours") else float
        parser.add_argument("--" + key.replace("_", "-"), type=kind, default=default,
                            help=f"default {default}")
    try:
        print(json.dumps(simulate(**vars(parser.parse_args())), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
