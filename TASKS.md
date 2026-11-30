# Task register

The work items of the open phase and of the next one; later phases are in
[`ROADMAP.md`](ROADMAP.md) and are detailed when the gate before them is passed. Code is
written only for a task listed here
([coding standards](docs/engineering/05-coding-standards.md) §1).

Status values: `todo`, `in progress`, `done`, `blocked`, `dropped`, and `waiting` for a gate
or a decision that awaits the maintainer. A task is not started while something it depends
on is not `done`. The structural tests check this file.

## Phase 0 — Foundation

| ID | Task | Depends on | Done when | Status |
|---|---|---|---|---|
| T0.1 | Propose the charter | — | `CHARTER.md` is the root commit on `main` | done |
| T0.2 | Create the repository scaffold | T0.1 | the layout of charter §7.1 exists and `uv sync --locked` succeeds | done |
| T0.3 | Write the scientific documentation | T0.1 | `docs/science/` covers evidence, hypotheses, method and experiment plan, with references | done |
| T0.4 | Write the engineering documentation | T0.1 | `docs/engineering/` covers architecture, record store, cycle protocol, security and budget, coding standards, and the decision records exist | done |
| T0.5 | Propose `PREREG-E0` | T0.3, T0.4 | `prereg/PREREG-E0.md` follows the charter's Appendix B as far as it applies and lists its open points | done |
| T0.6 | Write the roadmap and this register | T0.3, T0.4, T0.5 | `ROADMAP.md` and `TASKS.md` exist and are consistent with the charter | done |
| T0.7 | Add structural tests for the mechanical rules of the charter | T0.2, T0.3, T0.4, T0.5, T0.6 | ruff, black, mypy for Linux and Windows, and pytest pass; every check has a companion that fails on a violation | done |
| G0 | The maintainer adopts the charter | T0.2, T0.3, T0.4, T0.5, T0.6, T0.7 | ledger line with the confirmed values of charter §10; foundation branch merged into `main` | waiting |
| G1 | The maintainer approves `PREREG-E0` | G0 | its hash is in `prereg/LOCK` and in the ledger | waiting |

## Pilot P0 — one exploratory cycle, outside the sequence of gates

Requested by the maintainer on 2026-11-29. It admits nothing and replaces no gate (charter
R2, R27). Plan, report and artifacts: [`reports/PILOT-P0-PLAN.md`](reports/PILOT-P0-PLAN.md),
[`reports/REPORT-P0.md`](reports/REPORT-P0.md), [`artifacts/P0/`](artifacts/P0/README.md).

| ID | Task | Depends on | Done when | Status |
|---|---|---|---|---|
| T0.8 | Run pilot P0 and report | T0.7 | the plan is fixed before the run; the report lists every agent run, every deviation and the corrections proposed; the artifacts are stored and their event chain verifies | done |
| T0.9 | The maintainer decides on the corrections C1–C9 of `REPORT-P0` | T0.8 | a ledger line accepts, changes or rejects each correction | done |
| T0.10 | Apply the accepted corrections to the documents | T0.9 | the documents named in `REPORT-P0` §6 carry the accepted changes and the checks pass | done |

## Pilot P1 — two exploratory cycles under a rule module, outside the sequence of gates

Requested by the maintainer on 2026-11-29, with a rule module (fixed rules, regulated
parameters, change rules) and an evaluation of the state of four systems after every
development. It admits nothing and replaces no gate (charter R2, R27). Plan, report and
artifacts: [`reports/PILOT-P1-PLAN.md`](reports/PILOT-P1-PLAN.md),
[`reports/REPORT-P1.md`](reports/REPORT-P1.md), [`artifacts/P1/`](artifacts/P1/README.md).

