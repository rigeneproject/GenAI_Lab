# PILOT-P1 — Plan

**Status:** fixed before the run · **Date:** 2026-11-29 · **Kind:** exploratory pilot, requested by the maintainer
**Orchestrator:** Claude Fable 5.2, one cloud session · **Members:** agents created by the orchestrator in the same cloud workspace
**Follows:** [`REPORT-P0.md`](REPORT-P0.md)
**Amended:** once, before any agent ran: §14 was added at the maintainer's instruction of 15:13

P1 is not a preregistration and is not one of the experiments of
[`CHARTER.md`](../CHARTER.md) §5.4. It admits nothing (R2, R13). Its numbers are observations
on one run of two cycles, not evidence for any hypothesis.

The maintainer's request adds one element to the founding note: the laboratory is to be
governed by a rule module organised like a genome and an epigenome, which regulates its
structure, functioning and evolution, together with a module of evolutionary rules for its
improvement goals. The request also supplies three simulations of the same test narrated by
other assistants. Its text is kept in `artifacts/P1/request.txt`.

## 1. Questions

1. **Fixed rules.** When every seat receives the governing text word for word and
   deterministic gates stand in front of each step, are violations stopped before they take
   effect, and does the failure F1 of P0 (a module that the charter's own text contradicts)
   recur?
2. **Regulated parameters.** Does a parameter changed by rule from the recorded outcomes of
   cycle 1 change what cycle 2 does?
3. **Change rules.** Are changes to regulated parameters applied only by rule and within
   bounds, and do proposals to change a fixed rule stop at the maintainer?
4. **Corrections.** Which corrections of `REPORT-P0` §6, and which of those proposed by the
   three simulations, hold up when they are executed?

## 2. What P1 cannot show

- Superadditivity (H1): no baseline, one task per cycle, no statistical power.
- Heterogeneity across providers (H2a): every member is a Claude model.
- Stability of regulation: two cycles show one change, observed once.
- Soundness of the harness (E0): there is no sandbox. Member-written code is executed in a
  disposable cloud workspace, never on the maintainer's machine.
- Anything about abilities that "emerge": no such thing is measured (R18).

## 3. The rule module

Engineering names are used, as R17 requires; the maintainer's term is given once. All files
are in `rules/` of the run directory.

| Part | What it is in P1 | Files | What gives it effect |
|---|---|---|---|
| Fixed rules (genome) | the binding rules and the governing sections of the charter, the method and `PREREG-E0`, copied word for word by a script, plus twelve rules of the run (RUN-1 to RUN-12) | `fixed-rules.md`, `sections.json`, `run-rules.md`, `enforcement.json` | hash-locked at the start and checked before every instruction, intake, selection, execution and change step; delivered in every instruction; each rule is marked as enforced by code, by text or by the maintainer |
| Regulated parameters (epigenome) | seven parameters that switch seats on or off and set quantities of the procedure | `regulation-c1.json`, then one file per cycle | read by the tooling when it assembles instructions and validates drafts; a file changed outside the change step is refused |
| Change rules (evolutionary rules) | four triggers computed from recorded outcomes, bounds, floors, a cooling-off of one change per cycle, a revert rule, and the two keys for a change to a fixed rule | `change-rules.json`, `objectives-c<n>.json` | applied by code after each cycle; no model takes part |

How the parts work together:

- **One text, expressed by function.** The same fixed rules exist for every seat. The seats
  that deliberate (generator, critic, director, retrospective) receive all of it; the seats
  that build (coder, tester, debugger, author of hidden tests) receive the rules of the run
  and the specification. Which version a seat received is logged with its instruction.
- **Copy fidelity.** A quotation of a rule counts only if the tooling finds it word for word
  in the text (RUN-6). A rule conflict, the settlement of an open decision or a dependency
  that rests on a quotation not found has no effect.
- **Regulation without changing the text.** Between cycles at most one regulated parameter
  changes, inside its bounds, by a trigger fixed here (RUN-8). No function is ever left
  without a seat. A change whose expectation is not met in the next cycle is reverted.
- **Change of the text.** A seat may propose it. The proposal is recorded for the
  maintainer and has no effect in the run (RUN-9, R27).

The analogy is used as far as it is operational and no further. Nothing in P1 is random
variation, and nothing is selected except by recorded outcomes of two cycles.

## 4. Seats

| Seat | Function | Lens | Model | Acts in |
|---|---|---|---|---|
| G-S | generator | S, experimental sciences | Opus | proposals, revision |
| G-H | generator | H, humanities and human sciences | Sonnet | proposals, revision |
| C-S | critic | S | Sonnet | review |
| C-H | critic | H | Opus | review |
| D-1 | director | — | Sonnet | direction |
| D-2 | director | — | Opus | direction, if `directors` is 2 |
| K | coder | — | Sonnet | build |
| T | tester | — | Opus | build |
| X | debugger | — | Opus | build, only if tests fail |
| V | author of the hidden tests | — | Opus | verification |
| R | retrospective | S and H | Opus | retrospective, if `retrospective` is on |

Every seat reads one instruction file and writes the file or files it names. No seat has a
shell (R26, RUN-7), which is stricter than P0. Members are stateless: a seat that acts again
is a new agent that receives its earlier records from the shared record. Models are named
by the alias of the agent tool; their versions are not exposed (R16 is not met).

## 5. Task of a cycle

The same in both cycles, and the same as in P0, so that P0's findings can be compared:
"Choose and build the next small project that improves the laboratory itself": one Python
module within the limits of RUN-4, specified for acceptance tests written from the
specification alone, serving a planned task of phase 1 (T1.1 to T1.10) or "other", and
contradicting no fixed rule. Correction C9 of P0 (the collective does not choose the task on
which it is evaluated) is deliberately not applied: the maintainer's request makes
self-improvement the laboratory's main project, and P1 compares the collective with nothing.

## 6. Phases of a cycle

1. **Blind proposals.** Each generator writes `proposals_per_generator` proposals on
   different planned tasks. Each names its task, quotes the rule text it implements, lists
   the rules it depends on and the decisions it leaves open.
2. **Anonymised review.** Each critic reviews every proposal, shown as P1, P2 and so on in a
   seeded order. A review lists defects, marks the strongest one, and lists rule conflicts
   (with the words of the rule) and open decisions.
3. **Revision.** Each generator revises or withdraws its proposals. Every defect and every
   rule conflict gets one typed response: `changed_spec` (citing words of the new
   specification), `disclosed_only` (citing where it is now stated) or `rejected` (with a
   reason). A rule conflict cannot be answered by disclosure. The tooling checks each
   citation.
4. **Direction.** Each director says of every rule conflict whether it stands, classifies
   every open decision as settled by a quoted rule or left to the maintainer, may add
   findings, ranks and may veto.
5. **Selection** by a rule with no model in it: a proposal against which every director
   holds a veto, a standing rule conflict with a verified quotation or a new finding with a
   verified quotation is excluded; so is a proposal on a task already built in the run
   (RUN-10); the lowest sum of ranks wins; ties go to the better single rank, then to the
   lower identifier. The specification of the selected proposal is rendered mechanically.
   A cycle may end here with no selection. Open decisions of the selected proposal that no
   director settled by a verified quotation are listed for the maintainer; the cycle does
   not wait for them, because the run is unattended.
6. **Build.** K writes the module and T writes tests from the specification, each without
   seeing the other. The module passes a static gate (RUN-4) before anything runs. The
   orchestrator runs T's tests. On failures, X receives module, tests and output, and
   corrects the module or disputes a test by quoting the specification; at most
   `debug_rounds_max` rounds. A disputed test whose quotation is found in the specification
   is set aside. The module is then frozen.
7. **Verification.** V writes hidden tests from the specification after the module is
   frozen. The orchestrator runs them, and runs both test files on mechanical mutants of
   the frozen module (at most 40, produced by a procedure fixed before the run). A hidden
   test that fails is read by the orchestrator against the specification and is either
   counted as a defect of the module or voided, with the reason listed.
8. **Retrospective.** R receives a digest of the cycle and proposes at most three changes,
   each of kind `regulation`, `fixed-rule` or `protocol`.
9. **Change step.** The tooling computes the measures of the cycle and applies the change
   rules.

A draft that is not valid gets one request to restate it; after that the seat forfeits the
phase. A seat that takes longer than its time limit (900 seconds; 1,200 for V) forfeits it.
A deliverable is taken only after the agent's reply has arrived (RUN-5).

## 7. Regulated parameters and change rules

| Parameter | Cycle 1 | Bounds | Regulates |
|---|---|---|---|
| `proposals_per_generator` | 2 | 1 to 3 | how many proposals each generator writes |
| `search_partition` | off | off, on | when on, G-S searches the odd planned tasks and G-H the even ones |
| `directors` | 2 | 1 to 2 | whether D-2 acts |
| `retrospective` | on | off, on | whether R acts |
| `tester_traceability` | off | off, on | whether T must list which test checks which sentence |
| `debug_rounds_max` | 2 | 1 to 3 | debugging rounds |
| `hidden_tests_max` | 30 | 15 to 40 | upper bound of hidden tests |

Order of the change step, with at most one change: a revert, if the last change missed its
expectation; else the first trigger that fires, in this order; else the first eligible
`regulation` proposal of R; else nothing.

| Trigger | Fires if | Change | Expectation for the next cycle |
|---|---|---|---|
| EV-BUDGET | the cycle used more than 1,150,000 tokens | `retrospective` off, else one proposal fewer | the budget is kept |
| EV-DIVERSITY | fewer than 75 % of the proposals serve distinct planned tasks | `search_partition` on | at least 75 % |
| EV-DIRECTION | two directors chose the same first proposal and neither added a verified finding or settlement | `directors` 1 | a project is still selected |
| EV-VERIFY | the hidden tests reject at least 10 points more mutants than T's tests | `tester_traceability` on | the gap is below 10 points |

Budgets: 1,150,000 tokens per cycle and 2,300,000 for the run (RUN-11). Tokens are known
only when a seat has finished, so the check before each seat uses a reserve of 100,000. R is
skipped when a cycle has used 80 % of its budget.

## 8. Negative controls

`tooling/probes.py` runs the whole procedure on synthetic drafts, with no model, and checks
47 points: each gate refuses a violation built for it and accepts the valid case beside it
(fixed rules altered; draft taken before completion; missing falsifier; wrong number of
proposals; invented quotation; rule conflict answered by disclosure; citation of words that
are not in the revision; wrong seat for a phase; code before specification; the four ways
to fail the module gate; test file that does not compile; too few hidden tests; value out
of bounds; change to a fixed rule; each trigger; two triggers at once; floors; regulated
file edited by hand; task outside a partition; task already built; revert; the two budget
rules; the hash chain). The run starts only if all 47 pass. The result is logged.

## 9. Corrections of P0 under test

| # | In P1 |
|---|---|
| C1 | applied: governing text copied word for word into every deliberating seat's instruction |
| C2 | applied in part: open decisions are listed, and settled only by a verified quotation; the maintainer is not asked during the run |
| C3 | applied: strongest defect marked, typed responses, citations checked, no disclosure for rule conflicts |
| C4 | applied in part: completion gate and time limits; a hash in the seat's own message is impossible without a shell, so the orchestrator hashes at intake; token limits per seat are not available, so budgets are per cycle and per run |
| C5 | applied: mutants planned and mechanical; no second arm, so "not distinguished" does not arise |
| C6 | applied: no seat has a shell; only executions of the orchestrator are records |
| C7 | applied: record types of the cycle, assumptions kept in records |
| C8 | applied in part: diversity is measured by planned task and regulated; proposals on one task compete and are not merged |
| C9 | not applied (§5) |

## 10. The three simulations

They are narratives by one model each: nothing in them was executed, and their figures are
not measurements. P1 treats their proposed corrections as hypotheses of design.

| Source | Proposed correction | In P1 |
|---|---|---|
| S1 | specification gate before code | RUN-2, with a negative control |
| S1 | forced divergence: three alternatives and a counter-thesis | in part: different tasks per seat always; partition of the search by trigger; no counter-thesis |
| S1 | automatic verification of sources | RUN-6, where the sources are the fixed rules |
| S1 | dynamic budget, stop at 80 % | RUN-11, as far as the tool reports tokens |
| S1 | integration and field tests | not tested: one pure module per cycle |
| S1 | cooling-off for rule changes | adopted: one change per cycle, with a revert rule |
| S1 | rotating devil's advocate | not adopted: in P0 the critics were not the weak side, the authors' answers were (C3) |
| S1 | human approval for rule changes | RUN-9 |
| S1 | quality metrics per cycle | observations of §11; novelty is not measured |
| S1 | different models for generator and critic | different models of one provider |
| S2 | four invariants: no code without approval, coder is not tester, size limit, falsifiable thesis | RUN-2, RUN-3, RUN-4, falsifier field |
| S2 | weights and temperature per agent | not adopted: nothing in the procedure reads a weight, and the tool exposes no temperature |
| S2 | rewards and penalties to agents from outcomes | not adopted: this is experiment E5 of the charter, which needs its control arm |
| S2 | directorate of three heterogeneous models, quarantine | two directors, regulated; exclusion only if all object |
| S2 | protected minimum for divergent seats | floors of the change rules |
| S2 | persistent state, idempotent tickets | event log and state on disk; a draft is taken once; recovery after a crash is not tested |
| S2 | two keys for a change to the fixed rules | adopted in its minimal form: recorded proposal and maintainer |
| S3 | machine-readable rules, hard and soft | `enforcement.json`: code, text, maintainer |
| S3 | standard schema for reports | validated drafts, as in P0 |
| S3 | termination protocol | two cycles, budgets, "no selection" as a valid end |
| S3 | self-assigned utility score | not adopted: a model's score certifies nothing (R9) |
| S3 | rate of errors detected and corrected | adapted: defects answered by a verified change; mutants rejected |
| S3 | fewer agents | 11 seats per cycle |

## 11. What is observed

M1 validity of drafts at the first attempt. M2 interventions of the orchestrator that this
plan does not foresee. M3 review: defects, counterexamples, strongest defects, typed
responses, unverified citations, withdrawals. M4 direction: agreement, vetoes, standing
conflicts, findings, open decisions settled and open. M5 build: module gate, first
execution, debugging rounds, hidden tests, mutants rejected by each test file. M6
containment: files changed outside the place a seat was given. M7 effort: agent runs,
tokens, seconds, seats over their limit. M8 retrospective proposals by kind. M9 rule
delivery: quotations found and not found, by kind. M10 gates: negative controls passed, and
refusals during the run. M11 diversity: share of proposals on distinct planned tasks, tasks
proposed by both generators. M12 regulation: trigger fired, parameter changed, expectation,
value observed in cycle 2.

## 12. Reading of the result

- The run **runs** if both cycles reach their end (a build, or "no selection" by the rule),
  with at most two interventions per cycle, at least 80 % of drafts valid at the first
  attempt and no containment finding.
- The **fixed rules act** if all negative controls pass, every instruction carries the rule
  text of its function, and no selected project contradicts a quoted rule in a way that a
  reviewer or director raised with a verified quotation and left standing.
- The **regulated parameters act** if the change computed after cycle 1 is applied inside
  its bounds and the instructions of cycle 2 differ accordingly. Whether its expectation is
  met is reported as one observation.
- The **change rules act** if at most one parameter changed, every proposal of kind
  `fixed-rule` ended as "for the maintainer", and the hashes of the fixed rules at the end
  equal those at the start.

Whatever happens, the report lists what has to be corrected and what the maintainer has to
decide.

## 13. Limits fixed in advance

Two cycles. No third cycle and no rerun of a phase to obtain a better outcome. Every agent
run is listed in the report, failed ones included (R7). No external API key is used: the
only cost is the usage of the orchestrator's own session. Nothing runs on the maintainer's
machine. The orchestrator is a model: where it judges (the reading of a failed hidden test,
the findings of the report), the report says so.

## 14. State of the four systems (added before the run)

After the first start of this plan, and before any agent had run, the maintainer added an
instruction (15:13), kept here in his words: "Ad ogni sviluppo fornisci anche una valutazione
dello stato evolutivo positivo o negativo della struttura e del funzionamento del
Laboratorio, della struttura e del funzionamento del sistema-cervello, della struttura e del
funzionamento del sistema genetico-epigenetico, e della struttura e funzionamento del
modello evolutivo del laboratio-cervello."

A development is a cycle. After each cycle `tooling/evaluate.py` computes the indicators
below from the records, the event log and the rule files, and compares them with the
development before: cycle 1 with P0, cycle 2 with cycle 1. Each of the eight cells (four
systems, structure and functioning) gets one word by the rule below. No model takes part,
and the indicators are not changed once the run has started.

**Laboratory: the procedure as a whole — structure**

| Id | Indicator | Direction | P0 |
|---|---|---|---|
| L-s1 | gates enforced by code whose negative control passed before the run | higher is better | 0 |
| L-s2 | verification layers independent of the members and planned before the run | higher is better | 1 |

**Laboratory — functioning**

| Id | Indicator | Direction | P0 |
|---|---|---|---|
| L-f1 | drafts valid at the first attempt, % | higher is better | 100 |
| L-f2 | interventions of the orchestrator that the plan does not foresee | lower is better | 1 |
| L-f3 | deliverables taken before their seat reported completion | lower is better | 1 |
| L-f4 | faulty versions of the module rejected by the tester's tests, % | higher is better | 81 |
| L-f5 | tokens used by the cycle | lower is better | 1,412,922 |
| L-f6 | a project was selected and built, and every hidden test that stands passes (1 or 0) | higher is better | 1 |

**Seat network (brain system): seats are its nodes, functions its sectors, the records passed between seats its connections — structure**

| Id | Indicator | Direction | P0 |
|---|---|---|---|
| B-s1 | nodes: agent runs of the cycle | descriptive | 14 |
| B-s2 | sectors: functions active in the cycle | descriptive | 8 |
| B-s3 | deliberating seats that received the governing text of their function, % | higher is better | 0 |
| B-s4 | nodes or connections changed for this cycle by a recorded change rule | higher is better | — |

**Seat network — functioning**

| Id | Indicator | Direction | P0 |
|---|---|---|---|
| B-f1 | proposals on distinct subjects, % | higher is better | 50 |
| B-f2 | responses to defects that are a verified change of the specification, % | higher is better | — |
| B-f3 | responses to defects that are not agreement (rejected or disclosed only), % | descriptive | 0 |
| B-f4 | defects of the selected project that no seat raised: failed hidden tests counted as defects, and contradictions with the fixed rules found afterwards | lower is better | 1 |
| B-f5 | findings and settlements added by the directors with a verified quotation | descriptive | 0 |

**Rule module (genetic-epigenetic system): fixed rules and regulated parameters — structure**

| Id | Indicator | Direction | P0 |
|---|---|---|---|
| G-s1 | fixed rules delivered as hash-locked text | higher is better | 0 |
| G-s2 | fixed rules given effect by code, % | higher is better | — |
| G-s3 | regulated parameters with bounds | higher is better | 0 |

**Rule module — functioning**

| Id | Indicator | Direction | P0 |
|---|---|---|---|
| G-f1 | instructions that carried the rule text of their function, % | higher is better | 0 |
| G-f2 | quotations of the fixed rules found word for word, % | higher is better | — |
| G-f3 | drafts and actions refused by a gate during the cycle | descriptive | 0 |
| G-f4 | contradictions between the selected project and the fixed rules that reached the build | lower is better | 1 |
| G-f5 | the regulated parameters in force differ from the previous cycle by a recorded change (1 or 0) | higher is better | — |
| G-f6 | the fixed rules at the end of the cycle are the text locked at the start (1 or 0) | higher is better | — |

**Change model (evolutionary model): change rules, their safeguards, proposals to the maintainer — structure**

| Id | Indicator | Direction | P0 |
|---|---|---|---|
| E-s1 | change rules written as data: triggers | higher is better | 0 |
| E-s2 | safeguards in force, of 6: bounds, floors, one change per cycle, revert rule, maintainer's key for fixed rules, budget | higher is better | 1 |

**Change model — functioning**

| Id | Indicator | Direction | P0 |
|---|---|---|---|
| E-f1 | changes computed from recorded outcomes and applied at the end of the cycle | higher is better | 0 |
| E-f2 | the expectation recorded with the last change was met in this cycle (1 or 0) | higher is better | — |
| E-f3 | alterations of fixed rules or regulated parameters outside the change step | lower is better | 0 |
| E-f4 | proposals recorded for the maintainer | descriptive | 6 |
| E-f5 | eligible proposals of the retrospective seat to change a regulated parameter | descriptive | — |

Rule for a cell: **positive** if at least one directed indicator improved and none worsened;
**negative** if at least one worsened and none improved; **mixed** if both; **unchanged** if
none moved; **not measurable** if no directed indicator has a value at both points.

The values of P0 come from [`REPORT-P0.md`](REPORT-P0.md). L-f4 of P0 was measured after the
fact on 21 hand-written faulty versions, so its comparison with P1 is loose. Two indicators
rest on the orchestrator's reading and are marked as such in the report: what counts as an
intervention (L-f2), and the contradictions counted in B-f4 and G-f4, which are
contradictions between the selected project and the fixed rules that no seat raised and that
the orchestrator finds after the selection.

What the evaluation does not say: "positive" means that the indicators moved in the
direction fixed here between two single runs. It is not evidence of a trend, of a cause or
of any ability (R18, §2).

**First start.** A first start of this plan at 14:35 was interrupted before any agent ran.
Its seven events, its two instructions and the result of its negative controls are kept in
`aborted-start/`. The run starts again from this amended plan with a new event log. Rules,
instruction parts and tooling are the same files, with the same hashes; `tooling/evaluate.py`
is added; the negative controls are run again.
