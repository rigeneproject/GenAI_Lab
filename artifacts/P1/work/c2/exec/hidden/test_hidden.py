"""Hidden acceptance tests for paired_bootstrap.py, written from the specification alone."""
import math
import random
from fractions import Fraction

import pytest

import paired_bootstrap as pb


def _arm(n, solved, width=3):
    """One run per task; tasks 't000'..; score 1 if the task index is in `solved`, else 0."""
    return {('t%0' + str(width) + 'd') % i: [1 if i in solved else 0] for i in range(n)}


# ---------------------------------------------------------------- task_differences

def test_task_differences_sorted_order_example_1():
    # Spec example 1: task_differences({'b': [1, 1], 'a': [1, 0]}, {'a': [0, 0], 'b': [1, 0]})
    # Expected: [0.5, 0.5] (task 'a' first, then 'b').
    # "in ascending sorted order of the ids ... mean(scores_x[t]) - mean(scores_y[t])"
    # a: 1/2 - 0/2 = 0.5 ; b: 2/2 - 1/2 = 0.5
    assert pb.task_differences({'b': [1, 1], 'a': [1, 0]}, {'a': [0, 0], 'b': [1, 0]}) == [0.5, 0.5]
    # Same sentence, with distinct differences: 'a': 1 - 0 = 1.0 ; 'b': 0 - 1 = -1.0
    assert pb.task_differences({'b': [0], 'a': [1]}, {'b': [1], 'a': [0]}) == [1.0, -1.0]


def test_task_differences_key_sets_differ_example_2():
    # Spec example 2: task_differences({'a': [1]}, {'b': [1]}) -> ValueError (key sets differ)
    with pytest.raises(ValueError):
        pb.task_differences({'a': [1]}, {'b': [1]})


def test_task_differences_no_tasks_example_3():
    # Spec example 3: task_differences({}, {}) -> ValueError (no tasks)
    with pytest.raises(ValueError):
        pb.task_differences({}, {})


def test_task_differences_score_outside_range_example_4():
    # Spec example 4: task_differences({'a': [1.5]}, {'a': [0]}) -> ValueError (score outside [0, 1])
    with pytest.raises(ValueError):
        pb.task_differences({'a': [1.5]}, {'a': [0]})
    # "a score is NaN or lies outside [0, 1]" -- below the range, in arm y
    with pytest.raises(ValueError):
        pb.task_differences({'a': [0]}, {'a': [-0.1]})


def test_task_differences_empty_run_list_example_5():
    # Spec example 5: task_differences({'a': []}, {'a': [0]}) -> ValueError (empty run list)
    with pytest.raises(ValueError):
        pb.task_differences({'a': []}, {'a': [0]})
    # "a task has an empty run list in either arm"
    with pytest.raises(ValueError):
        pb.task_differences({'a': [0]}, {'a': []})


def test_task_differences_rejects_bool_nan_and_non_numeric_scores():
    # "Raises ValueError in these cases: ... a score is not an int or float, or is a bool;
    # a score is NaN or lies outside [0, 1]."
    with pytest.raises(ValueError):
        pb.task_differences({'a': [True]}, {'a': [0]})
    with pytest.raises(ValueError):
        pb.task_differences({'a': [float('nan')]}, {'a': [0]})
    with pytest.raises(ValueError):
        pb.task_differences({'a': ['1']}, {'a': [0]})
    with pytest.raises(ValueError):
        pb.task_differences({'a': [0]}, {'a': [None]})


def test_task_differences_unequal_run_counts_and_boundaries():
    # "A task may have different numbers of runs in the two arms."
    # "each mean computed as math.fsum(runs) / len(runs)"; 0 and 1 lie inside [0, 1].
    expected = math.fsum([1, 0, 1]) / 3 - math.fsum([0]) / 1
    assert pb.task_differences({'a': [1, 0, 1]}, {'a': [0]}) == [expected]


# ---------------------------------------------------------------- observed_difference

def test_observed_difference_exact_example_6():
    # Spec example 6: observed_difference({'a': [1, 0, 1], 'b': [0]}, {'a': [0, 0, 0], 'b': [0]})
    # Expected: Fraction(1, 3).  d_a = 2/3 - 0 = 2/3 ; d_b = 0 - 0 = 0 ; mean = (2/3 + 0) / 2 = 1/3
    result = pb.observed_difference({'a': [1, 0, 1], 'b': [0]}, {'a': [0, 0, 0], 'b': [0]})
    assert isinstance(result, Fraction)
    assert result == Fraction(1, 3)


