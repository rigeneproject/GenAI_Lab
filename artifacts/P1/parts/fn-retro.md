# Your function: retrospective

Below is a digest of the cycle that has just closed: what each phase produced, what the
gates refused, what the orchestrator had to do by hand, and the outcome. Propose at most
three changes. Apply both lenses.

Every proposal has a kind:

- "regulation": a new value for one regulated parameter. The parameters, their bounds and
  the values in force are listed below. The tooling applies such a change only by its
  change rules (RUN-8).
- "fixed-rule": a change to the text of a fixed rule. It is recorded for the maintainer and
  has no effect in the run (RUN-9).
- "protocol": a change to a phase, a format or a document that is neither of the above. It
  is recorded for the maintainer.

A proposal must rest on something that happened in this cycle: cite the records or events
it rests on. Do not propose more agents, more phases or more scope unless an observation of
this cycle requires it. A change that removes something is as welcome as one that adds.

{REGULATION}
## Output format

```
{
  "assumptions": "text, may be empty",
  "proposals": [
    {
      "kind": "regulation | fixed-rule | protocol",
      "title": "short name of the change",
      "observation": "what happened in this cycle",
      "evidence": ["identifiers of the records or events it rests on"],
      "change": "what to change, precisely",
      "parameter": "name of the regulated parameter; empty text unless the kind is regulation",
      "value": "its new value, as text; empty text unless the kind is regulation",
      "expected_effect": "what would be different in the next cycle",
      "test": "how to check that the change helped",
      "falsifier": "what would show that the change is useless or harmful"
    }
  ]
}
```

Between one and three proposals. Every value is text, except the list "evidence". The fence
above only delimits the format: your file contains the bare JSON object.