| ID | Task | Depends on | Done when | Status |
|---|---|---|---|---|
| T0.11 | Run pilot P1 and report | T0.8 | the plan is fixed before the run; the report lists every agent run, every deviation, the state of the four systems after each cycle and the corrections proposed; the artifacts are stored and their event chain verifies | done |
| T0.12 | The maintainer decides on the corrections C10–C21 of `REPORT-P1` and on how the questions of its §10 are handled | T0.11 | a ledger line accepts, changes or rejects each correction; the questions are opened one by one (T0.18) | done |
| T0.13 | Apply the accepted corrections and the answers to the documents | T0.12 | the charter, the method, `PREREG-E0` and the cycle protocol carry the accepted changes and the checks pass | done |
| T0.14 | Record the external review of `REPORT-P1` and replay on the stored records the corrections it puts first | T0.11 | the review is stored as received; its statements are checked against the records; the replay uses no model and leaves `artifacts/P1` unchanged; a decision sheet for T0.12 lists every item ([`reports/REVIEW-P1.md`](reports/REVIEW-P1.md)) | done |
| T0.15 | Write the plan of pilot P2 | T0.13 | the plan carries the decisions of the sheet that concern the next pilot, with budget, controls and the reading of each outcome ([`reports/PILOT-P2-PLAN.md`](reports/PILOT-P2-PLAN.md)) | done |
| T0.16 | The maintainer starts pilot P2 and fixes its cap | T0.15 | a ledger line with the cap; the plan is fixed at that moment | waiting |
| T0.17 | Run pilot P2 and report | T0.16 | every negative control passes before the first agent; the report lists every agent run, the state of each cycle, every deviation and the state of the four systems | todo |
| T0.18 | The maintainer answers questions Q1 to Q10 and Q12 | T0.13 | each answer is in [`docs/science/05-open-questions.md`](docs/science/05-open-questions.md) and in the ledger, and the text concerned is amended | waiting |

## Review of the parallel laboratory — outside the sequence of gates

Requested by the maintainer on 2026-11-30: a reading of GenAI Lab_GPT, a laboratory with
the same purpose built by a builder of another provider, which in turn reviewed this
repository. It admits nothing and replaces no gate (charter R2, R27). Record, checks and
decision sheet: [`reports/REVIEW-GPT-LAB.md`](reports/REVIEW-GPT-LAB.md),
[`artifacts/GPT-LAB-review/`](artifacts/GPT-LAB-review/README.md).

| ID | Task | Depends on | Done when | Status |
|---|---|---|---|---|
| T0.19 | Record the reading of GenAI Lab_GPT and check on the records the review of this repository written there | T0.13 | the texts received are stored as received; every statement that can be checked is recomputed by a script that uses no model; a decision sheet lists every item | done |
| T0.20 | The maintainer decides on the items of the decision sheet | T0.19 | a ledger line records the decision | done |
| T0.21 | Apply the items to the documents and to the structural tests | T0.20 | the documents named in the sheet carry the items; the check of this register refuses a dependency cycle and has a companion test; nothing under `lab/`, `evals/`, `core/` or `candidates/` changes; the checks pass | done |

## Phase 1 — E0, harness soundness

No model is called and nothing is spent in this phase. Check and probe numbers refer to
[`PREREG-E0`](prereg/PREREG-E0.md) §4.

| ID | Task | Depends on | Done when | Status |
|---|---|---|---|---|
| T1.1 | Choose the sandbox mechanism on the maintainer's WSL2 | G1 | a mechanism passes P1–P13 in a prototype; the choice is a decision record | todo |
| T1.2 | Build the sandbox runner and the stub sandbox | T1.1 | every fixture submission gets its expected category; the stub has the same interface | todo |
| T1.3 | Build the verifier and the task loader | T1.2 | the process model of ADR-0002 is in place; V1–V3 pass on the calibration material | todo |
| T1.4 | Write the in-house fixtures and shared submissions | G1 | twelve tasks with reference and wrong solutions; null, limit and probe submissions | todo |
| T1.5 | Build the budget meter, the member interface and the stub member | G1 | V8 passes | todo |
| T1.6 | Build the statistics module | G1 | V9 passes | todo |
| T1.7 | Load the calibration instrument | T1.3 | licence confirmed; eligible tasks converted and counted; calibration part runs | todo |
| T1.8 | Build the runner and the artifact writer | T1.3, T1.5 | V10 passes on the calibration material | todo |
| T1.9 | Acceptance run and `REPORT-E0` | T1.2, T1.3, T1.4, T1.5, T1.6, T1.7, T1.8 | two independent executions; report with every attempt | todo |
| T1.10 | Independent review of E0 | T1.9 | review note with the reviewer's probes (V7) and the charter's Appendix C | todo |
| G2 | The maintainer records the decision on E0 | T1.10 | ledger line | waiting |

## Phase 2 — E1, baselines (outline)

Detailed when G2 is passed. In order: choice of members and admission suite with the
maintainer; `PREREG-E1` with price table, budget and cap; member adapters; baselines A, B
and C with the selection rule; calibration; held-out run; report; review; decision.
