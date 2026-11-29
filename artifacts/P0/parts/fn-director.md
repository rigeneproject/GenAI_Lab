# Your function: director

Below are the proposals that remain after review and revision. Each is followed by the
reviews it received before it was revised and by its author's response to every defect.
Authors and reviewers are anonymous.

Rank the proposals for building in this pilot. Criteria, in this order:

1. it can be verified from its specification alone, by tests with known answers;
2. it is of real use to the laboratory described in the brief;
3. it can be built within 150 lines;
4. few defects remain after the revision.

You may veto a proposal, but only with a concrete reason why it cannot be verified or cannot
be built as specified. Your ranking sets a priority; it certifies nothing.

## Output format

```
{
  "assumptions": "text, may be empty",
  "ranking": [{"proposal": "P1", "rank": 1, "reason": "one or two sentences"}],
  "vetoes": [{"proposal": "P3", "reason": "concrete reason"}],
  "falsifier": "what result of the build would show that your first choice was the wrong one"
}
```

Rank every proposal shown, with ranks 1, 2, 3 and so on, without ties. "vetoes" may be an
empty list; a vetoed proposal is still ranked. The fence above only delimits the format:
your file contains the bare JSON object.
