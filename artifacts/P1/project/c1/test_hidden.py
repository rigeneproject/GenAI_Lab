"""Hidden acceptance tests for budget_meter.py, written from the specification alone."""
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


# ---------------------------------------------------------------- call_charge

def test_call_charge_cost_example_1():
    # Example 1: call_charge('cost', 1000, 500, '0.000003', '0.000015') == Fraction(21, 2000)
    # "returns input_tokens * price_in + output_tokens * price_out exactly"
    # 1000 * 3/1000000 = 3/1000 = 6/2000; 500 * 15/1000000 = 3/400 = 15/2000; sum = 21/2000
    result = call_charge('cost', 1000, 500, '0.000003', '0.000015')
    assert result == Fraction(21, 2000)
    assert isinstance(result, Fraction)


def test_call_charge_tokens_example_2():
    # Example 2: call_charge('tokens', 1000, 500) == Fraction(1500)
    # "unit 'tokens': returns Fraction(input_tokens + output_tokens)"
    result = call_charge('tokens', 1000, 500)
    assert result == Fraction(1500)
    assert isinstance(result, Fraction)


def test_call_charge_zero_tokens_example_3():
    # Example 3: call_charge('cost', 0, 0, '0.1', '0.2') == Fraction(0)
    assert call_charge('cost', 0, 0, '0.1', '0.2') == Fraction(0)


def test_call_charge_fraction_string_price_example_4():
    # Example 4: call_charge('cost', 2, 0, '3/4', '1') == Fraction(3, 2)
    # 2 * 3/4 + 0 * 1 = 3/2
    assert call_charge('cost', 2, 0, '3/4', '1') == Fraction(3, 2)


def test_call_charge_int_and_fraction_prices():
    # "with per-token prices converted to Fraction"; price type "Fraction | int | str"
    # 3 * 1/3 + 2 * 2 = 1 + 4 = 5
    assert call_charge('cost', 3, 2, Fraction(1, 3), 2) == Fraction(5)


def test_call_charge_unit_price_presence_errors():
    # Example 5: call_charge('cost', 1000, 500) -> ValueError
    # Example 6: call_charge('tokens', 10, 5, '0.1', '0.1') -> ValueError
    # Example 7: call_charge('euros', 10, 5, '0.1', '0.1') -> ValueError
    # "Raises ValueError if unit is not 'cost' or 'tokens'; if unit is 'cost' and a price is
    #  None; if unit is 'tokens' and a price is given"
    with pytest.raises(ValueError):
        call_charge('cost', 1000, 500)
    with pytest.raises(ValueError):
        call_charge('cost', 1000, 500, '0.1', None)
    with pytest.raises(ValueError):
        call_charge('tokens', 10, 5, '0.1', '0.1')
    with pytest.raises(ValueError):
        call_charge('tokens', 10, 5, None, '0.1')
    with pytest.raises(ValueError):
        call_charge('euros', 10, 5, '0.1', '0.1')


def test_call_charge_negative_values():
    # Example 8: call_charge('cost', -1, 0, '1', '1') -> ValueError
    # "if a token count or a price is negative"
    with pytest.raises(ValueError):
        call_charge('cost', -1, 0, '1', '1')
    with pytest.raises(ValueError):
        call_charge('tokens', 0, -1)
    with pytest.raises(ValueError):
        call_charge('cost', 1, 1, -1, '1')
    with pytest.raises(ValueError):
        call_charge('cost', 1, 1, '1', Fraction(-1, 2))


def test_call_charge_type_before_value_and_order():
    # Example 9: call_charge('cost', -1, 0, 0.5, '1') -> ValueError
    # "(input_tokens is checked before price_in)"
    with pytest.raises(ValueError):
        call_charge('cost', -1, 0, 0.5, '1')
    # "Arguments are checked in signature order, and for each argument its type before its
    #  value, so the first failing argument decides which error is raised."
    # input_tokens (float: TypeError) comes before output_tokens (negative: ValueError)
    with pytest.raises(TypeError):
        call_charge('cost', 1.5, -1, '1', '1')
    # unit (invalid: ValueError) comes before input_tokens (bool: TypeError)
    with pytest.raises(ValueError):
        call_charge('euros', True, 0)


