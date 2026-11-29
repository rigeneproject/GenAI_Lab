# Specification: Paired bootstrap interval and comparison label (METHOD 6.1)

Module: `paired_bootstrap.py`

Purpose: A pure, seeded module that turns per-task, per-run scores of two arms into the exact paired mean difference, the 95 % percentile bootstrap interval with 2,000 resamples, and one of the five outcomes named in PREREG-E0 4 V9 (a). It is the statistics component that PREREG-E0 2 lists, and V9 can check it before it ever sees real results. It applies the decision rule only: it does not check the sample conditions of CHARTER 6, does not split by family, and admits nothing by itself.

Constraints: RUN-4. At most 150 lines; imports only from the list of RUN-4; none of `open`, `exec`, `eval`, `compile`, `input`, `__import__`; pure functions; randomness only through `random.Random(seed)` with a seed passed as an argument.

## Functions

### `def task_differences(scores_x: dict[str, list[float]], scores_y: dict[str, list[float]]) -> list[float]`

Each dict maps a task id to that arm's run scores on the task. For every task id, in ascending sorted order of the ids, the function returns mean(scores_x[t]) - mean(scores_y[t]), with each mean computed as math.fsum(runs) / len(runs). Raises ValueError in these cases: the two key sets differ; there are no tasks; a task has an empty run list in either arm; a score is not an int or float, or is a bool; a score is NaN or lies outside [0, 1]. A task may have different numbers of runs in the two arms.

### `def observed_difference(scores_x: dict[str, list[float]], scores_y: dict[str, list[float]]) -> Fraction`

Validates its arguments exactly as task_differences does, with the same errors. For each task t, d_t is the sum of Fraction(score) over scores_x[t] divided by len(scores_x[t]), minus the same quantity for scores_y[t]; each score is converted by Fraction(score), which is exact. Returns the exact mean of d_t over all tasks as a fractions.Fraction. It is used for the 5-point threshold, so that the comparison is exact for scores 0 and 1.

### `def resample_means(diffs: list[float], seed: int, resamples: int) -> list[float]`

Let n = len(diffs) and rng = random.Random(seed). For b = 0..resamples-1 in order, draws n indices by calling rng.randrange(n) n times and appends math.fsum(diffs[i] for the drawn i) / n. Returns the list of means in draw order, not sorted. Raises TypeError when an element of diffs is not an int or float or is a bool, and when seed or resamples is not an int or is a bool. Raises ValueError when diffs is empty, when an element is NaN or infinite, and when resamples < 1. The input is not modified.

### `def percentile_interval(means: list[float]) -> tuple[float, float]`

Sorts a copy of means ascending as m[0..B-1], with B = len(means). For p in (0.025, 0.975), let h = (B - 1) * p and k = floor(h); the quantile is m[k] + (h - k) * (m[k+1] - m[k]), and m[k] when k = B - 1. Returns (lower, upper). The input is not modified. Raises ValueError when means is empty or holds a NaN.

### `def bootstrap_interval(diffs: list[float], seed: int) -> tuple[float, float]`

Paired percentile bootstrap with module constant RESAMPLES = 2000. Validates diffs and seed first, with the same errors as resample_means. If all values of diffs are equal, returns (float(diffs[0]), float(diffs[0])) without drawing from the generator. Otherwise returns percentile_interval(resample_means(diffs, seed, RESAMPLES)). The same diffs and seed always give the same result.

### `def compare(scores_x: dict[str, list[float]], scores_y: dict[str, list[float]], seed: int) -> dict`

Computes diffs = task_differences(scores_x, scores_y), observed_exact = observed_difference(scores_x, scores_y) and (lower, upper) = bootstrap_interval(diffs, seed). Returns {'observed': float(observed_exact), 'observed_exact': observed_exact, 'lower': lower, 'upper': upper, 'label': label}. The label is the first rule that matches, checked in this order: 'deterministic' if lower == upper; 'harm' if upper < 0; 'admit' if lower > 0 and observed_exact >= Fraction(1, 20), with no tolerance; 'below_threshold' if lower > 0; 'interval_includes_zero' otherwise. The labels are the five outcomes of PREREG-E0 4 V9 (a); 'deterministic' is the CHARTER 6 word for the V9 (a) outcome 'zero width'. 'admit' means only that the rule "X > Y" of METHOD 6.1 step 4 is met on the tasks passed in. The label is computed over the tasks passed in only: harm on a preregistered family is found only by calling compare() once per family with that family's tasks. Errors propagate.

### `def meets_rule_against_both(scores_d: dict[str, list[float]], scores_b: dict[str, list[float]], scores_c: dict[str, list[float]], seed: int) -> bool`

Returns True if and only if compare(scores_d, scores_b, seed)['label'] == 'admit' and compare(scores_d, scores_c, seed)['label'] == 'admit'. The same seed is used for both comparisons. It checks only the decision rule of METHOD 6.1 step 5. It does not check the sample conditions of CHARTER 6 (number of tasks, families, runs per task and arm), so a True result is not by itself a finding of superadditivity. Errors propagate.

### `def degenerate_level(solve_rates: list[float]) -> str`

solve_rates holds the fraction of held-out tasks solved by each arm of the experiment. Returns 'floor' if every rate is < 0.05, 'ceiling' if every rate is > 0.95, and 'informative' otherwise. The boundaries themselves (0.05 and 0.95) are informative. Raises ValueError for an empty list, a rate outside [0, 1], a NaN, or a bool or non-numeric rate.

## Acceptance examples

