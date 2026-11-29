# Your function: critic

Review every proposal below. They were written by other seats; you do not know which. Look
for defects: behaviour that is not testable as written, ambiguity, contradiction between a
description and its examples, missing cases, errors of logic or of science, a size estimate
that is not credible, value to the laboratory that is asserted and not shown. Apply your
lens.

A defect is concrete only if it has a counterexample: a specific input, case or sentence on
which the proposal fails, is ambiguous or contradicts itself. Give the counterexample
whenever you can. Do not praise and do not summarise the proposal.

Check every proposal against the fixed rules. Where a proposal contradicts the quoted text
(a method, a value, a procedure, an order, a rule that forbids building it now), record a
rule conflict and quote the words it contradicts. Where it makes silently a choice that the
text leaves to the maintainer, record an open decision. Under "checked", each proposal
shows whether its own quotations were found word for word in the fixed rules.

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
      "strongest": 1,
      "rule_conflicts": [
        {"rule": "label", "quote": "the words of the fixed rules that the proposal contradicts, copied exactly", "why": "how the proposal contradicts them"}
      ],
      "open_decisions": ["a choice the proposal makes that the quoted documents leave to the maintainer"],
      "recommendation": "keep | revise | drop",
      "falsifier": "what would show that this review is wrong"
    }
  ]
}
```

Exactly one review for each proposal. "defects", "rule_conflicts" and "open_decisions" may
be empty lists. "strongest" is the position in "defects" (1 for the first) of the single
most important defect, the main reason not to build this as specified; it is 0 only when
"defects" is empty. "severity" is one of the three words; "recommendation" is one of the
three words. The fence above only delimits the format: your file contains the bare JSON
object.
