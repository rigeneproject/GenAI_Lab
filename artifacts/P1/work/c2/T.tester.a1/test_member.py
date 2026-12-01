"""Tests for paired_bootstrap.py, written from the specification alone (METHOD 6.1)."""
import math
import random
from fractions import Fraction

import pytest

import paired_bootstrap as pb


# ---------------------------------------------------------------- helpers

def arm(n, solved, width):
    """One run per task; score 1 for task indices in `solved`, else 0."""
    return {f"t{i:0{width}d}": [1 if i in solved else 0] for i in range(n)}


def ref_resample(diffs, seed, resamples):
    """Reference for the drawing procedure stated in the specification."""
    n = len(diffs)
    rng = random.Random(seed)
    out = []
    for _ in range(resamples):
        idx = [rng.randrange(n) for _ in range(n)]
        out.append(math.fsum(diffs[i] for i in idx) / n)
    return out


# ---------------------------------------------------------------- task_differences

def test_task_differences_sorted_order_example1():
    got = pb.task_differences({'b': [1, 1], 'a': [1, 0]}, {'a': [0, 0], 'b': [1, 0]})
    assert got == [0.5, 0.5]


def test_task_differences_sorted_order_distinct_values():
    got = pb.task_differences({'b': [1], 'a': [0]}, {'a': [0], 'b': [0]})
    assert got == [0.0, 1.0]


def test_task_differences_different_run_counts():
    got = pb.task_differences({'a': [1, 0, 1, 1]}, {'a': [0, 1]})
    assert got == [0.25]


def test_task_differences_uses_fsum_mean():
    got = pb.task_differences({'a': [0.1] * 10}, {'a': [0.1]})
    assert got == [math.fsum([0.1] * 10) / 10 - math.fsum([0.1]) / 1]
    assert got == [0.0]


def test_task_differences_boundary_scores_accepted():
    assert pb.task_differences({'a': [0.0, 1.0]}, {'a': [0, 1]}) == [0.0]


def test_task_differences_key_sets_differ():
    with pytest.raises(ValueError):
        pb.task_differences({'a': [1]}, {'b': [1]})


def test_task_differences_key_subset_differs():
    with pytest.raises(ValueError):
        pb.task_differences({'a': [1], 'b': [1]}, {'a': [1]})


def test_task_differences_no_tasks():
    with pytest.raises(ValueError):
        pb.task_differences({}, {})


def test_task_differences_score_above_one():
    with pytest.raises(ValueError):
        pb.task_differences({'a': [1.5]}, {'a': [0]})


def test_task_differences_score_below_zero():
    with pytest.raises(ValueError):
        pb.task_differences({'a': [0]}, {'a': [-0.1]})


def test_task_differences_score_infinite():
    with pytest.raises(ValueError):
        pb.task_differences({'a': [float('inf')]}, {'a': [0]})


def test_task_differences_empty_run_list_x():
    with pytest.raises(ValueError):
        pb.task_differences({'a': []}, {'a': [0]})


def test_task_differences_empty_run_list_y():
    with pytest.raises(ValueError):
        pb.task_differences({'a': [0]}, {'a': []})


def test_task_differences_bool_score():
    with pytest.raises(ValueError):
        pb.task_differences({'a': [True]}, {'a': [0]})


def test_task_differences_string_score():
    with pytest.raises(ValueError):
        pb.task_differences({'a': [0]}, {'a': ['1']})


def test_task_differences_none_score():
    with pytest.raises(ValueError):
        pb.task_differences({'a': [None]}, {'a': [0]})


def test_task_differences_nan_score():
    with pytest.raises(ValueError):
        pb.task_differences({'a': [float('nan')]}, {'a': [0]})


# ---------------------------------------------------------------- observed_difference

def test_observed_difference_example6():
    got = pb.observed_difference({'a': [1, 0, 1], 'b': [0]}, {'a': [0, 0, 0], 'b': [0]})
    assert got == Fraction(1, 3)


def test_observed_difference_returns_fraction():
    got = pb.observed_difference({'a': [1]}, {'a': [0]})
    assert isinstance(got, Fraction)
    assert got == Fraction(1)


def test_observed_difference_different_run_counts():
    assert pb.observed_difference({'a': [1, 0, 0]}, {'a': [0, 0]}) == Fraction(1, 3)


def test_observed_difference_mean_over_tasks():
    got = pb.observed_difference({'a': [1], 'b': [0]}, {'a': [0], 'b': [0]})
    assert got == Fraction(1, 2)


def test_observed_difference_exact_float_conversion():
    got = pb.observed_difference({'a': [0.1]}, {'a': [0.0]})
    assert got == Fraction(0.1)


def test_observed_difference_negative():
    assert pb.observed_difference({'a': [0.25]}, {'a': [0.5]}) == Fraction(-1, 4)


