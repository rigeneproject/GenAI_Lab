"""Tests for budget_meter.py, written from the specification alone."""
import dataclasses
from decimal import Decimal
from fractions import Fraction

import pytest

from budget_meter import (
    MeterState,
    call_charge,
    make_state,
    new_run,
    new_task,
    preflight,
    record,
)


def ms(task_budget, run_cap, experiment_cap, task_spent=0, run_spent=0,
       experiment_spent=0, stopped=False, pending_bound=None):
    return MeterState(
        Fraction(task_budget), Fraction(run_cap), Fraction(experiment_cap),
        Fraction(task_spent), Fraction(run_spent), Fraction(experiment_spent),
        stopped,
        None if pending_bound is None else Fraction(pending_bound),
    )


# ---------------------------------------------------------------- call_charge

def test_ex01_cost_decimal_strings():
    assert call_charge('cost', 1000, 500, '0.000003', '0.000015') == Fraction(21, 2000)


def test_ex02_tokens_unit():
    assert call_charge('tokens', 1000, 500) == Fraction(1500)


def test_tokens_unit_returns_fraction():
    assert isinstance(call_charge('tokens', 1000, 500), Fraction)


def test_cost_unit_returns_fraction():
    assert isinstance(call_charge('cost', 2, 3, 1, 2), Fraction)


def test_ex03_cost_zero_tokens():
    assert call_charge('cost', 0, 0, '0.1', '0.2') == Fraction(0)


def test_ex04_cost_ratio_string():
    assert call_charge('cost', 2, 0, '3/4', '1') == Fraction(3, 2)


def test_cost_int_prices():
    assert call_charge('cost', 2, 3, 1, 2) == Fraction(8)


def test_cost_fraction_prices():
    assert call_charge('cost', 4, 6, Fraction(1, 4), Fraction(1, 3)) == Fraction(3)


def test_cost_is_exact_not_float():
    assert call_charge('cost', 3, 0, '0.1', '0') == Fraction(3, 10)


def test_cost_every_input_token_at_price_in():
    assert call_charge('cost', 7, 0, '2', '100') == Fraction(14)


def test_cost_output_tokens_at_price_out():
    assert call_charge('cost', 0, 5, '100', '3') == Fraction(15)


def test_ex05_cost_without_prices():
    with pytest.raises(ValueError):
        call_charge('cost', 1000, 500)


def test_cost_price_out_none():
    with pytest.raises(ValueError):
        call_charge('cost', 10, 5, '0.1', None)


def test_cost_price_in_none():
    with pytest.raises(ValueError):
        call_charge('cost', 10, 5, None, '0.1')


def test_ex06_tokens_with_prices():
    with pytest.raises(ValueError):
        call_charge('tokens', 10, 5, '0.1', '0.1')


def test_tokens_with_one_price():
    with pytest.raises(ValueError):
        call_charge('tokens', 10, 5, '0.1')


def test_tokens_with_price_out_only():
    with pytest.raises(ValueError):
        call_charge('tokens', 10, 5, None, '0.1')


def test_ex07_unknown_unit():
    with pytest.raises(ValueError):
        call_charge('euros', 10, 5, '0.1', '0.1')


def test_ex08_negative_input_tokens():
    with pytest.raises(ValueError):
        call_charge('cost', -1, 0, '1', '1')


def test_negative_output_tokens():
    with pytest.raises(ValueError):
        call_charge('tokens', 0, -1)


def test_negative_int_price():
    with pytest.raises(ValueError):
        call_charge('cost', 1, 1, -1, '1')


def test_negative_fraction_price():
    with pytest.raises(ValueError):
        call_charge('cost', 1, 1, '1', Fraction(-1, 2))


def test_negative_string_price():
    with pytest.raises(ValueError):
        call_charge('cost', 1, 1, '-1', '1')


def test_ex09_input_tokens_checked_before_price_in():
    with pytest.raises(ValueError):
        call_charge('cost', -1, 0, 0.5, '1')


def test_ex10_float_price():
    with pytest.raises(TypeError):
        call_charge('cost', 1, 0, 0.5, '1')


def test_ex11_decimal_price():
    with pytest.raises(TypeError):
        call_charge('cost', 1, 0, Decimal('0.1'), '1')


def test_decimal_price_out():
    with pytest.raises(TypeError):
        call_charge('cost', 1, 0, '1', Decimal('0.1'))


def test_bool_price():
    with pytest.raises(TypeError):
        call_charge('cost', 1, 0, True, '1')


def test_ex12_bool_token_count():
    with pytest.raises(TypeError):
        call_charge('tokens', True, 0)


def test_bool_output_tokens():
    with pytest.raises(TypeError):
        call_charge('tokens', 0, False)


def test_float_token_count():
    with pytest.raises(TypeError):
        call_charge('tokens', 1.0, 0)


