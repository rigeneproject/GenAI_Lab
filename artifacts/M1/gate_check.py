"""Post-hoc check on M1: how the search of version 2 removes the flag "declared owner first".

Written after the first run of M1, so its readings are post-hoc (R8). It uses the script
`model_run.py` of this directory and changes none of its mechanisms.

Part 1 records every trial of the gate in 300 replications of 600 cycles of `v2_full`, and
counts the accepted removals of the flag by the way they came about: in a mutant that
changed that flag alone or another flag as well, and with or without any replayed task that
differed from what really happened.

Part 2 says whether the removal is a loss: version 2 without the search, with the flag on
and with it off, on the same tasks.

Usage: python gate_check.py [--out gate_check.json]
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

REPLICATIONS = 300
CYCLES = 600
OWNER_FIRST = m.FLAG_NAMES.index("nominal_routing")
EXTRA_STEP = m.FLAG_NAMES.index("extra_step")


def trials_of_the_gate(p: m.Parameters, table: list[list[float]]) -> dict[str, int]:
    seen: list[tuple[tuple[int, ...], tuple[int, ...], bool, int]] = []
    gate = m.gate

    def recording_gate(state, mutant, differences, parameters):  # type: ignore[no-untyped-def]
        before = state.flags
        accepted = gate(state, mutant, differences, parameters)
        seen.append((before, mutant, accepted, sum(d != 0.0 for d in differences)))
        return accepted

    m.gate = recording_gate  # the search calls the gate by this name
    try:
        for index in range(REPLICATIONS):
            m.run_replication(f"gate/{index}", CYCLES, p, table, ("v2_full",))
    finally:
        m.gate = gate
    removals = [t for t in seen if t[2] and t[0][OWNER_FIRST] == 1 and t[1][OWNER_FIRST] == 0]
    alone = [t for t in removals if sum(a != b for a, b in zip(t[0], t[1], strict=True)) == 1]
    together = [t for t in removals if t not in alone]
    return {
        "trials": len(seen),
        "accepted": sum(t[2] for t in seen),
        "accepted_with_no_replayed_task_different": sum(t[2] and t[3] == 0 for t in seen),
        "removals_proposed": sum(t[0][OWNER_FIRST] == 1 and t[1][OWNER_FIRST] == 0 for t in seen),
        "removals_accepted": len(removals),
        "removals_alone": len(alone),
        "removals_alone_with_no_replayed_task_different": sum(t[3] == 0 for t in alone),
        "removals_with_another_flag": len(together),
        "removals_with_the_extra_step_removed_too": sum(
            t[0][EXTRA_STEP] == 1 and t[1][EXTRA_STEP] == 0 for t in together
        ),
        "removals_with_another_flag_and_no_replayed_task_different": sum(
            t[3] == 0 for t in together
        ),
        "restorations_accepted": sum(
            t[2] and t[0][OWNER_FIRST] == 0 and t[1][OWNER_FIRST] == 1 for t in seen
        ),
    }


def flag_on_against_off(p: m.Parameters, table: list[list[float]]) -> dict[str, float]:
    arms = m.ARMS
    m.ARMS = {"v2_without_search": m.Design(2, 2, 2, 2, 0)}
    try:
        runs = {}
        for label, value in (("on", 1), ("off", 0)):
            flags = tuple(value if i == OWNER_FIRST else f for i, f in enumerate(p.start_flags))
            rows = []
            for index in range(REPLICATIONS):
                run, _ = m.run_replication(
                    f"flag/{index}", CYCLES, replace(p, start_flags=flags), table
                )
                data = run["v2_without_search"]
                done = sum(data["solved"])
                rows.append((done / CYCLES, done / sum(data["cost"])))
            runs[label] = rows
    finally:
        m.ARMS = arms
    report = {}
    for column, name in ((0, "solved"), (1, "yield_per_cost")):
        on = [row[column] for row in runs["on"]]
        off = [row[column] for row in runs["off"]]
        mean, error = m.mean_and_error([a - b for a, b in zip(on, off, strict=True)])
        report[name + "_flag_on"] = round(m.mean_and_error(on)[0], 4)
        report[name + "_flag_off"] = round(m.mean_and_error(off)[0], 4)
        report[name + "_on_minus_off"] = round(mean, 4)
        report[name + "_on_minus_off_se"] = round(error, 4)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("gate_check.json"))
    arguments = parser.parse_args()
    p = m.Parameters()
    table = m.competence_table(p)
    script = Path(m.__file__).read_bytes()
    result = {
        "meta": {
            "check": "post-hoc (R8): written after the first run of M1",
            "model_run_sha256": hashlib.sha256(script).hexdigest(),
            "python": platform.python_version(),
            "replications": REPLICATIONS,
            "cycles": CYCLES,
        },
        "trials_of_the_gate": trials_of_the_gate(p, table),
        "owner_first_on_against_off_without_search": flag_on_against_off(p, table),
    }
    arguments.out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
