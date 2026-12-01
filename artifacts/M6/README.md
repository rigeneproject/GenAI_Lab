# M6 — Version 6 of the mathematical model: the apparatus inside the laboratory, against M4

A numerical run of a sixth version of the mathematical model, on the tasks and draws of M0
to M4. [M5](../M5/README.md) computed a first apparatus alone; here its idea enters the
cycle of the laboratory. Requested by the maintainer on 2026-11-30 ("Si", at 22:40, to the
question whether to record M5 and bring the apparatus into the laboratory: the reviews of
the members as cheap and noisy readings, the verifier as a dear reference, a choice that
looks two steps ahead). Outside the sequence of gates (task T0.32 of
[`TASKS.md`](../../TASKS.md)).

Nothing here is evidence for a hypothesis and nothing here admits an element (charter R2).
The tasks are synthetic and in-house (R13), no model is called and nothing is spent. Every
value of `Parameters` is an assumption of the builder, not a measurement.

## Content

| Path | Content |
|---|---|
| [`model_run.py`](model_run.py) | the six versions of the model, the arms, the checks and the expectations written before the first run; standard library only |
| [`result.json`](result.json) | its output: the checks, the comparison with the stored result of M4, 60 cycles by 1,000 replications, 600 cycles by 100, section `flags`, four scenarios of 300 cycles by 100 |
| [`belief_check.py`](belief_check.py), [`belief_check.json`](belief_check.json) | written after the first run, so post-hoc (R8): the belief of version 6 against the truth, by size of task |
| [`review_check.py`](review_check.py), [`review_check.json`](review_check.json) | post-hoc (R8): version 6 when the laboratory is told what its reviews are worth |
| [`SHA256SUMS`](SHA256SUMS) | checksums of the files above |

## Running it

```
python -B artifacts/M6/model_run.py --sections check --commit "$(git rev-parse HEAD)"
python -B artifacts/M6/model_run.py --sections base --commit "$(git rev-parse HEAD)"
python -B artifacts/M6/model_run.py --sections long,flags --commit "$(git rev-parse HEAD)"
python -B artifacts/M6/model_run.py --sections scenario:weak_transfer --commit "$(git rev-parse HEAD)"
```

and so on for `sound_transfer`, `errors_cost_three` and `verification_dear`, then the two
checks. About seven minutes in all on the maintainer's notebook. The outputs are the same,
value for value, on Python 3.10.12 and 3.13.18. `model_run.py` exits with 1 if a check
fails or if an arm of M4 does not reproduce its stored result.

## What version 6 changes

12. **The choice of an observation.** Until M4 a review was drawn at random during the
    work, at a regulated rate, and a flagged answer was thrown away. In version 6 the
    answer is assembled first. The laboratory holds a belief that each part is right, from
    who gave it (a record, the declared owner, another member; each with an estimate fitted
    on the answers whose truth it comes to know); the belief in the answer is the product.
    It may then buy readings: a review of the most doubtful part by a member who did not
    write it (cost 0.5; the laboratory fits its own estimates of how often a review flags
    a wrong part and a right one, for the declared owner and for anyone else), or the exact
    verification of the whole (cost 1). A review is worth the expected value after its
    reading, looking two reviews ahead, minus its cost. Then it delivers, verifies or
    withholds as in Correction 11. A flag lowers a belief; it no longer throws an answer
    away.

Arms added: `v6_full`; `v6_one_step` (one review ahead); `v6_no_reviews` (no review can be
bought: what the belief case by case is worth alone). All the arms of M4 are kept unchanged.

## Deviations

None in the run: mechanisms, values and expectations were fixed before the first run, which
is the one stored. The two checks were written after it and are post-hoc (R8).

## Readings

"Net yield per cost" is (solved − delivered wrong) / cost, with search, verification and
reviews included.

