"""Post-hoc check for M6 (R8): is the belief of version 6 right, by size of task?

Written after the first run of model_run.py had shown that version 6 solves 6 points fewer
tasks than version 5 over 600 cycles, almost all of them on tasks with four disciplines.
The belief that an assembled answer is right is the product of the beliefs in its parts,
which treats the parts as independent; M3 had already found that a product under-estimates
large tasks, because the ease of a task is common to its parts. This file measures it: for
every assembled answer of version 6 in the long run it records the size of the task, the
belief at the decision, the choice, and whether the answer was right.

Nothing in model_run.py changes: this file wraps its function `measure`. Version 6 inside it
must reproduce the stored long run value for value.

Usage: python belief_check.py [--out belief_check.json]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path

import model_run as m

measure = m.measure
tally: dict[int, dict[str, float]] = {}
live = [False]


def watched(rng, task, hold, state, p, ahead, error_price, authors, truth):
    result = measure(rng, task, hold, state, p, ahead, error_price, authors, truth)
    if live[0]:
        choice, belief = result[0], result[3]
        right = all(truth[k] for k in task.required)
        row = tally.setdefault(
            len(task.required),
            dict.fromkeys(
                ("answers", "belief", "right", "deliver", "verify", "withhold", "withheld_right"),
                0.0,
            ),
        )
        row["answers"] += 1.0
        row["belief"] += belief
        row["right"] += right
        row[choice] += 1.0
        row["withheld_right"] += right and choice == "withhold"
    return result


def cycle(rng, task, hold, state, p, flags, records, graph, is_live, *more):
    live[0] = is_live  # replays of the search are not counted
    return solve_lab(rng, task, hold, state, p, flags, records, graph, is_live, *more)


solve_lab = m.solve_lab


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("belief_check.json"))
    parser.add_argument("--result", type=Path, default=Path(__file__).with_name("result.json"))
    arguments = parser.parse_args()
    m.measure, m.solve_lab = watched, cycle
    block = m.run_block(
        "M0/long",
        600,
        100,
        m.Parameters(),
        {"first_60": (0, 60), "last_300": (300, 600), "all": (0, 600)},
        50,
        None,
        {"v6_full": m.ARMS["v6_full"]},
    )
    stored = json.loads(arguments.result.read_text(encoding="utf-8"))
    same = m.compare_with_stored(
        block, stored["run_long"], ("v6_full",), stored["meta"]["script_sha256"]
    )
    by_size = {}
    for size, row in sorted(tally.items()):
        n = row["answers"]
        by_size[str(size)] = {
            "assembled_answers_per_run": round(n / 100, 1),
            "mean_belief": round(row["belief"] / n, 4),
            "share_right": round(row["right"] / n, 4),
            "delivered_unverified": round(row["deliver"] / n, 4),
            "verified": round(row["verify"] / n, 4),
            "withheld_unverified": round(row["withhold"] / n, 4),
            "right_among_withheld_unverified": round(
                row["withheld_right"] / max(row["withhold"], 1.0), 4
            ),
            "right_answers_withheld_per_run": round(row["withheld_right"] / 100, 2),
        }
    report = {
        "meta": {
            "run": "post-hoc check for M6 (R8): the belief of version 6 by size of task",
            "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "model_run_sha256": stored["meta"]["script_sha256"],
            "python": platform.python_version(),
        },
        "version_6_same_as_stored_long_run": same,
        "by_required_disciplines": by_size,
    }
    arguments.out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(f"version 6 same as the stored long run: {same['identical']}")
    for size, row in by_size.items():
        print(f"  {size} disciplines: {row}")
    return 0 if same["identical"] else 1


if __name__ == "__main__":
    sys.exit(main())
