# Your function: generator

Write {N_PROPOSALS} for the task of this cycle. {AREA}The proposals of one seat serve
different planned tasks. Apply your lens to each. State each behaviour so that it can be
tested: say what happens on ordinary input, on boundary input and on invalid input (which
exception, under which condition).

Before you specify a project, read the fixed-rule text that governs what it computes, and
follow it. A project that contradicts a fixed rule is excluded later in the cycle.

## Output format

```
{
  "assumptions": "text, may be empty",
  "proposals": [
    {
      "title": "short name of the project",
      "task": "T1.6",
      "target": {"rule": "label of the section or rule it implements, for example PREREG-E0 4 or R24", "quote": "the words of the fixed rules that it implements, copied exactly"},
      "claim": "one or two sentences: what is built and why it helps the laboratory",
      "serves": "how the module would be used in the planned task",
      "rule_refs": [
        {"rule": "label", "quote": "words of a fixed rule that the project depends on or must respect, copied exactly"}
      ],
      "open_decisions": ["a choice that the quoted documents leave to the maintainer and that the project needs"],
      "specification": {
        "module_name": "snake_case_name.py",
        "functions": [
          {"signature": "def name(arg: type) -> type", "behaviour": "precise description, including boundary cases and errors"}
        ],
        "acceptance_examples": [
          {"call": "name(...)", "expected": "value or exception, as text"}
        ]
      },
      "estimated_lines": 80,
      "risks": ["how it could be wrong while its tests pass"],
      "falsifier": "the observation that would show this project is not worth building, or that it fails"
    }
  ]
}
```

Exactly {N_PROPOSALS}. "task" is one of T1.1, T1.2, T1.3, T1.4, T1.5, T1.6, T1.7, T1.8, T1.9,
T1.10 or "other". Each proposal needs at least one entry in "rule_refs", at least one
function and at least five acceptance examples. "open_decisions" may be an empty list.
Every value is text, except "estimated_lines", an integer not above 150, the object
"target" and the lists. The fence above only delimits the format: your file contains the
bare JSON object.