1. **Better than version 5 at the start, not over 600 cycles, and below "verify
   everything".** Over 60 cycles: 0.1302 against 0.1205 (+0.0097 ± 0.0017). Over 600
   cycles: 0.2886 against 0.2954 for version 5 (−0.0068 ± 0.0063) and 0.3097 for "verify
   everything" (−0.0211 ± 0.0055). It delivers a wrong answer in 4.6 % of the cycles
   (version 5: 13.5 %) and solves 61.6 % of the tasks (67.7 %).
2. **No review is ever bought when a verification costs one unit.** Not one in the base
   case, with weak or sound transfer, or with errors priced at three. The post-hoc check
   shows that this is what reviews are worth, not ignorance: told the rates that follow
   from the model (a declared owner flags 64 % of the wrong parts and 6 % of the right
   ones; anyone else 32 % and 10 %), the laboratory still buys none (0.0001 per answer). An
   exact reading at twice the price leaves a noisy one no room.
3. **Where verification costs three units reviews are bought, and add nothing that can be
   measured.** 0.06 per assembled answer; against the same laboratory without reviews,
   +0.0066 ± 0.0050. With the rates known it buys 0.28 per answer and gains +0.0018 ±
   0.0052 more.
4. **The laboratory cannot learn an instrument it does not use.** Its estimates stay at
   their starting values (flag on wrong 0.67, flag on right 0.33) in every setting where it
   buys nothing; where it buys a few, at cycle 300 three of the four are still 0.12 to 0.37
   away from what the reviews really did.
5. **What it loses is on tasks with four disciplines, and the belief is not the cause.**
   There it solves 37.4 % against 51.2 % for version 5. The belief is close: 0.24 against
   0.27 right on average (0.72 against 0.69 with one discipline, 0.51 against 0.54 with
   two). But at 0.24 neither delivering nor verifying looks worth its cost, so 45 % of
   those answers are withheld unverified, and 23 % of the withheld ones were right (16
   answers per run). The value given to a verified answer is too low: a new record is
   counted as half a solved task. Where verification is dear, both "deliver everything"
   (version 3: 0.1849) and "verify everything" (0.1744) beat the two versions that choose
   (version 5: 0.1622; version 6: 0.1358). The same loss as in M3, by another route.
6. **Two reviews ahead against one cannot be told apart here** (+0.0049 ± 0.0057 over 600
   cycles; +0.0060 ± 0.0053 where verification is dear): reviews are hardly ever on the
   table. The result of M5 stands for an apparatus that has cheap readings worth buying;
   this laboratory has none.
7. **Where it does better.** With sound transfer (errors rare) version 6 is above version 5
   (+0.0246 ± 0.0076) and above "verify everything" (+0.0311 ± 0.0075): after the first
   hundred cycles it verifies 6 to 9 % of the cycles instead of half.

## Expectations and outcomes

| | Expectation, written before the first run | Outcome |
|---|---|---|
| E24 | over 600 cycles above version 5 and not below "verify everything" | not met (−0.0068 ± 0.0063; −0.0211 ± 0.0055) |
| E25 | over 600 cycles a wrong answer in fewer than 5 % of the cycles; at most 3 points fewer solved than version 5 | first part met (4.6 %); second not (−6.1 points) |
| E26 | reviews rare when verification costs one unit, at least twice as frequent when it costs three; there above versions 5 and 3 | first two parts met (0 and 0.06 per answer); third not (0.1358 against 0.1622 and 0.1849) |
| E27 | two reviews ahead not below one in any scenario; more than 0.005 above only where verification is dear | not below anywhere within the error; the differences cannot be told from zero |
| E28 | fitted rates of the reviews within 0.10 of the measured ones at cycle 300, for the kinds bought at least 0.02 times per cycle | not testable as written (no kind is bought that often); where a few are bought, three of four are further away |
| E29 | not below version 6 without reviews in any scenario; at least 0.005 above where verification is dear | not below anywhere within the error; +0.0066 ± 0.0050 where verification is dear |

### Checks

The closed form, the rules worked out by hand, every live cycle of the searched arms
replayed from its record with none different, the two runs with nothing to gain. All the
arms of M4 reproduce its stored result: 31,576 values over the seven comparisons. In both
post-hoc checks version 6 reproduces its stored run.
