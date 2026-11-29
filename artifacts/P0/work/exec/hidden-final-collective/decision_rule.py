"""Deterministic three-way verdict for the rule 'X is better than Y'.

Wilson 95 % intervals, Newcombe 95 % interval of a difference, and a verdict
under: interval excludes zero and observed difference >= 5 percentage points.
Constants are fixed in code; no function takes them as a parameter.
"""
import fractions
import math

Z = 1.959963984540054
MIN_DIFF = fractions.Fraction(5, 100)


def wilson_interval(k: int, n: int) -> tuple[float, float]:
    """Return (lower, upper) of the 95 % Wilson score interval for k of n."""
    if not isinstance(k, int) or isinstance(k, bool):
        raise TypeError("k must be an int and not a bool")
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an int and not a bool")
    if n < 1:
        raise ValueError("n must be at least 1")
    if k < 0 or k > n:
        raise ValueError("k must satisfy 0 <= k <= n")
    p = k / n
    z2 = Z * Z
    denom = 1 + z2 / n
    centre = (p + z2 / (2 * n)) / denom
    half = Z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / denom
    lower = 0.0 if k == 0 else max(0.0, centre - half)
    upper = 1.0 if k == n else min(1.0, centre + half)
    return (lower, upper)


def newcombe_difference(k1: int, n1: int, k2: int, n2: int) -> tuple[float, float, float]:
    """Return (d, lower, upper): Newcombe 95 % interval of p1 - p2."""
    l1, u1 = wilson_interval(k1, n1)
    l2, u2 = wilson_interval(k2, n2)
    p1 = k1 / n1
    p2 = k2 / n2
    d = p1 - p2
    lower = max(-1.0, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2))
    upper = min(1.0, d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2))
    return (d, lower, upper)


def verdict(k1: int, n1: int, k2: int, n2: int) -> str:
    """Return 'X_BETTER', 'Y_BETTER' or 'NOT_ESTABLISHED'.

    The 5-point test uses the exact difference D; 'NOT_ESTABLISHED' means only
    that neither arm is shown better under the rule, not 'equal' or 'no difference'.
    """
    _, lower, upper = newcombe_difference(k1, n1, k2, n2)
    D = fractions.Fraction(k1, n1) - fractions.Fraction(k2, n2)
    if lower > 0.0 and D >= MIN_DIFF:
        return "X_BETTER"
    if upper < 0.0 and -D >= MIN_DIFF:
        return "Y_BETTER"
    return "NOT_ESTABLISHED"
