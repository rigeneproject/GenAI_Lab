"""Hidden acceptance tests for the module decision_rule.py.

Written from the specification alone; no implementation was seen.

Conventions
- Every test checks one behaviour that the specification states, and a comment in the
  test quotes the sentence or the acceptance example(s) of the specification it checks.
- A test with "example" in its name holds acceptance examples of the specification and
  nothing else; examples that instantiate the same stated clause may share one test. All
  26 acceptance examples are present, each under its number.
- The other tests check a sentence of the specification directly (constants, signatures,
  stated properties) or apply it to inputs that are not among the acceptance examples. The
  latter are marked "Not an acceptance example", and the comment gives the arithmetic that
  fixes the expected result.
- "within 1e-6" and "within 1e-12" are applied as absolute bounds on each component.
"""

import inspect
from fractions import Fraction

import pytest

import decision_rule


# ---------------------------------------------------------------------------------------
# Module constants and signatures
# ---------------------------------------------------------------------------------------


def test_module_constants_z_and_min_diff_have_the_stated_values():
    # Specification, wilson_interval: "Module constants: Z = 1.959963984540054 and
    # MIN_DIFF = fractions.Fraction(5, 100)"
    assert decision_rule.Z == 1.959963984540054
    assert isinstance(decision_rule.MIN_DIFF, Fraction)
    assert decision_rule.MIN_DIFF == Fraction(5, 100)


