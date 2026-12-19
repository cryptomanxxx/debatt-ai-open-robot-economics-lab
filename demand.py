"""RE-008. First-round demand for one sector, monthly SEK and robot hours."""

import argparse
import json

from wealth import experiment


def demand(*, month=180, growth=.07, wages=3000000, shift=.2, wage_mpc=.9,
           lower_mpc=.9, top_mpc=.5, other=300000, price=100,
           price_ratio=1.0, elasticity=1.0, productivity=20):
    """Use RE-007 top-decile shares to allocate a fixed wage-to-profit transfer."""
    assumptions = dict(month=month, growth=growth, wages=wages, shift=shift,
                       wage_mpc=wage_mpc, lower_mpc=lower_mpc, top_mpc=top_mpc,
                       other=other, price=price, price_ratio=price_ratio,
                       elasticity=elasticity, productivity=productivity)
    for name in ("shift", "wage_mpc", "lower_mpc", "top_mpc"):
        x = assumptions[name]
        if type(x) not in (int, float) or not 0 <= x <= 1:
            raise ValueError(f"{name} must be a fraction in [0, 1]")
    for name, low, high in (("wages", 0, 1e15), ("other", 0, 1e15),
                            ("price", .01, 1e9), ("price_ratio", .1, 10),
                            ("elasticity", 0, 5), ("productivity", .01, 1e9)):
        x = assumptions[name]
        if type(x) not in (int, float) or not low <= x <= high:
            raise ValueError(f"{name} must be between {low} and {high}")
    wealth = experiment(month=month, growth=growth)

    def scenario(share, transfer, ratio):
        remaining = wages - transfer
        # Interpolation makes equal spending propensities independent of ownership.
        propensity = lower_mpc + share * (top_mpc - lower_mpc)
        wage_spending = remaining * wage_mpc
        dividend_spending = transfer * propensity
        consumption = wage_spending + dividend_spending
        orders = (consumption / price) * ratio ** (-elasticity) + other / price
        return dict(top_10_share=share, wage_income=remaining, dividends=transfer,
                    wage_spending=wage_spending, dividend_spending=dividend_spending,
                    consumption_at_base_price=consumption,
                    demand_at_base_price=consumption + other,
                    orders=orders, robot_hours=orders / productivity)

    results = {"baseline": scenario(0, 0, 1)}
    results["baseline"]["top_10_share"] = None
    for name in ("equal", "concentrated"):
        share = wealth[name]["top_10_share"]
        if share is None:
            raise ValueError("Cannot allocate dividends without positive holdings")
        results[name] = scenario(share, wages * shift, price_ratio)
    return dict(model="RE-008", assumptions=assumptions, outputs=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in demand()["assumptions"].items():
        parser.add_argument("--" + key.replace("_", "-"), default=default,
                            type=int if key == "month" else float, help=f"default {default}")
    try:
        print(json.dumps(demand(**vars(parser.parse_args())), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
