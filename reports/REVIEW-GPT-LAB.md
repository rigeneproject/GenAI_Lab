# REVIEW-GPT-LAB — The parallel laboratory read, and its review of this repository checked

**Status:** record of two readings; the maintainer instructed the integration on 2026-11-30 (§6) · **Date:** 2026-11-30
**Subjects:** GenAI Lab_GPT at `894740e` ([GenAILabGPT2026](../docs/science/references.md)); this repository at `5cbfbf3`
**Texts kept as received:** [`artifacts/GPT-LAB-review/`](../artifacts/GPT-LAB-review/README.md), two files, verbatim
**Readings, checks and decision sheet:** the orchestrator (Claude Fable 5.2)

On 2026-11-30 at 11:47 the maintainer asked the orchestrator: "Analizza il progetto parallelo
in […] GenAI Lab_GPT e idividua eventuali errori, bug, problemi, incoerenze, ma anche
eventuali elementi utili per il progetto corrente GenAI Lab_Fable." GenAI Lab_GPT is a
laboratory with the same purpose as this one, built for the maintainer by a builder of
another provider. While the orchestrator was reading it, that builder committed a review of
this repository (11:49), and later its evaluation of the orchestrator's findings (12:27).

Who is independent of what (R6):

- The review of this repository is the second reading of it by someone who did not write it,
  and the first by a builder of another provider. It ran this repository's tests and the
  frozen suites of pilot P1. Its statements are checked below by the orchestrator, who wrote
  what it reviews: those checks are not independent.
- The orchestrator's reading of GenAI Lab_GPT is independent of its builder. It reran that
  repository's tests and scoring. It is not a verification of its experiments (R9).

Nothing in either reading is evidence for a hypothesis, and nothing here admits an element
(R2). Every number below is recomputed by
[`checks.py`](../artifacts/GPT-LAB-review/checks.py), with no model; the letter and number
after a statement name its entry in the stored output.

## 1. In brief

- **GenAI Lab_GPT is a small pilot that runs.** About 2,000 lines of Python: nine seats, a
  cycle of seven phases, a numeric gate, transports for four kinds of provider, three
  experiments with real inference on a model of 1.5 billion parameters. Its 25 tests pass
  and its stored scores are reproduced (B1, B2).
- **Its numeric gate did what R9 asks.** With a real model, three evaluators voted
  unanimously to adopt a candidate equal to the baseline, with a gain of zero. The gate kept
  the baseline (B11).
- **Four faults in how it works** (§3): one failed call blocks a workspace for good; the
  tester reads the candidate and sets its own tolerance; the research track cannot run a
  second cycle; the dossier of its first experiment is outside its repository.
- **Its experiments describe the member more than the procedure** (§3, items 5 to 7). That
  laboratory's own evaluation confirms the counts and qualifies three readings; one minor
  remark of the orchestrator is withdrawn.
- **Its review of this repository makes six statements, and all six match the records**
  (§4). One was already decided (Q11). Four lead to changes here; one is noted for the start
  of pilot P2.
- **Twelve items are carried into this repository** (§6), on the maintainer's instruction of
  12:28: one in the structural tests, ten in documents, one as an open question. No code of
  the other laboratory is copied, because R1 does not allow it yet (§5).

## 2. The parallel laboratory

| | GenAI Lab_GPT at `894740e` | This repository at `5cbfbf3` |
|---|---|---|
| Runtime code | `lab/`, 1,303 lines; it runs | none (R1); two pilots ran with tooling kept in `artifacts/` |
| Members | one model in nine seats; adapters for four kinds of provider, exercised with one | agents of one provider, by alias |
| What decides | a numeric gate on 20 fixed panels, then a vote | hidden tests, a mutation check, a selection rule with no model |
| Budget | calls: 16 per cycle, 3 per seat | tokens, with a look-ahead check (C10) |
| Fixed and regulated rules | two JSON files, merged into one configuration | texts locked by hash, parameters with bounds, change rules (charter §11) |
| Experiments | E01 to E03, preregistered in a commit, 16 to 54 calls each | none; P0 and P1 are pilots |
| Record of evidence | reports per call; votes of E02 and E03 in git; E01 outside git | records, event chain, manifests of hashes |

