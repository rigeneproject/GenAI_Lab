# P1-review — An external review of REPORT-P1 and a replay on the records of P1

Record of the review, with the checks and a decision sheet:
[`reports/REVIEW-P1.md`](../../reports/REVIEW-P1.md).
Subject of the review: [`reports/REPORT-P1.md`](../../reports/REPORT-P1.md).
Run that is replayed: [`artifacts/P1/`](../P1/README.md).

Nothing here is a decision and nothing here changes a rule. The review recommends; the
maintainer decides (charter R27).

## Content

| Path | Content |
|---|---|
| `review.txt` | the review as the maintainer forwarded it on 2026-11-29 at 20:47, byte for byte, in Italian; its author is not named in the text |
| `replay.py` | recomputes, from the stored run alone, the figures that the review quotes and what the corrections C10, C11, C12, C13, C16 and C17 would have computed on the records of P1 |
| `replay-output.txt` | its output on `artifacts/P1`, made in the cloud workspace with `--run-module` |
| `replay.json` | the same results as data |
| `SHA256SUMS` | SHA-256 of every other file of this directory, this README included |

## Running the replay

From the repository root, with Python 3.12:

```
python artifacts/P1-review/replay.py artifacts/P1
```

The script reads the run directory, writes nothing into it and imports nothing from it; no
model takes part. Its output equals `replay-output.txt` except for the threshold tests at
the end of part F, which need `--run-module`. That option executes the frozen module of
cycle 2, which a member of the pilot wrote, on four inputs: use it only in a disposable
environment. `--json FILE` also writes the results as data.

## Reading notes

- **A replay holds every recorded cost fixed.** It says what a rule would have computed at
  the points where the run stood. It does not say what the seats would have done.
- **Bounds.** The budgets of 1,150,000 tokens per cycle and 2,300,000 for the run are those
  of RUN-11, and the script checks them against `rules/run-rules.md` of the run. The reserve
  of 100,000 tokens for one seat and the 80 % rule for the retrospective seat are those of
  the plan.
- **The debugger never ran in P1.** Wherever a debugging round is reserved, its cost is an
  assumption: the mean, or the maximum, of the build seats.
- **Part D.** Which measure a proposal of the retrospective seat addresses is a reading of
  the proposal's own text, written in the script as a table; the form of P1 has no field
  for it.
- **Part E.** "Issued beyond RUN-11 as written" is recomputed for all 24 instructions from
  the tokens recorded before each of them. It finds the four instructions that the README of
  the run lists.