def test_observed_difference_key_sets_differ():
    with pytest.raises(ValueError):
        pb.observed_difference({'a': [1]}, {'b': [1]})


def test_observed_difference_no_tasks():
    with pytest.raises(ValueError):
        pb.observed_difference({}, {})


def test_observed_difference_empty_run_list():
    with pytest.raises(ValueError):
        pb.observed_difference({'a': [1]}, {'a': []})


def test_observed_difference_bool_score():
    with pytest.raises(ValueError):
        pb.observed_difference({'a': [False]}, {'a': [0]})


def test_observed_difference_string_score():
    with pytest.raises(ValueError):
        pb.observed_difference({'a': ['0']}, {'a': [0]})


def test_observed_difference_nan_score():
    with pytest.raises(ValueError):
        pb.observed_difference({'a': [0]}, {'a': [float('nan')]})


def test_observed_difference_out_of_range():
    with pytest.raises(ValueError):
        pb.observed_difference({'a': [2]}, {'a': [0]})


# ---------------------------------------------------------------- resample_means

def test_resample_means_example12():
    r = random.Random(7)
    idx = [r.randrange(4) for _ in range(4)]
    m = math.fsum([0.0, 1.0, 2.0, 3.0][i] for i in idx) / 4
    assert pb.resample_means([0.0, 1.0, 2.0, 3.0], 7, 1) == [m]


def test_resample_means_single_value_example13():
    assert pb.resample_means([1.0], 3, 5) == [1.0, 1.0, 1.0, 1.0, 1.0]


def test_resample_means_draw_order_matches_procedure():
    diffs = [0.0, 0.5, 1.0, -0.25, 0.75]
    assert pb.resample_means(diffs, 42, 50) == ref_resample(diffs, 42, 50)


def test_resample_means_length():
    assert len(pb.resample_means([0.0, 1.0, 0.5], 1, 37)) == 37


def test_resample_means_int_elements_accepted():
    diffs = [0, 1, 1]
    assert pb.resample_means(diffs, 9, 10) == ref_resample(diffs, 9, 10)


def test_resample_means_input_not_modified():
    diffs = [0.75, 0.0, 0.5, 0.25]
    pb.resample_means(diffs, 11, 20)
    assert diffs == [0.75, 0.0, 0.5, 0.25]


def test_resample_means_resamples_zero():
    with pytest.raises(ValueError):
        pb.resample_means([0.0, 1.0], 1, 0)


def test_resample_means_resamples_negative():
    with pytest.raises(ValueError):
        pb.resample_means([0.0, 1.0], 1, -3)


def test_resample_means_empty():
    with pytest.raises(ValueError):
        pb.resample_means([], 1, 5)


def test_resample_means_nan():
    with pytest.raises(ValueError):
        pb.resample_means([0.0, float('nan')], 1, 5)


def test_resample_means_inf():
    with pytest.raises(ValueError):
        pb.resample_means([0.0, float('inf')], 1, 5)


def test_resample_means_neg_inf():
    with pytest.raises(ValueError):
        pb.resample_means([float('-inf'), 0.0], 1, 5)


def test_resample_means_bool_element():
    with pytest.raises(TypeError):
        pb.resample_means([0.0, True], 1, 5)


def test_resample_means_string_element():
    with pytest.raises(TypeError):
        pb.resample_means([0.0, '1'], 1, 5)


def test_resample_means_seed_bool():
    with pytest.raises(TypeError):
        pb.resample_means([0.0, 1.0], False, 5)


def test_resample_means_seed_float():
    with pytest.raises(TypeError):
        pb.resample_means([0.0, 1.0], 1.0, 5)


def test_resample_means_resamples_bool():
    with pytest.raises(TypeError):
        pb.resample_means([0.0, 1.0], 1, True)


def test_resample_means_resamples_float():
    with pytest.raises(TypeError):
        pb.resample_means([0.0, 1.0], 1, 5.0)


# ---------------------------------------------------------------- percentile_interval

def test_percentile_interval_example8():
    lo, hi = pb.percentile_interval([float(i) for i in range(41)])
    assert lo == pytest.approx(1.0, abs=1e-9)
    assert hi == pytest.approx(39.0, abs=1e-9)


def test_percentile_interval_descending_input_example9():
    lo, hi = pb.percentile_interval([float(i) for i in range(1999, -1, -1)])
    assert lo == pytest.approx(49.975, abs=1e-9)
    assert hi == pytest.approx(1949.025, abs=1e-9)


def test_percentile_interval_single_example10():
    assert pb.percentile_interval([3.0]) == (3.0, 3.0)


def test_percentile_interval_returns_tuple():
    assert isinstance(pb.percentile_interval([3.0]), tuple)


