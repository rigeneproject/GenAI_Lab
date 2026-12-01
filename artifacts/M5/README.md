# M5 — A first apparatus, alone and in closed form: fixed against chosen measurements

The maintainer asked that the laboratory have a system of apparatuses, first digital and
later hardware, and passed on a proposal written for the parallel laboratory. Its first
project: the laboratory commands a light source, reads a level below the expected one, and
three explanations compete (the source emits less, the sensor reads less, there is less
ambient light). The proposal asks to compare, on the same hidden faults and at equal budget,
a fixed sequence of measurements with measurements chosen one after the other, and says
that this comparison is missing. This directory holds that comparison, computed exactly.

Computed on 2026-11-30 in the builder's workspace after the maintainer pasted the proposal
(21:32) with no words about a run; stored here after his "Si" (22:40) to the question
whether to record it as M5. Task T0.31 of [`TASKS.md`](../../TASKS.md). Outside the
sequence of gates.

Nothing here is evidence for a hypothesis and nothing here admits an element (charter R2).
The model is the builder's (R13), no model is called and nothing is spent. Every number in
`Parameters` is an assumption. The apparatus stands alone: it is not yet part of the model
of the laboratory (that is M6).

## Content

| Path | Content |
|---|---|
| [`apparatus_run.py`](apparatus_run.py) | the model, the policies, the expectations written before the first run; every figure is a sum over all sequences of readings, nothing is drawn at random; standard library only |
| [`apparatus_result.json`](apparatus_result.json) | its output: four scenarios, eight budgets, five policies |
| [`simulation_check.py`](simulation_check.py) | the same policies run on 200,000 cases drawn at random, against the exact figures |
| [`simulation_check.json`](simulation_check.json) | its output |
| [`SHA256SUMS`](SHA256SUMS) | checksums of the files above |

## Running it

```
python -B artifacts/M5/apparatus_run.py
python -B artifacts/M5/simulation_check.py
```

Under a minute. Both outputs are the same, value for value, on Python 3.10.12 and 3.13.18.

## The model

The reading with the source commanded at level u is y = g (B + e u) + noise: g the gain of
the sensor, B the ambient light, e the efficiency of the source. The sensor alone fixes two
products, g B (source off) and g e (the step when the source is switched on): three
unknowns, two equations. So a faulty sensor cannot be told from "source and ambient both
low", whatever the number of readings; one reference on any of the three breaks the tie.
(The proposal writes y = b + g l and says that halving g or halving l gives the same
reading at equal background b. With the background read through the same sensor, b is
g B: the dark reading does separate the sensor from the source, and the ambiguity is the
one above.)

Each of the three can be faulty or not: eight states. A case opens on a first reading that
is low. Two measurements are readings of the laboratory's own sensor (cost 1 and 2, wrong
15 % of the time); three are references, one per unknown (cost 4, 4 and 6, wrong 3 % of the
time). A state is declared, at the price of one correct diagnosis if it is wrong, or the
case is suspended, worth 0. A unit of cost is worth 0.02.

**Correction 12** (version 6 of the model). With b the belief over the states and
V0(b) = max(0, (1 + κ) max b − κ) the value of stopping, a measurement m is worth
E[V(b after the reading)] − λ cost(m), and V(b) is the larger of V0(b) and the best
measurement. "One step ahead" puts V0 in place of V inside the expectation; "two steps
ahead" looks one measurement further; "optimal" solves the recursion. Correction 11
(verify, deliver or withhold) is the case with two states and one exact measurement.

## Readings

Value is correct − wrong − 0.02 × cost, per case.

| Budget 16 | Value | Correct | Wrong | Suspended | Mean cost |
|---|---|---|---|---|---|
| best fixed design | 0.545 | 91.3 % | 8.7 % | 0 % | 14.0 |
| chosen, one step ahead | 0.332 | 55.6 % | 8.9 % | 35.6 % | 6.7 |
| chosen, two steps ahead | 0.583 | 91.6 % | 7.4 % | 1.0 % | 13.0 |
| chosen, optimal | 0.620 | 92.5 % | 7.4 % | 0.1 % | 11.5 |

1. **One step ahead is not enough.** It beats the best fixed design up to budget 8 and is
   below it from budget 12 on (0.331 against 0.446; 0.332 against 0.545; 0.350 against
   0.545). After one low dark reading and one low step reading, 35.6 % of the cases, no
   single measurement pays for itself (−0.02 to −0.11) while two references together are
   worth +0.27: the rule suspends exactly where it should buy.
2. **The optimal choice beats the best fixed design** by 0.07 to 0.12 from budget 8 on, and
   spends less (11.5 against 14.0 at budget 16). Two steps ahead recovers most of it from
   budget 12 on, and is far from optimal at budget 8 (0.298 against 0.368).
3. **What the sensor alone cannot tell.** Without references the correct diagnoses cannot
   exceed 59.8 % at any budget. The optimal choice reaches 57.4 % at budget 24 and suspends
   96 % of the mass of the ambiguous signature.
4. **Not knowing one's instrument costs more than its noise.** With the own readings wrong
   30 % of the time, at budget 24: the laboratory that knows it gets 0.561 (0.656 with the
   readings as assumed); the one that still believes 15 % gets 0.438 with the policy that
   is optimal for its belief, below the fixed design of the three references (0.545), and
   its wrong diagnoses declared with a confidence of 0.9 or more go from 3.1 % to 10.8 %.
   One step ahead, with the noise known, buys nothing and suspends every case.

## Expectations and outcomes

| | Expectation, written before the first run | Outcome |
|---|---|---|
| A1 | one step ahead at least as good as the best fixed design from budget 4; at least 0.02 better from budget 8, at lower cost | met up to budget 8; not met from budget 12 |
| A2 | one step ahead within 0.02 of the optimal value at every budget | not met (0.08 below at budget 8, 0.29 at budget 16) |
| A3 | without references, correct diagnoses never above the ceiling of the signatures; at budget 16 at least 90 % of the ambiguous mass suspended | met (57.4 % against 59.8 %; 94 to 96 %) |
| A4 | noise twice the believed one: at budget 12, wrong and confident at least three times as often for one step ahead, and a smaller advantage over the best fixed design | not met as written: one step ahead never reaches that confidence at budget 12 and was already below the fixed design; for the optimal policy the share goes from 3.2 % to 7.4 % |
| A5 | the first measurement chosen is an own reading at every budget from 2 | met for one step ahead; the optimal policy opens with a reference at budgets 12 and 16 |

Two additions were made after the first run, without touching the policies (the 915 figures
of that run are unchanged): the suspended mass inside the ambiguous signature, to read A3
as written, and the scenario in which the noise is known.

### Check

`simulation_check.py`: the three policies checked agree with the exact figures within 1.3
standard errors on 200,000 cases each.
