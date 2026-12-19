"""RE-015. Repricing, contract protection and resale after a technology shock."""

import argparse
from decimal import Decimal, localcontext
import json


def simulate(*, cost=35000, new_cost=12000, productivity=2, fixed=7250,
             new_fixed=7250, hours=3600, price=6, rate=.10, life=4,
             shock=18, locked=0, pass_through=1, resale=3500):
    """Value one installed robot. Shock and lock dates count completed months."""
    inputs = dict(cost=cost, new_cost=new_cost, productivity=productivity,
                  fixed=fixed, new_fixed=new_fixed, hours=hours, price=price,
                  rate=rate, life=life, shock=shock, locked=locked,
                  pass_through=pass_through, resale=resale)
    if type(life) is not int or not 1 <= life <= 50:
        raise ValueError("life must be a whole number in [1, 50]")
    for key, low, high in (("hours", 1, 8760),
                           ("shock", 0, 12 * life), ("locked", 0, 12 * life)):
        if type(inputs[key]) is not int or not low <= inputs[key] <= high:
            raise ValueError(f"{key} must be a whole number in [{low}, {high}]")
    for key in ("cost", "new_cost", "productivity", "fixed", "new_fixed",
                "price", "rate", "pass_through", "resale"):
        low = 1 if key in ("cost", "new_cost", "productivity") else 0
        high = 1 if key in ("rate", "pass_through") else 10**12
        if type(inputs[key]) not in (int, float) or not low <= inputs[key] <= high:
            raise ValueError(f"{key} must be finite and in [{low}, {high}]")
    with localcontext() as ctx:
        ctx.prec = 50
        outputs = _value(**{k: v if k in ("life", "hours", "shock", "locked")
                            else Decimal(str(v)) for k, v in inputs.items()})
    return dict(model="RE-015", inputs=inputs, outputs=outputs)


def _value(*, cost, new_cost, productivity, fixed, new_fixed, hours, price,
           rate, life, shock, locked, pass_through, resale):
    months = 12 * life
    discount = (1 + rate) ** (-Decimal(1) / 12)
    factors = [discount**m for m in range(months + 1)]
    annuity = [Decimal(0)]
    for factor in factors[1:]:
        annuity.append(annuity[-1] + factor)

    # Spread the full purchase over monthly receipts for either generation.
    volume = Decimal(hours) / 12
    old_floor = (cost / annuity[-1] + fixed / 12) / volume
    new_floor = (new_cost / annuity[-1] + new_fixed / 12) / (volume * productivity)
    cut = pass_through * max(Decimal(0), 1 - new_floor / old_floor)
    market = price * (1 - cut)
    original_cash = price * volume - fixed / 12
    repriced_cash = market * volume - fixed / 12
    baseline = original_cash * annuity[-1] - cost

    def offer(m):
        return resale * (months - m) / (months - shock) if m < months else Decimal(0)

    def pv(release, end):
        return (original_cash * annuity[end] +
                (repriced_cash - original_cash) * (annuity[end] - annuity[release]) +
                offer(end) * factors[end] - cost)

    # For equal contract coverage, every permitted exit has the same pre-release
    # receipts. Scan backwards, retaining the best remaining sale or retirement.
    best_end = months
    decisions = {}
    for m in range(months, shock - 1, -1):
        if pv(m, m) > pv(m, best_end) + Decimal("1e-18"):
            best_end = m
        decisions[m] = best_end

    def clean(amount):
        return Decimal(0) if abs(amount) <= Decimal("1e-18") else amount

    def evaluate(lock):
        release = max(lock, shock)
        end = decisions[release]
        npv = clean(pv(release, end))
        net = clean(original_cash * release + repriced_cash * (end - release) + offer(end) - cost)
        return dict(locked=lock, release=release, exit_month=end,
                    decision="sell" if end < months else "retire_at_end",
                    sale_proceeds=float(offer(end)), net_cash=float(net), npv=float(npv),
                    capital_recovered=net >= 0, hurdle_met=npv >= 0)

    # Longer contracts can delay a valuable sale, so check every duration.
    sweep = [evaluate(m) for m in range(months + 1)]
    chosen = sweep[locked]
    release, end = chosen["release"], chosen["exit_month"]
    hold = pv(release, months)
    selected = pv(release, end)
    path = []
    cumulative = -cost
    for m in range(end + 1):
        operating = (original_cash if m <= release else repriced_cash) if m else Decimal(0)
        sale = offer(end) if m == end else Decimal(0)
        cumulative += operating + sale
        path.append(dict(month=m, purchase=float(cost) if not m else 0,
                         operating_cash=float(operating), sale=float(sale),
                         cumulative_net_cash=float(clean(cumulative))))
    return dict(old_floor=float(old_floor), new_floor=float(new_floor),
                repriced_hourly_rate=float(market), monthly_cash_before=float(original_cash),
                monthly_cash_after=float(repriced_cash), baseline_npv=float(clean(baseline)),
                hold_npv=float(clean(hold)), exit_option_gain=float(clean(selected - hold)),
                npv_loss_vs_baseline=float(baseline - selected),
                remaining_value_loss_at_shock=float((baseline - selected) / factors[shock]),
                net_cash_before_sale_at_shock=float(clean(original_cash * shock - cost)),
                selected=chosen, monthly=path,
                first_cash_recovery_lock=next((x["locked"] for x in sweep if x["capital_recovered"]), None),
                first_hurdle_lock=next((x["locked"] for x in sweep if x["hurdle_met"]), None),
                contract_sweep=sweep)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in simulate()["inputs"].items():
        kind = int if key in ("life", "hours", "shock", "locked") else float
        parser.add_argument("--" + key.replace("_", "-"), type=kind, default=default,
                            help=f"default {default}")
    try:
        print(json.dumps(simulate(**vars(parser.parse_args())), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
