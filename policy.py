"""RE-009. Equal-budget allocations of monthly automation income in real SEK."""

import argparse
import json
from math import fsum

from capital import accumulate
from wealth import distribution, experiment


def policies(*, budget=600000, months=120, growth=.03, lower_mpc=.9,
             top_mpc=.5, cash_share=.5, workers=20):
    """Compare incremental consumption and new assets for 100 households."""
    params = dict(budget=budget, months=months, growth=growth, lower_mpc=lower_mpc,
                  top_mpc=top_mpc, cash_share=cash_share, workers=workers)
    if type(workers) is not int or not 1 <= workers <= 90:
        raise ValueError("Workers must be an integer from 1 to 90")
    if type(months) is not int or not 1 <= months <= 1200:
        raise ValueError("Months must be an integer from 1 to 1200")
    for key in ("budget", "lower_mpc", "top_mpc", "cash_share"):
        value = params[key]
        if type(value) not in (int, float) or not 0 <= value <= (1e12 if key == "budget" else 1):
            raise ValueError(f"Invalid {key}")
    # Future value of one SEK deposited at the end of each month.
    factor = accumulate(initial=0, saving=1, growth=growth, cutoff=months,
                        horizon=months)["outputs"]["capital_at_cutoff"]
    top = experiment()["concentrated"]["top_10_share"]
    groups = [("displaced", workers, lower_mpc, (1 - top) / 90),
              ("other", 90 - workers, lower_mpc, (1 - top) / 90),
              ("top", 10, top_mpc, top / 10)]
    results = {}
    for name in ("private", "employee", "citizen_fund", "basic_income", "hybrid"):
        rows = []
        for label, count, mpc, stake in groups:
            if not count:
                continue
            cash = equity = 0
            if name == "private":
                cash = budget * stake
            elif name == "employee":
                equity = budget / workers if label == "displaced" else 0
            elif name == "citizen_fund":
                equity = budget / 100
            elif name == "basic_income":
                cash = budget / 100
            else:
                cash = budget * cash_share / 100
                equity = budget * (1 - cash_share) / 100
            spent = cash * mpc
            saved = cash - spent
            rows.append(dict(group=label, count=count, cash=cash, equity=equity,
                             consumption=spent, saved_cash=saved,
                             ending_assets=(equity + saved) * factor))

        def aggregate(key):
            return fsum(row["count"] * row[key] for row in rows)

        results[name] = dict(
            monthly_consumption=aggregate("consumption"),
            monthly_equity=aggregate("equity"),
            monthly_saved_cash=aggregate("saved_cash"),
            ending_assets=aggregate("ending_assets"),
            new_asset_distribution=distribution((r["count"], r["ending_assets"]) for r in rows),
            per_household=rows,
        )
    return dict(model="RE-009", assumptions=params, initial_top_share=top, outputs=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in policies()["assumptions"].items():
        parser.add_argument("--" + key.replace("_", "-"), default=default,
                            type=int if key in ("workers", "months") else float,
                            help=f"default {default}")
    try:
        print(json.dumps(policies(**vars(parser.parse_args())), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
