# Laboratory cycle and rule module

Status: specifying. This is the procedure that pilots P0 and P1 ran, with the corrections
that the maintainer adopted on 2026-11-29 ([`LEDGER.md`](../../LEDGER.md);
[`REVIEW-P1.md`](../../reports/REVIEW-P1.md) §6). It is exploratory: a run of it admits
nothing ([`CHARTER.md`](../../CHARTER.md) R2) and none of its parts is an admitted element.
The architecture of its rule module is in the charter, §11. Its values are fixed in the
plan of each run. The correction behind a rule is named in brackets. Those marked G come
from the review of a parallel laboratory and were applied on the maintainer's instruction
of 2026-11-30
([`REVIEW-GPT-LAB.md`](../../reports/REVIEW-GPT-LAB.md) §6).

## 1. Purpose

In a laboratory cycle the collective is not given a task to solve. It proposes a small
project for the laboratory itself, chooses one, builds it and verifies it, and the
parameters of the procedure may change between cycles. It is the form in which the pipeline
of the founding note is exercised before the experiments of the charter exist. Protocol D
([`03-cycle-protocol.md`](03-cycle-protocol.md)) is a different thing: it solves benchmark
tasks under a verifier, and it is what E2 tests.

Three things are kept apart throughout: what a seat writes (a draft), what the tooling
accepts (a record) and what was run (an execution record). Only the last two count.

## 2. Seats

| Function | Seats | What it does | Can be switched off |
|---|---|---|---|
| generator | 2 | writes proposals without seeing any other; later revises its own | no |
| critic | 2 | reviews anonymised proposals | no |
| director | 1 or 2 | ranks the revised proposals; may veto with a verified quotation | the second only |
| rule reader | 0 or 1 | reads the selected specification against the fixed rules, and nothing else | by the plan |
| coder | 1 | writes the module from the specification | no |
| tester | 1 | writes tests from the specification, without seeing the module | no |
| debugger | 1 | when a test fails, corrects the module or disputes the test by quoting the specification | no |
| author of the hidden tests | 1 | writes tests that no other seat sees | no |
| retrospective | 1 | reads the record of the cycle and proposes changes | no |

Every seat is a separate agent with no shell: it reads its instruction and writes its
deliverables (C6). The plan assigns models to seats.

## 3. Phases

| # | Phase | Who | Output |
|---|---|---|---|
| 1 | Blind proposals | generators | `proposal` records, each on a planned task, quoting the fixed-rule text it implements |
| 2 | Anonymised review | critics | `review` records: defects with counterexamples, one marked as the strongest; rule conflicts with quotations |
| 3 | Revision | generators | `revision` records: one typed response per defect; a withdrawal is a valid revision |
| 4 | Direction | directors | `ranking` records; an open decision is settled only by a verified quotation |
| 5 | Selection | tooling | `selection` by a rule with no model in it; the `specification` |
| 6 | Rule reading | rule reader, when the plan has one | findings against the selected specification, and settlements of its open decisions, each with a verified quotation |
| 7 | Maintainer's gate | maintainer | answers to the open decisions that concern the reading of a fixed rule, and to the findings of phase 6 |
| 8 | Budget gate | tooling | the build starts, or the cycle closes (§7) |
| 9 | Build | coder, tester, debugger | `code`, `test` and `execution` records |
| 10 | Verification | author of the hidden tests, tooling, tester | hidden tests, mutation check, required tests (§8) |
| 11 | Retrospective | retrospective seat | proposals of kind regulation, protocol or fixed-rule |
| 12 | Change step | tooling | at most one change to a regulated parameter (§10) |

A cycle ends in one of these states. Each is a result, and each is reported.

| State | Meaning |
|---|---|
| built and accepted | the module passed the gates of §8 |
| built, not accepted | a test still fails after the debugging rounds allowed, or a required test is missing |
| not built: budget | the budget gate refused the build |
| not built: waiting for the maintainer | phase 7 had questions and no answer came within the time fixed in the plan |
| not built: rule conflict | the maintainer stopped the build at phase 7 |
| no selection | no proposal survived phases 3 to 5 |

Phases 11 and 12 run in every state. A cycle that built nothing is the one that most needs
them.

**Phase 7.** The cycle does not make the maintainer's choices for him (C2, C18). After
selection the tooling lists, for the selected project only, the distinct open decisions
marked as readings of a fixed rule and the findings of the rule reader. The maintainer
answers each one: for a decision, the reading to follow; for a finding, "correct as the
finding says", "build as it is" or "stop". His answers are appended to the specification as
binding text, with their source. Every other open decision keeps the default of its author
and stays listed.

## 4. Fixed rules in a run