## 3. Findings on GenAI Lab_GPT

The last column is that laboratory's own evaluation of each finding, kept as received in
`evaluation-of-the-orchestrators-review.md`.

| # | Finding | Check | Its evaluation |
|---|---|---|---|
| 1 | **A failed cycle blocks the workspace.** After a cycle with status `failed`, every later start exits with code 1 before the engine is called (`lab/__main__.py:78`). The recovery in `lab/engine.py:253-256` is never reached from the command line. A time-out or a malformed reply is enough, and there is no command to clear it. | B3 | confirmed; stopping is right, the explicit and audited transition to restart is missing |
| 2 | **The tester's gate is not independent.** The tester's context holds the candidate and the reports of five phases (`lab/engine.py:273-274`), and a tolerance up to 1,000,000 is accepted (`lab/bench.py:133`). With a real model, three cases with expected value 50 passed with results 50, 55 and 60 under a tolerance of 10. | B4, B11 | confirmed; the distance shows permissiveness and does not by itself say which value is right |
| 3 | **The research track runs one cycle.** Both of its outcomes end the project (`lab/__main__.py:81-84`), so the instruction to use the dossier of the cycle before (`lab/project.py:38`) never applies. | B5 | confirmed |
| 4 | **The dossier of E01 is outside the repository.** `.gitignore` excludes `evidence/`; the dossier exists on the maintainer's disk and as an artifact of a CI run, which expires. | B9 | confirmed as a risk; a later commit there is titled as storing it (not read) |
| 5 | **E03: the stated cause is partly the instrument.** The field of the sheet is `report_id`, and the only `reports[].id` in a dossier is that of the proposal. All 18 sheets carry that identifier. With that field set aside, 6 sheets of 18 are faithful, on two cases, and none of their votes is correct: the conclusion "no quorum" stands, the explanation does not. | B7 | counts confirmed; the name is a plausible confound, and its effect needs a trial that varies the name alone |
| 6 | **The member is too weak to read the procedure from.** In E03 the individual votes match the key in 2 of 18 and 5 of 18; in E02, 42 ballots of 48 declare a confidence of 95, none names the identifier of the measurement, and the limit of 40 words is exceeded up to 108. Three seats are one model with one seed. | B7, B8 | counts confirmed; the 18 votes are grouped in six cases, so one half is a description and not a test |
| 7 | **An aggregate was shown and came back.** In E01 the evaluators' context held the council's aggregate confidence, 86.666…, and two of three evaluators declared exactly that number. | B11 | exposure confirmed; influence would need a trial with the number masked |
| 8 | **Fixed and regulated rules are one dictionary.** `{**genome, **rules("epigenome")}` (`lab/__main__.py:46`) lets a key of the regulated file replace the seats or the size of the board. No hash of the rules is in a cycle's summary, the state that changed lives only in the workspace, and nothing restores a value. | B6 | confirmed; since its E04 a summary carries the hash of the numeric rule |
| 9 | **The budget has no margin and counts calls.** A cycle uses 16 calls of 16, and one seat 3 of 3. | B10 | confirmed |
| 10 | Minor: a reviewer reads the earlier reviews (B4); two schema validators; WebP accepted by the transport and refused by the loader; an incomplete map of providers ends in a `KeyError`. | read | confirmed |

Corrections to the orchestrator's first summary, after that evaluation:

- "Below chance" for the votes of E03 was a reading. The counts stand; the votes are not
  independent, and no test was made.
- The remark that its roadmap names 19 tests where 25 exist is withdrawn: the 19 are the
  baseline of its first task.

One fact concerns both repositories. Their parent directory is 231 characters long, so
nearly every file of either is beyond the 260 characters of many Windows tools. The README
here already says so, and ADR-0005 sets `core.longpaths`; the other laboratory reports that
Git for Windows did not recognise this repository at that path.

