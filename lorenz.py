"""Render the default RE-007 comparison as a standalone SVG on stdout."""

from wealth import experiment


def chart():
    data = experiment()
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 530" role="img">',
        '<title>RE-007 | Lorenz curves for robot holdings after 15 years</title>',
        '<rect width="640" height="530" fill="white"/>',
        '<g font-family="sans-serif" font-size="15" fill="#132d46">',
        '<text x="60" y="32" font-size="20">Cumulative share of robot holdings (%)</text>',
    ]
    for tick in range(0, 101, 20):
        x, y = 60 + 4 * tick, 460 - 4 * tick
        lines.extend([
            f'<path d="M60 {y}h400 M{x} 60v400" stroke="#d4dfe8"/>',
            f'<text x="48" y="{y+5}" text-anchor="end">{tick}</text>',
            f'<text x="{x}" y="482" text-anchor="middle">{tick}</text>',
        ])
    lines.append('<path d="M60 460L460 60" stroke="#687889" stroke-dasharray="5 5"/>')
    for key, label, colour, y in (
            ("equal", "Equal saving", "#007669", 100),
            ("initial", "Initial", "#264386", 155),
            ("concentrated", "Concentrated", "#b44016", 210)):
        points = " ".join(f"{60+400*x:.2f},{460-400*v:.2f}" for x, v in data[key]["lorenz"])
        lines.extend([
            f'<polyline points="{points}" stroke="{colour}" stroke-width="3" fill="none"/>',
            f'<text x="480" y="{y}" fill="{colour}" font-weight="bold">{label}</text>',
            f'<text x="480" y="{y+21}">Gini {data[key]["gini"]:.3f}</text>',
        ])
    lines.append('<text x="60" y="514">Households from lowest to highest holdings (%)</text></g></svg>')
    return "\n".join(lines)


if __name__ == "__main__":
    print(chart())
