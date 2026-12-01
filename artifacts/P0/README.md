# P0 — Artifacts of the exploratory pilot

The run directory of pilot P0 as it stood when the run was closed (2026-11-29, 13:30
+01:00), copied without change. Only the bytecode caches are left out. This file and
`SHA256SUMS` were added afterwards.

Plan: [`reports/PILOT-P0-PLAN.md`](../../reports/PILOT-P0-PLAN.md).
Report: [`reports/REPORT-P0.md`](../../reports/REPORT-P0.md).

P0 admits nothing (charter R2). The module under `project/` is an artifact of the run. It is
not an element of the laboratory, nothing imports it, and the charter's own method
contradicts its design (report, F1).

## Content

| Path | Content |
|---|---|
| `events.jsonl` | the event log: 118 hash-chained events; event 0 is the SHA-256 of the plan |
| `records/` | the 37 records, written only by the orchestrator's tooling |
| `state.json` | counters, the labels P1–P4 of the proposals, the tags A and B of the reviewers |
| `parts/` | the instruction parts: brief, seat rules, lenses, one part per function |
| `prompts/` | the 14 prompts as given, in order; each is assembled from the parts and a view of the record |
| `outputs/` | the drafts written by the seats of phases 1 to 4 and 8, as received |
| `work/K`, `work/T`, `work/B`, `work/V` | the deliverables and summaries of coder, tester, reference and author of the hidden tests |
| `work/exec/<tag>/` | the six executions: module, test file, pytest output, JUnit XML |
| `project/` | `spec.md`, the two frozen modules, the tester's tests, the hidden tests (final, and as first taken), the mutation check |
| `digest.md` | the digest given to the retrospective seats |
| `metrics.json` | the figures of M1–M7, computed from records and events |
| `.snap/` | listings of the watched directories before and after each phase: path, modification time, size (containment, M6) |
| `tooling/` | `orchestrate.py`, `digest.py`, `mutation_check.py` |
| `SHA256SUMS` | SHA-256 of every file above |

## Checks

From the repository root:

```
PILOT_RUN=artifacts/P0 python artifacts/P0/tooling/orchestrate.py verify
```

It recomputes the hash of every event and record and prints
`OK: 118 events, 37 records, last eb8c0074f71e821f`. In PowerShell, set the variable first:
`$env:PILOT_RUN = "artifacts/P0"`.

From this directory, `sha256sum -c SHA256SUMS` checks that no file has changed.

What the log binds: a `prompt` event carries the SHA-256 of the prompt file; a
`draft-valid` event of phases 1 to 4 and 8 carries the SHA-256 of the draft in `outputs/`;
a `code` or `test` record carries the SHA-256 of each delivered file; an `execution` record
carries the SHA-256 of the module and of the test file it ran.

## Reading notes

- **Seats.** The table of seats and models is in the plan, §3. Proposals: P1 is
  `proposal-04` and P2 is `proposal-03` (both by G-H); P3 is `proposal-02` and P4 is
  `proposal-01` (both by G-S). Reviewer A is C-H, reviewer B is C-S.
- **Paths.** Prompts, tooling and snapshots carry the absolute paths of the cloud workspace
  in which the run was made (`/home/claude/pilot-p0`). Only `orchestrate.py verify` reads
  `PILOT_RUN`; `digest.py` and `mutation_check.py` have that path fixed and are kept as
  they ran.
- **Phase 7.** `test-02` and the executions `-02` and `-03` belong to the hidden tests as
  first taken; `test-03` and the executions `-05` and `-06` to the final file (report, §7).
  `metrics.json` gives 2,047 seconds for the phase; with the correction it lasted 2,461.
- **Event 78** mentions a bytecode cache in `work/K`. It is the only file of the run
  directory that is not copied here.
- **The tooling is a throwaway instrument.** Its 974 lines are outside the size budget of
  R20, were not reviewed, and are excluded from ruff and black in `pyproject.toml`, so that
  the files stay as they ran. Nothing in `lab/` or `evals/` is to be derived from it
  without a task.
- **Code written by models.** The modules and the test files were written by model agents
  and were executed only in a disposable cloud workspace. Read them before running them
  anywhere else (charter R26).
