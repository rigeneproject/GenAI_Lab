"""Post-hoc check for M2 (R8): what the request table learns when requests are bought for it.

Written after the first run of model_run.py had shown that expectation E9 fails: version 3
grades about 0.4 answers per non-owner and discipline in 600 cycles, because it grades only
on solved tasks and asks a non-owner almost only when the task is about to fail. Correction
9 had been agreed with the maintainer as "exploratory requests to non-owners"; model_run.py
steers the requests it would make anyway and adds none. This script tries the agreed reading:
one more request is bought, at the cost of one answer, for each discipline worked live, as
long as some non-owner of that discipline has fewer than three graded answers. It goes to
the non-owner with the fewest graded answers (ties by lot). Its answer is not used for the
task; it is graded like any other answer if the task is solved.

Nothing in model_run.py changes: this file wraps its cycle. Two arms on the tasks and draws
of the long run: version 3 as stored (it must reproduce `run_long` value for value) and
version 3 with bought requests.

Expectations, written before the first run of this file:
P1. At cycle 600 the member with the undeclared second discipline is alone on top of the
    non-owners in at least 60 % of the disciplines (version 3: 28 %) and the mean entry of
    those members exceeds that of the other non-owners by at least 0.20.
P2. In the last 300 cycles the solved share is at least 1 point above that of version 3 and
    the share of delivered wrong answers at least 1 point below.
P3. In the first 60 cycles the net yield per cost is below that of version 3: the requests
    are bought before they are of use. Over 600 cycles the sign is open.

Usage: python table_check.py [--out table_check.json]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from dataclasses import replace
from pathlib import Path

import model_run as m

ENOUGH = 3.0  # graded answers per non-owner and discipline after which nothing is bought
BOUGHT = 5  # the value of `Design.graph` that this file adds: 4 with bought requests

cycle = m.solve_lab
after_cycle = m.learn
bought_total = [0.0]
COUNTED = ("live_cycles", "disciplines_worked_live", "requests_to_non_owners", "of_which_graded")
counts = {4: dict.fromkeys(COUNTED, 0.0), BOUGHT: dict.fromkeys(COUNTED, 0.0)}


def count(graph: int, outcome: m.Outcome) -> None:
    """What the table of an arm had to learn from, bought requests not included."""
    tally = counts[graph]
    to_non_owners = sum(1 for k, member, _ in outcome.answers if member != k)
    tally["live_cycles"] += 1.0
    tally["disciplines_worked_live"] += outcome.live_parts
    tally["requests_to_non_owners"] += to_non_owners
    tally["of_which_graded"] += to_non_owners * outcome.solved


def cycle_with_bought_requests(rng, task, hold, state, p, flags, records, graph, live, *more):
    if graph != BOUGHT:
        outcome = cycle(rng, task, hold, state, p, flags, records, graph, live, *more)
        if live and graph == 4:
            count(4, outcome)
        return outcome
    outcome = cycle(rng, task, hold, state, p, flags, records, 4, live, *more)
    if live:
        count(BOUGHT, outcome)
    budget = p.budget_per_discipline * len(task.required)
    worked = list(dict.fromkeys(k for k, _, _ in outcome.answers))
    for k in worked:
        others = [i for i in range(p.members) if i != k]
        fewest = min(state.counts[k][i] for i in others)
        if fewest >= p.table_count_start + ENOUGH or outcome.cost + 1.0 > budget:
            continue
        member = rng.choice([i for i in others if state.counts[k][i] == fewest])
        outcome.cost += 1.0
        outcome.answers.append((k, member, m.answer(rng, hold[k][member], p)))
        bought_total[0] += float(live)
    return outcome


def learn_with_bought_requests(state, outcome, size, p, design):
    after_cycle(
        state, outcome, size, p, replace(design, graph=4) if design.graph == BOUGHT else design
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("table_check.json"))
    parser.add_argument("--result", type=Path, default=Path(__file__).with_name("result.json"))
    parser.add_argument("--replications", type=int, default=100)
    arguments = parser.parse_args()
    m.solve_lab = cycle_with_bought_requests
    m.learn = learn_with_bought_requests
    arms = {"v3_full": m.ARMS["v3_full"], "v3_bought_requests": m.Design(3, 3, BOUGHT, 2, 4)}
    m.CONTRASTS = (("v3_bought_requests", "v3_full"),)
    block = m.run_block(
        "M0/long",
        600,
        arguments.replications,
        m.Parameters(),
        {"first_60": (0, 60), "last_300": (300, 600), "all": (0, 600)},
        50,
        None,
        arms,
    )
    stored = json.loads(arguments.result.read_text(encoding="utf-8"))
    same = m.compare_with_stored(
        block, stored["run_long"], ("v3_full",), stored["meta"]["script_sha256"]
    )
    kept = ("table_owner", "table_second_discipline", "table_others", "table_second_first")
    report = {
        "meta": {
            "run": "post-hoc check for M2 (R8): bought requests to non-owners",
            "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "model_run_sha256": stored["meta"]["script_sha256"],
            "python": platform.python_version(),
        },
        "version_3_same_as_stored_long_run": same,
        "bought_requests_per_run": round(bought_total[0] / arguments.replications, 2),
        "per_run_of_600_cycles": {
            arm: {name: round(value / arguments.replications, 2) for name, value in tally.items()}
            for arm, tally in (("v3_full", counts[4]), ("v3_bought_requests", counts[BOUGHT]))
        },
        "windows": block["windows"],
        "contrasts": block["contrasts"],
        "table_by_block_of_50_cycles": {
            arm: {metric: block["trajectories"][arm][metric] for metric in kept} for arm in arms
        },
        "cost_by_block_of_50_cycles": {arm: block["trajectories"][arm]["cost"] for arm in arms},
    }
    arguments.out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(f"version 3 same as the stored long run: {same['identical']}")
    print(f"bought requests per run: {report['bought_requests_per_run']}")
    for arm, tally in report["per_run_of_600_cycles"].items():
        print(f"  {arm}: {tally}")
    for label, rows in block["contrasts"].items():
        for name, entry in rows.items():
            print(
                f"  {label:9s} {name}: solved {entry['solved']:+.4f} ± {entry['solved_se']:.4f}"
                f"  wrong {entry['delivered_wrong']:+.4f} ± {entry['delivered_wrong_se']:.4f}"
                f"  net yield/cost {entry['net_yield_per_cost']:+.4f}"
                f" ± {entry['net_yield_per_cost_se']:.4f}"
            )
    print(f"written {arguments.out.name}")
    return 0 if same["identical"] else 1


if __name__ == "__main__":
    sys.exit(main())
