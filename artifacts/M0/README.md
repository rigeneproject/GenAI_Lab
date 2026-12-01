# M0 — Exploratory numerical run of the closed mathematical model

A numerical run of the mathematical model that the maintainer keeps in
`docs/Architettura matematica del GenAI Lab.txt` (version 1), with one closure fixed for each
of the five relations that the text leaves open. Requested by the maintainer on 2026-11-30,
outside the sequence of gates (task T0.22 of [`TASKS.md`](../../TASKS.md)).

Nothing here is evidence for a hypothesis and nothing here admits an element (charter R2).
The tasks are synthetic and in-house (R13), no model is called and nothing is spent. Every
value of `Parameters` in the script is an assumption of the builder, not a measurement: the
run shows how the architecture of the text behaves, not how a laboratory of real members
would perform. Levels depend on those assumptions. The readings below are differences
between arms on the same tasks and behaviours over time.

## Content

| Path | Content |
|---|---|
| [`model_run.py`](model_run.py) | the model with its closures, the arms and a closed-form check; standard library only |
| [`result.json`](result.json) | its output: the check, 60 cycles by 1,000 replications, a control of 600 cycles by 100, and four scenarios of 300 cycles by 100 with one assumption changed |
| `SHA256SUMS` | SHA-256 of every other file of this directory, this README included |

## Running it

From the repository root, with Python 3.10 or later:

```
python artifacts/M0/model_run.py
```

It takes about a minute and a half and rewrites `result.json`. Run on Python 3.10.12 and on
3.13.18, it gives the same value in every section; only the fields `python`, `commit` and
`seconds` of `meta` differ. The stored file was made on the maintainer's notebook with
`--commit 370549c11ac532ad54248cca19957a39d9a21093`.

## Arms

All arms see the same tasks and the same draws of which member holds which discipline, under
the same budget cap per task.

- `best_single`, `ensemble`: the best single member, and four members working alone with one
  solution selected. They keep no state between tasks.
- `lab_static`: a lead asks the declared owner of each required discipline, then others,
  integrates and reviews. No state between tasks.
- `lab_records`, `lab_weights`, `lab_regulated`, `lab_full`: the same with the record store,
  then the weight update (c), then the regulation (d), then the variant search (e) added.
- `full_without_records`, `full_without_weights`, `full_without_regulation`: the full
  laboratory with one of them removed.

## Readings

Over 60 cycles and 1,000 replications, with standard errors over replications.

- **Check.** In a symmetric case the three closed forms of the text (single member,
  ensemble, composition) are reproduced within the Monte Carlo error.
- **Interaction.** The static laboratory solves 31.3 % of the tasks, the best single member
  20.3 %, the ensemble 23.8 %. The difference is absent on tasks with one discipline and
  about ten points on tasks with two or four.
- **Record store.** +14.3 ± 0.3 points of solved tasks, the largest effect. Its size is set
  by how often tasks recur in the generator. The model text has no equation for it.
- **Weight update (c).** −0.2 ± 0.3 points; −0.3 ± 0.4 over 600 cycles. With the centred
  credit the share of attention to the members that really collaborate falls below the
  uniform value.
- **Regulation (d).** Both regulated parameters reach their upper bound within 25 cycles and
  stay there, because the set-points cannot be reached. +1.6 ± 0.3 points of solved tasks,
  and a yield per unit of cost 20 % lower.
- **Variant search (e).** It removes the step with no effect in 73 % of the replications by
  cycle 60. Replaying the variants costs 2.0 times the live work, so the yield per cost
  with that cost counted falls from 0.083 to 0.030.
- **Criteria.** The yield per cost, the solved share at equal cap, the criterion of the
  search and the set-points of the regulation rank the arms differently.

The second version of the model, written from these readings, is run in
[`../M1/README.md`](../M1/README.md).
