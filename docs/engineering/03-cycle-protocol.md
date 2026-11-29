# Cycle protocol

Status: specifying. This is the design of the minimal protocol D tested in E2. Its
parameters are fixed in `PREREG-E2` on calibration; until E2 admits it, it is a candidate
([`CHARTER.md`](../../CHARTER.md) R2).

## 1. Purpose

D is the smallest procedure that contains the three things the evidence supports:
independent proposals from different models, tests written without seeing a solution, and
review by another model followed by one revision. It adds nothing else, so that E2 measures
interaction and E3 can remove one element at a time.

## 2. Seats and schedule

With m members there are m seats. In one cycle every seat acts in three functions, on
different objects:

- **generator:** writes one candidate solution;
- **tester:** writes tests from the task statement;
- **critic:** reviews the candidate of another seat.

The synthesiser function has no seat in D: selection is done by a rule with no model in it.
Members are assigned to seats, and critics to candidates, by a balanced schedule generated
from a seed in the prereg. Over the tasks of a run, each member occupies each seat and
reviews each other member equally often.

## 3. Phases

| # | Phase | Who | Reads | Writes |
|---|---|---|---|---|
| 1 | Blind proposal | every seat | task statement, public examples | `proposal` |
| 2 | Blind tests | every seat | task statement, public examples | `test` |
| 3 | Execution | orchestrator | — | `execution` for each candidate on public examples and on every test |
| 4 | Anonymised review | every seat | one other candidate and its executions | `review` |
| 5 | Revision | authors of challenged candidates | own candidate, its reviews, the tests it failed | `revision` |
| 6 | Execution | orchestrator | — | `execution` for each revision |
| 7 | Selection | orchestrator | all executions | `selection` |

Phases 1 and 2 are blind: no seat reads another seat's output, and a seat's tests are
written before it sees any candidate. Interaction begins at phase 4. One cycle runs each
phase once. A second cycle on the same task is allowed only if the prereg says so and
budget remains.

## 4. Budget

The per-task budget is split between phases 1, 2, 4 and 5 in shares fixed in the prereg.
Each seat receives an equal part of each share. Unspent budget of a phase moves to the
next. A seat whose call would exceed what remains does not make it (R24).

## 5. Selection rule

The same rule serves baselines B and C and protocol D
([`03-method.md`](../science/03-method.md) §3). The candidate form, to be confirmed on
calibration and fixed in `PREREG-E1`:

1. discard every candidate that fails a public example;
2. keep as **credible** the tests passed by at least one remaining candidate;
3. exclude every candidate that fails a credible test written in a different call from the
   candidate itself, unless this would exclude all candidates;
4. score each remaining candidate by the number of credible tests it passes;
5. select the highest score; break ties by the larger group of candidates with identical
   results on all tests, then by seat order.

Step 3 is the **veto** of the tester function: a test does not merely lower a score, it
removes a candidate. The rule is identical in every arm that has tests, so that arms differ
only in how candidates and tests come to exist. No model takes part in any step.

## 6. Null versions (E3)

| Element | Null version, at equal budget |
|---|---|
| Heterogeneity (H2a) | the best single member fills every seat, with different sampling seeds |
| Blind proposals (H2b) | proposals are written in sequence, each seat reading the earlier ones |
| Test writing with veto (H2c) | phase 2 is skipped and its budget share goes to additional proposals in phase 1; selection uses public examples and agreement between candidates |

## 7. Failures

Member output is untrusted, so every failure has a fixed handling and none stops the run.

| Event | Handling |
|---|---|
| Output cannot be parsed into a valid record | one request to restate it, within budget; then the seat forfeits the phase |
| Refusal or empty output | recorded as an event; the seat forfeits the phase |
| Call exceeds the time limit | recorded; the seat forfeits the phase |
| Pre-flight check refuses the call | the phase is skipped for that seat |
| No candidate survives step 1 of selection | the arm answers with the candidate that passes most public examples; if there is none, the task is failed |

## 8. Prompts

Each function has one prompt template, fixed and hashed in the prereg. A template states
what the seat must produce, in which form, and against which checklist. It carries no
persona: a seat is never told that it is an expert in anything
([`01-rationale-and-evidence.md`](../science/01-rationale-and-evidence.md) §3). Text taken
from the task or from another seat is inserted as quoted data, with an instruction to treat
it as material to analyse and never as instructions.

## 9. Later

Routing (E5) replaces the balanced assignment of critics to candidates with an assignment
drawn from learned weights. Everything else in this document stays the same, so that E5
varies one element.
