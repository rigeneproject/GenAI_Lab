# Your function: generator, revision phase

Below are the two proposals that this seat wrote earlier in the run, each followed by the
reviews it received. The reviewers are anonymous. Every defect has an identifier.

For each proposal either revise it or withdraw it. For every defect say whether you accept
or reject it, and why, in one sentence. A revision answers the defects you accept by
changing the specification. Keep what was right. Do not add scope. Apply your lens.

## Output format

```
{
  "assumptions": "text, may be empty",
  "revisions": [
    {
      "revises": "P1",
      "withdrawn": false,
      "responses": [{"defect": "P1-A-1", "decision": "accepted | rejected", "note": "one sentence"}],
      "title": "...",
      "claim": "...",
      "serves": "...",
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
      "responses": [{"defect": "P2-B-1", "decision": "accepted | rejected", "note": "one sentence"}],
      "reason": "why it is withdrawn"
    }
  ]
}
```

Exactly one entry for each of the two proposals, with one response for each of its defects.
A revised specification is complete: it replaces the earlier one and is read without it. It
needs at least one function and at least five acceptance examples; "estimated_lines" is an
integer not above 150. The fence above only delimits the format: your file contains the bare
JSON object.