def test_call_charge_price_type_errors():
    # Example 10: call_charge('cost', 1, 0, 0.5, '1') -> TypeError
    # Example 11: call_charge('cost', 1, 0, Decimal('0.1'), '1') -> TypeError
    # "Raises TypeError ... if a price is a bool, a float or a Decimal."
    with pytest.raises(TypeError):
        call_charge('cost', 1, 0, 0.5, '1')
    with pytest.raises(TypeError):
        call_charge('cost', 1, 0, Decimal('0.1'), '1')
    with pytest.raises(TypeError):
        call_charge('cost', 1, 0, True, '1')
    with pytest.raises(TypeError):
        call_charge('cost', 1, 0, '1', 0.5)


def test_call_charge_token_type_errors():
    # Example 12: call_charge('tokens', True, 0) -> TypeError
    # "Raises TypeError if a token count is not an int or is a bool"
    with pytest.raises(TypeError):
        call_charge('tokens', True, 0)
    with pytest.raises(TypeError):
        call_charge('tokens', 1, False)
    with pytest.raises(TypeError):
        call_charge('tokens', 1.0, 0)
    with pytest.raises(TypeError):
        call_charge('tokens', '1', 0)


def test_call_charge_rejected_price_strings():
    # Example 13: call_charge('cost', 1, 1, '1_0', '1') -> ValueError
    # Example 14: call_charge('cost', 1, 1, '1/0', '1') -> ValueError
    # "so '1/0', '1_0', ' 1 ' and '-1' raise ValueError"; forms are "digits, digits.digits or
    #  digits/digits", so '.5' and '1.' (no digits on one side of the point) match none.
    for bad in ['1_0', '1/0', ' 1 ', '-1', '.5', '1.', 'abc', '']:
        with pytest.raises(ValueError):
            call_charge('cost', 1, 1, bad, '1')


# ---------------------------------------------------------------- make_state

def test_make_state_example_15():
    # Example 15: make_state('1', 10, 100) ==
    #   MeterState(Fraction(1), Fraction(10), Fraction(100), Fraction(0), Fraction(0),
    #              Fraction(0), False, None)
    s = make_state('1', 10, 100)
    assert s == MeterState(Fraction(1), Fraction(10), Fraction(100), Fraction(0),
                           Fraction(0), Fraction(0), False, None)
    # "all amounts as Fraction"
    for v in (s.task_budget, s.run_cap, s.experiment_cap,
              s.task_spent, s.run_spent, s.experiment_spent):
        assert isinstance(v, Fraction)
    assert s.stopped is False
    assert s.pending_bound is None


def test_make_state_accepted_forms():
    # "int, Fraction or a string of an accepted form"; '1.5' = 3/2, '3/4' = 3/4
    s = make_state('1.5', Fraction(7, 2), '3/4')
    assert s.task_budget == Fraction(3, 2)
    assert s.run_cap == Fraction(7, 2)
    assert s.experiment_cap == Fraction(3, 4)


def test_make_state_is_frozen():
    # "Returns a frozen dataclass MeterState(...)"
    s = make_state(1, 10, 100)
    with pytest.raises(dataclasses.FrozenInstanceError):
        s.task_spent = Fraction(1)


def test_make_state_value_errors():
    # Example 16: make_state(-1, 10, 100) -> ValueError
    # Example 17: make_state('1/0', 10, 100) -> ValueError
    # "a negative value or a string not of an accepted form raises ValueError"
    with pytest.raises(ValueError):
        make_state(-1, 10, 100)
    with pytest.raises(ValueError):
        make_state('1/0', 10, 100)
    with pytest.raises(ValueError):
        make_state(1, ' 10 ', 100)
    with pytest.raises(ValueError):
        make_state(1, 10, Fraction(-1, 3))