- The plan names the sections of the charter, of the method and of the prereg in scope, and
  its own rules. A script copies them word for word. Their hashes are logged before the
  first instruction and checked before every instruction, intake, selection, execution and
  change step.
- Every deliberating seat receives the whole text that governs its function. A summary
  never replaces the text (C1).
- A seat that relies on a rule quotes it. A quotation counts only if the tooling finds it
  word for word in the delivered text. One that is not found has no effect, and the record
  keeps one result for each quotation (C21).
- An enforcement table says, for every fixed rule, whether code, text alone or the
  maintainer gives it effect. Every check made by code is proven before the run by a
  negative control: a synthetic draft or action that the check must refuse.

## 5. Records

Records follow [`02-record-store.md`](02-record-store.md), with the types of §3.

- **Open decisions.** A choice that the quoted text leaves open is listed and is not made
  silently. In revision, every open decision raised by a reviewer is marked "same as" an
  existing one or "new". The record keeps one entry for each distinct decision, with its
  sources, and says whether it concerns the reading of a fixed rule and of which (C2, C18).
- **Defects and responses.** A review marks its strongest defect. A revision answers every
  defect with `changed_spec`, citing words of the new specification that the tooling then
  looks for, or with `disclosed_only`, or with `rejected` and a reason (C3).
- **Evidence.** A statement about the result of a test cites an execution record (C6).
- **Drafts.** The assumptions of a draft are kept in its record. A falsifier is required
  only for the types where it means something (C7).

## 6. Seats, limits and executions

- **Completion.** A deliverable is taken only after its seat has reported completion, and
  its SHA-256 is recorded at intake. Every seat has a time limit fixed in the plan; a seat
  that exceeds it forfeits the phase (C4).
- **Executions.** Only the tooling executes. It runs a module only if its SHA-256 is that of
  an accepted `code` record of the cycle, and a test file only if it has an accepted `test`
  record. Anything else is refused (C17).
- **The orchestrator.** Its commands pass the same gates as the seats' deliverables. A
  command that depends on the result of a gate is not issued together with it. Its working
  state is written to disk at every step and read after every pause. Its interventions and
  its deviations are logged as such and counted (C17). A record and its event are written,
  and reconciled before the first write after a pause, as
  [`02-record-store.md`](02-record-store.md) §5 says (G2).
- **Where code runs.** Code written by a member runs only in a disposable environment, with
  limits, and never on the maintainer's machine.

## 7. Budget

- **Cap and unit.** The maintainer fixes the cap of the run, in tokens as the agent tool
  reports them. The orchestrator's own usage is outside the cap, and every report says so
  (C11).
- **Estimates.** The plan gives an estimate of cost for each function, taken from measured
  costs, and the rule by which it is updated after each cycle. A function that has never
  run has an assumed estimate, marked as assumed (C11).
- **Allocation.** The plan divides the cap among the cycles. What a cycle does not use moves
  to the next.
- **Three checks, all made by code** (C10):
  1. *Start of a cycle.* The allocation covers every deliberating seat of the cycle and the
     retrospective seat. Otherwise the cycle is not started.
  2. *Before every instruction.* What remains covers that seat and what is still reserved.
  3. *Budget gate, before the build.* What remains covers the complete path: coder, tester,
     one restatement, the debugging rounds allowed, the author of the hidden tests, the
     round for required tests and the retrospective seat. Otherwise the cycle closes as
     "not built: budget".
- **Derogations.** Only the maintainer derogates from a budget rule. A derogation is
  recorded before the instruction it permits, with its amount in tokens, the seats it
  covers and its expiry: a phase, a cycle or the run. Without such a record an instruction
  beyond a budget rule is not issued (C11).

No module is frozen without its hidden tests, and none is accepted with a failing test that
nobody settled.

## 8. Verification

1. **Module gate.** Static checks fixed in the plan, before anything runs.
2. **Tester's tests.** They are executed on the accepted module. A failure goes to the
   debugger, who corrects the module or disputes the test by quoting the specification, for
   at most the rounds that the plan allows.
3. **Hidden tests.** The module is frozen. A seat that has seen neither the module nor the
   tester's tests writes the hidden tests, and the tooling executes them. A hidden test
   that fails is a defect of the module, unless the specification shows the test to be
   wrong; then it is void, and the reason is recorded.
4. **Mutation check.** Mechanical mutants of the frozen module are drawn by a seed fixed in
   the plan, before the hidden tests exist. A mutant counts as rejected by a test file only
   if a test that passes on the frozen module fails on it (C5, C16).
5. **Required tests.** A mutant that survives both files goes to the tester in one further
   round. For each, the tester writes a test that passes on the frozen module and fails on
   the mutant, which the tooling checks by executing both, or states that no input can tell
   the two apart, and why (C16).
6. **Thresholds.** For every numeric threshold quoted from a fixed rule, the tests hold one
   case on each side of it (C16).
