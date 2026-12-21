"""RE-016: synthetic annual liquidity under persistent common outages."""
import json
from fractions import Fraction as F
from itertools import product

P = F(1, 10)
CASH = (5600, -5200)


def transitions(q):
    """Rows are previous normal/outage and columns next normal/outage."""
    if not F(0) <= q <= F(1):
        raise ValueError("persistence must be in [0,1]")
    r = P * (1 - q) / (1 - P)
    return ((1 - r, r), (1 - q, q))


def deficit(years, reserve, q):
    """First strictly negative balance at year-end, exact probability."""
    if type(years) is not int or not 1 <= years <= 8 or reserve < 0:
        raise ValueError("bounded horizons 1..8 and nonnegative reserve")
    tr = transitions(q)
    live = {(0, reserve): 1-P, (1, reserve): P}
    # First year's state is stationary; subsequent states use transition rows.
    failed = F(0)
    for year in range(years):
        next_live = {}
        for (state, balance), mass in live.items():
            balance += CASH[state]
            if balance < 0:
                failed += mass
            elif year != years - 1:
                for nxt, prob in enumerate(tr[state]):
                    key = (nxt, balance)
                    next_live[key] = next_live.get(key, F(0)) + mass * prob
        live = next_live
    return failed


def exhaustive(years, reserve, q):
    """Independent enumeration: whole path probability, then minimum prefix."""
    total = F(0)
    all_mass = F(0)
    for path in product((0, 1), repeat=years):
        weight = P if path[0] else 1-P
        for a, b in zip(path, path[1:]):
            hit = q if a else (1-q)/9
            weight *= hit if b else 1-hit
        all_mass += weight
        if min(reserve + sum(CASH[s] for s in path[:t])
               for t in range(1, years+1)) < 0:
            total += weight
    assert all_mass == 1
    return total


def sweep():
    rows = []
    for years, reserve, q in product((1, 4, 8), (0, 5200, 10400, 20800),
                                     (F(1,10), F(1,2), F(9,10))):
        result = deficit(years, reserve, q)
        assert result == exhaustive(years, reserve, q)
        assert 0 <= result <= 1
        rows.append(dict(years=years, opening_buffer_usd=reserve,
                         persistence=str(q), probability=str(result),
                         percent=round(float(result)*100, 8)))
    return dict(model="RE-016", data="synthetic", stationary_outage=str(P),
                annual_cash_usd=CASH, expected_annual_surplus_usd=4520,
                exact_cross_checks=len(rows), rows=rows)


if __name__ == "__main__":
    print(json.dumps(sweep(), indent=2))
