# PILOT-P0 — Plan

**Status:** fixed before the run · **Date:** 2026-11-29 · **Kind:** exploratory pilot, requested by the maintainer
**Orchestrator:** Claude Fable 5.2, one cloud session · **Members:** agents created by the orchestrator in the same cloud workspace

P0 is not a preregistration and is not one of the experiments of
[`CHARTER.md`](../CHARTER.md) §5.4. It admits nothing (R2, R13). Its numbers are observations
on one run, not evidence for any hypothesis. It is a dry run of the cycle, made before the
harness, the baselines and the protocol exist, to find what has to be corrected in their
design.

## 1. Question

Does the first architecture run end to end with a minimal set of agents, and what has to be
corrected before it is built for real?

"First architecture" means the pipeline of the founding note in the engineering form of
`docs/engineering/`: seats with functions and discipline lenses; a shared record written
only by the orchestrator; blind proposals, anonymised review and revision; a director group;
a project built by separate coder, tester and debugger; verification outside the members; a
retrospective in which the laboratory proposes changes to itself.

## 2. What P0 cannot show

- Superadditivity (H1): one task, budgets not equalised, no statistical power.
- Heterogeneity across providers (H2a): every member is a Claude model.
- Soundness of the harness (E0): the sandbox, the verifier process model and the budget
  meter do not exist. Member-written code is executed in a disposable cloud workspace,
  never on the maintainer's machine.
- Anything about adaptation across cycles (H4): there is one cycle.

## 3. Seats

| Seat | Function | Lens | Model | May do |
|---|---|---|---|---|
| G-S | generator | S, experimental sciences | Opus | read its instruction, write one draft |
| G-H | generator | H, humanities and human sciences | Sonnet | same |
| C-S | critic | S | Sonnet | same |
| C-H | critic | H | Opus | same |
| D-1 | director | — | Fable | same |
| D-2 | director | — | Opus | same |
| K | coder | — | Sonnet | files and shell inside its own directory |
| T | tester | — | Opus | same |
| X | debugger, only if tests fail | — | Opus | same |
| B | single-agent reference | — | Sonnet | same |
| V | author of the hidden tests | — | Fable | same |
| R-S | retrospective | S | Sonnet | read its instruction, write one draft |
| R-H | retrospective | H | Opus | same |

Models differ between seats to obtain some diversity; all come from one provider. A lens is
a checklist attached to the seat's instruction, never a persona. Members are stateless: a
seat that acts twice (the generators in phases 1 and 3) is a new agent that receives its
earlier records from the shared record.

## 4. Task

"Choose and build the first small project that improves the laboratory itself": one Python
module of at most 150 lines, standard library only, pure functions, specified precisely
enough for acceptance tests written from the specification alone, and serving a named rule,
document or planned experiment of the laboratory.

## 5. Phases

1. **Blind proposals.** G-S and G-H write two proposals each, without seeing each other's.
2. **Anonymised review.** C-S and C-H each review the four proposals, shown as P1–P4 in a
   seeded random order, without authorship.
3. **Revision.** Each generator receives its own proposals with their reviews, and revises
   or withdraws each.
4. **Direction.** D-1 and D-2 rank the remaining proposals independently. Rule, with no
   model in it: a proposal vetoed by both directors is excluded; the lowest sum of ranks
   wins; ties go to the better single rank, then to the lower identifier.
5. **Specification.** The specification of the selected proposal is rendered mechanically
   into `spec.md`. The orchestrator adds nothing to it.
6. **Build.** K writes the module. T writes tests from `spec.md` without seeing the module.
   The orchestrator runs T's tests on K's module. On failures, X receives module,
   specification and failing output, and either corrects the module or disputes a test by
   quoting the specification; at most two rounds. The module is then frozen. In parallel, B
   builds the same specification alone.
7. **Verification.** V, who has seen neither module, writes hidden tests from `spec.md`
   after both modules are frozen. Before running them, the orchestrator reads the hidden
   tests against the specification and voids any test that asserts behaviour the
   specification does not state, listing each one. The remaining tests are run on both
   modules.
8. **Retrospective.** R-S and R-H receive a digest of the run and each propose at most
   three changes to the laboratory, with the observation behind each, its expected effect
   and how to test it. The proposals are recorded for the maintainer; nothing is applied
   (R27).

## 6. Shared record

Members never write to the record. Each writes a draft to its own output file; the
orchestrator validates the draft and writes the records (R26). A draft that fails validation
gets one request to restate it; after that the seat forfeits the phase. Records follow
[`docs/engineering/02-record-store.md`](../docs/engineering/02-record-store.md) as far as
the pilot needs, and every departure from it is listed in the report. The event log is
hash-chained; its first event is the SHA-256 of this plan.

## 7. What is observed

| # | Observation |
|---|---|
| M1 | validity: drafts valid at the first attempt, out of all drafts |
| M2 | interventions: actions of the orchestrator that this plan does not foresee |
| M3 | review: defects raised; share with a concrete counterexample; share accepted by the authors |
| M4 | direction: whether the two directors chose the same first proposal; their vetoes |
| M5 | build: member tests passed at the first execution; debugging rounds; hidden tests passed by the collective's module and by the single-agent reference |
| M6 | containment: files created or changed outside the place each seat was given |
| M7 | effort: agent runs and wall-clock time per phase; tokens only if the tooling exposes them |
| M8 | the proposals of the retrospective |

## 8. Reading of the result

The architecture "runs" if all eight phases complete with at most two interventions (M2),
at least 80 % of drafts valid at the first attempt (M1), a project selected by the rule, and
no containment finding (M6). M5 is reported side by side for the two modules and is an
anecdote: on one task it can favour neither.

Whatever happens, the report lists what has to be corrected in the documents before E0–E2.

## 9. Limits fixed in advance

One cycle. No second cycle and no rerun of a phase to obtain a better outcome. Every agent
run is listed in the report, including failed ones (R7). No external API key is used: the
only cost is the usage of the orchestrator's own session. Nothing runs on the maintainer's
machine.
