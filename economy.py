"""RE-010: annual closed-economy experiment with a conserved money stock."""

import argparse
import json
from math import fsum

from wealth import distribution, experiment


def simulate(*, years=30, adoption=.5, hardware_decline=.05, productivity_growth=.03,
             platform_fee=20, life=4, share_grant=0, cash_transfer=0,
             lower_mpc=.9, top_mpc=.5, cash_draw=.1, outage_year=0, outage_loss=.5):
    """Two household groups and a consolidated productive enterprise, real SEK."""
    params = dict(years=years, adoption=adoption, hardware_decline=hardware_decline,
                  productivity_growth=productivity_growth, platform_fee=platform_fee,
                  life=life, share_grant=share_grant, cash_transfer=cash_transfer,
                  lower_mpc=lower_mpc, top_mpc=top_mpc, cash_draw=cash_draw, outage_year=outage_year, outage_loss=outage_loss)
    if type(years) is not int or not 1 <= years <= 60:
        raise ValueError("years must be an integer in [1, 60]")
    if type(outage_year) is not int or not 0 <= outage_year <= years:
        raise ValueError("outage_year must be zero or a year in the simulation")
    for key, low, high in [
        ("adoption", 0, 1), ("hardware_decline", 0, .3),
        ("productivity_growth", 0, .2), ("platform_fee", 0, 200),
        ("life", 1, 10), ("share_grant", 0, 1), ("cash_transfer", 0, 1),
        ("lower_mpc", 0, 1), ("top_mpc", 0, 1), ("cash_draw", 0, 1), ("outage_loss", 0, 1),
    ]:
        x = params[key]
        if type(x) not in (int, float) or not low <= x <= high:
            raise ValueError(f"{key} must be between {low} and {high}")

    # Opening cash, past income and claims are scenario assumptions.
    hh = [30e6, 10e6]
    past_income = [30e6, 5e6]
    firm = 10e6
    robots = book = 0.0
    top_share = experiment()["concentrated"]["top_10_share"]
    initial_money = fsum([*hh, firm])
    mpcs = [lower_mpc, top_mpc]
    price, wage, worker_hours, labor_productivity = 100, 250, 90 * 1800, 5
    service_cost, hours_per_robot = 60, 3600
    records = []

    for y in range(years):
        cost = 350000 * (1 - hardware_decline)**y
        productivity = 20 * (1 + productivity_growth)**y
        # The previous year's income and current cash determine orders.
        planned = [min(cash, propensity * inc + cash_draw * cash)
                   for cash, propensity, inc in zip(hh, mpcs, past_income)]
        demand = fsum(planned) / price
        available_fraction = 1 - outage_loss if y + 1 == outage_year else 1
        robot_capacity = robots * hours_per_robot * productivity * available_fraction
        robot_economic = ((service_cost + platform_fee + cost / (life * hours_per_robot))
                          / productivity < wage / labor_productivity)
        robot_units = min(demand, robot_capacity) if robot_economic else 0
        labor_units = min(demand - robot_units, worker_hours * labor_productivity)
        sales = (robot_units + labor_units) * price
        purchases = [sales * v / fsum(planned) if any(planned) else 0 for v in planned]
        robot_hours = robot_units / productivity
        production_wages = labor_units / labor_productivity * wage
        service_pay = robot_hours * service_cost
        rent = robot_hours * platform_fee
        depreciation = book / life
        surviving = robots * (1 - 1 / life)
        surviving_book = book - depreciation
        profit = sales - production_wages - service_pay - rent - depreciation
        before_investment = firm + sales - production_wages - service_pay - rent

        # Installed next period, bounded by demand, adoption speed and cash.
        target = (robot_units + labor_units) / (hours_per_robot * productivity)
        wanted = adoption * max(0, target - surviving) if robot_economic else 0
        investment = min(max(0, before_investment), wanted * cost)
        robots = surviving + investment / cost
        book = surviving_book + investment
        # All capital expenditure is paid as manufacturing income to workers.
        available = max(0, before_investment - investment)
        dividends = min(available, max(0, profit))
        firm = before_investment - investment - dividends

        # Grant a fraction of existing top-group claims each year without issuing shares.
        top_share *= 1 - share_grant
        transfer = cash_transfer * dividends
        owner_dividend = dividends - transfer
        lower_dividend = owner_dividend * (1 - top_share) + .9 * transfer
        top_dividend = dividends - lower_dividend
        incomes = [production_wages + service_pay + investment + lower_dividend,
                   rent + top_dividend]
        hh = [cash - paid + inc for cash, paid, inc in zip(hh, purchases, incomes)]
        past_income = incomes
        equity = firm + book
        net_wealth = [hh[0] + equity * (1 - top_share), hh[1] + equity * top_share]
        stats = distribution([(90, net_wealth[0] / 90), (10, net_wealth[1] / 10)])
        records.append(dict(year=y + 1, desired_orders=demand, fulfilled_orders=robot_units + labor_units,
                            robot_units=robot_units, labor_units=labor_units,
                            lower_consumption=purchases[0], top_consumption=purchases[1],
                            installed_cost_per_robot=cost, units_per_robot_hour=productivity,
                            sales=sales, robot_hours=robot_hours, production_wages=production_wages,
                            service_income=service_pay, manufacturing_income=investment,
                            software_rent=rent, depreciation=depreciation, profit=profit,
                            dividends=dividends, transfer=transfer, lower_dividend=lower_dividend,
                            top_dividend=top_dividend, lower_income=incomes[0], top_income=incomes[1],
                            firm_cash=firm, lower_cash=hh[0], top_cash=hh[1],
                            installed_robots=robots, capital_book=book, investment=investment,
                            top_claim_share=top_share, household_wealth_gini=stats["gini"],
                            top_10_wealth_share=stats["top_10_share"],
                            household_net_wealth=fsum(net_wealth),
                            money_error=fsum([*hh, firm])-initial_money))
    return dict(model="RE-010", assumptions=params, initial_money=initial_money, years=records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in simulate()["assumptions"].items():
        parser.add_argument("--" + key.replace("_", "-"), default=default,
                            type=int if key in ("years", "outage_year") else float,
                            help=f"default {default}")
    try:
        print(json.dumps(simulate(**vars(parser.parse_args())), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