def test_make_state_type_errors_and_order():
    # Example 18: make_state(True, 10, 100) -> TypeError
    # "bool, float and Decimal raise TypeError"
    with pytest.raises(TypeError):
        make_state(True, 10, 100)
    with pytest.raises(TypeError):
        make_state(1, 10.0, 100)
    with pytest.raises(TypeError):
        make_state(1, 10, Decimal('100'))
    # "Limits are checked in signature order": task_budget (negative) before run_cap (float)
    with pytest.raises(ValueError):
        make_state(-1, 0.5, 100)


# ---------------------------------------------------------------- preflight

def test_preflight_send_at_exact_limit_example_19():
    # Example 19: r, s = preflight(make_state(1, 10, 100), Fraction(1), False);
    #   (r, s.pending_bound) == ('send', Fraction(1))
    # "A bound that brings spending exactly to a limit is sent. On 'send', new_state is
    #  state with pending_bound set to bound"; "The input state is not modified."
    state = make_state(1, 10, 100)
    r, s = preflight(state, Fraction(1), False)
    assert (r, s.pending_bound) == ('send', Fraction(1))
    assert s == dataclasses.replace(state, pending_bound=Fraction(1))
    assert state == make_state(1, 10, 100)
    assert state.pending_bound is None


def test_preflight_task_budget_refusal_example_20():
    # Example 20: preflight(make_state(1, 10, 100), Fraction(3, 2), False)
    #   == ('task_budget', make_state(1, 10, 100))
    # 0 + 3/2 > 1
    assert preflight(make_state(1, 10, 100), Fraction(3, 2), False) == \
        ('task_budget', make_state(1, 10, 100))


def test_preflight_run_and_experiment_caps_examples_21_22():
    # Example 21: ... MeterState(5, 10, 100, 0, 9, 9, False, None), Fraction(2) -> 'run_cap'
    #   task 0 + 2 <= 5; run 9 + 2 = 11 > 10
    # Example 22: ... MeterState(5, 10, 100, 0, 0, 99, False, None), Fraction(2)
    #   -> 'experiment_cap'; task 2 <= 5, run 2 <= 10, experiment 99 + 2 = 101 > 100
    s21 = MeterState(Fraction(5), Fraction(10), Fraction(100), Fraction(0), Fraction(9),
                     Fraction(9), False, None)
    assert preflight(s21, Fraction(2), False)[0] == 'run_cap'
    s22 = MeterState(Fraction(5), Fraction(10), Fraction(100), Fraction(0), Fraction(0),
                     Fraction(99), False, None)
    r, ns = preflight(s22, Fraction(2), False)
    assert r == 'experiment_cap'
    # "on any other reason, new_state equals state and nothing is pending"
    assert ns == s22
    assert ns.pending_bound is None


def test_preflight_reason_order():
    # Example 23: preflight(make_state(1, 10, 100), Fraction(0), True)[0] == 'stop_flag'
    # "otherwise the first applicable reason in this order: 'stop_flag' ...; 'stopped' ...;
    #  'task_budget' ...; 'run_cap' ...; 'experiment_cap' ..."
    assert preflight(make_state(1, 10, 100), Fraction(0), True)[0] == 'stop_flag'
    all_bad = MeterState(Fraction(1), Fraction(1), Fraction(1), Fraction(0), Fraction(0),
                         Fraction(0), True, None)
    # bound 2 exceeds every limit (0 + 2 > 1), state.stopped is True
    assert preflight(all_bad, Fraction(2), True)[0] == 'stop_flag'
    assert preflight(all_bad, Fraction(2), False)[0] == 'stopped'
    not_stopped = dataclasses.replace(all_bad, stopped=False)
    assert preflight(not_stopped, Fraction(2), False)[0] == 'task_budget'
    # task 0 + 2 <= 5, run 0 + 2 > 1, experiment 0 + 2 > 1 -> 'run_cap' comes first
    s = MeterState(Fraction(5), Fraction(1), Fraction(1), Fraction(0), Fraction(0),
                   Fraction(0), False, None)
    assert preflight(s, Fraction(2), False)[0] == 'run_cap'


