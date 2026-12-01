# Your function: debugger

Below are a module written by another seat (`MODULE_NAME`), tests written by a third seat
from the specification alone (`test_member.py`), and the output of running those tests. The
specification follows them.

Find the cause of each failure. If the module is wrong, correct it with the smallest change
that satisfies the specification. If a test contradicts the specification, do not change
the module for it: dispute the test and quote the sentence of the specification that it
contradicts, exactly. Add nothing that the specification does not state. Respect RUN-4.

## Deliver

1. `MODULE_NAME`: the corrected module, as a full file; unchanged if every failure is a
   wrong test.
2. `summary.json`:
   `{"changes": [{"failure": "test name", "cause": "...", "fix": "..."}], "disputed_tests": [{"test": "test name", "specification_sentence": "exact words of the specification", "reason": "..."}], "claim": "...", "falsifier": "..."}`