def test_percentile_interval_two_values_interpolation():
    lo, hi = pb.percentile_interval([1.0, 0.0])
    assert lo == pytest.approx(0.025, abs=1e-12)
    assert hi == pytest.approx(0.975, abs=1e-12)


def test_percentile_interval_input_not_modified():
    means = [3.0, 1.0, 2.0, 0.0]
    pb.percentile_interval(means)
    assert means == [3.0, 1.0, 2.0, 0.0]


def test_percentile_interval_empty():
    with pytest.raises(ValueError):
        pb.percentile_interval([])


def test_percentile_interval_nan():
    with pytest.raises(ValueError):
        pb.percentile_interval([0.0, float('nan'), 1.0])


# ---------------------------------------------------------------- bootstrap_interval

def test_resamples_constant():
    assert pb.RESAMPLES == 2000


def test_bootstrap_interval_all_equal_example15():
    assert pb.bootstrap_interval([0.25] * 10, 1) == (0.25, 0.25)


def test_bootstrap_interval_all_equal_ints_give_floats():
    lo, hi = pb.bootstrap_interval([1, 1, 1], 4)
    assert (lo, hi) == (1.0, 1.0)
    assert isinstance(lo, float) and isinstance(hi, float)


def test_bootstrap_interval_single_value():
    assert pb.bootstrap_interval([-0.3], 2) == (-0.3, -0.3)


def test_bootstrap_interval_empty():
    with pytest.raises(ValueError):
        pb.bootstrap_interval([], 1)


def test_bootstrap_interval_inf():
    with pytest.raises(ValueError):
        pb.bootstrap_interval([0.0, float('inf')], 1)


def test_bootstrap_interval_nan():
    with pytest.raises(ValueError):
        pb.bootstrap_interval([0.0, float('nan')], 1)


def test_bootstrap_interval_bool_element():
    with pytest.raises(TypeError):
        pb.bootstrap_interval([True, 0.0], 1)


def test_bootstrap_interval_string_element():
    with pytest.raises(TypeError):
        pb.bootstrap_interval(['a', 0.0], 1)


def test_bootstrap_interval_seed_bool():
    with pytest.raises(TypeError):
        pb.bootstrap_interval([0.0, 1.0], True)


def test_bootstrap_interval_seed_float():
    with pytest.raises(TypeError):
        pb.bootstrap_interval([0.0, 1.0], 1.5)


def test_bootstrap_interval_validates_seed_before_equal_shortcut():
    with pytest.raises(TypeError):
        pb.bootstrap_interval([0.25] * 3, True)


def test_bootstrap_interval_matches_percentile_of_resamples_example20():
    diffs = [0.0, 1.0, 0.0, 1.0]
    expected = pb.percentile_interval(pb.resample_means(diffs, 7, 2000))
    assert pb.bootstrap_interval(diffs, 7) == expected


def test_bootstrap_interval_matches_reference_procedure():
    diffs = [0.0, 1.0, 0.0, 1.0]
    expected = pb.percentile_interval(ref_resample(diffs, 7, 2000))
    assert pb.bootstrap_interval(diffs, 7) == expected


def test_bootstrap_interval_deterministic_example20():
    diffs = [0.0, 1.0, 0.0, 1.0]
    assert pb.bootstrap_interval(diffs, 7) == pb.bootstrap_interval(diffs, 7)


def test_bootstrap_interval_bounds_example20():
    lo, hi = pb.bootstrap_interval([0.0, 1.0, 0.0, 1.0], 7)
    assert 0.0 <= lo <= hi <= 1.0


# ---------------------------------------------------------------- compare

def _ex22():
    return arm(200, range(60), 3), arm(200, range(40), 3)


def test_compare_keys_and_types():
    x, y = _ex22()
    res = pb.compare(x, y, 20261129)
    assert set(res) == {'observed', 'observed_exact', 'lower', 'upper', 'label'}
    assert isinstance(res['observed_exact'], Fraction)
    assert res['observed'] == float(res['observed_exact'])


def test_compare_interval_is_bootstrap_of_task_differences():
    x, y = _ex22()
    res = pb.compare(x, y, 20261129)
    expected = pb.bootstrap_interval(pb.task_differences(x, y), 20261129)
    assert (res['lower'], res['upper']) == expected


def test_compare_deterministic_example21():
    res = pb.compare({'a': [1], 'b': [1], 'c': [1]}, {'a': [0], 'b': [0], 'c': [0]}, 5)
    assert res['label'] == 'deterministic'


def test_compare_deterministic_before_harm():
    res = pb.compare({'a': [0], 'b': [0]}, {'a': [1], 'b': [1]}, 5)
    assert res['label'] == 'deterministic'


def test_compare_deterministic_identical_arms():
    res = pb.compare({'a': [1], 'b': [0]}, {'a': [1], 'b': [0]}, 5)
    assert res['label'] == 'deterministic'
    assert res['lower'] == res['upper'] == 0.0


