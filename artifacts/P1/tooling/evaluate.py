#!/usr/bin/env python3
"""State of the four systems after each cycle of pilot P1 (plan, section 14).

The maintainer asked, before the run, for an evaluation after every development: is the
state of each system better or worse than before, in its structure and in its functioning?
This script answers from indicators fixed in the plan. It computes them from the records,
the event log and the rule files, compares each cycle with the development before it, and
gives each of the eight cells one word by a fixed rule. No model takes part.

Usage: evaluate.py <cycles, e.g. 1 or 1,2>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab  # noqa: E402

DELIBERATION = {"generator", "critic", "reviser", "director", "retro"}
STRUCTURAL = {"directors", "retrospective", "search_partition"}
INDICATORS = {  # id: (system/aspect, direction: 1 higher is better, -1 lower is better, 0 descriptive, text)
    "L-s1": ("laboratory/structure", 1, "gates enforced by code whose negative control passed before the run"),
    "L-s2": ("laboratory/structure", 1, "verification layers independent of the members and planned before the run"),
    "L-f1": ("laboratory/functioning", 1, "drafts valid at the first attempt, %"),
    "L-f2": ("laboratory/functioning", -1, "interventions of the orchestrator that the plan does not foresee"),
    "L-f3": ("laboratory/functioning", -1, "deliverables taken before their seat reported completion"),
    "L-f4": ("laboratory/functioning", 1, "faulty versions of the module rejected by the tester's tests, %"),
    "L-f5": ("laboratory/functioning", -1, "tokens used by the cycle"),
    "L-f6": ("laboratory/functioning", 1, "a project was selected and built, and every hidden test that stands passes (1 or 0)"),
    "B-s1": ("seat network/structure", 0, "nodes: agent runs of the cycle"),
    "B-s2": ("seat network/structure", 0, "sectors: functions active in the cycle"),
    "B-s3": ("seat network/structure", 1, "deliberating seats that received the governing text of their function, %"),
    "B-s4": ("seat network/structure", 1, "nodes or connections changed for this cycle by a recorded change rule"),
    "B-f1": ("seat network/functioning", 1, "proposals on distinct subjects, %"),
    "B-f2": ("seat network/functioning", 1, "responses to defects that are a verified change of the specification, %"),
    "B-f3": ("seat network/functioning", 0, "responses to defects that are not agreement (rejected or disclosed only), %"),
    "B-f4": ("seat network/functioning", -1, "defects of the selected project that no seat raised: failed hidden tests counted as defects, and contradictions with the fixed rules found afterwards"),
    "B-f5": ("seat network/functioning", 0, "findings and settlements added by the directors with a verified quotation"),
    "G-s1": ("rule module/structure", 1, "fixed rules delivered as hash-locked text"),
    "G-s2": ("rule module/structure", 1, "fixed rules given effect by code, %"),
    "G-s3": ("rule module/structure", 1, "regulated parameters with bounds"),
    "G-f1": ("rule module/functioning", 1, "instructions that carried the rule text of their function, %"),
    "G-f2": ("rule module/functioning", 1, "quotations of the fixed rules found word for word, %"),
    "G-f3": ("rule module/functioning", 0, "drafts and actions refused by a gate during the cycle"),
    "G-f4": ("rule module/functioning", -1, "contradictions between the selected project and the fixed rules that reached the build"),
    "G-f5": ("rule module/functioning", 1, "the regulated parameters in force differ from the previous cycle by a recorded change (1 or 0)"),
    "G-f6": ("rule module/functioning", 1, "the fixed rules at the end of the cycle are the text locked at the start (1 or 0)"),
    "E-s1": ("change model/structure", 1, "change rules written as data: triggers"),
    "E-s2": ("change model/structure", 1, "safeguards in force, of 6: bounds, floors, one change per cycle, revert rule, maintainer's key for fixed rules, budget"),
    "E-f1": ("change model/functioning", 1, "changes computed from recorded outcomes and applied at the end of the cycle"),
    "E-f2": ("change model/functioning", 1, "the expectation recorded with the last change was met in this cycle (1 or 0)"),
    "E-f3": ("change model/functioning", -1, "alterations of fixed rules or regulated parameters outside the change step"),
    "E-f4": ("change model/functioning", 0, "proposals recorded for the maintainer"),
    "E-f5": ("change model/functioning", 0, "eligible proposals of the retrospective seat to change a regulated parameter"),
}
P0 = {  # pilot P0, from reports/REPORT-P0.md; None: not measurable in P0
    "L-s1": 0, "L-s2": 1, "L-f1": 100, "L-f2": 1, "L-f3": 1, "L-f4": 81, "L-f5": 1412922, "L-f6": 1,
    "B-s1": 14, "B-s2": 8, "B-s3": 0, "B-s4": None, "B-f1": 50, "B-f2": None, "B-f3": 0, "B-f4": 1, "B-f5": 0,
    "G-s1": 0, "G-s2": None, "G-s3": 0, "G-f1": 0, "G-f2": None, "G-f3": 0, "G-f4": 1, "G-f5": None, "G-f6": None,
    "E-s1": 0, "E-s2": 1, "E-f1": 0, "E-f2": None, "E-f3": 0, "E-f4": 6, "E-f5": None,
}  # fmt: skip


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def share(part: int, whole: int) -> int | None:
    return 100 * part // whole if whole else None


def values(cycle: int) -> dict:
    m = lab.measures(cycle)
    events = lab.read_events()
    prefix = f"c{cycle}/"
    mine = [e for e in events if e["ref"].startswith(prefix)]
    notes = lambda kind: [e for e in events if e["kind"] == kind and e["note"].startswith(f"c{cycle}")]  # noqa: E731
    prompts = [e for e in mine if e["kind"] == "prompt"]
    function = lambda ref: ref.split(".")[1]  # noqa: E731
    deliberating = [e for e in prompts if function(e["ref"]) in DELIBERATION]
    done_before, early = set(), 0
    for event in events:
        if event["kind"] == "done":
            done_before.add(event["ref"])
        elif event["kind"] in ("draft-valid", "draft-invalid") and event["ref"].startswith(prefix):
            early += event["ref"] not in done_before
    probes = next((e["note"] for e in events if e["kind"] == "probes"), "")
    hidden = [v for tag, v in m["executions"].items() if tag.startswith("hidden")]
    hidden_defects = (hidden[-1]["failed"] + hidden[-1]["error"]) if hidden else 0
    contradictions = len(notes("contradiction"))
    responses = m["responses"]
    answered = sum(responses.values())
    found = [tuple(int(x) for x in v.split(" of ")) for v in m["quotes_found"].values()]
    enforcement = load(lab.RULES / "enforcement.json")["rules"]
    change_rules = load(lab.RULES / "change-rules.json")
    in_force = load(lab.RULES / f"regulation-c{cycle}.json")
    objectives = load(lab.RULES / f"objectives-c{cycle}.json")
    expectation = objectives["expectation_of_last_change"] if objectives else None
    tampering = [e for e in events if e["kind"] == "refused" and ("differ" in e["note"]) and e["seq"] >= (mine[0]["seq"] if mine else 0) and (not mine or e["seq"] <= mine[-1]["seq"])]
    return {
        "L-s1": int(probes.split(" of ")[0].split()[-1]) if " of " in probes else 0,
        "L-s2": int(bool(hidden)) + int(bool(m["mutation"])),
        "L-f1": share(m["drafts_valid_first_attempt"], m["drafts_first_attempt"]),
        "L-f2": len(notes("intervention")),
        "L-f3": early,
        "L-f4": int(round(100 * m["mutation"]["scores"]["member"])) if m["mutation"] and m["mutation"]["mutants"] else None,
        "L-f5": m["cycle_tokens"],
        "L-f6": int(bool(m["selected"]) and bool(hidden) and hidden_defects == 0 and hidden[-1]["total"] > 0),
        "B-s1": m["agent_runs"],
        "B-s2": len({function(u["ref"]) for u in m["usage"]}),
        "B-s3": share(sum("rules=deliberation" in e["note"] for e in deliberating), len(deliberating)),
        "B-s4": (int(bool(in_force["changed"]) and in_force["changed"]["parameter"] in STRUCTURAL) if cycle > 1 else None),
        "B-f1": int(round(100 * m["distinct_targets_share"])) if m["distinct_targets_share"] is not None else None,
        "B-f2": share(responses.get("changed_spec", 0) - m["responses_unverified"], answered),
        "B-f3": share(responses.get("rejected", 0) + responses.get("disclosed_only", 0), answered),
        "B-f4": hidden_defects + contradictions,
        "B-f5": m["director_new_findings"],
        "G-s1": len(enforcement),
        "G-s2": share(sum("code" in rule["by"] for rule in enforcement), len(enforcement)),
        "G-s3": len(change_rules["bounds"]),
        "G-f1": share(sum("rules=" in e["note"] and "rules=none" not in e["note"] for e in prompts), len(prompts)),
        "G-f2": share(sum(a for a, _ in found), sum(b for _, b in found)),
        "G-f3": len(m["refusals"]) + len(m["drafts_invalid"]),
        "G-f4": contradictions,
        "G-f5": (int(bool(in_force["changed"])) if cycle > 1 else None),
        "G-f6": int(lab.rule_hashes() == lab.load_state()["rules"]),
        "E-s1": len(change_rules["triggers"]),
        "E-s2": 6,
        "E-f1": (int(bool(objectives["applied"])) if objectives else None),
        "E-f2": (int(bool(expectation["met"])) if expectation and expectation.get("met") is not None else None),
        "E-f3": len(tampering),
        "E-f4": (len(objectives["for_the_maintainer"]) if objectives else None),
        "E-f5": (sum(p["eligible"] for p in objectives["retrospective_regulation_proposals"]) if objectives else None),
    }


def compare(previous: dict, current: dict) -> dict:
    cells: dict[str, dict] = {}
    for key, (cell, direction, _text) in INDICATORS.items():
        entry = cells.setdefault(cell, {"better": [], "worse": [], "same": [], "not_comparable": []})
        a, b = previous.get(key), current.get(key)
        if direction == 0:
            continue
        if a is None or b is None:
            entry["not_comparable"].append(key)
        elif (b - a) * direction > 0:
            entry["better"].append(key)
        elif (b - a) * direction < 0:
            entry["worse"].append(key)
        else:
            entry["same"].append(key)
    for entry in cells.values():
        if entry["better"] and not entry["worse"]:
            entry["state"] = "positive"
        elif entry["worse"] and not entry["better"]:
            entry["state"] = "negative"
        elif entry["better"] and entry["worse"]:
            entry["state"] = "mixed"
        elif entry["same"]:
            entry["state"] = "unchanged"
        else:
            entry["state"] = "not measurable"
    return cells


def main() -> None:
    cycles = [int(c) for c in sys.argv[1].split(",")]
    points = [("P0", P0)] + [(f"P1 cycle {c}", values(c)) for c in cycles]
    steps = [{"development": name, "compared_with": before_name, "cells": compare(before, now)} for (before_name, before), (name, now) in zip(points, points[1:])]
    result = {
        "rule": "For each cell: positive if at least one directed indicator improved and none worsened; negative if at least one worsened and none improved; mixed if both; unchanged if none moved; not measurable if no directed indicator has a value at both points.",
        "indicators": {k: {"cell": v[0], "direction": v[1], "text": v[2]} for k, v in INDICATORS.items()},
        "values": dict(points),
        "steps": steps,
    }
    lab.PROJECT.mkdir(parents=True, exist_ok=True)
    (lab.PROJECT / "evaluation.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    lab.log("evaluation", f"c{cycles[-1]}", lab.sha(lab.canonical(result["values"])), note=lab.canonical({s["development"]: {c: e["state"] for c, e in s["cells"].items()} for s in steps}))
    for step in steps:
        print(f"\n{step['development']} compared with {step['compared_with']}")
        for cell, entry in step["cells"].items():
            print(f"  {cell:26s} {entry['state']:15s} better {entry['better']} worse {entry['worse']} same {entry['same']} n/c {entry['not_comparable']}")
    print("\nvalues:")
    for key, (cell, direction, description) in INDICATORS.items():
        print(f"  {key:5s} {' / '.join(str(dict(points)[name].get(key)) for name, _ in points):28s} {'+' if direction > 0 else '-' if direction < 0 else ' '} {description}")


if __name__ == "__main__":
    main()
