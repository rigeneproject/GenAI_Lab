# M4 — Version 5 of the mathematical model: verify before delivering, run against M3

A numerical run of a fifth version of the mathematical model, on the tasks and draws of
M0 to M3. Requested by the maintainer on 2026-11-30 ("Si", at 21:18, in answer to the
proposal at the end of the reading of M3), outside the sequence of gates (task T0.30 of
[`TASKS.md`](../../TASKS.md)).

Nothing here is evidence for a hypothesis and nothing here admits an element (charter R2).
The tasks are synthetic and in-house (R13), no model is called and nothing is spent. Every
value of `Parameters` is an assumption of the builder, not a measurement; the two new ones,
the cost of a verification and the value of a new record, are not learned by the model.

## Content

| Path | Content |
|---|---|
| [`model_run.py`](model_run.py) | the five versions of the model, the arms, the checks and the expectations written before the first run; standard library only |
| [`result.json`](result.json) | its output: the checks, the comparison with the stored result of M3, 60 cycles by 1,000 replications, 600 cycles by 100, section `flags`, four scenarios of 300 cycles by 100 |
| [`SHA256SUMS`](SHA256SUMS) | checksums of the files above |

## Running it

```
python -B artifacts/M4/model_run.py --sections check,base,flags --commit "$(git rev-parse HEAD)"
python -B artifacts/M4/model_run.py --sections long --commit "$(git rev-parse HEAD)"
python -B artifacts/M4/model_run.py --sections scenarios --commit "$(git rev-parse HEAD)"
```

`result.json` is the same, value for value, on Python 3.10.12 and 3.13.18. The script exits
with 1 if a check fails or if an arm of M3 does not reproduce its stored result.

## What version 5 changes

11. **Verify, deliver or withhold.** For an assembled answer, with q the estimate of
    Correction 10 for tasks of that size, V the value of the record a verified right answer
    leaves (half a solved task), λ the price of cost and κ the price of an error:
    deliver is worth q(1 + V) − κ(1 − q); verify, q(1 + V) − λ · `verify_cost`, then deliver
    if right and withhold if wrong; withhold, 0. The laboratory takes the largest. A
    verification costs one unit, the cost of one answer of a member, paid outside the budget
    of the task; it teaches as a delivery does, and a verified wrong answer costs no error.
    The idea is taken from the formulation of the builder of the parallel laboratory
    ("Versione 2" in `docs/`).

Arms added: `v5_full`; `v5_no_record_value` (V = 0); `v5_always_verify`. All the arms of M3
are kept unchanged. Scenario added: `verification_dear` (three units).

## Deviations

None: mechanisms, values and expectations were fixed before the first run of the file, and
that run is the one stored.

## Readings

"Net yield per cost" is (solved − κ · delivered wrong) / cost, verification and search
included; κ = 1 unless said otherwise.

1. **Verification is the first correction since M1 that raises the net yield.** Over 60
   cycles version 5 solves 57.1 % and delivers a wrong answer in 1.3 % of the cycles
   (version 3: 56.0 % and 32.0 %); net yield per cost 0.1205 against 0.0691 (+0.0514 ±
   0.0021). Over 600 cycles: 67.7 % and 13.5 % (version 3: 67.5 % and 26.7 %), 0.2954
   against 0.2443 (+0.0511 ± 0.0081). Tasks with four disciplines go from 0.14 to 0.39 of
   net yield per task.
2. **The choice between delivering and verifying is the weak part.** Verifying every
   answer does better over 600 cycles (0.3097; +0.0143 ± 0.0062 over version 5) and
   delivers no wrong answer. Version 5 verifies 60 % of the answers in the first 50 cycles
   and 15 to 20 % later: as records make tasks easier, q rises, the price of cost rises
   (0.45), and delivering looks cheaper than verifying, while 13 to 16 % of the cycles end
   with a wrong answer delivered. The rule uses one estimate per size of task, an average
   over tasks whose chances differ widely, and gives no value to what a wrong answer
   teaches or to the decayed record it exposes.
3. **The value of the record matters, a little.** Without it version 5 verifies less and
   solves 2.5 points fewer tasks (−0.0207 ± 0.0061 in net yield per cost over 600 cycles).
4. **Where it helps most and where it does not.** With weak transfer, version 5 has 0.1290
   against 0.0481 for version 3 and 0.0709 for "never take" in M2. With an error priced at
   three, 0.2266 where every arm of M2 was below zero. With sound transfer (fidelity 0.95)
   it is below version 3 (−0.0323 ± 0.0102): errors are rare and verification is cost. With
   verification three times dearer it is below version 3 too (−0.0227 ± 0.0085) and below
   "verify everything" (−0.0123 ± 0.0065).

## Expectations and outcomes

| | Expectation, written before the first run | Outcome |
|---|---|---|
| E18 | net yield per cost above version 3 over 60 and 600 cycles | met (+0.0514 ± 0.0021; +0.0511 ± 0.0081) |
| E19 | over 600 cycles fewer than 5 % of cycles with a wrong answer delivered, and at most 3 points fewer solved than version 3 | first part not met (13.5 %); second met (+0.2 ± 0.6) |
| E20 | not below "verify everything" over 600 cycles | not met (−0.0143 ± 0.0062) |
| E21 | not below version 5 without the value of the record over 600 cycles | met (+0.0207 ± 0.0061) |
| E22 | κ = 3: net yield per cost above 0.05 over 300 cycles | met (0.2266) |
| E23 | verification three times dearer: not more than 0.01 below version 3 | not met (−0.0227 ± 0.0085) |

### Checks

The closed form, the rules worked out by hand, every live cycle of the searched arms
replayed from its record with none different, the two runs with nothing to gain. All the
arms of M3 reproduce its stored result: 21,746 values over the six comparisons.
