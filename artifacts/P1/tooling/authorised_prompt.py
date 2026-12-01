#!/usr/bin/env python3
"""Instruction for a seat that the maintainer allowed to start above a budget of RUN-11.

Used only after the maintainer's decision recorded in the event log (kind "maintainer"),
and only for one call. It leaves lab.py, the rules and the change step untouched.

- Seats V and R: the decision names them. Both ceilings are raised (1,400,000 per cycle,
  2,700,000 for the run), and for R the 80 % rule is set aside.
- Seats K, T and X in cycle 2: the decision approved an estimated total of about 2.5
  million tokens for the two cycles. The orchestrator reads it as covering the run cap for
  the seats without which cycle 2 cannot reach its verification. Only the ceiling of the
  run is raised (2,700,000); the budget of the cycle applies as written.

Usage: authorised_prompt.py <cycle> <seat> <phase> [attempt] [error]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402

cycle, seat, phase = int(sys.argv[1]), sys.argv[2], sys.argv[3]
attempt = int(sys.argv[4]) if len(sys.argv) > 4 else 1
error = sys.argv[5] if len(sys.argv) > 5 else ""
if seat in ("V", "R"):
    lab.CYCLE_BUDGET, lab.RUN_BUDGET = 1_400_000, 2_700_000
    if seat == "R":
        lab.SOFT = 1.0
elif seat in ("K", "T", "X") and cycle == 2:
    lab.RUN_BUDGET = 2_700_000
else:
    raise SystemExit("the maintainer's decision does not cover this seat")
try:
    print(lab.make_prompt(cycle, seat, phase, attempt, error))
except lab.Refused as error_raised:
    raise SystemExit(f"REFUSED {error_raised}") from error_raised
