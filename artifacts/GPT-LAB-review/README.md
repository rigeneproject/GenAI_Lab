# GPT-LAB-review — Two readings between this repository and GenAI Lab_GPT, with their checks

Record of both readings, with the checks and a decision sheet:
[`reports/REVIEW-GPT-LAB.md`](../../reports/REVIEW-GPT-LAB.md).

Nothing here is a decision and nothing here changes a rule. A review recommends; the
maintainer decides (charter R27).

## Content

| Path | Content |
|---|---|
| `review-of-this-repository.md` | the review of this repository at `5cbfbf3` written by the builder of GenAI Lab_GPT, byte for byte, in Italian: `reports/2026-11-30-revisione-fable.md` of that repository at its commit `710098f` |
| `evaluation-of-the-orchestrators-review.md` | that builder's evaluation of the orchestrator's findings on GenAI Lab_GPT, byte for byte, in Italian: `reports/2026-11-30-valutazione-revisione-gpt.md` at its commit `a61868e` |
| `checks.py` | part A recomputes, from the stored files of this repository, what the first text states about them; part B recomputes the orchestrator's findings on a checkout of GenAI Lab_GPT |
| `checks-output.json` | its output with both parts, made on Linux with Python 3.12 |
| `SHA256SUMS` | SHA-256 of every other file of this directory, this README included |

## Running the checks

From the repository root, with Python 3.12:

```
python artifacts/GPT-LAB-review/checks.py
python artifacts/GPT-LAB-review/checks.py --gpt <checkout at 894740e> --evidence <its evidence/cloud-qwen/000001>
```

The first line runs part A alone. The script writes nothing into either repository; part B
works on a temporary copy of the checkout. No model takes part and no network is used.

Part A imports the frozen module of cycle 2 of pilot P1, which a member of that pilot
wrote, and part B runs the code of the other repository: use both only in a disposable
environment.

## Reading notes

- **The reviewed commits.** The review read this repository at `5cbfbf3`. Check A5 reads
  the register checker of that commit through `git show`, because the checker was corrected
  afterwards (item G1 of the decision sheet). The orchestrator read GenAI Lab_GPT at
  `894740e`; a checkout of it is `git archive 894740e` of that repository.
- **The first text was first seen at another commit.** The orchestrator read it at commit
  `86086fb` of that repository. Its history was then rewritten, and the same bytes are now
  at `710098f`.
- **A4 is a reading of the source.** It gives the lines at which the tooling of P1 saves
  its counter, writes a record and appends the event, and says whether its check loops over
  the records and over the events. The tooling was not run.
- **B11 needs a dossier that is not in git.** The dossier of the first experiment of
  GenAI Lab_GPT with a real model was read from the maintainer's disk. Without `--evidence`
  the entry is absent.
- **Not rerun.** The frozen test suites of P1, whose counts the first text reports, and the
  event chain of P1.
