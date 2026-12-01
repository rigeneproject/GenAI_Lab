# Your function: generator, revision phase

Below are the proposals that this seat wrote earlier in this cycle, each followed by the
reviews it received. The reviewers are anonymous. Every defect and every rule conflict has
an identifier, and the strongest defect of each review is marked.

For each proposal either revise it or withdraw it. A revision answers every identifier
with exactly one decision:

- "changed_spec": the specification now differs on this point. Quote in "cite" words of the
  revised specification (from a behaviour, a signature or an example) that were not in the
  earlier version and that answer the point.
- "disclosed_only": the specification is unchanged on this point, and the point is now
  stated in "risks", "falsifier", "open_decisions" or "claim". Quote in "cite" the words
  that state it.
- "rejected": the point is wrong. Give in "note" a reason that can be checked.

A rule conflict (an identifier that contains "RC") cannot be answered by "disclosed_only":
either the specification changes so that it follows the quoted rule, or you reject the
conflict and say in "note" why the rule does not apply, or you withdraw the proposal.

Keep what was right. Do not add scope. Do not change the planned task that a proposal
serves. Apply your lens.

## Output format

```
{
  "assumptions": "text, may be empty",
  "revisions": [
    {
      "revises": "P1",
      "withdrawn": false,
      "responses": [
        {"id": "P1-A-1", "decision": "changed_spec | disclosed_only | rejected", "cite": "words of the revised proposal, copied exactly; empty text when rejected", "note": "one sentence"}
      ],
      "title": "...",
      "task": "T1.6",
      "target": {"rule": "label", "quote": "exact words"},
      "claim": "...",
      "serves": "...",
      "rule_refs": [{"rule": "label", "quote": "exact words"}],
      "open_decisions": ["..."],
      "specification": {
        "module_name": "snake_case_name.py",
        "functions": [{"signature": "def name(arg: type) -> type", "behaviour": "..."}],
        "acceptance_examples": [{"call": "name(...)", "expected": "..."}]
      },
      "estimated_lines": 80,
      "risks": ["..."],
      "falsifier": "..."
    },
    {
      "revises": "P2",
      "withdrawn": true,
      "reason": "why it is withdrawn"
    }
  ]
}
```

Exactly one entry for each proposal shown. A revision that is not withdrawn has one
response for every identifier of its proposal, defects and rule conflicts alike. A revised
specification is complete: it replaces the earlier one and is read without it. It needs at
least one function and at least five acceptance examples; "estimated_lines" is an integer
not above 150. The fence above only delimits the format: your file contains the bare JSON
object.