def test_string_token_count():
    with pytest.raises(TypeError):
        call_charge('tokens', 0, '5')


def test_ex13_underscore_string():
    with pytest.raises(ValueError):
        call_charge('cost', 1, 1, '1_0', '1')


def test_ex14_zero_denominator():
    with pytest.raises(ValueError):
        call_charge('cost', 1, 1, '1/0', '1')


def test_zero_denominator_multi_digit():
    with pytest.raises(ValueError):
        call_charge('cost', 1, 1, '1/00', '1')


def test_padded_string():
    with pytest.raises(ValueError):
        call_charge('cost', 1, 1, ' 1 ', '1')


@pytest.mark.parametrize('bad', ['', '.5', '1.', '1e3', '+1', 'abc', '1/2/3', '1.5/2'])
def test_string_not_of_accepted_form(bad):
    with pytest.raises(ValueError):
        call_charge('cost', 1, 1, bad, '1')


def test_string_digits_form():
    assert call_charge('cost', 1, 1, '3', '4') == Fraction(7)


def test_string_zero_numerator_ratio_accepted():
    assert call_charge('cost', 1, 1, '0/5', '1') == Fraction(1)


def test_order_input_type_before_price_value():
    with pytest.raises(TypeError):
        call_charge('cost', 1.0, 0, '1/0', '1')


def test_order_input_value_before_output_type():
    with pytest.raises(ValueError):
        call_charge('cost', -1, 1.5, '1', '1')


def test_order_price_in_none_before_price_out_type():
    with pytest.raises(ValueError):
        call_charge('cost', 1, 0, None, 0.5)


def test_order_price_in_type_before_price_out_value():
    with pytest.raises(TypeError):
        call_charge('cost', 1, 0, 0.5, '-1')


def test_order_unit_before_token_type():
    with pytest.raises(ValueError):
        call_charge('euros', True, 0)


# ----------------------------------------------------------------- make_state

def test_ex15_make_state():
    assert make_state('1', 10, 100) == MeterState(
        Fraction(1), Fraction(10), Fraction(100), Fraction(0), Fraction(0),
        Fraction(0), False, None)


def test_make_state_fields_are_fractions():
    s = make_state('1/2', 10, Fraction(7, 3))
    for v in (s.task_budget, s.run_cap, s.experiment_cap,
              s.task_spent, s.run_spent, s.experiment_spent):
        assert isinstance(v, Fraction)


def test_make_state_values():
    s = make_state('1/2', '0.25', Fraction(7, 3))
    assert (s.task_budget, s.run_cap, s.experiment_cap) == (
        Fraction(1, 2), Fraction(1, 4), Fraction(7, 3))


def test_make_state_defaults():
    s = make_state(1, 2, 3)
    assert (s.task_spent, s.run_spent, s.experiment_spent, s.stopped,
            s.pending_bound) == (0, 0, 0, False, None)


def test_make_state_zero_limits_accepted():
    assert make_state(0, 0, 0).task_budget == Fraction(0)


def test_make_state_frozen():
    s = make_state(1, 10, 100)
    with pytest.raises(dataclasses.FrozenInstanceError):
        s.task_spent = Fraction(1)


def test_ex16_make_state_negative():
    with pytest.raises(ValueError):
        make_state(-1, 10, 100)


def test_make_state_negative_run_cap():
    with pytest.raises(ValueError):
        make_state(1, Fraction(-1, 2), 100)


def test_ex17_make_state_zero_denominator():
    with pytest.raises(ValueError):
        make_state('1/0', 10, 100)


def test_make_state_bad_string_experiment_cap():
    with pytest.raises(ValueError):
        make_state(1, 10, '1_00')


def test_ex18_make_state_bool():
    with pytest.raises(TypeError):
        make_state(True, 10, 100)


def test_make_state_float():
    with pytest.raises(TypeError):
        make_state(1, 10.0, 100)


def test_make_state_decimal():
    with pytest.raises(TypeError):
        make_state(1, 10, Decimal('100'))


def test_make_state_order_value_before_later_type():
    with pytest.raises(ValueError):
        make_state(-1, 1.5, 100)


def test_make_state_order_type_before_later_value():
    with pytest.raises(TypeError):
        make_state(1.5, -1, 100)


# ------------------------------------------------------------------ preflight

def test_ex19_send_bound_equal_task_budget():
    r, s = preflight(make_state(1, 10, 100), Fraction(1), False)
    assert (r, s.pending_bound) == ('send', Fraction(1))


def test_send_new_state_only_pending_changes():
    st = make_state(1, 10, 100)
    r, s = preflight(st, Fraction(1, 2), False)
    assert s == dataclasses.replace(st, pending_bound=Fraction(1, 2))


