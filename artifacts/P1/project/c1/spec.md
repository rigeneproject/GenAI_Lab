# Specification: Budget meter: call charge, pre-flight check and usage recording

Module: `budget_meter.py`

Purpose: A pure module that computes the charge of a call in the prereg's unit (priced cost or total tokens), decides before each call whether it may be sent against the task budget, run cap, experiment cap and stop flag, remembers the bound of the approved call, and records reported usage against that bound, stopping the meter when usage exceeds it. It has explicit task and run boundaries. It is the arithmetic and decision core of the budget meter that V8 tests, with no I/O, so the stub member and the real adapters can share it. It does not mark a task as failed (R11); the runner does that when preflight refuses a call.

Constraints: RUN-4. At most 150 lines; imports only from the list of RUN-4; none of `open`, `exec`, `eval`, `compile`, `input`, `__import__`; pure functions; randomness only through `random.Random(seed)` with a seed passed as an argument.

## Functions

### `def call_charge(unit: str, input_tokens: int, output_tokens: int, price_in: Fraction | int | str | None = None, price_out: Fraction | int | str | None = None) -> Fraction`

unit 'cost': returns input_tokens * price_in + output_tokens * price_out exactly, with per-token prices converted to Fraction. unit 'tokens': returns Fraction(input_tokens + output_tokens). Cached-input discounts are not modelled: every input token is charged at price_in. Used both for the bound (with the maximum output tokens) and for the charge (with reported usage). Arguments are checked in signature order, and for each argument its type before its value, so the first failing argument decides which error is raised. Raises ValueError if unit is not 'cost' or 'tokens'; if unit is 'cost' and a price is None; if unit is 'tokens' and a price is given; if a token count or a price is negative; or if a price string is not of an accepted form. A string is accepted only if re.fullmatch finds one of the forms digits, digits.digits or digits/digits with a non-zero denominator, so '1/0', '1_0', ' 1 ' and '-1' raise ValueError. Raises TypeError if a token count is not an int or is a bool, or if a price is a bool, a float or a Decimal.

### `def make_state(task_budget: Fraction | int | str, run_cap: Fraction | int | str, experiment_cap: Fraction | int | str) -> MeterState`

Returns a frozen dataclass MeterState(task_budget, run_cap, experiment_cap, task_spent=0, run_spent=0, experiment_spent=0, stopped=False, pending_bound=None), all amounts as Fraction. Every limit follows the amount rules of call_charge for prices: int, Fraction or a string of an accepted form; bool, float and Decimal raise TypeError; a negative value or a string not of an accepted form raises ValueError. Limits are checked in signature order. Expected values in the examples are compared with ==, never by repr.

### `def preflight(state: MeterState, bound: Fraction | int, stop_flag: bool) -> tuple[str, MeterState]`

Returns (reason, new_state). reason is 'send' if the call may be sent, otherwise the first applicable reason in this order: 'stop_flag' if stop_flag is True; 'stopped' if state.stopped; 'task_budget' if task_spent + bound > task_budget; 'run_cap' if run_spent + bound > run_cap; 'experiment_cap' if experiment_spent + bound > experiment_cap. A bound that brings spending exactly to a limit is sent. On 'send', new_state is state with pending_bound set to bound; on any other reason, new_state equals state and nothing is pending, because a call refused by preflight is never sent and is never recorded. Raises TypeError if bound is not an int or Fraction (bool, float and Decimal included) or stop_flag is not a bool; ValueError if bound is negative; ValueError if state.pending_bound is not None, because the previous approved call has not been recorded. The input state is not modified.

### `def record(state: MeterState, charge: Fraction | int) -> MeterState`

Records the reported usage of the one call that preflight approved. Returns a new state with charge added to task_spent, run_spent and experiment_spent (a sent call counts at reported usage even if the provider refused or truncated it), and pending_bound reset to None. record compares the charge with the pending_bound stored by preflight; the caller does not pass the bound again. If charge > pending_bound the returned state has stopped=True; otherwise stopped is unchanged. The comparison is of aggregate charges in the budget unit, not of input and output token counts separately. Raises ValueError if state.pending_bound is None (no approved call) or charge is negative; TypeError if charge is not an int or Fraction (bool, float and Decimal included). The input state is not modified.

### `def new_task(state: MeterState) -> MeterState`

Returns a new state with task_spent reset to 0 and every other field unchanged, including run_spent, experiment_spent and stopped. Raises ValueError if state.pending_bound is not None.

### `def new_run(state: MeterState) -> MeterState`

Starts the next run of the same experiment: returns a new state with task_spent and run_spent reset to 0 and experiment_spent, the three limits and stopped unchanged. Raises ValueError if state.pending_bound is not None.

## Acceptance examples

1. Call: `call_charge('cost', 1000, 500, '0.000003', '0.000015')`
   Expected: `== Fraction(21, 2000)`
2. Call: `call_charge('tokens', 1000, 500)`
   Expected: `== Fraction(1500)`
3. Call: `call_charge('cost', 0, 0, '0.1', '0.2')`
   Expected: `== Fraction(0)`
