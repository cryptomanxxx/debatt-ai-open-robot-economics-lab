"""RE-005. Real SEK household savings and income at a chosen cutoff."""

import argparse
import json
from decimal import Decimal, localcontext


def accumulate(*, initial=0, saving=5000, income=25000, growth=0.07,
               payout=0.05, cutoff=180, horizon=1200):
    """Compare continued saving with an immediate income switch at cutoff."""
    inputs = dict(initial=initial, saving=saving, income=income, growth=growth,
                  payout=payout, cutoff=cutoff, horizon=horizon)
    if (type(cutoff) is not int or type(horizon) is not int
            or not 0 <= cutoff <= horizon <= 1200):
        raise ValueError("Require integer months 0 <= cutoff <= horizon <= 1200")
    for value in (initial, saving, income, growth, payout):
        if type(value) not in (int, float) or not -1 <= value <= 1e15:
            raise ValueError("Expected finite numeric inputs within model bounds")
    if min(initial, saving, income) < 0 or not -1 < growth <= 1 or not 0.000001 <= payout <= 1:
        raise ValueError("Require nonnegative SEK, -1 < growth <= 1 and 0.000001 <= payout <= 1")

    with localcontext() as ctx:
        ctx.prec = 90
        initial, saving, income, growth, payout = map(
            lambda x: Decimal(str(x)), (initial, saving, income, growth, payout))
        annual = 1 + growth
        monthly = annual ** (Decimal(1) / 12)
        target = 12 * income / payout

        def covered(amount):
            # Allow for rounding of the monthly root at exact annual thresholds.
            return amount >= target * (1 - Decimal("1e-80"))

        balance = initial
        first = None
        for month in range(horizon + 1):
            if first is None and covered(balance):
                first = month
            if month == cutoff:
                capital = balance
            if month < horizon:
                balance = balance * monthly + saving
        available = capital * payout / 12
        return {
            "model": "RE-005", "inputs": inputs,
            "outputs": {
                "target_capital": float(target),
                "first_month_if_saving_continues": first,
                "capital_at_cutoff": float(capital),
                "monthly_income_at_cutoff": float(available),
                "monthly_gap_at_cutoff": 0.0 if covered(capital) else float(income - available),
                "covered_at_cutoff": covered(capital),
            },
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in accumulate()["inputs"].items():
        parser.add_argument("--" + key, type=int if key in ("cutoff", "horizon") else float,
                            default=default, help=f"default {default}")
    try:
        print(json.dumps(accumulate(**vars(parser.parse_args())), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
