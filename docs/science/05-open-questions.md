# Open questions on the fixed texts

Status: register. Opened by the maintainer's decision of 2026-11-29 (correction C19;
[`LEDGER.md`](../../LEDGER.md)). In pilot P1 the collective built trial versions of the
budget meter and of the statistics module. Each build met places where the charter, the
method or `PREREG-E0` does not say what the code must do
([`REPORT-P1.md`](../../reports/REPORT-P1.md) F9 and §10). They are listed here, one
decision each.

Only the maintainer decides a question. A decision is written in this file and in the
ledger, and the text concerned is then amended: the charter by its §9, the method directly,
`PREREG-E0` before its approval. Until a question is decided, tasks T1.5 and T1.6 cannot be
closed, and a laboratory cycle that meets the question stops at its maintainer's gate
([`06-laboratory-cycle.md`](../engineering/06-laboratory-cycle.md) §3).

Q12 was added on 2026-11-30, on the maintainer's instruction, from the review of this
repository written in a parallel laboratory
([`REVIEW-GPT-LAB.md`](../../reports/REVIEW-GPT-LAB.md) §4, statement 2).

The order is the one the review asked for: first the questions whose answer can change an
admission. "Built in P1" is what the trial module did; it binds nobody. The last column is
a recommendation of the orchestrator, who is not independent of the builds.

## Questions that can change an admission

| # | Question | Text concerned | Options | Built in P1 | Recommended |
|---|---|---|---|---|---|
| Q1 | Who checks the conditions on the sample: at least 200 tasks, 4 families and 2 runs per task and arm? | charter §6, "Never fewer than 200 tasks from at least 4 families, with at least 2 independent runs per task and arm." | (a) the function that answers for an admission refuses a sample outside the conditions, and the function that only computes an interval does not; (b) the runner checks before it calls the statistics; (c) nobody: the report states the sample | no check; one run per task accepted | (a) |
| Q2 | Which definition of the 2.5th and 97.5th percentiles of the 2,000 resampled means? | method §6.1, step 3 | (a) order statistics: the 50th and the 1,951st of the sorted means; (b) linear interpolation between ranks, at position (B − 1) × p | (b) | (a): it can be checked by hand in V9 (a) |
| Q3 | How are tasks resampled? The method fixes exact values and the run time of V9. | method §6.1, "Resample tasks with replacement 2,000 times" | (a) the standard-library generator, seeded once per comparison, one draw of n task indices per resample, tasks in sorted order of identifier; (b) a faster method on counts, for outcomes of 0 or 1 only | (a), one index at a time | (a) |
| Q4 | Is a zero-width interval that lies below 0 also harm? | charter §6, "Harm: the interval of the difference lies entirely below 0", and "a zero-width interval is reported as 'deterministic' and cannot admit an element" | (a) both: the outcome is harm and is marked deterministic; (b) deterministic only, with the sign left in the observed difference | (b) | (a): a loss without variation is still a loss |
| Q5 | Does "ceiling (> 95 %)" mean every arm or any arm? | charter §6, "Results at floor (< 5 % solved in all arms) or ceiling (> 95 %) are uninformative." | (a) every arm, as for the floor; (b) any arm | (a) | (a) |
| Q12 | What does the function that computes an interval call an outcome above the threshold, when nobody has checked the sample? | charter §6, "'X > Y' means both"; `PREREG-E0` V9 (a), the names of the outcomes | (a) the function that only computes an interval returns `above_threshold`, and `admit` is returned only by the function that answers for an admission, after the conditions of Q1; (b) one name, `admit`, in both | (b): `compare` returns `admit` on three tasks with one run each | (a), with Q1 (a); the name joins those of Q6 |

## Questions on names, seeds and the budget meter

| # | Question | Text concerned | Options | Built in P1 | Recommended |
|---|---|---|---|---|---|
| Q6 | What are the five outcomes called in code and reports? | `PREREG-E0` V9 (a), "admit, interval includes zero, below threshold, zero width, harm" | (a) `admit`, `interval_includes_zero`, `below_threshold`, `deterministic`, `harm`; (b) other names | (a) | (a) |
| Q7 | How do the seeds of the simulated experiments and of their bootstraps derive from 20261129, and do the two comparisons of superadditivity share one? | `PREREG-E0` §5, "Seed of the simulations in V9" | (a) one seed per simulated experiment, derived from 20261129, the condition and the index of the experiment by a formula written in the prereg; the two comparisons of one experiment share it, so that both intervals rest on the same resampled tasks; (b) one generator consumed in sequence | one seed per call, shared by the two comparisons; derivation left to the caller | (a) |
| Q8 | In which unit are the caps of the run and of the experiment when the charge is counted in tokens? | method §2, "Caps in currency for the run and for the experiment" | (a) in the unit of the experiment: currency, or tokens when a member is local; (b) always in currency | (a) | (a), with method §2 amended |
| Q9 | Which reasons does a refusal report when several apply, and in which order? | `PREREG-E0` V8 (b) | (a) every reason that applies, in a fixed order: stop flag, stopped meter, task budget, run cap, experiment cap; (b) only the first in that order | (b) | (a) |
| Q10 | In V8 (d), is "reported usage exceeds its bound" judged on the total charge or on input and output tokens separately? | `PREREG-E0` V8 (d) | (a) on the total charge, in the unit of the experiment; (b) on each of the two counts | (a) | (a) |

## Decided

| # | Question | Decision | Date | Text amended |
|---|---|---|---|---|
| Q11 | Does the check of superadditivity validate both comparisons before it answers? In P1 it returned a negative verdict without looking at the second comparison when the first already failed, and one test of the tester expected an error. | Yes. Data that are invalid for either comparison give an error and never a negative decision: a valid comparison with a negative outcome and an experiment with invalid data are different things. One test for each case. No fault is assigned to the coder or to the tester of P1: the specification supported both readings. | 2026-11-29 | `PREREG-E0` V9 (d) |
