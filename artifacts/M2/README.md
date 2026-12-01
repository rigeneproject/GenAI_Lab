# M2 — Version 3 of the mathematical model, run against M1 and M0

A numerical run of a third version of the mathematical model, on the tasks and draws of
[M0](../M0/README.md) and [M1](../M1/README.md). Requested by the maintainer on 2026-11-30,
outside the sequence of gates (task T0.25 of [`TASKS.md`](../../TASKS.md)), together with a
review of three other formulations of the same specification that the maintainer collected
in `docs/Architettura matematica del GenAI Lab.txt`.

Nothing here is evidence for a hypothesis and nothing here admits an element (charter R2).
The tasks are synthetic and in-house (R13), no model is called and nothing is spent. Every
value of `Parameters` in the script is an assumption of the builder, not a measurement. The
price of a delivered wrong answer (`error_price`, one solved task) is one more assumption,
and the one on which the sign of most results below depends: a scenario repeats the run with
a price of three.

## Content

| Path | Content |
|---|---|
| [`model_run.py`](model_run.py) | the three versions of the model, the arms, the checks and the expectations written before the first run; standard library only |
| [`result.json`](result.json) | its output: four checks, the comparison with the stored results of M0 and M1, 60 cycles by 1,000 replications, 600 cycles by 100, what each flag is worth (300 cycles by 200), three scenarios of 300 cycles by 100 |
| [`table_check.py`](table_check.py) | a check written after the first run, so post-hoc (R8): the request table when requests to non-owners are bought for it |
| [`table_check.json`](table_check.json) | its output |
| [`other_formulations_check.py`](other_formulations_check.py) | takes the two scripts of the other formulations out of the text in `docs/`, runs them as they are, then with what they should respond to taken away; needs numpy |
| [`other_formulations_check.json`](other_formulations_check.json) | its output |
| [`SHA256SUMS`](SHA256SUMS) | checksums of the files above |

## Running it

```
python -B artifacts/M2/model_run.py --sections check,base,flags --commit "$(git rev-parse HEAD)"
python -B artifacts/M2/model_run.py --sections long,scenarios --commit "$(git rev-parse HEAD)"
python -B artifacts/M2/table_check.py
python -B artifacts/M2/other_formulations_check.py
```

About three minutes in all on the maintainer's notebook. The sections of `result.json`,
`table_check.json` and `other_formulations_check.json` are the same, value for value, on
Python 3.10.12 (the maintainer's machine, numpy 2.2.6) and Python 3.13.18 (the builder's
workspace, numpy 2.5.3). `model_run.py` exits with 1 if a check fails or if an arm kept from
M0 or M1 does not reproduce its stored result.

## What version 3 changes

Numbered after the five corrections of version 2.

6. **A delivered error has a price.** U = Y − `error_price` · X − price · cost, with X = 1
   when an answer is delivered and is wrong. In M0 and M1 a wrong answer and no answer were
   worth the same. The laboratory still delivers every answer it assembles.
7. **The filter.** One flag per trial, in turn; the paired differences of a flag accumulate
   (at most forty) while the protocol in force does not change; a change is admitted when
   the whole interval is above zero and at least one replay differs; no bonus for a shorter
   protocol; each flag has its first trial by cycle 30.
8. **Trust in parts taken from a record.** An estimate of the chance that a taken part is
   right, fitted on delivered answers only; parts are taken when the expected U of taking
   them, at that estimate plus one standard deviation, is above that of live work.
9. **The request table.** An entry changes only when the task is solved, against the
   verified answer; the step is one over the number of graded answers; requests after the
   first carry a bonus for members with few graded answers. No request is added.

Corrections 7 to 9 were agreed with the maintainer. Correction 6 is taken from the
formulation of the builder of the parallel laboratory ("Versione 2" in the text in `docs/`:
an error costs one point, a verification a quarter), together with the three-way reading of
an interval and the rule that only a verified outcome teaches.

## Arms

| Arm | What it is |
|---|---|
| `best_single`, `ensemble` | the baselines of M0 |
| `lab_static`, `lab_full` | the static and the full laboratory of M0 |
| `v2_full` | the full laboratory of M1 |
| `v3_full` | version 3 |
| `v3_no_error_price` | version 3 deciding with the utility of M1 |
| `v3_old_gate` | version 3 with the filter of M1 |
| `v3_gate_single_look` | version 3 with the filter as announced (one flag per trial, no admission without a different replay) and nothing more |
| `v3_blind_transfer` | version 3 that always takes the parts a record offers, as M1 did |
| `v3_exact_reuse_only` | version 3 that never takes them |
| `v3_old_table` | version 3 with the request table of M1 |
| `v3_fixed…` (section `flags`) | version 3 without search, from the starting protocol and from each single flip of it |

## Deviations

