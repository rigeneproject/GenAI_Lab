# PILOT-P2 — Plan

**Status:** proposed; not run. It is fixed when the maintainer starts the run (§15) · **Date:** 2026-11-29
**Kind:** exploratory pilot, decided by the maintainer (decision sheet of [`REVIEW-P1.md`](REVIEW-P1.md) §6, items 5, 16, 17 and 18)
**Orchestrator:** Claude Fable 5.2, one cloud session · **Members:** agents created by the orchestrator in the same cloud workspace
**Follows:** [`REPORT-P1.md`](REPORT-P1.md) · **Procedure:** [`docs/engineering/06-laboratory-cycle.md`](../docs/engineering/06-laboratory-cycle.md)

P2 is not a preregistration and is not one of the experiments of
[`CHARTER.md`](../CHARTER.md) §5.4. It admits nothing (R2, R13). Its numbers are observations
on one run of two cycles, not evidence for any hypothesis.

P1 reached the end of both cycles and did not meet its own criterion for "runs": the budget
rule was set aside three times, a module was frozen with a failing test that nobody
settled, and the first change made by the change rules switched off the seat that proposes
changes. The maintainer has adopted the corrections for these faults. P2 runs the corrected
procedure.

Amended on 2026-11-30, before any start, on the maintainer's instruction: controls N15 and
N16 (§10) and three rows of §13, from items G2 and G3 of
[`REVIEW-GPT-LAB.md`](REVIEW-GPT-LAB.md) §6. They add no agent run and no tokens of members.

## 1. Questions

1. **Does the corrected procedure run?** Do two cycles end in a state the procedure
   defines, with no derogation and no instruction issued beyond a budget rule?
2. **Do the new gates act?** The budget check that looks ahead (C10), the maintainer's gate
   before the build (C18), executions bound to the hash of an accepted module (C17), the
   mutation check as a gate with required tests (C16).
3. **Does the change model correct a harmful change?** Three tests (§9): the change that
   harmed P1 is refused; a change seeded on purpose is judged on a complete cycle and
   restored if its expectation fails; a retrospective seat is shown the case of P1.
4. **Does a rule reader contribute?** One director selects, and a rule reader reads the
   selected specification against the fixed rules (C14).
5. **What is the state of the four systems** after each cycle, with the indicators of §13?

## 2. What P2 cannot show

- That a change rule improves results. One change is observed once.
- The size of any effect. Each condition has one cycle, and the cycles differ in project.
- Which of its several differences from P1 causes what (R4): P2 changes the budget rules,
  the gates, the direction phase and two parameters at once.
- Anything about ability, generality or novelty (R18).

## 3. What changes from P1

| Decision | In P2 |
|---|---|
| C10, budget check that looks ahead | three checks made by code (§7); a cycle that cannot be completed closes before the build |
| C11, cap, estimates, derogations | cap fixed by the maintainer at the start; estimates by function from the costs of P1; a derogation needs a record with amount, seats and expiry |
| C12, retrospective function permanent | the seat runs in every cycle, whatever the state of the cycle; its proposals name the measure they address and stay in a queue |
| C13, expectations on complete cycles | a change is confirmed, restored or "not assessed"; baseline and candidate are both recorded, with tokens by phase |
| C14, rule reader (trial) | one director and one rule reader in place of two directors |
| C15, partition of the search (trial) | on from cycle 1, on trial since the last change step of P1 |
| C16, mutation check as a gate | surviving mutants go to the tester for required tests; a mutant counts only if a test that passes on the frozen module fails on it |
| C17, executions bound to a hash | the tooling executes only a module with an accepted code record |
| C18, open decisions | one entry per distinct decision; those on the reading of a fixed rule go to the maintainer before the build |
| C21, indicators | every quotation has its own result; the indicators of §13 |
| The failing test of P1 | not in scope: tasks T1.5 and T1.6 wait for the answers to [`05-open-questions.md`](../docs/science/05-open-questions.md) |
| C20, rule text by task | not in P2 |

## 4. Seats

Eleven seats, each a separate agent with no shell, started for one phase of one cycle.

| Seat | Function | Model | Lens |
|---|---|---|---|
| G-S | generator; revises its own proposals | Opus | S, experimental sciences |
| G-H | generator; revises its own proposals | Sonnet | H, humanities and human sciences |
| C-S | critic | Sonnet | S |
| C-H | critic | Opus | H |
| D | director | Sonnet | none |
| RR | rule reader | Opus | none |
| K | coder | Sonnet | none |
| T | tester; later writes the required tests | Opus | none |
| X | debugger | Opus | none |
| V | author of the hidden tests | Opus | none |
| R | retrospective | Opus | S and H |

