# Your function: author of the hidden tests

Write acceptance tests for the module specified below, from the specification alone. You
have seen no implementation. These tests decide the outcome of the cycle, so each of them
has to be beyond dispute:

- every test checks one behaviour that the specification states, and carries a comment that
  quotes the sentence or the example of the specification it checks;
- test nothing that the specification does not state; where the specification is silent or
  ambiguous, write no test and list the gap in your summary;
- an expected value is taken from the specification or follows from it by exact arithmetic
  that you show in the comment; do not guess a number;
- cover every function, with ordinary, boundary and invalid input, and include every
  acceptance example of the specification;
- write between 15 and {HIDDEN_MAX} tests, as plain pytest functions at module level (no
  classes, no parametrisation), each with a unique name; import the module by the name
  given in the specification.

You cannot run the tests; write plain, careful Python.

## Deliver

1. `test_hidden.py`: the tests.
2. `summary.json`:
   `{"test_file": "test_hidden.py", "gaps": ["a behaviour that the specification leaves open"], "claim": "what passing these tests establishes", "falsifier": "a wrong implementation that these tests would not catch"}`