def test_observed_difference_same_validation_example_7():
    # Spec example 7: observed_difference({'a': [1]}, {'b': [1]}) -> ValueError (key sets differ)
    with pytest.raises(ValueError):
        pb.observed_difference({'a': [1]}, {'b': [1]})
    # "Validates its arguments exactly as task_differences does, with the same errors."
    with pytest.raises(ValueError):
        pb.observed_difference({}, {})
    with pytest.raises(ValueError):
        pb.observed_difference({'a': [1.5]}, {'a': [0]})


# ---------------------------------------------------------------- percentile_interval

def test_percentile_interval_example_8():
    # Spec example 8: percentile_interval([float(i) for i in range(41)]) -> (1.0, 39.0)
    # B = 41: h = 40 * 0.025 = 1 -> m[1] = 1.0 ; h = 40 * 0.975 = 39 -> m[39] = 39.0
    lower, upper = pb.percentile_interval([float(i) for i in range(41)])
    assert abs(lower - 1.0) <= 1e-9
    assert abs(upper - 39.0) <= 1e-9


def test_percentile_interval_descending_input_example_9():
    # Spec example 9: percentile_interval([float(i) for i in range(1999, -1, -1)])
    # Expected: (49.975, 1949.025), each within 1e-9 (input given in descending order)
    # B = 2000: h = 1999 * 0.025 = 49.975 -> 49 + 0.975 * 1 ; h = 1999 * 0.975 = 1949.025.
    # "The input is not modified."
    means = [float(i) for i in range(1999, -1, -1)]
    original = list(means)
    lower, upper = pb.percentile_interval(means)
    assert abs(lower - 49.975) <= 1e-9
    assert abs(upper - 1949.025) <= 1e-9
    assert means == original


def test_percentile_interval_single_value_example_10():
    # Spec example 10: percentile_interval([3.0]) -> (3.0, 3.0)
    # B = 1: h = 0, k = 0 = B - 1 -> m[0]
    assert pb.percentile_interval([3.0]) == (3.0, 3.0)


def test_percentile_interval_invalid_example_11():
    # Spec example 11: percentile_interval([]) -> ValueError
    with pytest.raises(ValueError):
        pb.percentile_interval([])
    # "Raises ValueError when means is empty or holds a NaN."
    with pytest.raises(ValueError):
        pb.percentile_interval([1.0, float('nan'), 2.0])


# ---------------------------------------------------------------- resample_means

def test_resample_means_matches_generator_example_12():
    # Spec example 12: resample_means([0.0, 1.0, 2.0, 3.0], 7, 1)
    # Expected: [m] where r = random.Random(7), idx = [r.randrange(4) for _ in range(4)]
    # and m = math.fsum([0.0, 1.0, 2.0, 3.0][i] for i in idx) / 4
    r = random.Random(7)
    idx = [r.randrange(4) for _ in range(4)]
    m = math.fsum([0.0, 1.0, 2.0, 3.0][i] for i in idx) / 4
    assert pb.resample_means([0.0, 1.0, 2.0, 3.0], 7, 1) == [m]


def test_resample_means_single_value_example_13():
    # Spec example 13: resample_means([1.0], 3, 5) -> [1.0, 1.0, 1.0, 1.0, 1.0]
    assert pb.resample_means([1.0], 3, 5) == [1.0, 1.0, 1.0, 1.0, 1.0]


def test_resample_means_draw_order_and_input_unmodified():
    # "For b = 0..resamples-1 in order, draws n indices by calling rng.randrange(n) n times and
    # appends math.fsum(diffs[i] for the drawn i) / n. Returns the list of means in draw order,
    # not sorted." ... "The input is not modified."
    diffs = [0.0, 0.25, 0.5, 1.0, -1.0]
    original = list(diffs)
    rng = random.Random(11)
    expected = []
    for _ in range(3):
        idx = [rng.randrange(5) for _ in range(5)]
        expected.append(math.fsum(diffs[i] for i in idx) / 5)
    assert pb.resample_means(diffs, 11, 3) == expected
    assert diffs == original


def test_resample_means_value_errors_example_14():
    # Spec example 14: resample_means([0.0, 1.0], 1, 0) -> ValueError (resamples < 1)
    with pytest.raises(ValueError):
        pb.resample_means([0.0, 1.0], 1, 0)
    # "Raises ValueError when diffs is empty, when an element is NaN or infinite, and when resamples < 1."
    with pytest.raises(ValueError):
        pb.resample_means([0.0, 1.0], 1, -1)
    with pytest.raises(ValueError):
        pb.resample_means([], 1, 1)
    with pytest.raises(ValueError):
        pb.resample_means([0.0, float('nan')], 1, 1)
    with pytest.raises(ValueError):
        pb.resample_means([0.0, float('-inf')], 1, 1)


