# M7 — Version 7 of the mathematical model: the value of a record, learned, against M6

A numerical run of a seventh version of the mathematical model, on the tasks and draws of
M0 to M6. Requested by the maintainer ("Si", at 23:59 of 2026-11-30, to the proposal at the
end of the reading of M6), outside the sequence of gates (task T0.33 of
[`TASKS.md`](../../TASKS.md)).

Nothing here is evidence for a hypothesis and nothing here admits an element (charter R2).
The tasks are synthetic and in-house (R13), no model is called and nothing is spent. Every
value of `Parameters` is an assumption of the builder, not a measurement.

## Content

| Path | Content |
|---|---|
| [`model_run.py`](model_run.py) | the seven versions of the model, the arms, the checks and the expectations written before the first run; standard library only |
| [`result.json`](result.json) | its output: the checks, the comparison with the stored result of M6, 60 cycles by 1,000 replications, 600 cycles by 100, section `flags`, four scenarios of 300 cycles by 100 |
| [`SHA256SUMS`](SHA256SUMS) | checksums of the files above |

## Running it

```
python -B artifacts/M7/model_run.py --sections check --commit "$(git rev-parse HEAD)"
python -B artifacts/M7/model_run.py --sections base --commit "$(git rev-parse HEAD)"
python -B artifacts/M7/model_run.py --sections long,flags --commit "$(git rev-parse HEAD)"
python -B artifacts/M7/model_run.py --sections scenario:weak_transfer --commit "$(git rev-parse HEAD)"
```

and so on for the other three scenarios. The output is the same, value for value, on Python
3.10.12 and 3.13.18. The script exits with 1 if a check fails or if an arm of M6 does not
reproduce its stored result.

## What version 7 changes

13. **The value of a record, learned.** Each use of a record is credited with what it was
    worth against working live: an exact reuse with (solved − q) + λ(m · c − cost), a
    transfer with (j/m)(solved − q), where q is the laboratory's estimate of solving a task
    of that size live, m the disciplines, j the parts taken, c its estimate of the cost of
    a live part, λ the price of cost. The records lost (a decayed record exposed by a use)
    are counted. The value of a new record is the credit per record lost, both discounted
    at each cycle, starting from the assumed half a task with the weight of one record.

Arms added: `v7_choose` (version 5 with the value learned) and `v7_measure` (version 6 with
the value learned). All the arms of M6 are kept unchanged.

## Deviations

None: mechanisms, values and expectations were fixed before the first run, which is the one
stored. One figure below (the true rate of loss) comes from a short count made after the
run, on 20 replications, with nothing stored.

## Readings

"Net yield per cost" is (solved − delivered wrong) / cost, with search, verification and
reviews included.

| 600 cycles | Solved | Delivered wrong | Net yield per cost |
|---|---|---|---|
| version 3 | 67.5 % | 26.7 % | 0.2443 |
| version 5 | 67.7 % | 13.5 % | 0.2954 |
| verify everything | 67.6 % | 0 % | 0.3097 |
| version 6 | 61.6 % | 4.6 % | 0.2886 |
| `v7_choose` | 68.7 % | 13.8 % | 0.3051 |
| `v7_measure` | 67.2 % | 6.2 % | 0.3165 |

1. **Learning the value of a record removes the loss of M6.** `v7_measure` is above
   version 6 by 0.0279 ± 0.0063 over 600 cycles and solves 5.6 points more; on tasks with
   four disciplines 50.2 % against 37.4 % (verify everything: 51.1 %). It is the best arm
   so far over 600 cycles, 0.0069 ± 0.0053 above verifying everything: not a difference the
   run can tell from zero. Over the last 300 cycles `v7_choose` is the highest (0.4009).
2. **The value matters only for withholding.** Delivering and verifying both gain
   q(1 + V); only withholding gains nothing. A larger V therefore withholds less and leaves
   the choice between delivering and verifying unchanged: `v7_measure` withholds 17 to 23 %
   of the cycles after the first hundred against 27 to 31 % for version 6.
3. **The estimate is far above the assumption, and too high.** It settles at 4.5 to 6.6
   solved tasks per record (weak transfer: 1.8 to 2.3; sound transfer: 11 to 13), against
   the half assumed until M6. It is inflated: a decayed record counts as lost only when a
   use exposes it. A count after the run finds 0.12 losses per cycle counted against about
   0.31 decays (2 % of some 15 records), so the credit per real loss is about 2.3 solved
   tasks, not 5.9.
4. **Where it helps and where not.** Where verification is dear both arms gain over their
   counterparts (+0.0382 ± 0.0067 and +0.0259 ± 0.0072) and `v7_choose` beats verifying
   everything (+0.0136 ± 0.0064) and version 3. With weak transfer `v7_choose` loses a
   little (−0.0063 ± 0.0026): records are worth less there and the estimate still starts
   above what they are worth.

## Expectations and outcomes

| | Expectation, written before the first run | Outcome |
|---|---|---|
| E30 | learned value at cycle 600 between 0.8 and 3 solved tasks in both arms | not met (6.6 and 4.5); the value per real loss, about 2.3, would be |
| E31 | `v7_measure` above version 6 over 600 cycles, and not below verifying everything | met (+0.0279 ± 0.0063; +0.0069 ± 0.0053) |
| E32 | `v7_choose` not below verifying everything over 600 cycles | met within the error (−0.0045 ± 0.0050) |
| E33 | verification three times dearer: both arms above their counterparts | met (+0.0382 ± 0.0067; +0.0259 ± 0.0072) |
| E34 | tasks with four disciplines: `v7_measure` within 5 points of verifying everything | met (50.2 % against 51.1 %) |

### Checks

The closed form, the rules worked out by hand, every live cycle of the searched arms
replayed from its record with none different, the two runs with nothing to gain. All the
arms of M6 reproduce its stored result: 51,454 values over the seven comparisons.
