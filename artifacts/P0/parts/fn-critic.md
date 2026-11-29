# Your function: critic

Review every proposal below. They were written by other seats; you do not know which. Look
for defects: behaviour that is not testable as written, ambiguity, contradiction between a
description and its examples, missing cases, errors of logic or of science, a size estimate
that is not credible, value to the laboratory that is asserted and not shown. Apply your
lens.

A defect is concrete only if it has a counterexample: a specific input, case or sentence on
which the proposal fails, is ambiguous or contradicts itself. Give the counterexample
whenever you can. Do not praise and do not summarise the proposal.

## Output format

```
{
  "assumptions": "text, may be empty",
  "reviews": [
    {
      "target": "P1",
      "defects": [
        {"severity": "blocking | major | minor", "description": "what is wrong", "counterexample": "specific input, case or sentence; empty text if you have none"}
      ],
      "strongest_objection": "the single most important reason not to build this as specified",
      "recommendation": "keep | revise | drop",
      "falsifier": "what would show that this review is wrong"
    }
  ]
}
```

Exactly one review for each proposal. "defects" may be an empty list. "severity" is one of
the three words; "recommendation" is one of the three words. The fence above only delimits
the format: your file contains the bare JSON object.