def test_send_with_int_bound():
    r, s = preflight(make_state(1, 10, 100), 1, False)
    assert (r, s.pending_bound) == ('send', 1)


def test_send_zero_bound():
    assert preflight(make_state(0, 0, 0), 0, False)[0] == 'send'


def test_send_does_not_modify_input():
    st = make_state(1, 10, 100)
    preflight(st, Fraction(1, 2), False)
    assert st.pending_bound is None


def test_ex20_task_budget_refusal():
    assert preflight(make_state(1, 10, 100), Fraction(3, 2), False) == (
        'task_budget', make_state(1, 10, 100))


def test_ex21_run_cap():
    st = ms(5, 10, 100, 0, 9, 9)
    assert preflight(st, Fraction(2), False)[0] == 'run_cap'


def test_run_cap_exact_is_sent():
    st = ms(5, 10, 100, 0, 9, 9)
    assert preflight(st, Fraction(1), False)[0] == 'send'


def test_ex22_experiment_cap():
    st = ms(5, 10, 100, 0, 0, 99)
    assert preflight(st, Fraction(2), False)[0] == 'experiment_cap'


def test_experiment_cap_exact_is_sent():
    st = ms(5, 10, 100, 0, 0, 99)
    assert preflight(st, Fraction(1), False)[0] == 'send'


def test_task_budget_uses_task_spent():
    st = ms(1, 10, 100, Fraction(3, 4), Fraction(3, 4), Fraction(3, 4))
    assert preflight(st, Fraction(1, 2), False)[0] == 'task_budget'


def test_ex23_stop_flag():
    assert preflight(make_state(1, 10, 100), Fraction(0), True)[0] == 'stop_flag'


def test_stopped_state_refused():
    st = ms(1, 10, 100, stopped=True)
    assert preflight(st, Fraction(0), False)[0] == 'stopped'


def test_order_stop_flag_before_stopped():
    st = ms(1, 10, 100, stopped=True)
    assert preflight(st, Fraction(0), True)[0] == 'stop_flag'


def test_order_stopped_before_task_budget():
    st = ms(1, 10, 100, stopped=True)
    assert preflight(st, Fraction(5), False)[0] == 'stopped'


def test_order_task_budget_before_run_cap():
    st = ms(1, 10, 100, 0, 9, 0)
    assert preflight(st, Fraction(2), False)[0] == 'task_budget'


def test_order_run_cap_before_experiment_cap():
    st = ms(5, 10, 100, 0, 9, 99)
    assert preflight(st, Fraction(2), False)[0] == 'run_cap'


def test_refusal_state_equals_input():
    st = ms(5, 10, 100, 0, 9, 9)
    assert preflight(st, Fraction(2), False)[1] == st


def test_stop_flag_refusal_state_equals_input():
    st = make_state(1, 10, 100)
    assert preflight(st, Fraction(0), True)[1] == st


def test_refusal_leaves_nothing_pending():
    st = make_state(1, 10, 100)
    assert preflight(st, Fraction(3, 2), False)[1].pending_bound is None


def test_refused_call_cannot_be_recorded():
    s = preflight(make_state(1, 10, 100), Fraction(3, 2), False)[1]
    with pytest.raises(ValueError):
        record(s, Fraction(0))


def test_ex24_negative_bound():
    with pytest.raises(ValueError):
        preflight(make_state(1, 10, 100), Fraction(-1), False)


def test_negative_int_bound():
    with pytest.raises(ValueError):
        preflight(make_state(1, 10, 100), -1, False)


def test_ex25_bool_bound():
    with pytest.raises(TypeError):
        preflight(make_state(1, 10, 100), True, False)


def test_float_bound():
    with pytest.raises(TypeError):
        preflight(make_state(1, 10, 100), 0.5, False)


def test_decimal_bound():
    with pytest.raises(TypeError):
        preflight(make_state(1, 10, 100), Decimal('0.5'), False)


def test_string_bound():
    with pytest.raises(TypeError):
        preflight(make_state(1, 10, 100), '1', False)


def test_stop_flag_int():
    with pytest.raises(TypeError):
        preflight(make_state(1, 10, 100), Fraction(1), 1)


def test_stop_flag_none():
    with pytest.raises(TypeError):
        preflight(make_state(1, 10, 100), Fraction(1), None)


def test_ex26_pending_not_recorded():
    s = preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1]
    with pytest.raises(ValueError):
        preflight(s, Fraction(1, 4), False)


# --------------------------------------------------------------------- record

def test_ex27_record_adds_charge():
    r = record(preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1], Fraction(1, 4))
    assert (r.task_spent, r.run_spent, r.experiment_spent, r.stopped,
            r.pending_bound) == (Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), False, None)


def test_record_keeps_limits():
    r = record(preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1], Fraction(1, 4))
    assert (r.task_budget, r.run_cap, r.experiment_cap) == (1, 10, 100)


