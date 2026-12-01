"""Post-hoc check for M6 (R8): are reviews never bought because of what they are worth, or
because the laboratory does not know what they are worth?

In the first run of model_run.py version 6 bought no review at all when a verification
costs one unit, so its estimates of the reviews never left their starting values (a review
flags two wrong parts in three and one right part in three). This file gives the same
laboratory the rates that follow from the assumptions of the model, and holds them fixed:
a declared owner reviews as a member who holds the discipline with chance `own` times the
mean ease, anyone else with the mean chance of the other five members.

Two arms on the same tasks and draws: version 6 as stored (it must reproduce the stored
result value for value) and version 6 with the rates known. Two settings: the long run, and
the scenario in which a verification costs three units.

Usage: python review_check.py [--out review_check.json]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import sys
from dataclasses import replace
from pathlib import Path

import model_run as m

KNOWN = 9  # the value of `Design.withhold` that this file adds: 6 with the rates known
solve_lab = m.solve_lab
after_cycle = m.learn
known: dict[str, tuple[float, float]] = {}


def set_rates(state: m.LabState) -> None:
    for kind, (if_wrong, if_right) in known.items():
        state.flag_if_wrong[kind] = [if_wrong, 1.0 - if_wrong]
        state.flag_if_right[kind] = [if_right, 1.0 - if_right]


def cycle(rng, task, hold, state, p, flags, records, graph, live, explore, error_price, withhold):
    if withhold == KNOWN:
        set_rates(state)
        withhold = 6
    return solve_lab(
        rng, task, hold, state, p, flags, records, graph, live, explore, error_price, withhold
    )


def learn(state, outcome, size, p, design):
    after_cycle(
        state, outcome, size, p, replace(design, withhold=6) if design.withhold == KNOWN else design
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("review_check.json"))
    parser.add_argument("--result", type=Path, default=Path(__file__).with_name("result.json"))
    arguments = parser.parse_args()
    p = m.Parameters()
    ease = math.fsum(v * w for v, w in zip(p.ease_values, p.ease_weights, strict=True))
    for kind, chance in (("owner", p.own), ("other", (p.secondary + 4 * p.other) / 5)):
        holds = chance * ease
        known[kind] = (
            holds * p.detect_competent + (1.0 - holds) * p.detect_other,
            holds * p.false_alarm_competent + (1.0 - holds) * p.false_alarm_other,
        )
    m.solve_lab, m.learn = cycle, learn
    arms = {"v6_full": m.ARMS["v6_full"], "v6_rates_known": m.Design(3, 3, 4, 2, 4, None, KNOWN)}
    m.CONTRASTS = (("v6_rates_known", "v6_full"),)
    stored = json.loads(arguments.result.read_text(encoding="utf-8"))
    report: dict[str, object] = {
        "meta": {
            "run": "post-hoc check for M6 (R8): version 6 with the rates of the reviews known",
            "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "model_run_sha256": stored["meta"]["script_sha256"],
            "python": platform.python_version(),
        },
        "rates_given": {kind: [round(a, 4), round(b, 4)] for kind, (a, b) in known.items()},
    }
    settings = (
        ("long_run", "M0/long", 600, p, stored["run_long"]),
        (
            "verification_dear",
            "M0/scenario/verification_dear",
            300,
            replace(p, verify_cost=3.0),
            stored["scenarios"]["verification_dear"],
        ),
    )
    passed = True
    for name, seed, cycles, parameters, old in settings:
        block = m.run_block(seed, cycles, 100, parameters, {"all": (0, cycles)}, 50, None, arms)
        same = m.compare_with_stored(
            {**block, "windows": {"all": block["windows"]["all"]}},
            {**old, "windows": {"all": old["windows"]["all"]}, "contrasts": {}},
            ("v6_full",),
            stored["meta"]["script_sha256"],
        )
        passed = passed and same["identical"]
        rows = {}
        for arm in arms:
            t = block["trajectories"][arm]
            w = block["windows"]["all"][arm]
            rows[arm] = {
                "solved": w["solved"],
                "delivered_wrong": w["delivered_wrong"],
                "net_yield_per_cost_with_search": w["net_yield_per_cost_with_search"],
                "reviews_per_assembled_answer": round(sum(t["reviews"]) / sum(t["assembled"]), 4),
                "verified_per_cycle": round(sum(t["verified"]) / len(t["verified"]), 4),
            }
        report[name] = {
            "version_6_same_as_stored": same,
            "arms": rows,
            "contrast": block["contrasts"]["all"]["v6_rates_known - v6_full"],
        }
        c = report[name]["contrast"]
        print(
            f"{name}: same as stored {same['identical']}; reviews per answer"
            f" {rows['v6_full']['reviews_per_assembled_answer']} ->"
            f" {rows['v6_rates_known']['reviews_per_assembled_answer']};"
            f" net yield per cost {c['net_yield_per_cost_with_search']:+.4f}"
            f" ± {c['net_yield_per_cost_with_search_se']:.4f};"
            f" solved {c['solved']:+.4f} ± {c['solved_se']:.4f}"
        )
    arguments.out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