def test_compare_admit_example22():
    x, y = _ex22()
    res = pb.compare(x, y, 20261129)
    assert res['label'] == 'admit'
    assert res['observed_exact'] == Fraction(1, 10)
    assert res['lower'] > 0


def test_compare_harm_example23():
    x, y = _ex22()
    res = pb.compare(y, x, 20261129)
    assert res['label'] == 'harm'
    assert res['observed_exact'] == Fraction(-1, 10)
    assert res['upper'] < 0


def test_compare_admit_at_threshold_example24():
    res = pb.compare(arm(200, range(30), 3), arm(200, range(20), 3), 20261129)
    assert res['label'] == 'admit'
    assert res['observed_exact'] == Fraction(1, 20)


def test_compare_below_threshold_example25():
    res = pb.compare(arm(200, range(29), 3), arm(200, range(20), 3), 20261129)
    assert res['label'] == 'below_threshold'
    assert res['observed_exact'] == Fraction(9, 200)
    assert res['lower'] > 0


def test_compare_below_threshold_example26():
    res = pb.compare(arm(1000, range(40), 4), arm(1000, (), 4), 20261129)
    assert res['label'] == 'below_threshold'
    assert res['observed'] == 0.04
    assert res['lower'] > 0


def test_compare_interval_includes_zero_example27():
    res = pb.compare(arm(200, range(10), 3), arm(200, range(10, 18), 3), 20261129)
    assert res['label'] == 'interval_includes_zero'
    assert res['observed'] == 0.01


def test_compare_errors_propagate_keys():
    with pytest.raises(ValueError):
        pb.compare({'a': [1]}, {'b': [1]}, 1)


def test_compare_errors_propagate_bad_score():
    with pytest.raises(ValueError):
        pb.compare({'a': [1.5]}, {'a': [0]}, 1)


def test_compare_errors_propagate_bool_seed():
    with pytest.raises(TypeError):
        pb.compare({'a': [1], 'b': [0]}, {'a': [0], 'b': [0]}, True)


# ---------------------------------------------------------------- meets_rule_against_both

def test_meets_rule_true_example28():
    d, b, c = arm(200, range(60), 3), arm(200, range(40), 3), arm(200, range(30), 3)
    assert pb.meets_rule_against_both(d, b, c, 20261129) is True


def test_meets_rule_false_deterministic_example29():
    d, b, c = arm(200, range(60), 3), arm(200, range(40), 3), arm(200, range(60), 3)
    assert pb.meets_rule_against_both(d, b, c, 20261129) is False


def test_meets_rule_ignores_sample_conditions_example30():
    d, b, c = arm(10, range(10), 1), arm(10, range(5), 1), arm(10, range(5), 1)
    assert pb.meets_rule_against_both(d, b, c, 20261129) is True


def test_meets_rule_false_when_harm_against_b():
    d, b, c = arm(200, range(40), 3), arm(200, range(60), 3), arm(200, range(20), 3)
    assert pb.meets_rule_against_both(d, b, c, 20261129) is False


def test_meets_rule_errors_propagate():
    d = {'a': [1]}
    with pytest.raises(ValueError):
        pb.meets_rule_against_both(d, {'a': [0]}, {'b': [0]}, 1)


# ---------------------------------------------------------------- degenerate_level

def test_degenerate_floor_example31():
    assert pb.degenerate_level([0.04, 0.03]) == 'floor'


def test_degenerate_ceiling_example32():
    assert pb.degenerate_level([0.96, 0.99]) == 'ceiling'


def test_degenerate_lower_boundary_informative_example33():
    assert pb.degenerate_level([0.05, 0.01]) == 'informative'


def test_degenerate_upper_boundary_informative():
    assert pb.degenerate_level([0.95, 0.99]) == 'informative'


def test_degenerate_mixed_informative():
    assert pb.degenerate_level([0.01, 0.99]) == 'informative'


def test_degenerate_extremes():
    assert pb.degenerate_level([0.0]) == 'floor'
    assert pb.degenerate_level([1.0]) == 'ceiling'


def test_degenerate_empty_example34():
    with pytest.raises(ValueError):
        pb.degenerate_level([])


def test_degenerate_above_one_example35():
    with pytest.raises(ValueError):
        pb.degenerate_level([1.2])


def test_degenerate_below_zero():
    with pytest.raises(ValueError):
        pb.degenerate_level([0.5, -0.1])


def test_degenerate_nan():
    with pytest.raises(ValueError):
        pb.degenerate_level([float('nan')])


def test_degenerate_bool():
    with pytest.raises(ValueError):
        pb.degenerate_level([True])


def test_degenerate_non_numeric():
    with pytest.raises(ValueError):
        pb.degenerate_level(['0.5'])
