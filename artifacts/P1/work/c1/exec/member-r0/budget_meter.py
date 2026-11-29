"""Budget meter: call charge, pre-flight check and usage recording (pure, no I/O)."""
from __future__ import annotations

import re
from dataclasses import dataclass, replace
from decimal import Decimal
from fractions import Fraction

_FORM = re.compile(r"[0-9]+(\.[0-9]+)?|[0-9]+/[0-9]+")


@dataclass(frozen=True)
class MeterState:
    task_budget: Fraction
    run_cap: Fraction
    experiment_cap: Fraction
    task_spent: Fraction = Fraction(0)
    run_spent: Fraction = Fraction(0)
    experiment_spent: Fraction = Fraction(0)
    stopped: bool = False
    pending_bound: Fraction | None = None


def _check_amount_type(x):
    """TypeError unless x is an int, Fraction or str (bool, float, Decimal excluded)."""
    if isinstance(x, bool) or isinstance(x, (float, Decimal)):
        raise TypeError("amount must be int, Fraction or str, not %s" % type(x).__name__)
    if not isinstance(x, (int, Fraction, str)):
        raise TypeError("amount must be int, Fraction or str, not %s" % type(x).__name__)


def _amount(x) -> Fraction:
    """Convert an amount (type already acceptable or not) to a non-negative Fraction."""
    _check_amount_type(x)
    if isinstance(x, str):
        if _FORM.fullmatch(x) is None:
            raise ValueError("price string not of an accepted form: %r" % (x,))
        if "/" in x:
            num, den = x.split("/")
            if int(den) == 0:
                raise ValueError("zero denominator: %r" % (x,))
            value = Fraction(int(num), int(den))
        else:
            value = Fraction(x)
    else:
        value = Fraction(x)
    if value < 0:
        raise ValueError("amount must not be negative")
    return value


def _count(n) -> int:
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("token count must be an int")
    if n < 0:
        raise ValueError("token count must not be negative")
    return n


def _number(x, what: str) -> Fraction:
    """A bound or charge: int or Fraction only, non-negative checked by the caller."""
    if isinstance(x, bool) or not isinstance(x, (int, Fraction)):
        raise TypeError("%s must be an int or Fraction" % what)
    return Fraction(x)


def call_charge(unit, input_tokens, output_tokens, price_in=None, price_out=None) -> Fraction:
    if not isinstance(unit, str):
        raise TypeError("unit must be a str")
    if unit not in ("cost", "tokens"):
        raise ValueError("unit must be 'cost' or 'tokens'")
    n_in = _count(input_tokens)
    n_out = _count(output_tokens)
    prices = []
    for price in (price_in, price_out):
        if price is None:
            if unit == "cost":
                raise ValueError("price required for unit 'cost'")
            prices.append(None)
            continue
        _check_amount_type(price)
        if unit == "tokens":
            raise ValueError("no price allowed for unit 'tokens'")
        prices.append(_amount(price))
    if unit == "tokens":
        return Fraction(n_in + n_out)
    return n_in * prices[0] + n_out * prices[1]


def make_state(task_budget, run_cap, experiment_cap) -> MeterState:
    t = _amount(task_budget)
    r = _amount(run_cap)
    e = _amount(experiment_cap)
    return MeterState(t, r, e)


def preflight(state: MeterState, bound, stop_flag):
    b = _number(bound, "bound")
    if not isinstance(stop_flag, bool):
        raise TypeError("stop_flag must be a bool")
    if b < 0:
        raise ValueError("bound must not be negative")
    if state.pending_bound is not None:
        raise ValueError("the previous approved call has not been recorded")
    if stop_flag:
        return "stop_flag", state
    if state.stopped:
        return "stopped", state
    if state.task_spent + b > state.task_budget:
        return "task_budget", state
    if state.run_spent + b > state.run_cap:
        return "run_cap", state
    if state.experiment_spent + b > state.experiment_cap:
        return "experiment_cap", state
    return "send", replace(state, pending_bound=b)


def record(state: MeterState, charge) -> MeterState:
    c = _number(charge, "charge")
    if state.pending_bound is None:
        raise ValueError("no approved call to record")
    if c < 0:
        raise ValueError("charge must not be negative")
    return replace(
        state,
        task_spent=state.task_spent + c,
        run_spent=state.run_spent + c,
        experiment_spent=state.experiment_spent + c,
        stopped=True if c > state.pending_bound else state.stopped,
        pending_bound=None,
    )


def new_task(state: MeterState) -> MeterState:
    if state.pending_bound is not None:
        raise ValueError("an approved call has not been recorded")
    return replace(state, task_spent=Fraction(0))


def new_run(state: MeterState) -> MeterState:
    if state.pending_bound is not None:
        raise ValueError("an approved call has not been recorded")
    return replace(state, task_spent=Fraction(0), run_spent=Fraction(0))