def test_preflight_invalid_arguments():
    # Example 24: preflight(make_state(1, 10, 100), Fraction(-1), False) -> ValueError
    # Example 25: preflight(make_state(1, 10, 100), True, False) -> TypeError
    # "Raises TypeError if bound is not an int or Fraction (bool, float and Decimal included)
    #  or stop_flag is not a bool; ValueError if bound is negative"
    with pytest.raises(ValueError):
        preflight(make_state(1, 10, 100), Fraction(-1), False)
    with pytest.raises(TypeError):
        preflight(make_state(1, 10, 100), True, False)
    with pytest.raises(TypeError):
        preflight(make_state(1, 10, 100), 0.5, False)
    with pytest.raises(TypeError):
        preflight(make_state(1, 10, 100), Decimal('0.5'), False)
    with pytest.raises(TypeError):
        preflight(make_state(1, 10, 100), Fraction(1, 2), 1)


def test_preflight_pending_bound_example_26():
    # Example 26: s = preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1];
    #   preflight(s, Fraction(1, 4), False) -> ValueError
    s = preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1]
    with pytest.raises(ValueError):
        preflight(s, Fraction(1, 4), False)


# ---------------------------------------------------------------- record

def test_record_adds_charge_example_27():
    # Example 27: r = record(preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1],
    #   Fraction(1, 4)); (r.task_spent, r.run_spent, r.experiment_spent, r.stopped,
    #   r.pending_bound) == (Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), False, None)
    # "The input state is not modified."
    s = preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1]
    r = record(s, Fraction(1, 4))
    assert (r.task_spent, r.run_spent, r.experiment_spent, r.stopped, r.pending_bound) == \
        (Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), False, None)
    assert s.pending_bound == Fraction(1, 2)
    assert s.task_spent == Fraction(0)


def test_record_overrun_stops_examples_28_29():
    # Example 28: s = record(preflight(make_state(1, 10, 100), Fraction(1, 4), False)[1],
    #   Fraction(1, 2)); (s.stopped, preflight(s, 0, False)[0]) == (True, 'stopped')
    # Example 29: record(preflight(make_state(1, 10, 100), Fraction(1), False)[1],
    #   Fraction(5)).stopped == True
    # "If charge > pending_bound the returned state has stopped=True"
    s = record(preflight(make_state(1, 10, 100), Fraction(1, 4), False)[1], Fraction(1, 2))
    assert (s.stopped, preflight(s, 0, False)[0]) == (True, 'stopped')
    assert record(preflight(make_state(1, 10, 100), Fraction(1), False)[1],
                  Fraction(5)).stopped == True


def test_record_stopped_unchanged_when_within_bound():
    # "If charge > pending_bound the returned state has stopped=True; otherwise stopped is
    #  unchanged."  charge 1/2 <= pending 1, with stopped already True -> stays True
    # Also charge == bound is not > bound -> stopped stays False.
    s = MeterState(Fraction(10), Fraction(10), Fraction(10), Fraction(0), Fraction(0),
                   Fraction(0), True, Fraction(1))
    assert record(s, Fraction(1, 2)).stopped is True
    t = record(preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1], Fraction(1, 2))
    assert t.stopped is False


