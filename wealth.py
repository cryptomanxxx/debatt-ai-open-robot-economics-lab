"""RE-007. Household-weighted distribution of nonnegative robot holdings."""

import argparse
import json
from fractions import Fraction
from math import isfinite

from capital import accumulate


def distribution(rows):
    """Summarise (household count, real SEK per household) without expanding rows."""
    counts = {}
    for count, value in rows:
        if type(count) is not int or count <= 0:
            raise ValueError("Counts must be positive integers")
        if type(value) not in (int, float) or not 0 <= value <= 1e300 or not isfinite(value):
            raise ValueError("Use finite nonnegative holdings up to 1e300 SEK")
        amount = Fraction(str(value))
        counts[amount] = counts.get(amount, 0) + count
    n = sum(counts.values())
    if not 1 <= n <= 10**12:
        raise ValueError("Expected 1 to 10^12 households")
    total = sum(v * c for v, c in counts.items())
    points = [[0, 0]]
    people = assets = twice_area = 0
    median = lower = upper = Fraction(0)
    for value, count in sorted(counts.items()):
        end = people + count
        for rank in ((n + 1) // 2, n // 2 + 1):
            if people < rank <= end:
                median += value / 2
        lower += value * max(0, min(end, Fraction(n, 2)) - people)
        upper += value * max(0, end - max(people, Fraction(9 * n, 10)))
        twice_area += count * (2 * assets + count * value)
        assets += count * value
        people = end
        if total:
            points.append([people / n, float(assets / total)])
    return dict(households=n, owner_share=(n - counts.get(0, 0)) / n,
                median_sek=float(median), mean_sek=float(total / n),
                gini=float(1 - twice_area / (n * total)) if total else None,
                bottom_50_share=float(lower / total) if total else None,
                top_10_share=float(upper / total) if total else None,
                lorenz=points if total else None)


def experiment(month=180, growth=.07):
    """Compare equal and concentrated savings at the same aggregate budget."""
    profiles = [(10, 0, 100), (80, 100000, 500), (10, 200000, 15900)]
    equal = sum(n * s for n, _, s in profiles) // sum(n for n, _, _ in profiles)

    def project(uniform):
        rows = []
        for count, initial, saving in profiles:
            out = accumulate(initial=initial, saving=equal if uniform else saving,
                             growth=growth, cutoff=month, horizon=month)["outputs"]
            rows.append((count, out["capital_at_cutoff"]))
        return distribution(rows)

    return dict(model="RE-007", month=month, growth=growth,
                profiles_count_initial_saving=profiles, equal_monthly_saving=equal,
                initial=distribution((n, v) for n, v, _ in profiles),
                equal=project(True), concentrated=project(False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--month", type=int, default=180)
    parser.add_argument("--growth", type=float, default=.07)
    args = parser.parse_args()
    try:
        print(json.dumps(experiment(args.month, args.growth), indent=2, allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
