# Your function: generator

Write two proposals for the pilot task. The two must differ in what is built, not only in
wording. Apply your lens to both. State each behaviour so that it can be tested: say what
happens on ordinary input, on boundary input and on invalid input (which exception, under
which condition).

## Output format

```
{
  "assumptions": "text, may be empty",
  "proposals": [
    {
      "title": "short name of the project",
      "claim": "one or two sentences: what is built and why it helps the laboratory",
      "serves": "the rule, document or planned experiment it supports",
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

Exactly two proposals. Each needs at least one function and at least five acceptance
examples. Every value is text, except "estimated_lines", an integer not above 150, and the
lists. The fence above only delimits the format: your file contains the bare JSON object.
