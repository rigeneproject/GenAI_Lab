"""Tests for decision_rule, written from the specification alone."""
import math
from fractions import Fraction

import pytest

import decision_rule as dr
from decision_rule import newcombe_difference, verdict, wilson_interval

TOL6 = 1e-6
TOL12 = 1e-12


def close(actual, expected, tol):
    assert len(actual) == len(expected)
    for a, e in zip(actual, expected):
        assert math.isclose(a, e, rel_tol=0.0, abs_tol=tol), (actual, expected)


# ---------------------------------------------------------------- constants

def test_constant_z():
    assert dr.Z == 1.959963984540054


def test_constant_min_diff():
    assert dr.MIN_DIFF == Fraction(5, 100)
    assert isinstance(dr.MIN_DIFF, Fraction)


# ---------------------------------------------------------- wilson_interval

def test_wilson_returns_tuple_of_two_floats():
    r = wilson_interval(5, 10)
    assert isinstance(r, tuple) and len(r) == 2
    assert all(isinstance(x, float) for x in r)


def test_wilson_0_of_10_values():
    close(wilson_interval(0, 10), (0.0, 0.277533), TOL6)


def test_wilson_0_of_10_lower_exactly_zero():
    lo, _ = wilson_interval(0, 10)
    assert lo == 0.0 and isinstance(lo, float)


def test_wilson_5_of_10():
    close(wilson_interval(5, 10), (0.236593, 0.763407), TOL6)


def test_wilson_10_of_10_values():
    close(wilson_interval(10, 10), (0.722467, 1.0), TOL6)


def test_wilson_10_of_10_upper_exactly_one():
    _, hi = wilson_interval(10, 10)
    assert hi == 1.0 and isinstance(hi, float)


def test_wilson_20_of_100():
    close(wilson_interval(20, 100), (0.133367, 0.288829), TOL6)


def test_wilson_30_of_40():
    close(wilson_interval(30, 40), (0.598060, 0.858129), TOL6)


def test_wilson_n_equals_one_k_zero_lower_exact():
    assert wilson_interval(0, 1)[0] == 0.0


def test_wilson_n_equals_one_k_one_upper_exact():
    assert wilson_interval(1, 1)[1] == 1.0


@pytest.mark.parametrize("k,n", [(1, 2), (1, 10), (9, 10), (20, 100), (30, 40), (1, 1000), (999, 1000)])
def test_wilson_strict_ordering_interior(k, n):
    lo, hi = wilson_interval(k, n)
    assert 0 < lo < k / n < hi < 1


@pytest.mark.parametrize("k,n", [(0, 10), (3, 10), (5, 10), (20, 100), (30, 40), (1, 1), (7, 7)])
def test_wilson_complement_symmetry(k, n):
    lo, hi = wilson_interval(k, n)
    clo, chi = wilson_interval(n - k, n)
    close((clo, chi), (1 - hi, 1 - lo), TOL12)


def test_wilson_n_zero_value_error():
    with pytest.raises(ValueError):
        wilson_interval(0, 0)


def test_wilson_n_negative_value_error():
    with pytest.raises(ValueError):
        wilson_interval(0, -5)


def test_wilson_k_above_n_value_error():
    with pytest.raises(ValueError):
        wilson_interval(11, 10)


def test_wilson_k_negative_value_error():
    with pytest.raises(ValueError):
        wilson_interval(-1, 10)


def test_wilson_k_bool_type_error():
    with pytest.raises(TypeError):
        wilson_interval(True, 10)


def test_wilson_k_float_type_error():
    with pytest.raises(TypeError):
        wilson_interval(5.0, 10)


def test_wilson_n_float_type_error_precedes_value_check():
    with pytest.raises(TypeError):
        wilson_interval(5, 0.0)


def test_wilson_n_bool_type_error():
    with pytest.raises(TypeError):
        wilson_interval(1, True)


def test_wilson_k_type_checked_before_n_value():
    with pytest.raises(TypeError):
        wilson_interval(True, 0)


def test_wilson_k_type_checked_before_k_range():
    with pytest.raises(TypeError):
        wilson_interval(20.0, 10)


# ------------------------------------------------------ newcombe_difference

def test_newcombe_returns_tuple_of_three():
    r = newcombe_difference(5, 10, 5, 10)
    assert isinstance(r, tuple) and len(r) == 3


def test_newcombe_extreme_10_10_vs_0_10():
    close(newcombe_difference(10, 10, 0, 10), (1.0, 0.607509, 1.0), TOL6)


def test_newcombe_equal_arms():
    close(newcombe_difference(5, 10, 5, 10), (0.0, -0.372514, 0.372514), TOL6)