7. **Acceptance.** The module is accepted when every test of both files passes or is
   settled, and every surviving mutant has its required test or its statement.

A count of passed tests is not the result. The result is what the tests can tell apart:
the mutants each file rejects, those that survive, and why (C5).

## 9. Regulated parameters

The plan declares each regulated parameter with its bounds. No parameter can remove a seat
marked "no" in §2.

The retrospective function is permanent (C12). The seat that serves it may change only if
another seat receives its mandate, the record of the earlier cycles and the queue of
proposals.

**A parameter that is a rule (G9).** No plan has so far declared a regulated parameter that
is itself a rule of decision, such as the way the judgements of several seats are combined.
If a plan declares one, its values are expressions of a closed grammar fixed in the plan,
which the tooling parses and never executes as code. Each candidate value is checked
against the invariants of the plan before any seat judges it: over every input that the
rule can receive in the run, it leaves unchanged the outcomes that a fixed rule prescribes.
A value that fails is refused, like a value outside its bounds.

## 10. Change step

The tooling computes it from recorded outcomes. No model takes part.

1. **The change on trial, if there is one, is judged.** A cycle is complete when every
   function that was due in it was served and no derogation was used in it. On a complete
   cycle the expectation recorded with the change is either met, and the change is
   confirmed, or not met, and the parameter returns to the value it had: that is the one
   change of the step. On an incomplete cycle, or on one that did not produce the measure
   of the expectation, the change is "not assessed": it stays on trial and nothing else
   changes. The plan fixes after how many cycles without an assessment a change is restored
   (C13).
2. **Otherwise the triggers are read, in the order of the plan.** When one fires, the queue
   is searched for an eligible proposal of the retrospective function that addresses the
   measure of that trigger. The oldest such proposal is applied in place of the trigger's
   default change. Without one, the default is applied (C12).
3. **Otherwise the oldest eligible proposal in the queue is applied.**
4. **Otherwise nothing changes.**

A change records its source, the parameter, the value it replaces, its expectation (a
measure, a comparison and a value), its guards (measures that must not get worse, each with
its limit) and the measures of the cycle before it, which is its baseline. After the cycle
that tries it, the tooling writes the attribution: tokens by phase in baseline and
candidate, and every function that was due and did not run (C13).

**Proposals.** The retrospective seat writes each proposal in a fixed form: its kind
(regulation, protocol or fixed-rule); for a regulation, the parameter and the value; the
measure it addresses, from the list in the plan; the observation; the records it rests on;
the expected effect; the test that would show it wrong. A proposal of kind regulation is
eligible if its value is inside the bounds and differs from the value in force. Eligible
proposals that are not applied stay in the queue, oldest first, until one is applied,
withdrawn by a later proposal, or made ineligible by a change (C12).

**Two keys.** A proposal of kind protocol or fixed-rule is never applied in a run. It is
recorded for the maintainer, who alone holds the second key (R27).

## 11. The maintainer in a cycle

| When | What only the maintainer does |
|---|---|
| before the run | approves the plan; fixes the cap |
| phase 7 | answers open decisions on the reading of a fixed rule, and the rule reader's findings |
| at any time | grants a derogation, in the form of §7; stops the run |
| after the run | accepts, changes or rejects proposals of kind protocol and fixed-rule, and the corrections of the report |

## 12. Reporting

A run is reported as [`03-method.md`](../science/03-method.md) §9 says: every agent run,
failed ones included; the state in which each cycle ended; every intervention and
deviation; the state of the four systems, with indicators fixed in the plan. An indicator
on quotations counts every kind of quotation, and a cycle counts as built only when its
module was accepted (C21). The diversity of a proposal phase is measured as the share of
distinct planned tasks among its proposals (C8).

An indicator whose measure was not produced in the cycle is reported as "not assessable",
with what was missing. It is never reported as zero and never read as an improvement. A
safeguard is counted three times: as declared in the plan, as exercised in the cycle (a
refusal that it made, or its negative control, is in the records) and as derogated. Every
evaluation names its term of comparison: the cycle before, a control on the same task, or a
criterion fixed in the plan (G3). Where seats decide against a key, the report gives the
score of each constant policy beside theirs (G10).

## 13. What is still on trial

By the decision of 2026-11-29 these are tried before they become part of this procedure;
each is a candidate element in [`02-hypotheses.md`](../science/02-hypotheses.md).

- One director with a rule reader, in place of two directors (C14).
- A partition of the search among the generators (C15).
- Rule text delivered by task, in place of the whole text (C20).

In this procedure the collective chooses the project it builds (C9 is not applied). That
is why a run of it cannot evaluate the collective: evidence for admission comes only from
tasks that this project did not write (R13).