## 4. Its review of this repository, checked against the records

The review read this repository at `5cbfbf3`. What it says it ran:

| It reports | Check here |
|---|---|
| 19 tests of the repository pass | 19 passed at `5cbfbf3`, on Linux |
| frozen suites of P1: 151 passed for cycle 1; 132 passed and 1 failed for cycle 2 | not rerun; equal to the ledger line of P1 (121 + 30; 102 of 103, and 30) |
| manifests: P0 136 of 136, P1 233 of 233, review of P1 5 of 5; hashes equal to the ledger | A8: the same |
| the record of P1 verifies: 208 events, 55 records | 208 lines and 55 files counted; the chain was not recomputed here |
| Git for Windows does not recognise the directory at its path | not reproducible on Linux; consistent with the README |

Its six statements:

| # | Statement | Check | Result | What follows |
|---|---|---|---|---|
| 1 | `paired_bootstrap.py:131` answers `False` when the first comparison is negative and the third arm is invalid | A1 | matches | nothing new: decided as Q11 on 2026-11-29; the stored module is history |
| 2 | `compare` returns `admit` on three tasks with one run each, where charter §6 asks for 200 tasks, 4 families and 2 runs | A2 | matches | G4: question Q12, beside Q1 |
| 3 | `evaluate.py:131` sets the indicator E-s2 to 6 in every cycle, although the budget rule was set aside three times and the cap exceeded by 70,510 tokens (3.07 %); at line 92 the absence of hidden tests counts as zero hidden defects | A3, A7 | matches | G3: "not assessable"; a safeguard counted as declared, exercised and derogated |
| 4 | `lab.py` saves a counter, writes the record, then appends the event; `verify()` checks that each record has its event and not the reverse | A4 | matches (lines 144, 166, 167; one loop, over the records) | G2: one unit, reconciliation in both directions, one writer |
| 5 | the check of the task register accepts two tasks that depend on each other | A5 | matches | G1: the check now refuses a cycle |
| 6 | the pilots leave the central question open: in P0 collective and reference pass every test; P1 has no comparison arm; P2 changes several things together, and its reserve is 7,372 tokens of 1,525,000 (0.48 %) | A6; ledger | matches | G6: already among the limits of the plan of P2; the margin is noted for its start |

The review also proposes four transfers from this repository to its own. They concern that
repository and are not decided here.

## 5. What can be carried here, and what R1 holds back

The orchestrator's summary to the maintainer named seven useful elements: the review of
this repository; the transport for several providers; an open-weight member without spend;
atomic writes with a lock; a restricted language for rules that change; the rubric with
"not assessable"; and two practices of E02. At 12:28 the maintainer answered: "Registra
questa analisi in Fable e procedi con l'integrazione degli Elementi utili per Fable."

**Conflict reported (charter §4).** Three of the seven are code: the transport, the atomic
write with its lock, and the interpreter of the restricted language. R1 allows no runtime
code before E0 and E1, and the coding standards (§1) allow code only for a task under an
approved prereg, and nothing for a later experiment. `PREREG-E0` is not approved. The
instruction is therefore carried out in the form the charter allows now: each of the three
enters as a requirement in the document that specifies its component, with its source, and
its code is written by the task that builds the component. Changing that order is an
amendment of the charter (§9), which the maintainer has not made.

What is not carried: nine seats served by one model read as a collective; a budget in
calls; a tester that reads the candidate; evidence kept outside the repository.

## 6. Decision sheet

**Decision.** On 2026-11-30 at 12:28 the maintainer instructed the integration of the useful
elements, before this sheet existed. The sheet records the form the orchestrator gave to
each. The wording of every item stays his to change; a change is a new line in the ledger.

