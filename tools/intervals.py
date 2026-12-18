"""Print the README's held-out metrics with two-sided 95% Wilson intervals."""
from math import sqrt
from pathlib import Path
from statistics import NormalDist
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from grounded.evaluate import score
from grounded.judge import VERDICTS

Z = NormalDist().inv_cdf(0.975)


def wilson(k, n):
    if not 0 <= k <= n or n == 0:
        raise ValueError("Expected 0 <= k <= n with a positive denominator")
    p = k / n
    scale = 1 + Z**2 / n
    center = (p + Z**2 / (2 * n)) / scale
    half = Z * sqrt(p * (1 - p) / n + Z**2 / (4 * n**2)) / scale
    return (0.0 if k == 0 else center - half), (1.0 if k == n else center + half)


def cell(k, n):
    if not n:
        return "0/0 (undefined)"
    low, high = wilson(k, n)
    return f"{k}/{n} ({k/n:.1%}) [{low:.1%}, {high:.1%}]"


def metrics(naive):
    matrix, errors = score("heldout", naive)
    total = sum(matrix.values())

    def gold(v):
        return sum(c for (g, _), c in matrix.items() if g == v)

    def predicted(v):
        return sum(c for (_, p), c in matrix.items() if p == v)

    return [
        cell(total - len(errors), total),
        cell(matrix["CONTRADICTED", "CONTRADICTED"], gold("CONTRADICTED")),
        cell(predicted("UNCERTAIN"), total - predicted("NONE")),
        cell(sum(matrix[v, "SUPPORTED"] for v in VERDICTS[1:]),
             sum(gold(v) for v in VERDICTS[1:])),
    ]


if __name__ == "__main__":
    for name, naive in [("token overlap", True), ("rules", False)]:
        print(f"| Held-out, {name} | " + " | ".join(metrics(naive)) + " |")
