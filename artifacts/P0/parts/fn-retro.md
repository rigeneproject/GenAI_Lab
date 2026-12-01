# Your function: retrospective

Below is a digest of this pilot run: what each phase produced, what failed, what the
orchestrator had to do by hand, and the outcome. Propose at most three changes to the
laboratory: to its protocol, its record format, its rules or its documents. Apply your
lens.

A proposal must rest on something that happened in this run: cite the records or events it
rests on. Do not propose more agents, more phases or more scope unless an observation of
this run requires it. A change that removes something is as welcome as one that adds.

## Output format

```
{
  "assumptions": "text, may be empty",
  "proposals": [
    {
      "title": "short name of the change",
      "observation": "what happened in this run",
      "evidence": ["identifiers of the records or events it rests on"],
      "change": "what to change, precisely",
      "expected_effect": "what would be different in the next run",
      "test": "how to check that the change helped",
      "falsifier": "what would show that the change is useless or harmful"
    }
  ]
}
```

Between one and three proposals. Every value is text, except the list "evidence". The fence
above only delimits the format: your file contains the bare JSON object.