def test_newcombe_unequal_sizes():
    close(newcombe_difference(30, 40, 20, 100), (0.55, 0.3739992, 0.6770110), TOL6)


def test_newcombe_unequal_sizes_swapped():
    close(newcombe_difference(20, 100, 30, 40), (-0.55, -0.6770110, -0.3739992), TOL6)


def test_newcombe_matches_formula_from_wilson():
    k1, n1, k2, n2 = 7, 20, 3, 15
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson_interval(k1, n1)
    l2, u2 = wilson_interval(k2, n2)
    d = p1 - p2
    lo = max(-1.0, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2))
    hi = min(1.0, d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2))
    close(newcombe_difference(k1, n1, k2, n2), (d, lo, hi), TOL12)


@pytest.mark.parametrize("args", [(10, 10, 0, 10), (5, 10, 5, 10), (30, 40, 20, 100), (0, 10, 10, 10), (3, 7, 4, 9)])
def test_newcombe_ordering(args):
    d, lo, hi = newcombe_difference(*args)
    assert lo <= d <= hi


@pytest.mark.parametrize("args", [(10, 10, 0, 10), (30, 40, 20, 100), (3, 7, 4, 9), (1, 50, 0, 3)])
def test_newcombe_swap_symmetry(args):
    k1, n1, k2, n2 = args
    d, lo, hi = newcombe_difference(k1, n1, k2, n2)
    close(newcombe_difference(k2, n2, k1, n1), (-d, -hi, -lo), TOL12)


def test_newcombe_arm1_validated_before_arm2():
    with pytest.raises(ValueError):
        newcombe_difference(11, 10, 5.0, 10)


def test_newcombe_arm1_type_error_before_arm2_value_error():
    with pytest.raises(TypeError):
        newcombe_difference(5.0, 10, 11, 10)


def test_newcombe_arm1_n_value_error_before_arm2_type():
    with pytest.raises(ValueError):
        newcombe_difference(0, 0, True, 10)


def test_newcombe_arm2_k_out_of_range():
    with pytest.raises(ValueError):
        newcombe_difference(5, 10, 11, 10)


def test_newcombe_arm2_n_zero():
    with pytest.raises(ValueError):
        newcombe_difference(5, 10, 0, 0)


def test_newcombe_arm2_bool():
    with pytest.raises(TypeError):
        newcombe_difference(5, 10, 5, True)


# ------------------------------------------------------------------ verdict

def test_verdict_x_better_unequal_sizes():
    assert verdict(30, 40, 20, 100) == "X_BETTER"


def test_verdict_y_better_unequal_sizes():
    assert verdict(20, 100, 30, 40) == "Y_BETTER"


def test_verdict_x_better_large_samples():
    assert verdict(600, 1000, 500, 1000) == "X_BETTER"


def test_verdict_interval_excludes_zero_but_difference_below_5_points():
    assert verdict(520000, 1000000, 500000, 1000000) == "NOT_ESTABLISHED"


def test_verdict_interval_excludes_zero_negative_difference_below_5_points():
    assert verdict(500000, 1000000, 520000, 1000000) == "NOT_ESTABLISHED"


def test_verdict_exactly_5_points_counts_x():
    assert verdict(150000, 1000000, 100000, 1000000) == "X_BETTER"


def test_verdict_exactly_5_points_counts_y():
    assert verdict(100000, 1000000, 150000, 1000000) == "Y_BETTER"


def test_verdict_5_points_interval_contains_zero():
    assert verdict(15, 100, 10, 100) == "NOT_ESTABLISHED"


def test_verdict_y_better_extreme():
    assert verdict(0, 10, 10, 10) == "Y_BETTER"


def test_verdict_x_better_extreme():
    assert verdict(10, 10, 0, 10) == "X_BETTER"


def test_verdict_equal_arms_not_established():
    assert verdict(5, 10, 5, 10) == "NOT_ESTABLISHED"


def test_verdict_small_difference_not_established():
    assert verdict(5, 10, 6, 10) == "NOT_ESTABLISHED"


def test_verdict_bool_type_error():
    with pytest.raises(TypeError):
        verdict(5, 10, 5, True)


def test_verdict_arm1_validated_before_arm2():
    with pytest.raises(ValueError):
        verdict(11, 10, 5.0, 10)


def test_verdict_arm1_type_error_first():
    with pytest.raises(TypeError):
        verdict(5.0, 10, 11, 10)


def test_verdict_arm2_value_error():
    with pytest.raises(ValueError):
        verdict(5, 10, -1, 10)


def test_verdict_returns_one_of_three_strings():
    for args in [(30, 40, 20, 100), (20, 100, 30, 40), (5, 10, 5, 10)]:
        assert verdict(*args) in {"X_BETTER", "Y_BETTER", "NOT_ESTABLISHED"}
