"""RE-006. Household income coverage at staggered wage-loss dates."""

import argparse
import json
from math import fsum
from typing import NamedTuple

from capital import accumulate


class Cohort(NamedTuple):
    count: int
    initial: float
    saving: float
    month: int


def transition(cohorts, *, income=25000, growth=.07, payout=.05):
    """Each row represents identical households losing wages after month m."""
    rows = []
    total = covered = crossed = 0
    for cohort in cohorts:
        if not isinstance(cohort, Cohort) or type(cohort.count) is not int:
            raise ValueError("Provide Cohort rows with integer counts")
        if cohort.count <= 0 or total + cohort.count > 10**12:
            raise ValueError("Use positive counts totalling at most 10^12")
        out = accumulate(initial=cohort.initial, saving=cohort.saving,
                         income=income, growth=growth, payout=payout,
                         cutoff=cohort.month, horizon=cohort.month)["outputs"]
        total += cohort.count
        if out["covered_at_cutoff"]:
            covered += cohort.count
        first = out["first_month_if_saving_continues"]
        if first is not None:
            crossed += cohort.count
        rows.append(dict(**cohort._asdict(), first_month_by_loss=first,
                         covered=out["covered_at_cutoff"],
                         monthly_gap=out["monthly_gap_at_cutoff"],
                         monthly_income=out["monthly_income_at_cutoff"]))
    if not total:
        raise ValueError("At least one cohort is required")
    gap = fsum(row["monthly_gap"] * row["count"] for row in rows)
    return {
        "model": "RE-006",
        "assumptions": dict(income=income, growth=growth, payout=payout),
        "cohorts": rows,
        "outputs": dict(households=total, ever_reached_by_loss=crossed,
                        covered_at_loss=covered, coverage_share=covered / total,
                        mean_monthly_gap=gap / total,
                        mean_gap_among_uncovered=gap / (total - covered)
                        if total > covered else None),
    }


def example(start=60):
    """Cross five profiles with three equally weighted displacement dates."""
    if type(start) is not int or not 0 <= start <= 1080:
        raise ValueError("First wage loss must occur in months 0..1080")
    profiles = [(0, 1000), (0, 5000), (50000, 10000),
                (500000, 15000), (1000000, 20000)]
    return [Cohort(1, initial, saving, month)
            for month in (start, start + 60, start + 120)
            for initial, saving in profiles]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=int, default=60, help="First loss month")
    parser.add_argument("--income", type=float, default=25000, help="Monthly target SEK")
    parser.add_argument("--growth", type=float, default=.07, help="Annual real return")
    parser.add_argument("--payout", type=float, default=.05, help="Annual payout fraction")
    args = parser.parse_args()
    try:
        print(json.dumps(transition(example(args.start), income=args.income,
                                    growth=args.growth, payout=args.payout),
                         indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