def test_record_invalid_arguments_examples_30_31():
    # Example 30: record(make_state(1, 10, 100), Fraction(1, 4)) -> ValueError (no approved call)
    # Example 31: record(preflight(make_state(1, 10, 100), 1, False)[1], -1) -> ValueError
    # "TypeError if charge is not an int or Fraction (bool, float and Decimal included)"
    with pytest.raises(ValueError):
        record(make_state(1, 10, 100), Fraction(1, 4))
    with pytest.raises(ValueError):
        record(preflight(make_state(1, 10, 100), 1, False)[1], -1)
    pending = preflight(make_state(1, 10, 100), 1, False)[1]
    with pytest.raises(TypeError):
        record(pending, 0.5)
    with pytest.raises(TypeError):
        record(pending, True)
    with pytest.raises(TypeError):
        record(pending, Decimal('0.5'))


def test_record_accumulates_to_limit_example_32():
    # Example 32: two calls of 3/10 and 7/10 -> (s.task_spent, s.run_spent)
    #   == (Fraction(1), Fraction(1)); 3/10 + 7/10 = 1, which equals task_budget 1 and is sent
    s = make_state(1, 10, 100)
    s = record(preflight(s, Fraction(3, 10), False)[1], Fraction(3, 10))
    s = record(preflight(s, Fraction(7, 10), False)[1], Fraction(7, 10))
    assert (s.task_spent, s.run_spent) == (Fraction(1), Fraction(1))


# ---------------------------------------------------------------- new_task / new_run

def test_new_task_example_33():
    # Example 33: s = new_task(record(preflight(make_state(1, 10, 100), 1, False)[1],
    #   Fraction(1, 2))); (s.task_spent, s.run_spent, s.experiment_spent)
    #   == (Fraction(0), Fraction(1, 2), Fraction(1, 2))
    # "task_spent reset to 0 and every other field unchanged, including run_spent,
    #  experiment_spent and stopped"
    before = record(preflight(make_state(1, 10, 100), 1, False)[1], Fraction(1, 2))
    s = new_task(before)
    assert (s.task_spent, s.run_spent, s.experiment_spent) == \
        (Fraction(0), Fraction(1, 2), Fraction(1, 2))
    assert s == dataclasses.replace(before, task_spent=Fraction(0))
    stopped = MeterState(Fraction(1), Fraction(10), Fraction(100), Fraction(1),
                         Fraction(2), Fraction(3), True, None)
    assert new_task(stopped).stopped is True


def test_new_run_example_34():
    # Example 34: s = record(preflight(make_state(10, 10, 100), Fraction(8), False)[1],
    #   Fraction(8)); t = new_run(s); (t.task_spent, t.run_spent, t.experiment_spent,
    #   preflight(t, Fraction(3), False)[0], preflight(new_task(s), Fraction(3), False)[0])
    #   == (Fraction(0), Fraction(0), Fraction(8), 'send', 'run_cap')
    # new_task(s): run 8 + 3 = 11 > 10 -> 'run_cap'; new_run: 3 <= 10, 3 <= 10, 8 + 3 <= 100
    s = record(preflight(make_state(10, 10, 100), Fraction(8), False)[1], Fraction(8))
    t = new_run(s)
    assert (t.task_spent, t.run_spent, t.experiment_spent,
            preflight(t, Fraction(3), False)[0],
            preflight(new_task(s), Fraction(3), False)[0]) == \
        (Fraction(0), Fraction(0), Fraction(8), 'send', 'run_cap')
    # "experiment_spent, the three limits and stopped unchanged"
    stopped = MeterState(Fraction(1), Fraction(10), Fraction(100), Fraction(1),
                         Fraction(2), Fraction(3), True, None)
    assert new_run(stopped) == dataclasses.replace(stopped, task_spent=Fraction(0),
                                                   run_spent=Fraction(0))


def test_new_task_and_new_run_refuse_pending_examples_35_36():
    # Example 35: new_task(preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1])
    #   -> ValueError
    # Example 36: new_run(preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1])
    #   -> ValueError
    pending = preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1]
    with pytest.raises(ValueError):
        new_task(pending)
    with pytest.raises(ValueError):
        new_run(pending)
