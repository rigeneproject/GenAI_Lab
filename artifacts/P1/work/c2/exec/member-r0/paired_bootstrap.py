"""Paired bootstrap interval and comparison label (METHOD 6.1)."""
from __future__ import annotations

import math
import random
from fractions import Fraction

RESAMPLES = 2000


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _is_int(x) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def _validate_scores(scores_x, scores_y) -> list:
    if set(scores_x.keys()) != set(scores_y.keys()):
        raise ValueError("key sets differ")
    if not scores_x:
        raise ValueError("no tasks")
    tasks = sorted(scores_x.keys())
    for t in tasks:
        for arm in (scores_x, scores_y):
            runs = arm[t]
            if len(runs) == 0:
                raise ValueError("empty run list")
            for s in runs:
                if not _is_num(s):
                    raise ValueError("score is not an int or float")
                if math.isnan(s) or s < 0 or s > 1:
                    raise ValueError("score outside [0, 1]")
    return tasks


def task_differences(scores_x, scores_y) -> list:
    tasks = _validate_scores(scores_x, scores_y)
    out = []
    for t in tasks:
        mx = math.fsum(scores_x[t]) / len(scores_x[t])
        my = math.fsum(scores_y[t]) / len(scores_y[t])
        out.append(mx - my)
    return out


def observed_difference(scores_x, scores_y) -> Fraction:
    tasks = _validate_scores(scores_x, scores_y)
    total = Fraction(0)
    for t in tasks:
        mx = sum((Fraction(s) for s in scores_x[t]), Fraction(0)) / len(scores_x[t])
        my = sum((Fraction(s) for s in scores_y[t]), Fraction(0)) / len(scores_y[t])
        total += mx - my
    return total / len(tasks)


def _check_resample_args(diffs, seed, resamples) -> None:
    for d in diffs:
        if not _is_num(d):
            raise TypeError("difference is not an int or float")
    if not _is_int(seed):
        raise TypeError("seed is not an int")
    if not _is_int(resamples):
        raise TypeError("resamples is not an int")
    if len(diffs) == 0:
        raise ValueError("diffs is empty")
    for d in diffs:
        if math.isnan(d) or math.isinf(d):
            raise ValueError("difference is NaN or infinite")
    if resamples < 1:
        raise ValueError("resamples < 1")


def resample_means(diffs, seed, resamples) -> list:
    _check_resample_args(diffs, seed, resamples)
    n = len(diffs)
    rng = random.Random(seed)
    means = []
    for _ in range(resamples):
        idx = [rng.randrange(n) for _ in range(n)]
        means.append(math.fsum(diffs[i] for i in idx) / n)
    return means


def _quantile(m, p):
    b = len(m)
    h = (b - 1) * p
    k = math.floor(h)
    if k >= b - 1:
        return m[b - 1]
    return m[k] + (h - k) * (m[k + 1] - m[k])


def percentile_interval(means) -> tuple:
    if len(means) == 0:
        raise ValueError("means is empty")
    for x in means:
        if math.isnan(x):
            raise ValueError("means holds a NaN")
    m = sorted(means)
    return (_quantile(m, 0.025), _quantile(m, 0.975))


def bootstrap_interval(diffs, seed) -> tuple:
    _check_resample_args(diffs, seed, RESAMPLES)
    if all(d == diffs[0] for d in diffs):
        return (float(diffs[0]), float(diffs[0]))
    return percentile_interval(resample_means(diffs, seed, RESAMPLES))


def compare(scores_x, scores_y, seed) -> dict:
    diffs = task_differences(scores_x, scores_y)
    observed_exact = observed_difference(scores_x, scores_y)
    lower, upper = bootstrap_interval(diffs, seed)
    if lower == upper:
        label = "deterministic"
    elif upper < 0:
        label = "harm"
    elif lower > 0 and observed_exact >= Fraction(1, 20):
        label = "admit"
    elif lower > 0:
        label = "below_threshold"
    else:
        label = "interval_includes_zero"
    return {
        "observed": float(observed_exact),
        "observed_exact": observed_exact,
        "lower": lower,
        "upper": upper,
        "label": label,
    }


def meets_rule_against_both(scores_d, scores_b, scores_c, seed) -> bool:
    return (
        compare(scores_d, scores_b, seed)["label"] == "admit"
        and compare(scores_d, scores_c, seed)["label"] == "admit"
    )


def degenerate_level(solve_rates) -> str:
    if len(solve_rates) == 0:
        raise ValueError("solve_rates is empty")
    for r in solve_rates:
        if not _is_num(r):
            raise ValueError("rate is not an int or float")
        if math.isnan(r) or r < 0 or r > 1:
            raise ValueError("rate outside [0, 1]")
    if all(r < 0.05 for r in solve_rates):
        return "floor"
    if all(r > 0.95 for r in solve_rates):
        return "ceiling"
    return "informative"
