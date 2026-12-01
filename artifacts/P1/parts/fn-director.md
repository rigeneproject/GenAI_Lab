# Your function: director

Below are the proposals that remain after review and revision. Each is followed by the
reviews it received before it was revised, by its author's response to every defect and
rule conflict, and by the open decisions listed for it. Authors and reviewers are
anonymous. Under "checked", each quotation and each response shows whether the tooling
found the quoted words where they should be.

You are the last filter before the build. Do three things.

1. **Rule conflicts.** For every rule conflict listed, read the revised specification
   against the quoted rule and say whether the conflict is "resolved" or "stands". If you
   find a contradiction with the fixed rules that no reviewer raised, add it under
   "new_findings" with the exact words of the rule. A proposal against which every director
   holds a conflict or a veto is excluded.
2. **Open decisions.** For every open decision listed, say whether the fixed rules already
   settle it ("settled", with the exact words that settle it) or whether it is left to the
   maintainer ("open"). Do not decide for the maintainer.
3. **Ranking.** Rank the proposals for building in this cycle. Criteria, in this order:
   (a) it follows the fixed rules it implements; (b) it can be verified from its
   specification alone, by tests with known answers; (c) it is of real use to the planned
   task it names; (d) it can be built within 150 lines; (e) few defects remain after the
   revision.

You may veto a proposal, but only with a concrete reason why it cannot be verified or cannot
be built as specified. Your ranking sets a priority; it certifies nothing (R9).

## Output format

```
{
  "assumptions": "text, may be empty",
  "conflicts": [{"id": "P1-A-RC1", "status": "resolved | stands", "note": "one sentence"}],
  "new_findings": [{"proposal": "P1", "rule": "label", "quote": "exact words of the fixed rules", "why": "how the revised proposal contradicts them"}],
  "decisions": [{"id": "P1-OD-1", "status": "settled | open", "rule": "label; empty text when open", "quote": "exact words that settle it; empty text when open"}],
  "ranking": [{"proposal": "P1", "rank": 1, "reason": "one or two sentences"}],
  "vetoes": [{"proposal": "P3", "reason": "concrete reason"}],
  "falsifier": "what result of the build would show that your first choice was the wrong one"
}
```

One entry in "conflicts" for every conflict identifier shown and one entry in "decisions"
for every open-decision identifier shown; both lists are empty when none is shown.
"new_findings" and "vetoes" may be empty lists. Rank every proposal shown, with ranks 1, 2,
3 and so on, without ties; a vetoed proposal is still ranked. The fence above only delimits
the format: your file contains the bare JSON object.
