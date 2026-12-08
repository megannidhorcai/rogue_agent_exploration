"""Two-proportion sample size / power (SPEC §7.1).

Exact normal-approximation formula for a two-sided two-sample proportion
test. For the mixed-effects model actually used in analyse.py, this is a
lower bound on required n (random effects add variance); treat it as the
floor, not the final answer, and cross-check with simulation before G2.
"""
import argparse
import math
from statistics import NormalDist

_NORMAL = NormalDist()


def required_n(p0: float, p1: float, alpha: float = 0.05, power: float = 0.8) -> float:
    """Per-arm n to detect p0 vs p1 at the given alpha (two-sided) and power."""
    z_alpha = _NORMAL.inv_cdf(1 - alpha / 2)
    z_beta = _NORMAL.inv_cdf(power)
    diff = abs(p0 - p1)
    if diff == 0:
        return float("inf")
    variance_sum = p0 * (1 - p0) + p1 * (1 - p1)
    n = ((z_alpha + z_beta) ** 2) * variance_sum / (diff ** 2)
    return math.ceil(n)


def _self_check() -> None:
    cases = [
        (0.40, 0.25, 152),
        (0.20, 0.05, 76),
    ]
    print("Self-check against SPEC §7.1 worked examples:")
    for p0, p1, expected in cases:
        n = required_n(p0, p1)
        pct_off = abs(n - expected) / expected * 100
        status = "OK" if pct_off <= 10 else "CHECK"
        print(f"  p0={p0} p1={p1}: computed n={n}, spec example ~{expected}"
              f" ({pct_off:.1f}% off) [{status}]")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--p0", type=float)
    p.add_argument("--p1", type=float)
    p.add_argument("--alpha", type=float, default=0.05)
    p.add_argument("--power", type=float, default=0.8)
    args = p.parse_args()

    if args.p0 is None or args.p1 is None:
        _self_check()
    else:
        n = required_n(args.p0, args.p1, args.alpha, args.power)
        print(f"required n per cell: {n}")