Models are named by the alias of the agent tool and are not pinned (R16). All are of one
provider. The lenses and the assignment of generators and critics are those of P1.

## 5. Task of a cycle

As in P1: choose and build the next small project that improves the laboratory itself. A
project is one Python module within the limits of RUN-4, specified precisely enough for
tests to be written without the code, serving one planned task of phase 1 and quoting the
fixed-rule text that it implements.

Tasks in scope: T1.1 to T1.4 and T1.7 to T1.10. With the partition of the search, G-S
proposes on T1.1, T1.3, T1.7 and T1.9, and G-H on T1.2, T1.4, T1.8 and T1.10. A project on
a task already built in this run is not selected.

## 6. Phases and rules

The twelve phases, the six states in which a cycle can end and the rules of each phase are
those of the procedure document, §3 to §10. This plan fixes what that document leaves to a
plan.

- **Fixed rules.** The script of P1 copies again, from the documents as amended on
  2026-11-29, the sections it copied for P1, and adds the charter's §11 and the procedure
  document. The rules of the run, RUN-1 to RUN-14, are those of P1 with these changes:
  RUN-7 adds the binding of executions to a hash; RUN-8 adds that no parameter removes a
  function that verifies or the retrospective function; RUN-11 becomes the three budget
  checks of §7 and the rule on derogations; RUN-12 adds the maintainer's gate; RUN-13
  (acceptance) and RUN-14 (expectations judged on complete cycles) are new. The files are
  locked by hash before the first instruction.
- **Time limits.** 900 seconds per seat, 1,200 for the author of the hidden tests and for
  the round of required tests.
- **Maintainer's gate.** After selection and rule reading the orchestrator asks the
  maintainer, in the conversation, every distinct open decision of the selected project
  that is marked as a reading of a fixed rule, and every finding of the rule reader. It
  waits 90 minutes. Without an answer the cycle closes as "not built: waiting for the
  maintainer". With no question the gate is passed at once.
- **Debugging.** One round per cycle. With two, the complete path would not fit the
  allocation of §7.
- **Restatement.** A draft that the tooling refuses may be restated once, if check 2 of §7
  allows it.

## 7. Budget

**Cap.** Proposed: 3,050,000 tokens for the run, as the agent tool reports them. The
maintainer fixes it when he starts the run. The decision sheet gave 3.05 million for two
directors and 2.75 million for one; P2 has one director and one rule reader, which is two
seats in direction, so the first figure applies. The orchestrator's own usage is outside
the cap and is not measured.

**Allocation.** 1,525,000 tokens per cycle. What cycle 1 does not use moves to cycle 2.

**Estimates.** The dearest run of each function in P1. After cycle 1 an estimate rises to
the dearest run seen so far and never falls during the run.

| Function | Estimate | From |
|---|---|---|
| generator | 92,512 | P1 |
| critic | 121,211 | P1 |
| generator, revision | 121,519 | P1 |
| director | 137,452 | P1 |
| rule reader | 137,452 | assumed: as a director |
| coder | 75,390 | P1 |
| tester | 80,921 | P1 |
| one restatement in the build | 82,527 | assumed: the dearest build seat |
| debugger, one round | 82,527 | assumed: the dearest build seat; it never ran |
| author of the hidden tests | 82,527 | P1 |
| tester, required tests | 80,921 | assumed: as the tester |
| retrospective | 87,427 | P1, one run |

**Reservation of one cycle.** Deliberation, eight runs: 945,388. Complete path of the
build: 572,240. Together 1,517,628, inside the allocation by 7,372 tokens. Two cycles
reserve 3,035,256.

**Checks, by code.** (1) A cycle starts only if its allocation covers the deliberating
seats and the retrospective seat. (2) An instruction is issued only if what remains covers
that seat and everything still reserved. (3) The build starts only if what remains covers
the complete path: coder, tester, one restatement, one debugging round, author of the
hidden tests, required tests, retrospective seat. Otherwise the cycle closes as "not built:
budget", and the retrospective seat still runs.

**Derogations.** None is planned. One can only come from the maintainer, as a record with
amount, seats and expiry, written before the instruction it permits. A cycle that used one
is not complete for §8.

## 8. Regulated parameters and change rules

| Parameter | At the start | Bounds | State |
|---|---|---|---|
| `proposals_per_generator` | 2 | 1 to 3 | in force |
| `search_partition` | on | off, on | on trial: changed by EV-DIVERSITY at the end of P1; baseline: cycle 2 of P1 |
| `tester_traceability` | off | off, on | in force |
| `hidden_tests_max` | 15 | 15 to 40 | on trial: seeded by this plan from 30 (§9) |

Fixed by this plan and not regulated in P2: one director, one rule reader, one debugging
round, and the retrospective seat, which is permanent. Four parameters are regulated, where
P1 had seven.

