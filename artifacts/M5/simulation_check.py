"""Check for M5: the exact expectations of apparatus_run.py against a plain simulation.

apparatus_run.py sums over every sequence of readings. This file draws cases at random,
lets the same policies take measurements one reading at a time, and counts what happens.
The two must agree within sampling error; the run fails if a share is more than four
standard errors away.

Usage: python simulation_check.py [--cases 200000]
"""

from __future__ import annotations

import argparse
import json
import math
import platform
import random
import sys
from pathlib import Path

import apparatus_run as a

CHECKED = ((12, 1, "one_step"), (12, 99, "optimal"), (16, 2, "two_steps"))


def simulate(case: a.Case, rng: random.Random, budget: int, depth: int, cases: int) -> dict:
    p = case.p
    tally = dict.fromkeys(("correct", "wrong", "suspended", "cost"), 0.0)
    for _ in range(cases):
        while True:  # a case opens only when the first reading is low
            state = tuple(int(rng.random() < chance) for chance in p.prior)
            wrong_reading = rng.random() < p.first_reading_error
            if any(state) != wrong_reading:
                break
        node = case.root
        while (choice := case.ahead(node, budget, depth)[1]) is not None:
            m = p.measurements[choice]
            low = any(state[i] for i in m.low_if) != (rng.random() < m.error)
            node = case.after(node, choice, low)
        weights = case.weights(node, p)
        top = max(weights)
        tally["cost"] += case.spent(node)
        if (1.0 + p.error_price) * top - p.error_price * math.fsum(weights) > 0.0:
            right = a.STATES[weights.index(top)] == state
            tally["correct" if right else "wrong"] += 1.0
        else:
            tally["suspended"] += 1.0
    return {name: value / cases for name, value in tally.items()}


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--cases", type=int, default=200000)
    parser.add_argument(
        "--out", type=Path, default=Path(__file__).with_name("simulation_check.json")
    )
    arguments = parser.parse_args()
    exact = json.loads(Path(__file__).with_name("apparatus_result.json").read_text("utf-8"))
    case = a.Case(a.Parameters())
    rng = random.Random("M5/check")
    report: dict[str, object] = {"cases": arguments.cases, "python": platform.python_version()}
    worst = 0.0
    for budget, depth, name in CHECKED:
        seen = simulate(case, rng, budget, depth, arguments.cases)
        told = exact["base"][str(budget)][name]
        entry = {}
        for share in ("correct", "wrong", "suspended"):
            error = math.sqrt(max(told[share] * (1.0 - told[share]), 1e-9) / arguments.cases)
            away = (seen[share] - told[share]) / error
            worst = max(worst, abs(away))
            entry[share] = {
                "simulated": round(seen[share], 4),
                "exact": told[share],
                "standard_errors_away": round(away, 2),
            }
        entry["cost"] = {"simulated": round(seen["cost"], 3), "exact": told["cost"]}
        report[f"{name}_budget_{budget}"] = entry
    report["largest_distance_in_standard_errors"] = round(worst, 2)
    report["passed"] = worst <= 4.0
    arguments.out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(f"largest distance: {worst:.2f} standard errors; passed: {report['passed']}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