- Correction 6 was not among the three corrections agreed. It was added before the first run
  because Correction 8 has nothing to decide without it: the stored result of M1 shows that
  with weak transfer version 2 solved fewer tasks than without transfer and had the higher
  yield per cost.
- Correction 9 was agreed as "exploratory requests to non-owners". The script steers the
  requests it would make anyway and adds none, on the builder's estimate that a bought
  request does not pay back. `table_check.py` tries the agreed reading. It was written after
  the first run, so it is post-hoc (R8); its own expectations were written before its run.
- The run itself has no deviation: mechanisms, values and expectations were fixed before the
  first run of `model_run.py`.

## Readings

All figures are means over replications with their standard errors; contrasts are paired.
"Net yield per cost" is (solved − `error_price` · delivered wrong) / cost, with the cost of
the search included.

1. **A third of the cycles end with a wrong answer delivered, in every version.** Over 60
   cycles: version 2 solves 58.4 % and delivers a wrong answer in 32.6 %; version 3, 56.0 %
   and 32.0 %; the full laboratory of M0, 46.9 % and 40.5 %. The two baselines and the
   static laboratory deliver more wrong answers than right ones (best single member 20.3 %
   and 21.7 %; ensemble 23.8 % and 55.4 %; static laboratory 31.3 % and 43.3 %): at a price
   of one their net yield is below zero. Neither M0 nor M1 reported this.
2. **Version 3 as a whole is not better than version 2.** Net yield per cost over 600
   cycles: 0.2443 against 0.2413, a difference of +0.0030 ± 0.0091. Over the first 60
   cycles: 0.0691 against 0.0808, −0.0117 ± 0.0025. It delivers slightly fewer wrong
   answers (−1.1 ± 0.4 points over 600 cycles). Against M0 the gain of both is large
   (0.2443 against 0.0097).
3. **The rule of trust is an insurance, and its premium is paid at the start.** With weak
   transfer (fidelity 0.5) always taking the parts gives a net yield per cost below zero
   (−0.0188; version 2: −0.0324) and version 3 a positive one (0.0481), with 15 points fewer
   wrong answers; never taking them does better still (0.0709). At fidelity 0.8 version 3
   is below "always take" by 0.0120 ± 0.0025 over 60 cycles and by 0.0217 ± 0.0079 over
   600, and by nothing measurable in the last 300 (−0.0065 ± 0.0119): the estimate starts
   at one half and the laboratory declines parts while it climbs. At 0.95 the two are
   equal. The estimate itself is close after the first hundred cycles: 0.71 to 0.75
   against 0.71 to 0.73 measured (fidelity 0.8), 0.43 to 0.44 against 0.38 to 0.47 (0.5),
   0.85 to 0.86 against 0.83 to 0.84 (0.95).
4. **Pricing an error changes little while every answer is delivered.** Version 3 keeps its
   review rate at 0.40 at cycle 600, where the same laboratory without the price lets it
   fall to 0.10; wrong answers are 1.0 ± 0.3 points fewer. At a price of three every arm
   has a net yield below zero, version 3 included (−0.0424): tasks with four disciplines
   are answered wrongly more often than rightly (version 3, first 60 cycles: 36 % solved,
   43 % delivered wrong) and nothing in the model lets the laboratory withhold an answer.
5. **The filter does what it was written for, and there was nothing left to protect.** No
   change is admitted without a different replay (the filter of M1 on the same laboratory:
   0.24 such admissions per run of 600 cycles, and 0.49 that change two flags). The step
   with no effect is removed sooner, not later: at cycle 60 it is still on in 8 % of the
   runs, against 48 %. "Declared owner first" is removed in 1 % of the 1,000 runs of 60
   cycles and in none of the 100 runs of 600 (filter of M1 on the same laboratory: 12 % and
   39 %). But section `flags` shows that in version 3 that flag is
   worth nothing either way (−0.0042 ± 0.0062 for keeping it): the table now learns the
   owners by itself. Accumulating the evidence adds nothing over the filter as announced
   (+0.0002 ± 0.0088), and the stricter reading leaves the step with no effect on in 4 % of
   the runs for all 600 cycles. Net yield per cost against the filter of M1: +0.0134 ±
   0.0100.
6. **The request table still does not know the second holders, and it does not matter.**
   Version 3 grades 11 answers of non-owners per run of 600 cycles, over 30 pairs of
   non-owner and discipline: it works 0.46 disciplines live per cycle, asks a non-owner
   134 times, and 8 % of those requests fall in a solved task. The member with the second
   discipline is alone on top of the non-owners in 28 % of the disciplines at cycle 600
   (table of M1: 33 %). The post-hoc check buys 237 requests per run: 53 %, and a gap of
   0.25 between the mean entries (0.08 without). Solved tasks: −0.2 ± 0.5 points. Net yield
   per cost: −0.054 ± 0.009, a fifth less. The new table as stored is worth +1.0 ± 0.5
   points of solved tasks and −0.8 ± 0.4 of wrong answers over 600 cycles, most likely
   through the choice of the reviewer.