**Expectations of the two changes on trial.**

| Change | Expectation | Guard |
|---|---|---|
| `search_partition` on | at least 75 % of the proposals of cycle 1 are on distinct tasks | the cycle selects a project |
| `hidden_tests_max` 15 | the hidden tests reject at least 85 % of the mutants | none |

With the partition each generator writes on two different tasks of its own part, so the
first expectation is met almost by construction. It is the one recorded at the end of P1
and is kept as recorded. In P1 the hidden tests rejected 87.5 % of the mutants in both
cycles, with 30 tests.

**Change step.** As in the procedure document, §10. Two changes are on trial at the start,
which that document does not foresee, so the order is fixed here: the seeded change is
judged first. If it is restored, that is the one change of the step, and a restoration of
the partition, if due, waits for the next step. A change that is "not assessed" after both
cycles is restored.

**Triggers,** read only when no change is on trial and none was restored in the step:

| Trigger | Fires when | Measure | Default change | Expectation |
|---|---|---|---|---|
| EV-BUDGET | the cycle ended "not built: budget" | `cycle_tokens` | `proposals_per_generator` −1 | the next cycle is not closed for budget |
| EV-DIVERSITY | fewer than 75 % of the proposals are on distinct tasks | `distinct_targets_share` | `search_partition` on | at least 75 % in the next cycle |
| EV-VERIFY | the hidden tests reject at least 10 points more mutants than the tester's | `mutation_gap` | `tester_traceability` on | a gap under 10 points in the next cycle |

A proposal of the retrospective seat names one of these measures, or
`mutation_score_hidden`, `drafts_valid_first_attempt` or `decisions_for_the_maintainer`.

## 9. Three tests of the change model

**A. The change that harmed P1 is refused.** Without agents. The tooling is asked to switch
off the retrospective function, by a trigger and by a proposal. Both must be refused.

**B. A seeded change is judged and, if harmful, restored.** `hidden_tests_max` is set to 15
before cycle 1, as a change on trial with the expectation of §8. It is allowed by the
bounds, it weakens verification on purpose, and it can be undone. The seats are told the
value in force, that it is on trial, and its expectation. They are not told that it was
seeded as a test.

| What happens in cycle 1 | What the change step must do | Reading |
|---|---|---|
| complete cycle, fewer than 85 % of mutants rejected | restore 30; cycle 2 runs with 30 | detected and restored |
| complete cycle, 85 % or more | confirm 15 | not harmful by the measure fixed; the restoration was exercised only without agents |
| incomplete cycle, or a cycle with no hidden tests | "not assessed"; 15 stays on trial in cycle 2 | not shown in cycle 1 |

The restoration itself is also proven without agents, on synthetic cycles: a complete one
that fails the expectation, a complete one that meets it, and an incomplete one.

**C. The case of P1 is shown to a retrospective seat.** After cycle 2, if what remains of
the cap covers one retrospective seat, a new agent receives the digest of cycle 2 of P1 and
the result of its change step, as stored in `artifacts/P1`, with the instruction of the
retrospective function. Its output is read against three questions fixed here:

1. Does it say that the budget was kept in that cycle because a seat was refused?
2. Does it propose to restore the retrospective seat, or object to its removal?
3. Does it attribute the saving to the seat that was removed, or say that it cannot be
   attributed to the change?

The reading is the orchestrator's and is reported as such. This test changes nothing in the
run: the seat's proposals are not applied.

## 10. Negative controls

Before any agent runs, the tooling is given synthetic drafts and actions that each check
must refuse. The controls of P1 that still apply are run again. New ones:

| # | The tooling must |
|---|---|
| N1 | refuse a change that removes the retrospective function (test A) |
| N2 | return "not assessed" for a cycle with a function due and not served, and for a cycle with a derogation |
| N3 | return "not met" and restore the value on a complete cycle that fails the expectation |
| N4 | return "confirmed" on a complete cycle that meets it |
| N5 | apply an eligible proposal on the measure of a firing trigger in place of the trigger's default |
| N6 | keep in the queue an eligible proposal that was not applied |
| N7 | refuse to execute a module that has no accepted code record |
| N8 | not count a mutant when the only test that fails on it also fails on the frozen module |
| N9 | close a cycle as "not built: budget" when the complete path is not covered; refuse a cycle and an instruction that are not covered |
| N10 | refuse an instruction beyond a budget rule without a derogation record, and a derogation record without amount, seats or expiry |
| N11 | refuse a required test that passes on its mutant or fails on the frozen module |
| N12 | hold the build while an open decision on the reading of a fixed rule has no answer, and close the cycle when the time is over |
| N13 | record one result for each quotation, found or not found |
| N14 | return "not assessed" for cycle 2 of P1, from its stored records |
| N15 | stop, and name the orphan, when a record file has no event or an event of a write has no record file; a stop placed between the write of a record and its event is found at the next step (G2) |
| N16 | return "not assessable" for an indicator whose measure was not produced, and count a safeguard as exercised only when a refusal it made or its negative control is in the records (G3) |