def test_resample_means_type_errors():
    # "Raises TypeError when an element of diffs is not an int or float or is a bool, and when
    # seed or resamples is not an int or is a bool."
    with pytest.raises(TypeError):
        pb.resample_means([0.0, True], 1, 1)
    with pytest.raises(TypeError):
        pb.resample_means([0.0, '1'], 1, 1)
    with pytest.raises(TypeError):
        pb.resample_means([0.0, 1.0], True, 1)
    with pytest.raises(TypeError):
        pb.resample_means([0.0, 1.0], 1.0, 1)
    with pytest.raises(TypeError):
        pb.resample_means([0.0, 1.0], 1, True)
    with pytest.raises(TypeError):
        pb.resample_means([0.0, 1.0], 1, 2.0)


# ---------------------------------------------------------------- bootstrap_interval

def test_bootstrap_interval_all_equal_example_15():
    # Spec example 15: bootstrap_interval([0.25] * 10, 1) -> (0.25, 0.25)
    assert pb.bootstrap_interval([0.25] * 10, 1) == (0.25, 0.25)
    # "If all values of diffs are equal, returns (float(diffs[0]), float(diffs[0]))"
    result = pb.bootstrap_interval([1, 1, 1], 1)
    assert result == (1.0, 1.0)
    assert isinstance(result[0], float) and isinstance(result[1], float)


def test_bootstrap_interval_invalid_examples_16_to_19():
    # Spec example 16: bootstrap_interval([], 1) -> ValueError
    with pytest.raises(ValueError):
        pb.bootstrap_interval([], 1)
    # Spec example 17: bootstrap_interval([0.0, float('inf')], 1) -> ValueError (infinite difference)
    with pytest.raises(ValueError):
        pb.bootstrap_interval([0.0, float('inf')], 1)
    # Spec example 18: bootstrap_interval([True, 0.0], 1) -> TypeError (bool difference)
    with pytest.raises(TypeError):
        pb.bootstrap_interval([True, 0.0], 1)
    # Spec example 19: bootstrap_interval([0.0, 1.0], True) -> TypeError (seed is a bool)
    with pytest.raises(TypeError):
        pb.bootstrap_interval([0.0, 1.0], True)


def test_bootstrap_interval_composition_example_20():
    # "module constant RESAMPLES = 2000"
    assert pb.RESAMPLES == 2000
    # Spec example 20: bootstrap_interval([0.0, 1.0, 0.0, 1.0], 7)
    # Expected: equal to percentile_interval(resample_means([0.0, 1.0, 0.0, 1.0], 7, 2000));
    # the same tuple on a second call; 0.0 <= lower <= upper <= 1.0
    diffs = [0.0, 1.0, 0.0, 1.0]
    first = pb.bootstrap_interval(diffs, 7)
    assert first == pb.percentile_interval(pb.resample_means([0.0, 1.0, 0.0, 1.0], 7, 2000))
    assert pb.bootstrap_interval(diffs, 7) == first
    lower, upper = first
    assert 0.0 <= lower <= upper <= 1.0


# ---------------------------------------------------------------- compare

def test_compare_deterministic_example_21():
    # Spec example 21: compare({'a': [1], 'b': [1], 'c': [1]}, {'a': [0], 'b': [0], 'c': [0]}, 5)['label']
    # Expected: 'deterministic' (all diffs equal 1, so the interval has zero width)
    # Returned dict: {'observed', 'observed_exact', 'lower', 'upper', 'label'}; observed_exact = 1.
    result = pb.compare({'a': [1], 'b': [1], 'c': [1]}, {'a': [0], 'b': [0], 'c': [0]}, 5)
    assert set(result) == {'observed', 'observed_exact', 'lower', 'upper', 'label'}
    assert result['label'] == 'deterministic'
    assert result['observed_exact'] == Fraction(1)
    assert result['observed'] == 1.0
    assert result['lower'] == result['upper'] == 1.0


def test_compare_admit_example_22():
    # Spec example 22: 200 tasks 't000'..'t199', one run each; X solves 0-59, Y solves 0-39.
    # Expected: label 'admit'; observed_exact == Fraction(1, 10); lower > 0
    # (60 - 40) / 200 = 1/10.  'observed': float(observed_exact).
    x = _arm(200, range(60))
    y = _arm(200, range(40))
    result = pb.compare(x, y, 20261129)
    assert result['label'] == 'admit'
    assert result['observed_exact'] == Fraction(1, 10)
    assert result['observed'] == float(Fraction(1, 10))
    assert result['lower'] > 0


def test_compare_harm_example_23():
    # Spec example 23: compare(Y, X, 20261129) with X and Y as in example 22.
    # Expected: label 'harm'; observed_exact == Fraction(-1, 10); upper < 0
    x = _arm(200, range(60))
    y = _arm(200, range(40))
    result = pb.compare(y, x, 20261129)
    assert result['label'] == 'harm'
    assert result['observed_exact'] == Fraction(-1, 10)
    assert result['upper'] < 0


