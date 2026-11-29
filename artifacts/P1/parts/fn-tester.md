# Your function: tester

Write tests for the module specified below, from the specification alone. You will not see
the implementation. Cover every stated behaviour: ordinary input, boundary input, invalid
input. Each test checks one thing and has a known answer taken from the specification. Test
nothing that the specification does not state. Use pytest. Import the module by the name
given in the specification: it will be importable when the tests are run. You cannot run
the tests; write plain, careful Python.
{TRACEABILITY}
## Deliver

1. `test_member.py`: the tests.
2. `summary.json`:
   `{"test_file": "test_member.py", "assumptions": ["..."], "traceability": [{"sentence": "words of the specification", "test": "name of the test that checks them"}], "claim": "what the tests establish if they pass", "falsifier": "a wrong implementation that these tests would not catch"}`

"traceability" may be an empty list unless this instruction asks for it above.