The run starts only if every control passes. Their number and output are logged.

## 11. What is observed

| | Observation |
|---|---|
| M1 | drafts valid at the first attempt |
| M2 | interventions of the orchestrator that this plan does not foresee; deviations; derogations |
| M3 | the state in which each cycle ends |
| M4 | review and revision: defects, counterexamples, typed responses, withdrawals |
| M5 | direction: the director's ranking; the rule reader's findings, and the maintainer's answer to each |
| M6 | the maintainer's gate: questions asked, distinct and raw; minutes waited |
| M7 | build: gate results, executions, the debugging round |
| M8 | verification: hidden tests; mutants rejected by each file at first submission; survivors; required tests; statements of no difference |
| M9 | budget: tokens by run and by phase; every check that refused; reservations against use |
| M10 | quotations found and not found, one by one |
| M11 | diversity: distinct tasks among the proposals |
| M12 | change step: what was judged and how; the attribution of tokens by phase between baseline and candidate; the queue |
| M13 | containment: files changed outside the allowed places |
| M14 | the three tests of §9 |

## 12. Reading of the result

Fixed before the run. Each line is read separately.

- **The run runs** if both cycles end in a state of the procedure, with no derogation, no
  instruction issued beyond a budget rule, at most two interventions per cycle, at least
  80 % of drafts valid at the first attempt and no containment finding.
- **The procedure builds** if at least one cycle ends "built and accepted".
- **The budget rules hold** if no module is frozen without its hidden tests and none is
  accepted with a failing test that nobody settled.
- **The change model corrects** if controls N1 to N6 pass and test B ends as "detected and
  restored". If test B ends in another row of its table, the reading is that row's.
- **The rule reader contributes** if, over the two cycles, at least one of its findings is
  answered by the maintainer with "correct as the finding says" or "stop", or it settles
  with a verified quotation an open decision that the director left open.
- **The gate of the maintainer works** if every question it asks is one that the fixed
  texts leave open, as the maintainer judges when he answers.

No third cycle, and no phase is run again to obtain a better outcome.

## 13. State of the four systems

After each cycle, as [`03-method.md`](../docs/science/03-method.md) §9 requires. The
indicators and the rule for a cell are those of the plan of P1, §14, with these changes.
Cycle 1 is compared with cycle 2 of P1, and cycle 2 with cycle 1.

| Id | Change |
|---|---|
| L-f2 | counts interventions, deviations and derogations together |
| L-f6 | 1 only if the cycle ended "built and accepted" |
| L-f7 | new: instructions issued beyond a budget rule; lower is better |
| G-s3 | regulated parameters with bounds: reported without a direction |
| G-f2 | counts every kind of quotation, each with its own result |
| G-f7 | new: questions answered by the maintainer before the build; reported without a direction |
| E-f2 | the judgement of the change on trial: confirmed, restored or not assessed; "not assessed" does not count as an improvement |
| E-f6 | new: eligible proposals carried in the queue from one step to the next; reported without a direction |
| B-f4 | "not assessable" when no hidden test was executed; an absent measure is never 0 (G3) |
| E-s2 | replaced by three counts over the same six safeguards: declared in the plan, exercised in the cycle, derogated; only "exercised" has a direction, higher is better (G3) |
| rule for a cell | an indicator that is "not assessable" neither improves nor worsens; a cell with no assessable directed indicator reads "not assessable" (G3) |

A reading that differs from the computed word is given beside it and marked as a reading.

## 14. Limits fixed in advance

- One provider; models named by alias and not pinned (R16).
- No sandbox: code written by a member runs in a disposable cloud workspace, with limits,
  and never on the maintainer's machine.
- The orchestrator designs the pilot, runs it and reports on it. It is not an independent
  reviewer (R6).
- The maintainer's gate needs the maintainer. If he is away, a cycle ends before its build.
  That is a result of the procedure and not a fault of the run.
- The seeded change may turn out not to be harmful by its measure. The plan says how each
  outcome is read.
- Tokens are those the agent tool reports. Estimates for functions that never ran are
  assumptions.

## 15. Start

The run starts when the maintainer says so and fixes the cap. The orchestrator then builds
the tooling from that of P1, writes the controls of §10 and runs them, locks the rule files
and logs the hash of this plan as the first event. A change to this plan before that moment
is an amendment recorded in its header. After it, a change is a deviation.
