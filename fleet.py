"""RE-004. Enumerate annual renewal shortfalls for equal-sized risk groups."""

import argparse
import json
from fractions import Fraction
from math import comb

from robot import budget


def fleet(*, robots=100, groups=100, outage=0.1, obsolete=0.05, loss=0.5):
    """Probabilities and lost share of billed hours are fractions in [0, 1]."""
    if (type(robots) is not int or type(groups) is not int
            or not 1 <= groups <= 200 or not groups <= robots <= 1000000
            or robots % groups):
        raise ValueError("Use 1..200 equal groups dividing 1..1000000 robots")
    for value in (outage, obsolete, loss):
        if type(value) not in (int, float) or not 0 <= value <= 1:
            raise ValueError("outage, obsolete and loss must be in [0, 1]")

    p, q, severity = (Fraction(str(x)) for x in (outage, obsolete, loss))
    base = budget()["outputs"]
    accelerated = budget(life=2)["outputs"]
    hit = severity * base["revenue"] / groups
    # Common integer denominator keeps threshold comparisons exact.
    a, b = p.numerator, p.denominator
    denominator = b ** groups * q.denominator
    negative = 0
    gap = Fraction(0)
    for k in range(groups + 1):
        mass = comb(groups, k) * a ** k * (b - a) ** (groups - k)
        for state, weight in ((base, q.denominator - q.numerator),
                              (accelerated, q.numerator)):
            surplus = Fraction(state["surplus"]) - k * hit
            if surplus < 0:
                negative += mass * weight
                gap -= mass * weight * surplus

    mean = (Fraction(base["surplus"]) - p * severity * base["revenue"]
            + q * (accelerated["surplus"] - base["surplus"]))
    return {
        "model": "RE-004",
        "inputs": dict(robots=robots, groups=groups, outage=outage,
                       obsolete=obsolete, loss=loss),
        "outputs": dict(robots_per_group=robots // groups,
                        expected_surplus_per_robot=float(mean),
                        expected_fleet_surplus=float(mean * robots),
                        probability_of_shortfall=negative / denominator,
                        expected_gap_per_robot=float(gap / denominator),
                        expected_fleet_gap=float(gap * robots / denominator)),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in fleet()["inputs"].items():
        parser.add_argument("--" + key, type=type(default), default=default,
                            help=f"default {default}")
    try:
        print(json.dumps(fleet(**vars(parser.parse_args())), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