4. Call: `call_charge('cost', 2, 0, '3/4', '1')`
   Expected: `== Fraction(3, 2)`
5. Call: `call_charge('cost', 1000, 500)`
   Expected: `ValueError`
6. Call: `call_charge('tokens', 10, 5, '0.1', '0.1')`
   Expected: `ValueError`
7. Call: `call_charge('euros', 10, 5, '0.1', '0.1')`
   Expected: `ValueError`
8. Call: `call_charge('cost', -1, 0, '1', '1')`
   Expected: `ValueError`
9. Call: `call_charge('cost', -1, 0, 0.5, '1')`
   Expected: `ValueError (input_tokens is checked before price_in)`
10. Call: `call_charge('cost', 1, 0, 0.5, '1')`
   Expected: `TypeError`
11. Call: `call_charge('cost', 1, 0, Decimal('0.1'), '1')`
   Expected: `TypeError`
12. Call: `call_charge('tokens', True, 0)`
   Expected: `TypeError`
13. Call: `call_charge('cost', 1, 1, '1_0', '1')`
   Expected: `ValueError`
14. Call: `call_charge('cost', 1, 1, '1/0', '1')`
   Expected: `ValueError`
15. Call: `make_state('1', 10, 100)`
   Expected: `== MeterState(Fraction(1), Fraction(10), Fraction(100), Fraction(0), Fraction(0), Fraction(0), False, None)`
16. Call: `make_state(-1, 10, 100)`
   Expected: `ValueError`
17. Call: `make_state('1/0', 10, 100)`
   Expected: `ValueError`
18. Call: `make_state(True, 10, 100)`
   Expected: `TypeError`
19. Call: `r, s = preflight(make_state(1, 10, 100), Fraction(1), False); (r, s.pending_bound)`
   Expected: `== ('send', Fraction(1)) (bound exactly equal to the task budget)`
20. Call: `preflight(make_state(1, 10, 100), Fraction(3, 2), False)`
   Expected: `== ('task_budget', make_state(1, 10, 100))`
21. Call: `preflight(MeterState(Fraction(5), Fraction(10), Fraction(100), Fraction(0), Fraction(9), Fraction(9), False, None), Fraction(2), False)[0]`
   Expected: `== 'run_cap'`
22. Call: `preflight(MeterState(Fraction(5), Fraction(10), Fraction(100), Fraction(0), Fraction(0), Fraction(99), False, None), Fraction(2), False)[0]`
   Expected: `== 'experiment_cap'`
23. Call: `preflight(make_state(1, 10, 100), Fraction(0), True)[0]`
   Expected: `== 'stop_flag'`
24. Call: `preflight(make_state(1, 10, 100), Fraction(-1), False)`
   Expected: `ValueError`
25. Call: `preflight(make_state(1, 10, 100), True, False)`
   Expected: `TypeError`
26. Call: `s = preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1]; preflight(s, Fraction(1, 4), False)`
   Expected: `ValueError (the approved call has not been recorded)`
27. Call: `r = record(preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1], Fraction(1, 4)); (r.task_spent, r.run_spent, r.experiment_spent, r.stopped, r.pending_bound)`
   Expected: `== (Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), False, None)`
28. Call: `s = record(preflight(make_state(1, 10, 100), Fraction(1, 4), False)[1], Fraction(1, 2)); (s.stopped, preflight(s, 0, False)[0])`
   Expected: `== (True, 'stopped')`
29. Call: `record(preflight(make_state(1, 10, 100), Fraction(1), False)[1], Fraction(5)).stopped`
   Expected: `== True`
30. Call: `record(make_state(1, 10, 100), Fraction(1, 4))`
   Expected: `ValueError (no approved call)`
31. Call: `record(preflight(make_state(1, 10, 100), 1, False)[1], -1)`
   Expected: `ValueError`
32. Call: `s = make_state(1, 10, 100); s = record(preflight(s, Fraction(3, 10), False)[1], Fraction(3, 10)); s = record(preflight(s, Fraction(7, 10), False)[1], Fraction(7, 10)); (s.task_spent, s.run_spent)`
   Expected: `== (Fraction(1), Fraction(1))`
33. Call: `s = new_task(record(preflight(make_state(1, 10, 100), 1, False)[1], Fraction(1, 2))); (s.task_spent, s.run_spent, s.experiment_spent)`
   Expected: `== (Fraction(0), Fraction(1, 2), Fraction(1, 2))`
34. Call: `s = record(preflight(make_state(10, 10, 100), Fraction(8), False)[1], Fraction(8)); t = new_run(s); (t.task_spent, t.run_spent, t.experiment_spent, preflight(t, Fraction(3), False)[0], preflight(new_task(s), Fraction(3), False)[0])`
   Expected: `== (Fraction(0), Fraction(0), Fraction(8), 'send', 'run_cap')`
35. Call: `new_task(preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1])`
   Expected: `ValueError`
36. Call: `new_run(preflight(make_state(1, 10, 100), Fraction(1, 2), False)[1])`
   Expected: `ValueError`