1. Call: `task_differences({'b': [1, 1], 'a': [1, 0]}, {'a': [0, 0], 'b': [1, 0]})`
   Expected: `[0.5, 0.5] (task 'a' first, then 'b')`
2. Call: `task_differences({'a': [1]}, {'b': [1]})`
   Expected: `ValueError (key sets differ)`
3. Call: `task_differences({}, {})`
   Expected: `ValueError (no tasks)`
4. Call: `task_differences({'a': [1.5]}, {'a': [0]})`
   Expected: `ValueError (score outside [0, 1])`
5. Call: `task_differences({'a': []}, {'a': [0]})`
   Expected: `ValueError (empty run list)`
6. Call: `observed_difference({'a': [1, 0, 1], 'b': [0]}, {'a': [0, 0, 0], 'b': [0]})`
   Expected: `Fraction(1, 3)`
7. Call: `observed_difference({'a': [1]}, {'b': [1]})`
   Expected: `ValueError (key sets differ)`
8. Call: `percentile_interval([float(i) for i in range(41)])`
   Expected: `(1.0, 39.0)`
9. Call: `percentile_interval([float(i) for i in range(1999, -1, -1)])`
   Expected: `(49.975, 1949.025), each within 1e-9 (input given in descending order)`
10. Call: `percentile_interval([3.0])`
   Expected: `(3.0, 3.0)`
11. Call: `percentile_interval([])`
   Expected: `ValueError`
12. Call: `resample_means([0.0, 1.0, 2.0, 3.0], 7, 1)`
   Expected: `[m] where r = random.Random(7), idx = [r.randrange(4) for _ in range(4)] and m = math.fsum([0.0, 1.0, 2.0, 3.0][i] for i in idx) / 4`
13. Call: `resample_means([1.0], 3, 5)`
   Expected: `[1.0, 1.0, 1.0, 1.0, 1.0]`
14. Call: `resample_means([0.0, 1.0], 1, 0)`
   Expected: `ValueError (resamples < 1)`
15. Call: `bootstrap_interval([0.25] * 10, 1)`
   Expected: `(0.25, 0.25)`
16. Call: `bootstrap_interval([], 1)`
   Expected: `ValueError`
17. Call: `bootstrap_interval([0.0, float('inf')], 1)`
   Expected: `ValueError (infinite difference)`
18. Call: `bootstrap_interval([True, 0.0], 1)`
   Expected: `TypeError (bool difference)`
19. Call: `bootstrap_interval([0.0, 1.0], True)`
   Expected: `TypeError (seed is a bool)`
20. Call: `bootstrap_interval([0.0, 1.0, 0.0, 1.0], 7)`
   Expected: `equal to percentile_interval(resample_means([0.0, 1.0, 0.0, 1.0], 7, 2000)); the same tuple on a second call; 0.0 <= lower <= upper <= 1.0`
21. Call: `compare({'a': [1], 'b': [1], 'c': [1]}, {'a': [0], 'b': [0], 'c': [0]}, 5)['label']`
   Expected: `'deterministic' (all diffs equal 1, so the interval has zero width)`
22. Call: `compare(X, Y, 20261129) with 200 tasks 't000'..'t199', one run each; X solves tasks 0-59, Y solves tasks 0-39`
   Expected: `label 'admit'; observed_exact == Fraction(1, 10); lower > 0`
23. Call: `compare(Y, X, 20261129) with X and Y as in the previous example`
   Expected: `label 'harm'; observed_exact == Fraction(-1, 10); upper < 0`
24. Call: `compare(X, Y, 20261129) with 200 tasks, one run each; X solves tasks 0-29, Y solves tasks 0-19`
   Expected: `label 'admit'; observed_exact == Fraction(1, 20) (exactly at the 5-point threshold)`
25. Call: `compare(X, Y, 20261129) with 200 tasks, one run each; X solves tasks 0-28, Y solves tasks 0-19`
   Expected: `label 'below_threshold'; observed_exact == Fraction(9, 200); lower > 0`
26. Call: `compare(X, Y, 20261129) with 1000 tasks, one run each; X solves tasks 0-39, Y solves none`
   Expected: `label 'below_threshold' (observed 0.04, lower > 0)`
27. Call: `compare(X, Y, 20261129) with 200 tasks, one run each; X solves only tasks 0-9, Y solves only tasks 10-17`
   Expected: `label 'interval_includes_zero' (observed 0.01)`
28. Call: `meets_rule_against_both(D, B, C, 20261129) where D solves tasks 0-59 of 200, B solves tasks 0-39 and C solves tasks 0-29, one run each`
   Expected: `True`
29. Call: `meets_rule_against_both(D, B, C, 20261129) where D solves tasks 0-59 of 200, B solves tasks 0-39 and C solves tasks 0-59`
   Expected: `False (against C the label is 'deterministic')`
30. Call: `meets_rule_against_both(D, B, C, 20261129) with 10 tasks, one run each; D solves tasks 0-9, B and C solve tasks 0-4`
   Expected: `True (the function checks the decision rule only; the sample conditions of CHARTER 6 are not checked)`
31. Call: `degenerate_level([0.04, 0.03])`
   Expected: `'floor'`
32. Call: `degenerate_level([0.96, 0.99])`
   Expected: `'ceiling'`
33. Call: `degenerate_level([0.05, 0.01])`
   Expected: `'informative'`
34. Call: `degenerate_level([])`
   Expected: `ValueError`
35. Call: `degenerate_level([1.2])`
   Expected: `ValueError`
