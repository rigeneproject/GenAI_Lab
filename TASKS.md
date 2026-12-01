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

## Numerical runs of the mathematical model — outside the sequence of gates

Requested by the maintainer on 2026-11-30: a numerical run of the mathematical model that he
keeps in `docs/Architettura matematica del GenAI Lab.txt`, then a second version of that
model with the corrections the first run suggests, run against the first on the same tasks,
then a third against the second, with a review of the other formulations of the same
specification that he added to that text.
The runs call no model and spend nothing. They admit nothing and replace no gate (charter
R2, R27), and their synthetic tasks are never admission evidence (R13). The code is a script
stored with its output in a run directory; nothing under `lab/`, `evals/`, `core/` or
`candidates/` changes (R1). Records: [`artifacts/M0/README.md`](artifacts/M0/README.md),
[`artifacts/M1/README.md`](artifacts/M1/README.md),
[`artifacts/M2/README.md`](artifacts/M2/README.md),
[`artifacts/M3/README.md`](artifacts/M3/README.md),
[`artifacts/M4/README.md`](artifacts/M4/README.md),
[`artifacts/M5/README.md`](artifacts/M5/README.md),
[`artifacts/M6/README.md`](artifacts/M6/README.md),
[`artifacts/M7/README.md`](artifacts/M7/README.md),
[`artifacts/M8/README.md`](artifacts/M8/README.md),
[`Organismic_AI_ILF/M9/README.md`](Organismic_AI_ILF/M9/README.md).

| ID | Task | Depends on | Done when | Status |
|---|---|---|---|---|
| T0.22 | Write and run M0, a numerical run of version 1 of the mathematical model | — | the script and its output are stored; a closed-form check passes; the result is the same on two versions of Python | done |
| T0.23 | Write version 2 of the model and run it as M1 against M0 on the same tasks | T0.22 | the expectations are written before the first run; the arms of M0 inside M1 reproduce the stored result of M0 value for value; the script and its output are stored | done |
| T0.24 | Record M0 and M1 in this register and in the ledger | T0.22, T0.23 | each run directory has a README and its `SHA256SUMS`; the ledger has a line for each run; the structural checks pass | done |
| T0.25 | Write version 3 of the model and run it as M2 against M1 and M0 on the same tasks | T0.23 | the expectations are written before the first run; the arms of M0 and M1 inside M2 reproduce their stored results value for value; the script and its output are stored; the result is the same on two versions of Python | done |
| T0.26 | Review the other formulations collected in `docs/` and check what their scripts compute | — | the two scripts are run as they are and with what they should respond to taken away; the script that does it and its output are stored | done |
| T0.27 | Check the request table of M2 with requests bought for it (post-hoc, R8) | T0.25 | its expectations are written before its run; version 3 inside it reproduces the stored long run value for value | done |
| T0.28 | Record M2 in this register and in the ledger | T0.25, T0.26, T0.27 | the run directory has a README and its `SHA256SUMS`; the ledger has a line; the structural checks pass | done |
| T0.29 | Write version 4 of the model (an answer may be withheld) and run it as M3 against M2 on the same tasks | T0.25 | the expectations are written before the first run; the arms of M2 inside M3 reproduce its stored result value for value; the script, its output, a README and its `SHA256SUMS` are stored; the ledger has a line | done |
| T0.30 | Write version 5 of the model (verify, deliver or withhold) and run it as M4 against M3 on the same tasks | T0.29 | the expectations are written before the first run; the arms of M3 inside M4 reproduce its stored result value for value; the script, its output, a README and its `SHA256SUMS` are stored; the ledger has a line | done |
| T0.31 | Compute a first apparatus in closed form as M5: fixed against chosen measurements on the same hidden faults and at equal budget | — | the expectations are written before the first run; every figure is an exact sum; a simulation agrees with it; the script, its output, a README and its `SHA256SUMS` are stored; the ledger has a line | done |
| T0.32 | Write version 6 of the model (the choice of an observation inside the cycle: reviews as readings, the verifier as a reference) and run it as M6 against M4 on the same tasks | T0.30, T0.31 | the expectations are written before the first run; the arms of M4 inside M6 reproduce its stored result value for value; the script, its output, a README and its `SHA256SUMS` are stored; the ledger has a line | done |
| T0.33 | Write version 7 of the model (the value of a record learned from its use) and run it as M7 against M6 on the same tasks | T0.32 | the expectations are written before the first run; the arms of M6 inside M7 reproduce its stored result value for value; the script, its output, a README and its `SHA256SUMS` are stored; the ledger has a line | done |
| T0.34 | Put the documents of `docs/industrypqb_paradigm6/` (Industry P–Q–B, Paradigm 6.0) to the mathematical mode and compute, as M8, the comparisons they call for | — | the expectations are written before the first run; the script, its output, a README and its `SHA256SUMS` are stored; the result is the same on two versions of Python; the ledger has a line | done |
| T0.35 | Put the documents of `Organismic_AI_ILF/ILF/` and `Organismic_AI_ILF/Organismic_AI/` (until 2026-12-01 in `docs/`) to the mathematical mode and compute, as M9, the comparisons they call for | — | the expectations are written before the first run; the script, its output, a README and its `SHA256SUMS` are stored; the result is the same on two versions of Python; the ledger has a line | done |
| T0.36 | Write the mathematical form of the laboratory (version 1 of `docs/Architettura matematica del GenAI Lab.txt`) as a tested package, `genai_lab/`, with its specification and the history of the formulas | T0.22 | every worked example of the document is recomputed by a test; the apparatus reproduces the figures of M5; ruff, black, mypy and pytest pass; the ledger has a line | done |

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