7. **Unchanged.** The fall of the solved share at the change of regime (20.8 points; M1
   20.7; M0 20.1). The cost of the search (0.67 of the live cost over 60 cycles, 0.21 over
   600; M1 0.53 and 0.20).

### Checks

- Closed form (T7 of version 1), as in M0 and M1: passed.
- Rules worked out by hand: ten identical replays admit nothing, with or without the bonus
  of M1; the fit of trust recovers 0.60 and 0.75 from 20,000 delivered answers (0.6003,
  0.7402); a worked case of the expected gain; one graded answer on a starting entry.
- Replay: 9,600 live cycles of the eight searched arms replayed at once from their record,
  none different.
- Nothing to gain: with no competence no arm solves anything (0 of 36,000 tasks); with equal
  competence, perfect integration and no familiarity the two tables differ by −0.012 ±
  0.011.
- Arms kept from earlier runs: 820 values of M0 and 3,302 of M1 identical.

### The other formulations

`other_formulations_check.json` holds what follows; the review itself was given to the
maintainer in conversation.

- "Versione 3" reports numbers for minute 60 twice. The first set is given as the result of
  an analytic integration, before any script exists; the script then gives different ones,
  two of them with the opposite sign of change (algebraic connectivity announced 0.42 →
  0.79, computed 0.42 → 0.24; validation index announced 0.31 → 0.74, computed 0.07 at the
  end), and the verdicts stay the same.
- Its script gives the same output to the fourth decimal when no problem is submitted, when
  the learning rate is zero and when the dynamics of rule activation are off (with a
  learning rate ten times larger one figure moves by 0.0001): all members carry identical
  rows, so the term that should change the links is zero. With no links at all it still reports 14 new operators, a scaling exponent of 1.336
  and three systems "highly positive". Its verdict function has no negative branch that
  can be reached.
- "Versione 4" moves twenty scalars towards inputs chosen by its author. With the rule
  that changes its own rules frozen, the result is better than with it (total evaluation
  0.356 against 0.306). The gain per project follows the position in the sequence, not the
  project (reversed order: the last project becomes the first and gains most). With no work
  at all its main index still doubles (0.19 → 0.39). The "patterns observed" that it prints
  are literals in the source, and the table printed by the same run contradicts the first
  of them.
- "Versione 2" has no script in the text. Its test stops after two blocks of two decisions;
  the adaptive rule that switches after each pair loses 3 points where the best fixed rule
  loses 0.75.

## Expectations and outcomes

| | Expectation, written before the first run | Outcome |
|---|---|---|
| E6 | fewer wrong answers than version 2 at 60 and 600 cycles; review rate at 600 above that without the price; below version 2 on the measure of M1 | met, by little: −0.6 ± 0.3 and −1.1 ± 0.4 points; 0.40 against 0.10; −0.0265 ± 0.0025 at 60 cycles, no difference at 600 |
| E7a | no change admitted without a different replay | met (by construction) |
| E7b | a flag whose flip lowers the net yield is flipped in fewer than 5 % of the runs | not testable: no flip lowers it in version 3 |
| E7c | the step with no effect removed later than by the filter of M1; net yield not below over 600 cycles | first part wrong (removed sooner); second part met |
| E8 | within 5 % of the better of "always take" and "never take" at fidelity 0.8, 0.5, 0.95; at 0.5 at least 10 points fewer wrong answers than "always take"; estimate within 0.10 of the measure at cycle 300 | not met at 0.8 (8 % below over 600 cycles, 15 % over 60) and at 0.5 (32 % below); met at 0.95; 15 points; within 0.05 |
| E9 | gap of the entries at least 0.05 at cycle 60 and 0.20 at cycle 600; solved share at least 1 point above the table of M1 over 600 cycles, within 2 points over 60 | not met: 0.02 and 0.08; +1.0 ± 0.5; +0.5 ± 0.5 |
| E10 | above version 2 over 600 cycles; sign open over 60 | not met: +0.0030 ± 0.0091; below over 60 |
| E11 | tasks with four disciplines have a negative net yield in every arm | met over the first 60 cycles; over 600 cycles versions 2 and 3 are above zero (0.11 and 0.14), thanks to verified records |
| P1 | bought requests: second holder alone on top in at least 60 % of the disciplines at cycle 600; gap at least 0.20 | first part not met (53 %); second met (0.25) |
| P2 | bought requests: at least 1 point more solved and 1 point fewer wrong in the last 300 cycles | not met: −0.3 ± 0.7 and +0.2 ± 0.5 |
| P3 | bought requests: net yield per cost below version 3 over the first 60 cycles; sign open over 600 | −0.009 ± 0.007, not distinguishable from zero; −0.054 ± 0.009 over 600 |
