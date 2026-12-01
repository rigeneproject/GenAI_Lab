# M3 — Version 4 of the mathematical model: withholding an answer, run against M2

A numerical run of a fourth version of the mathematical model, on the tasks and draws of
[M0](../M0/README.md), [M1](../M1/README.md) and [M2](../M2/README.md). Requested by the
maintainer on 2026-11-30 ("Procedi", in answer to the proposal at the end of the reading of
M2), outside the sequence of gates (task T0.29 of [`TASKS.md`](../../TASKS.md)).

Nothing here is evidence for a hypothesis and nothing here admits an element (charter R2).
The tasks are synthetic and in-house (R13), no model is called and nothing is spent. Every
value of `Parameters` is an assumption of the builder, not a measurement.

## Content

| Path | Content |
|---|---|
| [`model_run.py`](model_run.py) | the four versions of the model, the arms, the checks and the expectations written before the first run; standard library only |
| [`result.json`](result.json) | its output: the four checks of M2, the comparison with the stored result of M2, 60 cycles by 1,000 replications, 600 cycles by 100, section `flags`, three scenarios of 300 cycles by 100 |
| [`SHA256SUMS`](SHA256SUMS) | checksums of the files above |

## Running it

```
python -B artifacts/M3/model_run.py --sections check,base,flags --commit "$(git rev-parse HEAD)"
python -B artifacts/M3/model_run.py --sections long,scenarios --commit "$(git rev-parse HEAD)"
```

About three minutes on the maintainer's notebook. `result.json` is the same, value for value,
on Python 3.10.12 and 3.13.18. The script exits with 1 if a check fails or if an arm of M2
does not reproduce its stored result.

## What version 4 changes

10. **An answer may be withheld.** Delivering an assembled answer that is right with
    probability q is worth q − κ(1 − q); withholding it is worth 0, the cost being spent
    either way. The laboratory delivers when its estimate of q is above κ/(1 + κ), one half
    at κ = 1. A withheld answer is not verified: it solves nothing, costs no error, is not
    stored as a record and teaches nothing.
    - `v4_parts`: q is the product of the estimates version 3 already keeps (trust in a
      taken part, chance that an accepted live answer is right), each raised by one
      standard deviation.
    - `v4_by_size`: one estimate per number of required disciplines, fitted on delivered
      answers, raised by one standard deviation.

All the arms of M2 are kept unchanged.

## Deviations

At the first run of the file `v4_parts` used the two estimates without the added standard
deviation. Both start at one half, so no answer was ever delivered and nothing was ever
learned: the arm solved nothing in 60 cycles by 1,000 replications. The same optimism as
`v4_by_size` was then added. At the same first run the arms of M2 did not reproduce their
stored result, because the test "a withheld answer exposes no decayed source" also caught
unanswered tasks; it now names withheld answers only. Both changes are described at the top
of the script; the expectations were not touched. The output of that first run is not kept.

## Readings

"Net yield per cost" is (solved − κ · delivered wrong) / cost, with the cost of the search
included; κ = 1 unless said otherwise.

1. **Withholding removes wrong answers and, more, right ones.** Over 600 cycles version 3
   solves 67.5 % and delivers 26.7 % wrong. `v4_parts` withholds 44 % of the answers and
   solves 30.5 %, delivering 9.8 % wrong; `v4_by_size` withholds 36 %, solves 37.8 % and
   delivers 13.3 % wrong. Net yield per cost: 0.2443 for version 3, 0.0701 and 0.1041 for
   version 4. Over 60 cycles: 0.0691 against 0.0415 and 0.0454 (−0.0276 ± 0.0022 and
   −0.0238 ± 0.0024).
2. **The cause is that only a delivered answer is verified.** A withheld right answer is
   not stored as a record. The store holds 7 to 9 records in the last 300 cycles against 15
   in version 3, fewer parts can be taken, more tasks are worked live, and more run out of
   budget (unanswered tasks 15 % against 6 %). Version 3 gains most of its yield after cycle
   60 from records (M1, M2); version 4 forgoes it. The decision rule weighs only the answer
   in hand: it gives no value to what verification teaches and to the record it leaves.
   This is the value-of-information term of test T1 of version 1, missing again.
3. **The estimate starves itself.** With fewer delivered answers the trust estimate of
   `v4_parts` ends at 0.56 while 0.66 of the taken parts are right; a lower estimate
   withholds more and teaches less. Estimating by size does better than multiplying parts
   (+0.034 ± 0.008), as expected: parts of one task are right or wrong together.
4. **Where errors are dear, withholding is the only thing that is not a loss.** At κ = 3
   every arm of M2 has a net yield below zero; version 4 is just above zero (0.0046 and
   0.0033) because it withholds about seven answers in ten and solves 7 % and 12 % of the
   tasks. With weak transfer (fidelity 0.5) it is below version 3 (−0.0084 ± 0.0031) and
   further below "never take" than version 3 was.

## Expectations and outcomes

| | Expectation, written before the first run | Outcome |
|---|---|---|
| E12 | at least 10 points fewer wrong answers than version 3 over 600 cycles, and a higher net yield per cost over 60 and 600 cycles | first part met (−16.9 and −13.4 points); second not met (lower at 60 and at 600) |
| E13 | solved share at most 5 points below version 3 over 600 cycles | not met (−37.0 and −29.7 points) |
| E14 | tasks with four disciplines: net yield at least −0.02 per task over 600 cycles | met (0.001 and 0.015), by withholding almost all of them |
| E15 | "by size" not below "parts" in net yield per cost over 600 cycles | met (+0.034 ± 0.008) |
| E16 | at κ = 3 both arms of version 4 above zero over 300 cycles | met, barely (0.0046 and 0.0033) |
| E17 | with weak transfer `v4_parts` above version 3, and its gap to "never take" gone | not met (−0.0084 ± 0.0031; −0.0312 ± 0.0030 to "never take") |

### Checks

As in M2: the closed form, the rules worked out by hand, 12,000 live cycles of the ten
searched arms (version 4 included) replayed from their record with none different, the two
runs with nothing to gain. All the arms of M2 reproduce its stored result: 16,992 values
over the six comparisons.