def test_no_function_has_a_parameter_beyond_the_counts():
    # Specification, wilson_interval, said of Z and MIN_DIFF: "neither is a parameter of
    # any function."
    # Specification, purpose: "The interval method, the constant z, the 5-point threshold
    # and the boundary arithmetic are fixed in code with no parameter"
    # Signatures given by the specification:
    #   "def wilson_interval(k: int, n: int) -> tuple[float, float]"
    #   "def newcombe_difference(k1: int, n1: int, k2: int, n2: int)
    #    -> tuple[float, float, float]"
    #   "def verdict(k1: int, n1: int, k2: int, n2: int) -> str"
    # So each function takes its two or four counts and no other parameter of any kind.
    plain = (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
    expected_counts = (
        (decision_rule.wilson_interval, 2),
        (decision_rule.newcombe_difference, 4),
        (decision_rule.verdict, 4),
    )
    for function, count in expected_counts:
        parameters = list(inspect.signature(function).parameters.values())
        assert len(parameters) == count
        assert all(parameter.kind in plain for parameter in parameters)


# ---------------------------------------------------------------------------------------
# wilson_interval
# ---------------------------------------------------------------------------------------


def test_wilson_example_1_zero_successes_lower_is_exactly_zero():
    # Specification: "If k == 0, lower is the literal 0.0"
    # Acceptance example 1: wilson_interval(0, 10) ->
    # "(0.0, 0.277533) within 1e-6; lower == 0.0 exactly"
    lower, upper = decision_rule.wilson_interval(0, 10)
    assert lower == 0.0
    assert abs(upper - 0.277533) <= 1e-6


def test_wilson_examples_2_4_5_interior_counts():
    # Specification: "Computation: p = k/n, centre = (p + Z^2/(2n)) / (1 + Z^2/n),
    # half = Z*sqrt(p(1-p)/n + Z^2/(4n^2)) / (1 + Z^2/n)." with
    # "otherwise lower = max(0.0, centre - half)" and
    # "otherwise upper = min(1.0, centre + half)".
    # Acceptance example 2: wilson_interval(5, 10) -> "(0.236593, 0.763407) within 1e-6"
    lower, upper = decision_rule.wilson_interval(5, 10)
    assert abs(lower - 0.236593) <= 1e-6
    assert abs(upper - 0.763407) <= 1e-6
    # Acceptance example 4: wilson_interval(20, 100) -> "(0.133367, 0.288829) within 1e-6"
    lower, upper = decision_rule.wilson_interval(20, 100)
    assert abs(lower - 0.133367) <= 1e-6
    assert abs(upper - 0.288829) <= 1e-6
    # Acceptance example 5: wilson_interval(30, 40) -> "(0.598060, 0.858129) within 1e-6"
    lower, upper = decision_rule.wilson_interval(30, 40)
    assert abs(lower - 0.598060) <= 1e-6
    assert abs(upper - 0.858129) <= 1e-6


def test_wilson_example_3_all_successes_upper_is_exactly_one():
    # Specification: "If k == n, upper is the literal 1.0"
    # Acceptance example 3: wilson_interval(10, 10) ->
    # "(0.722467, 1.0) within 1e-6; upper == 1.0 exactly"
    lower, upper = decision_rule.wilson_interval(10, 10)
    assert abs(lower - 0.722467) <= 1e-6
    assert upper == 1.0


def test_wilson_degenerate_ends_are_literal_at_every_n_up_to_200():
    # Not an acceptance example. Specification: "If k == 0, lower is the literal 0.0" and
    # "If k == n, upper is the literal 1.0". Neither sentence depends on n, and
    # "ValueError if n < 1" makes n = 1 the smallest valid number of trials.
    for n in range(1, 201):
        lower, _ = decision_rule.wilson_interval(0, n)
        assert lower == 0.0
        _, upper = decision_rule.wilson_interval(n, n)
        assert upper == 1.0


def test_wilson_properties_hold_for_every_k_at_every_n_up_to_60():
    # Specification: "Properties: for 0 < k < n, 0 < lower < k/n < upper < 1;
    # wilson_interval(n - k, n) == (1 - upper, 1 - lower) of wilson_interval(k, n)
    # within 1e-12."
    for n in range(1, 61):
        for k in range(0, n + 1):
            lower, upper = decision_rule.wilson_interval(k, n)
            if 0 < k < n:
                assert 0 < lower < k / n < upper < 1
            mirrored_lower, mirrored_upper = decision_rule.wilson_interval(n - k, n)
            assert abs(mirrored_lower - (1 - upper)) <= 1e-12
            assert abs(mirrored_upper - (1 - lower)) <= 1e-12


def test_wilson_example_19_zero_trials_raises_value_error():
    # Specification: "ValueError if n < 1"
    # Acceptance example 19: wilson_interval(0, 0) -> "ValueError"
    with pytest.raises(ValueError):
        decision_rule.wilson_interval(0, 0)


def test_wilson_examples_20_21_k_outside_0_to_n_raises_value_error():
    # Specification: "ValueError if k < 0 or k > n"
    # Acceptance example 20: wilson_interval(11, 10) -> "ValueError"
    with pytest.raises(ValueError):
        decision_rule.wilson_interval(11, 10)
    # Acceptance example 21: wilson_interval(-1, 10) -> "ValueError"
    with pytest.raises(ValueError):
        decision_rule.wilson_interval(-1, 10)


def test_wilson_examples_22_23_bool_or_float_k_raises_type_error():
    # Specification: "TypeError if k is not an int or is a bool"
    # Acceptance example 22: wilson_interval(True, 10) -> "TypeError"
    with pytest.raises(TypeError):
        decision_rule.wilson_interval(True, 10)
    # Acceptance example 23: wilson_interval(5.0, 10) -> "TypeError"
    with pytest.raises(TypeError):
        decision_rule.wilson_interval(5.0, 10)


def test_wilson_example_24_float_n_raises_type_error_before_value_check():
    # Specification: "TypeError if n is not an int or is a bool; ValueError if n < 1"
    # (in this order).
    # Acceptance example 24: wilson_interval(5, 0.0) ->
    # "TypeError (type checks precede value checks)"
    with pytest.raises(TypeError):
        decision_rule.wilson_interval(5, 0.0)


def test_wilson_type_check_of_n_precedes_value_check_of_k():
    # Not an acceptance example. Specification: "Validation, in this order: TypeError if k
    # is not an int or is a bool; TypeError if n is not an int or is a bool; ValueError if
    # n < 1; ValueError if k < 0 or k > n."
    # k = -1 passes the first check (it is an int and not a bool). n = 10.0 fails the
    # second check, which comes before the fourth check that k = -1 would fail. The first
    # failing check is therefore a TypeError, not a ValueError.
    with pytest.raises(TypeError):
        decision_rule.wilson_interval(-1, 10.0)


# ---------------------------------------------------------------------------------------
# newcombe_difference
# ---------------------------------------------------------------------------------------


def test_newcombe_examples_6_7_equal_group_sizes():
    # Specification: "lower = max(-1.0, d - sqrt((p1 - l1)^2 + (u2 - p2)^2)),
    # upper = min(1.0, d + sqrt((u1 - p1)^2 + (p2 - l2)^2)). Returns (d, lower, upper)."
    # Acceptance example 6: newcombe_difference(10, 10, 0, 10) ->
    # "(1.0, 0.607509, 1.0) within 1e-6"
    d, lower, upper = decision_rule.newcombe_difference(10, 10, 0, 10)
    assert abs(d - 1.0) <= 1e-6
    assert abs(lower - 0.607509) <= 1e-6
    assert abs(upper - 1.0) <= 1e-6
    # Acceptance example 7: newcombe_difference(5, 10, 5, 10) ->
    # "(0.0, -0.372514, 0.372514) within 1e-6"
    d, lower, upper = decision_rule.newcombe_difference(5, 10, 5, 10)
    assert abs(d - 0.0) <= 1e-6
    assert abs(lower - (-0.372514)) <= 1e-6
    assert abs(upper - 0.372514) <= 1e-6


def test_newcombe_examples_8_9_unequal_group_sizes_both_arm_orders():
    # Specification: "lower = max(-1.0, d - sqrt((p1 - l1)^2 + (u2 - p2)^2)),
    # upper = min(1.0, d + sqrt((u1 - p1)^2 + (p2 - l2)^2)). Returns (d, lower, upper)."
    # Acceptance example 8: newcombe_difference(30, 40, 20, 100) ->
    # "(0.55, 0.3739992, 0.6770110) within 1e-6 (unequal group sizes)"
    d, lower, upper = decision_rule.newcombe_difference(30, 40, 20, 100)
    assert abs(d - 0.55) <= 1e-6
    assert abs(lower - 0.3739992) <= 1e-6
    assert abs(upper - 0.6770110) <= 1e-6
    # Acceptance example 9: newcombe_difference(20, 100, 30, 40) ->
    # "(-0.55, -0.6770110, -0.3739992) within 1e-6"
    d, lower, upper = decision_rule.newcombe_difference(20, 100, 30, 40)
    assert abs(d - (-0.55)) <= 1e-6
    assert abs(lower - (-0.6770110)) <= 1e-6
    assert abs(upper - (-0.3739992)) <= 1e-6


def test_newcombe_properties_hold_for_every_pair_of_arms_on_a_grid():
    # Specification: "Properties: lower <= d <= upper; swapping the arms gives
    # (-d, -upper, -lower) within 1e-12."
    # Grid: every valid pair of arms with group sizes 1, 2, 3, 5, 10 and 40.
    sizes = (1, 2, 3, 5, 10, 40)
    for n1 in sizes:
        for n2 in sizes:
            for k1 in range(0, n1 + 1):
                for k2 in range(0, n2 + 1):
                    d, lower, upper = decision_rule.newcombe_difference(k1, n1, k2, n2)
                    assert lower <= d <= upper
                    swapped = decision_rule.newcombe_difference(k2, n2, k1, n1)
                    swapped_d, swapped_lower, swapped_upper = swapped
                    assert abs(swapped_d - (-d)) <= 1e-12
                    assert abs(swapped_lower - (-upper)) <= 1e-12
                    assert abs(swapped_upper - (-lower)) <= 1e-12


def test_newcombe_example_25_arm_1_is_validated_before_arm_2():
    # Specification: "Validation: arm 1 is validated completely by the rules of
    # wilson_interval(k1, n1) before arm 2 is validated by the rules of
    # wilson_interval(k2, n2); the first failing check raises."
    # Acceptance example 25: newcombe_difference(11, 10, 5.0, 10) ->
    # "ValueError (arm 1 is validated before arm 2)"
    with pytest.raises(ValueError):
        decision_rule.newcombe_difference(11, 10, 5.0, 10)


def test_newcombe_zero_trials_in_either_arm_raises_value_error():
    # Not an acceptance example. Specification: "arm 1 is validated completely by the
    # rules of wilson_interval(k1, n1) before arm 2 is validated by the rules of
    # wilson_interval(k2, n2)", and those rules include "ValueError if n < 1".
    # One arm is (0, 0), for which acceptance example 19 gives wilson_interval(0, 0) ->
    # "ValueError"; the other arm, (5, 10), is valid.
    with pytest.raises(ValueError):
        decision_rule.newcombe_difference(0, 0, 5, 10)
    with pytest.raises(ValueError):
        decision_rule.newcombe_difference(5, 10, 0, 0)


# ---------------------------------------------------------------------------------------
# verdict
# ---------------------------------------------------------------------------------------


def test_verdict_examples_10_12_x_better():
    # Specification: "Returns 'X_BETTER' if lower > 0.0 and D >= MIN_DIFF"
    # Acceptance example 10: verdict(30, 40, 20, 100) -> "'X_BETTER'"
    assert decision_rule.verdict(30, 40, 20, 100) == "X_BETTER"
    # Acceptance example 12: verdict(600, 1000, 500, 1000) -> "'X_BETTER'"
    assert decision_rule.verdict(600, 1000, 500, 1000) == "X_BETTER"


def test_verdict_examples_11_16_y_better():
    # Specification: "returns 'Y_BETTER' if upper < 0.0 and -D >= MIN_DIFF"
    # Acceptance example 11: verdict(20, 100, 30, 40) -> "'Y_BETTER'"
    assert decision_rule.verdict(20, 100, 30, 40) == "Y_BETTER"
    # Acceptance example 16: verdict(0, 10, 10, 10) -> "'Y_BETTER'"
    assert decision_rule.verdict(0, 10, 10, 10) == "Y_BETTER"


def test_verdict_example_13_two_points_is_not_established():
    # Acceptance example 13: verdict(520000, 1000000, 500000, 1000000) ->
    # "'NOT_ESTABLISHED' (interval excludes zero but the difference is 2 points)"
    assert decision_rule.verdict(520000, 1000000, 500000, 1000000) == "NOT_ESTABLISHED"


def test_verdict_example_14_exactly_five_points_is_x_better():
    # Specification: "The 5-point condition is tested on the exact observed difference D,
    # not on the interval bound; an observed difference of exactly 5 points satisfies it."
    # Acceptance example 14: verdict(150000, 1000000, 100000, 1000000) ->
    # "'X_BETTER' (difference exactly 5 points; a float test 0.15 - 0.1 >= 0.05 gives
    # False, and the alternative interval-above-5-points reading gives 'NOT_ESTABLISHED'
    # because the lower bound is about 0.0491)"
    assert decision_rule.verdict(150000, 1000000, 100000, 1000000) == "X_BETTER"


def test_verdict_example_15_five_points_but_interval_contains_zero():
    # Acceptance example 15: verdict(15, 100, 10, 100) ->
    # "'NOT_ESTABLISHED' (difference 5 points but the interval contains zero)"
    assert decision_rule.verdict(15, 100, 10, 100) == "NOT_ESTABLISHED"


def test_verdict_examples_17_18_not_established():
    # Specification: "otherwise returns 'NOT_ESTABLISHED'."
    # Acceptance example 17: verdict(5, 10, 5, 10) -> "'NOT_ESTABLISHED'"
    assert decision_rule.verdict(5, 10, 5, 10) == "NOT_ESTABLISHED"
    # Acceptance example 18: verdict(5, 10, 6, 10) -> "'NOT_ESTABLISHED'"
    assert decision_rule.verdict(5, 10, 6, 10) == "NOT_ESTABLISHED"


def test_verdict_exactly_five_points_in_favour_of_y_is_y_better():
    # Not an acceptance example. Specification: "returns 'Y_BETTER' if upper < 0.0 and
    # -D >= MIN_DIFF" and "an observed difference of exactly 5 points satisfies it."
    # These are the counts of acceptance example 14 with the arms swapped.
    # -D = 150000/1000000 - 100000/1000000 = 5/100 exactly, which equals MIN_DIFF.
    # By "swapping the arms gives (-d, -upper, -lower)", the upper bound is minus the
    # lower bound of example 14 ("about 0.0491"), so it is below zero.
    assert decision_rule.verdict(100000, 1000000, 150000, 1000000) == "Y_BETTER"


def test_verdict_two_points_in_favour_of_y_is_not_established():
    # Not an acceptance example. Specification: "returns 'Y_BETTER' if upper < 0.0 and
    # -D >= MIN_DIFF; otherwise returns 'NOT_ESTABLISHED'."
    # These are the counts of acceptance example 13 ("interval excludes zero but the
    # difference is 2 points") with the arms swapped.
    # -D = 520000/1000000 - 500000/1000000 = 2/100, below MIN_DIFF: not 'Y_BETTER'.
    # D is negative, so D >= MIN_DIFF is false: not 'X_BETTER'.
    assert decision_rule.verdict(500000, 1000000, 520000, 1000000) == "NOT_ESTABLISHED"


def test_verdict_exactly_five_points_with_unequal_group_sizes():
    # Not an acceptance example. Specification: "D = Fraction(k1, n1) - Fraction(k2, n2),
    # computed exactly." and "an observed difference of exactly 5 points satisfies it."
    # D = 1000/9000 - 1100/18000 = 1/9 - 11/180 = 20/180 - 11/180 = 9/180 = 5/100 exactly,
    # which equals MIN_DIFF. By the formulas of the specification the interval of the
    # difference is about (0.0427, 0.0575); it excludes zero by a wide margin.
    # (The same difference evaluated in floats is 0.049999999999999996.)
    assert decision_rule.verdict(1000, 9000, 1100, 18000) == "X_BETTER"
    # The same counts with the arms swapped: -D = 5/100 exactly and the interval is about
    # (-0.0575, -0.0427), so the verdict is 'Y_BETTER'.
    assert decision_rule.verdict(1100, 18000, 1000, 9000) == "Y_BETTER"


def test_verdict_just_below_five_points_is_not_established():
    # Not an acceptance example. Specification: "D = Fraction(k1, n1) - Fraction(k2, n2),
    # computed exactly. Returns 'X_BETTER' if lower > 0.0 and D >= MIN_DIFF; returns
    # 'Y_BETTER' if upper < 0.0 and -D >= MIN_DIFF; otherwise returns 'NOT_ESTABLISHED'.
    # The 5-point condition is tested on the exact observed difference D"
    # D = 54999999999999999/10**17 - 5*10**16/10**17 = 4999999999999999/10**17.
    # MIN_DIFF = 5/100 = 5000000000000000/10**17, so D is below MIN_DIFF by 1/10**17:
    # not 'X_BETTER'. -D is negative: not 'Y_BETTER'.
    # (The same difference evaluated in floats is 0.050000000000000044.)
    big = 10**17
    assert decision_rule.verdict(54999999999999999, big, 5 * 10**16, big) == "NOT_ESTABLISHED"
    # The same counts with the arms swapped: -D is below MIN_DIFF by 1/10**17, so it is
    # not 'Y_BETTER'; D is negative, so it is not 'X_BETTER'.
    assert decision_rule.verdict(5 * 10**16, big, 54999999999999999, big) == "NOT_ESTABLISHED"


def test_verdict_example_26_bool_n_raises_type_error():
    # Specification: "Validates exactly as newcombe_difference(k1, n1, k2, n2) and raises
    # what it raises." with "TypeError if n is not an int or is a bool".
    # Acceptance example 26: verdict(5, 10, 5, True) -> "TypeError"
    with pytest.raises(TypeError):
        decision_rule.verdict(5, 10, 5, True)


def test_verdict_raises_the_value_error_that_newcombe_difference_raises():
    # Not an acceptance example. Specification: "Validates exactly as
    # newcombe_difference(k1, n1, k2, n2) and raises what it raises."
    # Acceptance example 25 gives newcombe_difference(11, 10, 5.0, 10) ->
    # "ValueError (arm 1 is validated before arm 2)". Called with the same arguments,
    # verdict raises what newcombe_difference raises: a ValueError.
    with pytest.raises(ValueError):
        decision_rule.verdict(11, 10, 5.0, 10)
    # One arm with zero trials: newcombe_difference validates each arm by the rules of
    # wilson_interval, which include "ValueError if n < 1" (acceptance example 19:
    # wilson_interval(0, 0) -> "ValueError"), so verdict raises a ValueError as well.
    with pytest.raises(ValueError):
        decision_rule.verdict(0, 0, 5, 10)
    with pytest.raises(ValueError):
        decision_rule.verdict(5, 10, 0, 0)
