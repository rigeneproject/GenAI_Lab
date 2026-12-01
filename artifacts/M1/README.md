# M1 — Version 2 of the mathematical model, run against M0

A numerical run of a second version of the mathematical model, on the tasks and draws of
[M0](../M0/README.md). Version 2 changes five things, one for each reading of M0; they are
listed at the top of the script. Requested by the maintainer on 2026-11-30, outside the
sequence of gates (task T0.23 of [`TASKS.md`](../../TASKS.md)).

Nothing here is evidence for a hypothesis and nothing here admits an element (charter R2).
The tasks are synthetic and in-house (R13), no model is called and nothing is spent. Every
value of `Parameters` in the script is an assumption of the builder, not a measurement. Two
of the assumptions of version 2 are gains that it does not learn: that a part of a verified
solution fits an overlapping task four times in five (`transfer_fidelity`), and that
practice between two members raises the chance of integration (`familiarity_gain`). The
arms and scenarios below show what depends on them.

## Content

| Path | Content |
|---|---|
| [`model_run.py`](model_run.py) | both versions of the model, the arms, the checks and the expectations written before the first run; standard library only |
| [`result.json`](result.json) | its output: the closed-form check, the comparison with the stored result of M0, 60 cycles by 1,000 replications, a control of 600 cycles by 100, and two scenarios of 300 cycles by 100 |
| [`gate_check.py`](gate_check.py) | a check written after the first run, so post-hoc (R8): how the search comes to remove the flag "declared owner first", and whether that is a loss |
| [`gate_check.json`](gate_check.json) | its output: 300 replications of 600 cycles for each part |
| `SHA256SUMS` | SHA-256 of every other file of this directory, this README included |

## Running it

From the repository root, with Python 3.10 or later, and with `artifacts/M0/result.json` in
place:

```
python artifacts/M1/model_run.py
python artifacts/M1/gate_check.py
```

The first takes about a minute and a half, the second half a minute; each rewrites its
output. Run on Python 3.10.12 and on 3.13.18, each gives the same values. The stored
`result.json` was made on the maintainer's notebook with
`--commit 370549c11ac532ad54248cca19957a39d9a21093`.

## Arms

- `best_single`, `ensemble`, `lab_static`, `lab_full`: the arms of M0 with those names,
  unchanged. The run compares them with the stored result of M0: 820 values, none different.
- `v2_full`: version 2.
- `v2_old_records`, `v2_old_graph`, `v2_old_regulation`, `v2_old_search`: version 2 with one
  mechanism put back as it was in M0.
- `v2_no_familiarity`: version 2 without the assumed effect of familiarity.

## Deviations

None in the run. The mechanisms and the values of version 2 were fixed before its first run
and were not changed afterwards. `gate_check.py` was added after the run and changes nothing
in it.

## Readings

Over 60 cycles and 1,000 replications unless said otherwise, with standard errors over
replications. "With search" means that the cost of replaying variants is counted.

- **Against M0.** Version 2 solves 58.4 % of the tasks against 46.9 %, and its yield per
  cost with search is 0.173 against 0.030. Over 600 cycles: 67.6 % against 54.1 %, and 0.407
  against 0.034.
- **Most of the gain in solved tasks rests on one assumption.** Without transfer
  (`v2_old_records`) version 2 solves 45.7 % over 60 cycles and 53.7 % over 600, close to
  M0; its yield per cost with search is still 0.082 and 0.158. With a transfer fidelity of
  0.5 in place of 0.8, transfer lowers the solved share: 41.6 % against 51.0 % without it,
  over 300 cycles. Version 2 has no rule that decides whether a record is to be trusted.
- **Search (correction 4).** The replays cost 0.53 times the live work against 2.05 in M0,
  and 0.20 against 2.75 over 600 cycles.
- **A failure of the gate.** The flag "declared owner first" is removed in 12 % of the
  replications by cycle 60 and in 32 % by cycle 600. Without the search, version 2 with the
  flag solves 5.4 ± 0.3 points more than without it, so the removal is a loss. Of 106
  accepted removals in the post-hoc check, 33 had no replayed task that differed from what
  really happened, so that the term for description length decided alone, and 47 came in a
  mutant that also removed the step with no effect, whose saving carried them. The charter
  already has the two rules that would refuse both: a zero-width interval cannot admit
  (§6), and an experiment varies one element (R4).
- **Regulation (correction 2).** No parameter saturates. Against the regulation of M0:
  −1.6 ± 0.4 points of solved tasks, and a yield per cost 15 % higher. It is slow: the
  review rate goes from 0.50 to 0.46 in 60 cycles and to 0.13 in 600.
- **Graph (correction 3).** Not met. By cycle 60 the request table rates the members with
  the undeclared second discipline at 0.192 and the other non-owners at 0.183; by cycle 600
  at 0.159 and 0.129. Over 600 cycles the new graph adds 1.3 ± 0.6 points of solved tasks
  to the graph of M0, and the same graph without familiarity solves as much as the graph of
  M0 (66.2 % both): the gain is the one that is assumed, not one that the table learns.

## Expectations and outcomes

| | Expectation, written before the first run | Outcome |
|---|---|---|
| E1 | yield per cost with search well above M0 | met: 0.173 against 0.030 |
| E2 | no saturation; yield per cost above the old regulation | met; the old regulation solves 1.6 ± 0.4 points more by spending more |
| E3 | the request table finds the undeclared second discipline within 60 cycles | not met |
| E4 | a smaller fall of the solved share after the shift at cycle 31 | not met: 20.7 points against 20.1 |
| E5 | a solved share possibly below M0 | not met with transfer; without it 45.7 % against 46.9 % |