| # | Subject | Source | In this repository | State |
|---|---|---|---|---|
| G1 | Dependency cycles in the task register | review, statement 5 | `tests/test_repository_documents.py`: `dependency_cycles`, with a companion test | applied |
| G2 | A record and its event as one unit; reconciliation in both directions; atomic write; one writer under a lock | review, statement 4; `_write` and `_locked` of the other laboratory | [`02-record-store.md`](../docs/engineering/02-record-store.md) §5; [`06-laboratory-cycle.md`](../docs/engineering/06-laboratory-cycle.md) §6; control N15 of the plan of P2 | applied to documents; code with the store (E2) and with the tooling of P2 |
| G3 | "Not assessable"; safeguards declared, exercised and derogated; a named term of comparison | review, statement 3; the rubric of the other laboratory | [`03-method.md`](../docs/science/03-method.md) §9; laboratory cycle §12; plan of P2 §13 (B-f4, E-s2, rule for a cell) and control N16 | applied |
| G4 | The name of an outcome above the threshold when the sample was not checked | review, statement 2 | [`05-open-questions.md`](../docs/science/05-open-questions.md), Q12; recommended: (a) | opened; waits for the maintainer (T0.18) |
| G5 | The check of superadditivity validates both comparisons | review, statement 1 | none | already decided (Q11) |
| G6 | A reserve of 0.48 % in a cycle of P2 | review, statement 6 | none: the cap is fixed by the maintainer when he starts the run (T0.16) | noted for the start of P2 |
| G7 | Requirements on a member adapter | transport of the other laboratory and its tests | [`04-security-and-budget.md`](../docs/engineering/04-security-and-budget.md) §5 | applied to the document; code at E1 |
| G8 | An open-weight member without spend, and the floor | its CI workflows; E02 and E03 | [`04-experiment-plan.md`](../docs/science/04-experiment-plan.md), E1 | applied as a note; members are fixed in `PREREG-E1` |
| G9 | A regulated parameter that is a rule: closed grammar, invariants checked before any judgement | its interpreter of expressions and its check of the voting domain | laboratory cycle §9 | applied as a rule for a case no plan has declared |
| G10 | Constant policies beside a count of correct decisions | its E02, where "always keep" equals the treated arm at 4 of 6 | method §9; laboratory cycle §12 | applied |
| G11 | Three threats: a number shown and repeated; decision labels with a weak member; one model counted as a panel | its E01 to E03 | method §7 | applied |
| G12 | The other laboratory as a source | — | [`references.md`](../docs/science/references.md), [GenAILabGPT2026] | applied |

The charter is unchanged: no rule of §3, no value of §10, no text of §11. `PREREG-E0` is
unchanged. Nothing under `lab/`, `evals/`, `core/` or `candidates/` is changed.

## 7. State of the four systems

Term of comparison: this repository at `5cbfbf3`. No cycle ran.

| System | Structure | Functioning |
|---|---|---|
| Laboratory | positive, in documents and in one test: the store has a rule for units, reconciliation and a single writer; an adapter has requirements; the register check refuses dependency cycles (the one item exercised: its companion test fails on the old checker) | not assessable: no cycle ran |
| Seat network | unchanged | not assessable |
| Rule module | unchanged in its values; one rule added for a parameter that is itself a rule, a case no plan has declared | not assessable |
| Change model | unchanged in its procedure; its evaluation gains "not assessable", three counts for each safeguard and a named term of comparison | not assessable |

By the rule this document adds (G3), "positive" in the first cell is a reading of changes
in texts: only the check of the register is exercised, and the rest is declared.

## 8. Limits

- The orchestrator checks statements about its own work (§4). An independent check of them
  would be the other builder rerunning `checks.py`, or a person.
- Part B of the checks reads GenAI Lab_GPT at `894740e`. That repository has moved since:
  it ran an experiment E04 and changed its engine. Nothing after `894740e` was read, except
  the two texts kept as received.
- The dossier of its E01 with a real model was read from the maintainer's disk, outside
  git; B11 depends on that copy.
- The Windows branches of the other laboratory (file lock, network drives) were not
  exercised: the checks ran on Linux.
- The observations taken from its pilots are one replica each, with one small model.