def test_record_charge_equal_bound_not_stopped():
    r = record(preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1], Fraction(1, 2))
    assert r.stopped is False


def test_record_int_charge():
    r = record(preflight(make_state(1, 10, 100), 1, False)[1], 1)
    assert r.task_spent == Fraction(1)


def test_record_zero_charge():
    r = record(preflight(make_state(1, 10, 100), 1, False)[1], 0)
    assert (r.task_spent, r.pending_bound) == (Fraction(0), None)


def test_record_adds_to_existing_spending():
    st = ms(5, 10, 100, 1, 2, 3, pending_bound=1)
    r = record(st, Fraction(1, 2))
    assert (r.task_spent, r.run_spent, r.experiment_spent) == (
        Fraction(3, 2), Fraction(5, 2), Fraction(7, 2))


def test_ex28_over_bound_stops():
    s = record(preflight(make_state(1, 10, 100), Fraction(1, 4), False)[1], Fraction(1, 2))
    assert (s.stopped, preflight(s, 0, False)[0]) == (True, 'stopped')


def test_over_bound_still_charged():
    s = record(preflight(make_state(1, 10, 100), Fraction(1, 4), False)[1], Fraction(1, 2))
    assert (s.task_spent, s.run_spent, s.experiment_spent, s.pending_bound) == (
        Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), None)


def test_ex29_over_bound_and_budget_stops():
    assert record(preflight(make_state(1, 10, 100), Fraction(1), False)[1],
                  Fraction(5)).stopped == True


def test_stopped_unchanged_when_already_true():
    st = ms(5, 10, 100, stopped=True, pending_bound=1)
    assert record(st, Fraction(1, 2)).stopped is True


def test_record_does_not_modify_input():
    st = preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1]
    record(st, Fraction(1, 4))
    assert (st.pending_bound, st.task_spent) == (Fraction(1, 2), Fraction(0))


def test_ex30_record_without_approved_call():
    with pytest.raises(ValueError):
        record(make_state(1, 10, 100), Fraction(1, 4))


def test_ex31_negative_charge():
    with pytest.raises(ValueError):
        record(preflight(make_state(1, 10, 100), 1, False)[1], -1)


def test_float_charge():
    with pytest.raises(TypeError):
        record(preflight(make_state(1, 10, 100), 1, False)[1], 0.5)


def test_bool_charge():
    with pytest.raises(TypeError):
        record(preflight(make_state(1, 10, 100), 1, False)[1], True)


def test_decimal_charge():
    with pytest.raises(TypeError):
        record(preflight(make_state(1, 10, 100), 1, False)[1], Decimal('0.5'))


def test_ex32_two_calls_reach_budget():
    s = make_state(1, 10, 100)
    s = record(preflight(s, Fraction(3, 10), False)[1], Fraction(3, 10))
    s = record(preflight(s, Fraction(7, 10), False)[1], Fraction(7, 10))
    assert (s.task_spent, s.run_spent) == (Fraction(1), Fraction(1))


def test_after_record_next_preflight_allowed():
    s = record(preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1], Fraction(1, 2))
    assert preflight(s, Fraction(1, 2), False)[0] == 'send'


# ---------------------------------------------------------- new_task, new_run

def test_ex33_new_task():
    s = new_task(record(preflight(make_state(1, 10, 100), 1, False)[1], Fraction(1, 2)))
    assert (s.task_spent, s.run_spent, s.experiment_spent) == (
        Fraction(0), Fraction(1, 2), Fraction(1, 2))


def test_new_task_keeps_other_fields():
    st = ms(5, 10, 100, 1, 2, 3, stopped=True)
    assert new_task(st) == dataclasses.replace(st, task_spent=Fraction(0))


def test_ex34_new_run():
    s = record(preflight(make_state(10, 10, 100), Fraction(8), False)[1], Fraction(8))
    t = new_run(s)
    assert (t.task_spent, t.run_spent, t.experiment_spent,
            preflight(t, Fraction(3), False)[0],
            preflight(new_task(s), Fraction(3), False)[0]) == (
        Fraction(0), Fraction(0), Fraction(8), 'send', 'run_cap')


def test_new_run_keeps_other_fields():
    st = ms(5, 10, 100, 1, 2, 3, stopped=True)
    assert new_run(st) == dataclasses.replace(
        st, task_spent=Fraction(0), run_spent=Fraction(0))


def test_new_task_does_not_modify_input():
    st = ms(5, 10, 100, 1, 2, 3)
    new_task(st)
    assert st.task_spent == Fraction(1)


def test_ex35_new_task_with_pending():
    with pytest.raises(ValueError):
        new_task(preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1])


def test_ex36_new_run_with_pending():
    with pytest.raises(ValueError):
        new_run(preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1])
