"""Deterministic three-way verdict for the rule 'X is better than Y'.

Pure functions, standard library only. Z and MIN_DIFF are fixed constants and
are not parameters of any function.
"""
import math
from fractions import Fraction

Z = 1.959963984540054
MIN_DIFF = Fraction(5, 100)


def _check(k, n):
    if not isinstance(k, int) or isinstance(k, bool):
        raise TypeError("k must be an int (not bool)")
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an int (not bool)")
    if n < 1:
        raise ValueError("n must be >= 1")
    if k < 0 or k > n:
        raise ValueError("k must satisfy 0 <= k <= n")


def wilson_interval(k: int, n: int) -> tuple[float, float]:
    """95 % Wilson score interval (lower, upper) for k successes in n trials."""
    _check(k, n)
    p = k / n
    denom = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / denom
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    lower = 0.0 if k == 0 else max(0.0, centre - half)
    upper = 1.0 if k == n else min(1.0, centre + half)
    return (lower, upper)


def newcombe_difference(k1: int, n1: int, k2: int, n2: int) -> tuple[float, float, float]:
    """Newcombe 95 % interval of p1 - p2; returns (d, lower, upper)."""
    l1, u1 = wilson_interval(k1, n1)
    l2, u2 = wilson_interval(k2, n2)
    p1 = k1 / n1
    p2 = k2 / n2
    d = p1 - p2
    lower = max(-1.0, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2))
    upper = min(1.0, d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2))
    return (d, lower, upper)


def verdict(k1: int, n1: int, k2: int, n2: int) -> str:
    """'X_BETTER', 'Y_BETTER' or 'NOT_ESTABLISHED' (never read as 'equal')."""
    _d, lower, upper = newcombe_difference(k1, n1, k2, n2)
    diff = Fraction(k1, n1) - Fraction(k2, n2)
    if lower > 0.0 and diff >= MIN_DIFF:
        return "X_BETTER"
    if upper < 0.0 and -diff >= MIN_DIFF:
        return "Y_BETTER"
    return "NOT_ESTABLISHED"