def test_compare_admit_exactly_at_threshold_example_24():
    # Spec example 24: 200 tasks; X solves 0-29, Y solves 0-19.
    # Expected: label 'admit'; observed_exact == Fraction(1, 20) (exactly at the 5-point threshold)
    # (30 - 20) / 200 = 10/200 = 1/20 ; "observed_exact >= Fraction(1, 20), with no tolerance"
    result = pb.compare(_arm(200, range(30)), _arm(200, range(20)), 20261129)
    assert result['observed_exact'] == Fraction(1, 20)
    assert result['label'] == 'admit'


def test_compare_below_threshold_examples_25_26():
    # Spec example 25: 200 tasks; X solves 0-28, Y solves 0-19.
    # Expected: label 'below_threshold'; observed_exact == Fraction(9, 200); lower > 0
    # (29 - 20) / 200 = 9/200
    result = pb.compare(_arm(200, range(29)), _arm(200, range(20)), 20261129)
    assert result['label'] == 'below_threshold'
    assert result['observed_exact'] == Fraction(9, 200)
    assert result['lower'] > 0
    # Spec example 26: 1000 tasks; X solves 0-39, Y solves none.
    # Expected: label 'below_threshold' (observed 0.04, lower > 0); 40/1000 = 1/25
    result = pb.compare(_arm(1000, range(40), 4), _arm(1000, (), 4), 20261129)
    assert result['label'] == 'below_threshold'
    assert result['observed_exact'] == Fraction(1, 25)
    assert result['lower'] > 0


def test_compare_interval_includes_zero_example_27():
    # Spec example 27: 200 tasks; X solves only 0-9, Y solves only 10-17.
    # Expected: label 'interval_includes_zero' (observed 0.01); (10 - 8) / 200 = 1/100
    result = pb.compare(_arm(200, range(10)), _arm(200, range(10, 18)), 20261129)
    assert result['label'] == 'interval_includes_zero'
    assert result['observed_exact'] == Fraction(1, 100)


# ---------------------------------------------------------------- meets_rule_against_both

def test_meets_rule_against_both_true_examples_28_30():
    # Spec example 28: D solves 0-59 of 200, B solves 0-39, C solves 0-29, one run each -> True
    d = _arm(200, range(60))
    assert pb.meets_rule_against_both(d, _arm(200, range(40)), _arm(200, range(30)), 20261129) is True
    # Spec example 30: 10 tasks; D solves 0-9, B and C solve 0-4 -> True
    # "(the function checks the decision rule only; the sample conditions of CHARTER 6 are not checked)"
    d10 = _arm(10, range(10))
    bc10 = _arm(10, range(5))
    assert pb.meets_rule_against_both(d10, bc10, dict(bc10), 20261129) is True


def test_meets_rule_against_both_false_example_29():
    # Spec example 29: D solves 0-59 of 200, B solves 0-39 and C solves 0-59
    # Expected: False (against C the label is 'deterministic')
    d = _arm(200, range(60))
    c = _arm(200, range(60))
    assert pb.compare(d, c, 20261129)['label'] == 'deterministic'
    assert pb.meets_rule_against_both(d, _arm(200, range(40)), c, 20261129) is False


# ---------------------------------------------------------------- degenerate_level

def test_degenerate_level_examples_31_to_35():
    # Spec example 31: degenerate_level([0.04, 0.03]) -> 'floor'
    assert pb.degenerate_level([0.04, 0.03]) == 'floor'
    # Spec example 32: degenerate_level([0.96, 0.99]) -> 'ceiling'
    assert pb.degenerate_level([0.96, 0.99]) == 'ceiling'
    # Spec example 33: degenerate_level([0.05, 0.01]) -> 'informative'
    assert pb.degenerate_level([0.05, 0.01]) == 'informative'
    # "The boundaries themselves (0.05 and 0.95) are informative."
    assert pb.degenerate_level([0.95, 0.99]) == 'informative'
    # Spec example 34: degenerate_level([]) -> ValueError
    with pytest.raises(ValueError):
        pb.degenerate_level([])
    # Spec example 35: degenerate_level([1.2]) -> ValueError
    with pytest.raises(ValueError):
        pb.degenerate_level([1.2])
    # "Raises ValueError for ... a NaN, or a bool or non-numeric rate."
    with pytest.raises(ValueError):
        pb.degenerate_level([float('nan')])
    with pytest.raises(ValueError):
        pb.degenerate_level([False])
    with pytest.raises(ValueError):
        pb.degenerate_level(['0.5'])
