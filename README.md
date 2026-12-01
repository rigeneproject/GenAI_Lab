# genai-lab

A preregistered, ablation-gated study of one question:

> At equal budget, does a heterogeneous collective of language-model agents produce more
> verified results than its best single member, and than the same members working without
> interaction? If it does, can its coordination structure be adapted from verified outcomes
> so that the advantage grows over time?

The repository starts empty. A protocol element enters `core/` only after a preregistered
experiment on an external benchmark shows that it improves verified results at equal
budget. Every answer is acceptable, including "no".

## Read first

1. [`CHARTER.md`](CHARTER.md): purpose, binding rules R1–R28, scientific and engineering plan.
2. [`LEDGER.md`](LEDGER.md): every experiment and decision, append-only.
3. [`TASKS.md`](TASKS.md): the task register. [`ROADMAP.md`](ROADMAP.md): phases and gates.
4. The open preregistration in `prereg/`, if any.

If a requested task conflicts with a rule of the charter, stop and report the conflict.

## Status

- Charter 1.0-rc2 **proposed**, awaiting adoption by the maintainer (gate G0). It differs
  from 1.0-rc1 by §11, the architecture of the rule module.
- [`PREREG-E0`](prereg/PREREG-E0.md) **proposed**, awaiting approval (gate G1).
- No element admitted. No experiment run. Nothing spent.
- Exploratory pilot P0 run on 2026-11-29, outside the laboratory's code and outside the
  sequence of gates: one cycle with 14 agent runs in the builder's cloud session. It admits
  nothing. Its [report](reports/REPORT-P0.md) proposes nine corrections to the documents,
  which await the maintainer.
- Exploratory pilot P1 run on 2026-11-29, also outside the code and the gates: two cycles
  with 24 agent runs, governed by a rule module of fixed rules, regulated parameters and
  change rules. It admits nothing. By the criteria of its plan the fixed rules, the
  regulated parameters and the change rules acted, and the run as a whole did not meet the
  criterion for "runs". Its [report](reports/REPORT-P1.md) proposes twelve more corrections
  and lists the questions that its two builds left open for the maintainer.
- A first reading of that report by someone other than its author is on record, checked
  against the records, with a [decision sheet](reports/REVIEW-P1.md). On 2026-11-29 the
  maintainer adopted its eighteen items, and the documents now carry them.
- Pilot P2 is [planned](reports/PILOT-P2-PLAN.md) and not started: the maintainer starts it
  and fixes its cap. Ten [questions](docs/science/05-open-questions.md) on the fixed texts
  wait for his answers.
- On 2026-11-30 the orchestrator read the parallel laboratory GenAI Lab_GPT, and the builder
  of that laboratory reviewed this repository. Both readings are on
  [record](reports/REVIEW-GPT-LAB.md), with a script that recomputes their statements. All
  six statements about this repository match its records. On the maintainer's instruction
  twelve items were carried here: one into the structural tests, ten into documents, and
  one as an eleventh question, Q12. No code of that laboratory was copied (R1).
- No harness, runtime or protocol code yet (R1): the four packages of the layout are empty.
- On 2026-12-01 the mathematical form of the laboratory (version 1 of the document in
  `docs/`) was written as a tested package, `genai_lab/`, outside the four packages and
  outside the sequence of gates: closed forms, the terms of the cycle operator, the
  self-evolution of the formula and the first apparatus. Its tests recompute every worked
  example of the document. It calls no model and admits nothing.

## Documentation

| Document | Content |
|---|---|
| [Founding note](docs/founding-note.md) | the note that opened the project, verbatim |
| [Rationale and evidence](docs/science/01-rationale-and-evidence.md) | what existing systems show, what goes wrong, design principles |
| [Hypotheses](docs/science/02-hypotheses.md) | H1–H5, what falsifies each, candidate elements |
| [Method](docs/science/03-method.md) | budget accounting, arms, splits, statistics, cost model, threats to validity |
| [Experiment plan](docs/science/04-experiment-plan.md) | design notes for E0–E7 |
| [Open questions](docs/science/05-open-questions.md) | places where the fixed texts do not say what the code must do, one decision each |
| [References](docs/science/references.md) | sources and what each is used for |
| [Architecture](docs/engineering/01-architecture.md) | components, trust boundaries, interfaces, build order |
| [Record store](docs/engineering/02-record-store.md) | the shared record: schema, states, views, event log |
| [Cycle protocol](docs/engineering/03-cycle-protocol.md) | the minimal protocol: seats, phases, selection, null versions |
| [Security and budget](docs/engineering/04-security-and-budget.md) | threat model, sandbox requirements, keys, spending controls |
| [Coding standards](docs/engineering/05-coding-standards.md) | when and how code is written, tested and committed |
| [Laboratory cycle and rule module](docs/engineering/06-laboratory-cycle.md) | the procedure of the pilots: seats, phases, gates, budget, verification, change step |
| [Decision records](docs/engineering/decisions/README.md) | design decisions with their reasons |
| [Mathematical specification](docs/SPEC.md) | the laboratory as a stochastic dynamical system on three time scales: state, criterion, cycle operator, theorems, tests T1–T9, self-evolution, apparatuses |
| [History of the formulas](docs/HISTORY.md) | the seven formulas of runs M0–M7, their outcomes and what each one taught |
| [Mathematical form](docs/mathematical-form/README.md) | the package `genai_lab/`, its use and its roadmap |

## Layout

| Path | Content |
|---|---|
| `lab/` | shared runtime: member interface and adapters, budget meter, record store |
| `evals/` | verifier harness, sandbox runner, task loaders, statistics, baselines |
| `core/` | admitted protocol elements only (empty at start) |
| `candidates/` | one directory per element under test |
| `prereg/` | preregistrations, hash-locked on approval |
| `reports/` | experiment reports and review notes |
| `artifacts/` | result JSON and transcripts with the metadata of R23 |
| `genai_lab/` | the laboratory in mathematical form: closed forms and operators, standard library only; outside the layout of charter §7.1 |
| `tests/` | unit, regression and structural tests |

## Development

Python 3.12 and [uv](https://docs.astral.sh/uv/).

```
uv sync --locked
uv run ruff check .
uv run black --check .
uv run mypy --platform linux
uv run mypy --platform win32
uv run pytest
```

These are the checks of rule R22. The CI workflow that runs them on Ubuntu and Windows is
kept as a template in [`docs/engineering/ci/`](docs/engineering/ci/github-workflow.yml);
the maintainer installs it as `.github/workflows/ci.yml` when the remote repository is
created.

Anything that runs the sandbox runs on Linux (WSL2 on the maintainer's notebook). On
Windows the harness runs with a stub sandbox and a stub member.

On Windows, keep the repository at a short path. Under a long parent directory the files
of this repository exceed the 260-character limit of many Windows tools.
