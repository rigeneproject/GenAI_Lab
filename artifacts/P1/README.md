# P1 — Artifacts of the exploratory pilot

The run directory of pilot P1 as it stood when the run was closed (2026-11-29, 17:39
+01:00), copied without change. Only the bytecode caches are left out. This file and
`SHA256SUMS` were added afterwards.

Plan: [`reports/PILOT-P1-PLAN.md`](../../reports/PILOT-P1-PLAN.md).
Report: [`reports/REPORT-P1.md`](../../reports/REPORT-P1.md).

P1 admits nothing (charter R2). The two modules under `project/` are artifacts of the run.
They are not elements of the laboratory and nothing imports them. `paired_bootstrap.py`
still fails one test of the tester seat, which no seat settled (report, §9).

## Content

| Path | Content |
|---|---|
| `events.jsonl` | the event log: 208 hash-chained events; event 0 is the SHA-256 of the plan |
| `records/` | the 55 records, written only by the orchestrator's tooling |
| `state.json` | counters, the labels of the proposals and the tags of the reviewers in each cycle, the hashes of the rule files, the open decisions, what was selected and built |
| `rules/` | the rule module: `fixed-rules.md` (the governing text as delivered to the deliberating seats), `fixed-rules-build.md` (as delivered to the build seats), `run-rules.md`, `sections.json` (source file, lines and hashes of every copied section), `enforcement.json`, `change-rules.json`, `regulation-c1.json` to `-c3.json`, `objectives-c1.json` and `-c2.json` |
| `parts/` | the instruction parts: brief, seat rules, lenses, one part per function |
| `prompts/` | the 24 instructions as given, in order |
| `outputs/c1`, `outputs/c2` | the drafts written by the seats of phases 1 to 4 and 8, as received |
| `work/c<n>/<seat>.<phase>.a<k>/` | deliverables and summaries of coder, tester and author of the hidden tests; `K.coder.a1` of cycle 2 is the module that the gate refused |
| `work/c<n>/exec/<tag>/` | the six executions: module, test file, pytest output, JUnit XML |
| `work/c<n>/mutation/` | the files of the last mutant that was run; each mutant overwrote the one before |
| `project/c<n>/` | `spec.md`, the frozen module, the tester's tests, the hidden tests, `mutation.json`; for cycle 2 also `mutation-first.json` |
| `project/measures-c<n>.json`, `project/evaluation.json` | the measures of each cycle and the state of the four systems (plan, §14) |
| `digest-c1.md`, `digest-c2.md` | the digest given to the retrospective seat of cycle 1; that of cycle 2 was produced for the report and given to no seat |
| `probes/` | the negative controls run before the start: the synthetic drafts and the output, 47 of 47 |
| `aborted-start/` | the first start of 14:35, interrupted before any agent ran: events, state, two instructions, controls |
| `request.txt` | the maintainer's request, with the three narrated simulations |
| `.snap/` | listings of the watched directories before and after each phase: path, modification time, size (containment, M6) |
| `tooling/` | `lab.py`, `probes.py`, `build_rules.py`, `evaluate.py`, `authorised_prompt.py` |
| `SHA256SUMS` | SHA-256 of every other file of this directory, this README included |

## Checks

From the repository root:

```
PILOT_RUN=artifacts/P1 python artifacts/P1/tooling/lab.py verify
```

It recomputes the hash of every event and record and prints
`OK: 208 events, 55 records, last 7f589845bb727373`. In PowerShell, set the variable first:
`$env:PILOT_RUN = "artifacts/P1"`. The other commands of the tooling append events or write
files: they are not for use on this copy.

From this directory, `sha256sum -c SHA256SUMS` checks that no file has changed.

What the log binds: event 1 carries the SHA-256 of each of the six rule files, and a
`regulation` event that of the regulation file it introduces; a `prompt` event carries the
SHA-256 of the instruction file and the version of the rule text it contains; a
`draft-valid` event of phases 1 to 4 and 8 carries the SHA-256 of the draft in `outputs/`;
a `code` or `test` record carries the SHA-256 of each delivered file; an `execution` record
carries the SHA-256 of the module and of the test file it ran; a `mutation` event carries
the hash of its result.

## Reading notes

- **Seats.** The table of seats and models is in the plan, §4. Cycle 1: P1 is
  `proposal-04` (G-S, task T1.5), P2 is `proposal-01` (G-H, T1.6), P3 is `proposal-03`
  (G-S, T1.6), P4 is `proposal-02` (G-H, T1.9); reviewer A is C-S and reviewer B is C-H.
  Cycle 2: P1 to P4 are `proposal-01` to `-04` (G-S on T1.6 and T1.8, then G-H on T1.6 and
  T1.8); reviewer A is C-H and reviewer B is C-S.
- **Void and corrected results.** Execution `member-r0` of cycle 2 ran on the module that
  the gate had refused and is void. `project/c2/mutation-first.json` is the first mutation
  count of cycle 2, in which every mutant counted as rejected by the tester's file because
  one of its tests already failed on the real module; `mutation.json` is the corrected
  count. Execution `member-baseline-for-mutants` is the tester's file with that one test
  left out, made for the count only. Event 206 corrects the description of mutant M28
  given at event 198.
- **Deviations.** `tooling/authorised_prompt.py` assembled the four instructions that
  RUN-11 would have refused: those of seats V and R in cycle 1, of K (restatement) and V in
  cycle 2. The events of kind `maintainer`, `deviation` and `intervention` say why.
- **A cycle that was not run.** `rules/regulation-c3.json` and `objectives-c2.json` are the
  output of the change step after cycle 2. The run had two cycles.
- **Sources of the fixed rules.** `rules/sections.json` records the SHA-256 of each source
  document as it was at the run (repository commit `0e69856`). `docs/science/03-method.md`
  was amended afterwards, in its §9 only; the sections copied into the fixed rules are
  unchanged.
- **Paths.** Instructions, tooling and listings carry the absolute paths of the cloud
  workspace in which the run was made (`/home/claude/pilot-p1`). `lab.py` reads `PILOT_RUN`
  for the run directory and `PILOT_PY` for the interpreter that runs the tests.
