#!/usr/bin/env python3
"""Replay of proposed corrections on the stored records of pilot P1.

Reads a copy of the run directory (artifacts/P1) and writes nothing into it. No model takes
part. Every figure is recomputed by this file from events.jsonl, records/, rules/ and
project/; the tooling of the run (tooling/lab.py) is not imported.

Usage:
    python replay.py <run directory> [--run-module] [--json FILE]

With --run-module the frozen module of cycle 2, which a member wrote, is executed on four
inputs (part F). Do that only in a disposable environment.

Parts:
    A  figures quoted by the review, recomputed
    B  C10: a budget check that looks ahead, replayed at the two build gates
    C  C11: the budget of a cycle derived from the costs measured in P1
    D  C12: the change step after cycle 1 with the retrospective function kept
    E  C13: the expectation of the first change, judged on a complete cycle only
    F  C16: mutants counted by tests that pass on the frozen module; threshold tests
    G  C17: executions allowed only for the hash of an accepted module
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

# Bounds of the run: RUN-11 in rules/run-rules.md gives the two budgets; the plan
# (reports/PILOT-P1-PLAN.md, budgets) gives the reserve for one seat and the share of the
# cycle budget at which the retrospective seat is skipped.
CYCLE_BUDGET = 1_150_000
RUN_BUDGET = 2_300_000
RESERVE = 100_000
SOFT = Fraction(4, 5)

DELIBERATING = ("generator", "critic", "reviser", "director", "retro")
BUILD = ("coder", "tester", "verifier")
PHASE_OF = {
    "generator": "1 proposals",
    "critic": "2 review",
    "reviser": "3 revision",
    "director": "4 direction",
    "coder": "6 build",
    "tester": "6 build",
    "debugger": "6 build",
    "verifier": "7 verification",
    "retro": "8 retrospective",
}


def mean(values: Any) -> int:
    """Arithmetic mean of whole numbers, rounded half up to a whole number."""
    items = list(values)
    return int(Fraction(sum(items), len(items)) + Fraction(1, 2))


def load_events(run: Path) -> list[dict[str, Any]]:
    with (run / "events.jsonl").open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def load_records(run: Path, cycle: int, kind: str) -> list[dict[str, Any]]:
    files = sorted((run / "records" / f"c{cycle}").glob(f"{kind}-*.json"))
    return [json.loads(path.read_text(encoding="utf-8")) for path in files]


def split_ref(ref: str) -> tuple[int, str, str, int]:
    """'c2/K.coder.a2' -> (2, 'K', 'coder', 2)."""
    cycle, rest = ref.split("/")
    seat, function, attempt = rest.split(".")
    return int(cycle[1:]), seat, function, int(attempt[1:])


def usage(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for event in events:
        if event["kind"] != "done":
            continue
        cycle, seat, function, attempt = split_ref(event["ref"])
        payload = json.loads(event["payload"])
        rows.append(
            {
                "seq": event["seq"],
                "ref": event["ref"],
                "cycle": cycle,
                "seat": seat,
                "function": function,
                "attempt": attempt,
                "tokens": payload["tokens"],
                "model": payload["model"],
            }
        )
    return rows


def used_before(runs: list[dict[str, Any]], seq: int, cycle: int | None = None) -> int:
    return sum(
        run["tokens"]
        for run in runs
        if run["seq"] < seq and (cycle is None or run["cycle"] == cycle)
    )


def refused_as_written(function: str, used_cycle: int, used_run: int) -> str:
    """The reason for which RUN-11, applied as written, refuses an instruction, or ''."""
    if function == "retro" and used_cycle >= SOFT * CYCLE_BUDGET:
        return "retrospective skipped at 80 % of the cycle budget"
    if used_cycle + RESERVE > CYCLE_BUDGET:
        return "cycle budget"
    if used_run + RESERVE > RUN_BUDGET:
        return "run cap"
    return ""


def function_costs(runs: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    table: dict[str, dict[str, Any]] = {}
    for function in (*DELIBERATING, *BUILD):
        tokens = [run["tokens"] for run in runs if run["function"] == function]
        table[function] = {
            "runs": len(tokens),
            "mean": mean(tokens),
            "min": min(tokens),
            "max": max(tokens),
        }
    return table


# --------------------------------------------------------------------------------------
# A. Figures quoted by the review
# --------------------------------------------------------------------------------------


def part_a(run: Path, events: list[dict[str, Any]], runs: list[dict[str, Any]]) -> dict[str, Any]:
    total = sum(item["tokens"] for item in runs)
    deliberating = [item["tokens"] for item in runs if item["function"] in DELIBERATING]
    build = [item["tokens"] for item in runs if item["function"] in BUILD]
    cycle_2 = sum(item["tokens"] for item in runs if item["cycle"] == 2)
    rankings = {
        cycle: [
            sorted((row["proposal"], row["rank"]) for row in record["body"]["ranking"])
            for record in load_records(run, cycle, "ranking")
        ]
        for cycle in (1, 2)
    }
    first = json.loads((run / "project/c2/mutation-first.json").read_text(encoding="utf-8"))
    return {
        "agent_runs": len(runs),
        "total_tokens": total,
        "over_plan_cap": total - RUN_BUDGET,
        "over_plan_cap_percent": round(100 * (total - RUN_BUDGET) / RUN_BUDGET, 2),
        "under_2_500_000": total < 2_500_000,
        "mean_deliberating": mean(deliberating),
        "deliberating_runs": len(deliberating),
        "mean_build": mean(build),
        "build_runs": len(build),
        "dearest_run": max(runs, key=lambda item: item["tokens"])["ref"],
        "dearest_run_tokens": max(item["tokens"] for item in runs),
        "cycle_2_tokens": cycle_2,
        "cycle_2_under_objective": cycle_2 <= CYCLE_BUDGET,
        "debugger_runs": sum(item["function"] == "debugger" for item in runs),
        "rankings_identical": {
            f"c{cycle}": all(ranking == pair[0] for ranking in pair)
            for cycle, pair in rankings.items()
        },
        "first_mutation_count_member": first["killed"]["member"],
        "first_mutation_count_of": first["mutants"],
    }


# --------------------------------------------------------------------------------------
# B. C10: a budget check that looks ahead
# --------------------------------------------------------------------------------------


def reserve_paths(retrospective_on: bool, debug_rounds: int) -> dict[str, list[str]]:
    tail = ["retro"] if retrospective_on else []
    return {
        # the path of retrospective-02: first attempts of the mandatory seats
        "mandatory seats": ["coder", "tester", "verifier", *tail],
        # the path of the review: one restatement and the debugging rounds allowed as well
        "complete path": [
            "coder",
            "tester",
            "coder",
            *(["debugger"] * debug_rounds),
            "verifier",
            *tail,
        ],
    }


def cost_models(
    runs: list[dict[str, Any]], costs: dict[str, dict[str, Any]], seq: int
) -> dict[str, Any]:
    """Cost of one reserved run of a function, under four ways of estimating it."""
    before = [item["tokens"] for item in runs if item["seq"] < seq]
    so_far = max(RESERVE, mean(before))
    build_mean = mean(item["tokens"] for item in runs if item["function"] in BUILD)
    build_max = max(item["tokens"] for item in runs if item["function"] in BUILD)
    dearest = max(item["tokens"] for item in runs)
    functions = ("coder", "tester", "verifier", "retro", "debugger")
    return {
        # retrospective-02: the larger of the reserve and the mean of the runs so far;
        # the only model that uses nothing recorded after the gate
        "mean of the runs so far": dict.fromkeys(functions, so_far),
        # hindsight: the means of the whole run; the debugger never ran and is ASSUMED to
        # cost what a build seat costs on average
        "means of P1 by function": {
            **{f: costs[f]["mean"] for f in functions if f != "debugger"},
            "debugger": build_mean,
        },
        "maxima of P1 by function": {
            **{f: costs[f]["max"] for f in functions if f != "debugger"},
            "debugger": build_max,
        },
        # the stress case of the review: every reserved run at the cost of the dearest run
        "dearest run of P1 for every seat": dict.fromkeys(functions, dearest),
    }


def part_b(
    events: list[dict[str, Any]],
    runs: list[dict[str, Any]],
    costs: dict[str, dict[str, Any]],
    regulation: dict[int, dict[str, Any]],
) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for cycle in (1, 2):
        gate = min(
            event["seq"]
            for event in events
            if event["kind"] == "prompt" and split_ref(event["ref"])[:3] == (cycle, "K", "coder")
        )
        used_cycle, used_run = used_before(runs, gate, cycle), used_before(runs, gate)
        after = sum(
            item["tokens"] for item in runs if item["cycle"] == cycle and item["seq"] > gate
        )
        rounds = regulation[cycle]["debug_rounds_max"]
        cases = {"as it ran": regulation[cycle]["retrospective"] == "on"}
        if not cases["as it ran"]:
            cases["with the retrospective seat kept (C12)"] = True
        rows = []
        for case, retrospective_on in cases.items():
            for path_name, path in reserve_paths(retrospective_on, rounds).items():
                for model_name, model in cost_models(runs, costs, gate).items():
                    reserve = sum(model[function] for function in path)
                    need_cycle, need_run = used_cycle + reserve, used_run + reserve
                    rows.append(
                        {
                            "case": case,
                            "path": path_name,
                            "reserved_runs": len(path),
                            "cost_model": model_name,
                            "reserve": reserve,
                            "cycle_budget_needed": need_cycle,
                            "run_cap_needed": need_run,
                            "verdict": (
                                "build"
                                if need_cycle <= CYCLE_BUDGET and need_run <= RUN_BUDGET
                                else "not built: budget ("
                                + " and ".join(
                                    name
                                    for name, over in (
                                        ("cycle budget", need_cycle > CYCLE_BUDGET),
                                        ("run cap", need_run > RUN_BUDGET),
                                    )
                                    if over
                                )
                                + ")"
                            ),
                        }
                    )
        result[f"c{cycle}"] = {
            "gate_event": gate,
            "runs_so_far_in_the_run": sum(item["seq"] < gate for item in runs),
            "used_in_cycle": used_cycle,
            "used_in_run": used_run,
            "spent_after_the_gate_as_it_ran": after,
            "rows": rows,
        }
    return result


# --------------------------------------------------------------------------------------
# C. C11: the budget of a cycle derived from measured costs
# --------------------------------------------------------------------------------------


def part_c(runs: list[dict[str, Any]], costs: dict[str, dict[str, Any]]) -> dict[str, Any]:
    build_mean = mean(item["tokens"] for item in runs if item["function"] in BUILD)
    build_max = max(item["tokens"] for item in runs if item["function"] in BUILD)
    dearest = max(item["tokens"] for item in runs)
    complete = reserve_paths(True, 2)["complete path"]
    out: dict[str, Any] = {"by_function": costs, "debugger": "never ran in P1: its cost is assumed"}
    for directors in (2, 1):
        deliberation = (
            ["generator"] * 2 + ["critic"] * 2 + ["reviser"] * 2 + ["director"] * directors
        )
        seats = deliberation + complete
        out[f"cycle_with_{directors}_director(s)"] = {
            "runs_reserved": len(seats),
            "at_means": sum(costs[f]["mean"] if f != "debugger" else build_mean for f in seats),
            "at_maxima": sum(costs[f]["max"] if f != "debugger" else build_max for f in seats),
            "every_run_at_the_dearest": dearest * len(seats),
        }
    return out


# --------------------------------------------------------------------------------------
# D. C12: the change step after cycle 1 with the retrospective function kept
# --------------------------------------------------------------------------------------


def measures_for_triggers(run: Path, runs: list[dict[str, Any]], cycle: int) -> dict[str, Any]:
    proposals = load_records(run, cycle, "proposal")
    tasks = [record["body"]["task"] for record in proposals]
    rankings = load_records(run, cycle, "ranking")
    firsts = {
        next(row["proposal"] for row in record["body"]["ranking"] if row["rank"] == 1)
        for record in rankings
    }
    added = sum(
        sum(bool(item["quote_found"]) for item in record["body"]["new_findings"])
        + sum(
            item["status"] == "settled" and bool(item["quote_found"])
            for item in record["body"]["decisions"]
        )
        for record in rankings
    )
    mutation = json.loads((run / f"project/c{cycle}/mutation.json").read_text(encoding="utf-8"))
    killed, mutants = mutation["killed"], mutation["mutants"]
    return {
        "cycle_tokens": sum(item["tokens"] for item in runs if item["cycle"] == cycle),
        "distinct_targets_share": len(set(tasks)) / len(tasks),
        "directors": len(rankings),
        "directors_agree": len(firsts) == 1,
        "director_new_findings": added,
        "mutation_gap": (killed["hidden"] - killed["member"]) / mutants,
    }


def fired(measures: dict[str, Any]) -> list[str]:
    """The triggers of rules/change-rules.json, in their order."""
    out = []
    if measures["cycle_tokens"] > CYCLE_BUDGET:
        out.append("EV-BUDGET")
    if measures["distinct_targets_share"] < 0.75:
        out.append("EV-DIVERSITY")
    if (
        measures["directors"] == 2
        and measures["directors_agree"]
        and measures["director_new_findings"] == 0
    ):
        out.append("EV-DIRECTION")
    if measures["mutation_gap"] >= 0.10:
        out.append("EV-VERIFY")
    return out


def part_d(
    run: Path,
    events: list[dict[str, Any]],
    runs: list[dict[str, Any]],
    regulation: dict[int, dict[str, Any]],
) -> dict[str, Any]:
    measures = measures_for_triggers(run, runs, 1)
    triggers = fired(measures)
    stored = json.loads((run / "rules/objectives-c1.json").read_text(encoding="utf-8"))
    proposals = [
        {
            "id": record["id"],
            "kind": record["body"]["kind"],
            "parameter": record["body"]["parameter"],
            "value": record["body"]["value"],
            "eligible": record["body"].get("eligible", False),
            "expected_effect_first_sentence": record["body"]["expected_effect"].split(". ")[0]
            + ".",
        }
        for record in load_records(run, 1, "retrospective")
    ]
    eligible = [item for item in proposals if item["kind"] == "regulation" and item["eligible"]]
    # C12 needs to know which measure a proposal addresses. The form of P1 has no field for
    # it; this table is a reading of the proposal's own first sentence on its effect.
    addresses = {"P1/c1/retrospective-01": "cycle_tokens"}
    trigger_measure = {"EV-BUDGET": "cycle_tokens"}
    same_measure = [
        item
        for item in eligible
        if triggers and addresses.get(item["id"]) == trigger_measure.get(triggers[0])
    ]
    applied_c12 = (
        {
            "parameter": same_measure[0]["parameter"],
            "from": 2,
            "to": int(same_measure[0]["value"]),
            "source": same_measure[0]["id"],
        }
        if same_measure
        else None
    )
    # What cycle 2 would have met under RUN-11 as written with the second director switched
    # off: its recorded cost is taken out, every other recorded cost is left as it was.
    second_director = next(item for item in runs if item["cycle"] == 2 and item["seat"] == "D-2")
    gates: list[dict[str, Any]] = []
    for event in events:
        if event["kind"] not in ("prompt", "refused"):
            continue
        cycle, _seat, function, _attempt = split_ref(event["ref"])
        if cycle != 2 or function not in ("coder", "tester", "debugger", "verifier"):
            continue
        happened = (
            "refused (" + event["note"].split(":")[0] + ")"
            if event["kind"] == "refused"
            else "issued"
        )
        known = next((item for item in gates if item["instruction"] == event["ref"]), None)
        if known:
            if not known["as_it_ran"].endswith(happened):
                known["as_it_ran"] += ", then " + happened
            continue
        used_cycle = used_before(runs, event["seq"], 2) - second_director["tokens"]
        used_run = used_before(runs, event["seq"]) - second_director["tokens"]
        gates.append(
            {
                "instruction": event["ref"],
                "as_it_ran": happened,
                "used_in_cycle_with_one_director": used_cycle,
                "used_in_run_with_one_director": used_run,
                "run_11_as_written_with_one_director": refused_as_written(
                    function, used_cycle, used_run
                )
                or "starts",
            }
        )
    verifier_gate = next(item for item in gates if ".verifier." in item["instruction"])
    # The debugging round would have run before the hidden tests; its cost is not known.
    verifier_gate["run_11_as_written_with_one_director"] = (
        "depends on the cost of the debugging round before it: see the two bounds below"
    )
    return {
        "measures_c1": measures,
        "triggers_fired": triggers,
        "same_as_stored_objectives": triggers == stored["triggers_fired"],
        "applied_as_it_ran": stored["applied"],
        "retrospective_proposals": proposals,
        "carried_into_the_next_step_as_it_ran": json.loads(
            (run / "rules/objectives-c2.json").read_text(encoding="utf-8")
        )["retrospective_regulation_proposals"],
        "applied_under_c12": applied_c12,
        "regulation_c2_under_c12": {
            **regulation[1],
            **({applied_c12["parameter"]: applied_c12["to"]} if applied_c12 else {}),
        },
        "saving_as_it_ran": next(
            item["tokens"] for item in runs if item["cycle"] == 1 and item["function"] == "retro"
        ),
        "saving_under_c12_at_the_cost_recorded_in_c2": second_director["tokens"],
        "cycle_2_gates_with_one_director": gates,
        "debugger_may_cost_at_most_for_the_hidden_tests_to_start": {
            "by_the_cycle_budget": CYCLE_BUDGET
            - RESERVE
            - verifier_gate["used_in_cycle_with_one_director"],
            "by_the_run_cap": RUN_BUDGET - RESERVE - verifier_gate["used_in_run_with_one_director"],
        },
    }


# --------------------------------------------------------------------------------------
# E. C13: an expectation is judged on a complete cycle only
# --------------------------------------------------------------------------------------


def beyond_the_rule(
    events: list[dict[str, Any]], runs: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Instructions that were issued although RUN-11, as written, refuses them."""
    out = []
    for event in events:
        if event["kind"] != "prompt":
            continue
        cycle, _seat, function, _attempt = split_ref(event["ref"])
        reason = refused_as_written(
            function, used_before(runs, event["seq"], cycle), used_before(runs, event["seq"])
        )
        if reason:
            out.append(
                {
                    "event": event["seq"],
                    "instruction": event["ref"],
                    "cycle": cycle,
                    "reason": reason,
                }
            )
    return out


def part_e(run: Path, events: list[dict[str, Any]], runs: list[dict[str, Any]]) -> dict[str, Any]:
    tokens = {
        cycle: sum(item["tokens"] for item in runs if item["cycle"] == cycle) for cycle in (1, 2)
    }
    issued = beyond_the_rule(events, runs)
    executions = load_records(run, 2, "execution")
    failing = [
        {
            "execution": record["body"]["tag"],
            "failed": record["body"]["total"] - record["body"]["passed"],
        }
        for record in executions
        if record["body"]["tag"] == "member-r0b"
    ]
    debugger_refused = [
        event["seq"]
        for event in events
        if event["kind"] == "refused" and ".debugger." in event["ref"]
    ]
    debugger_ran = any(item["function"] == "debugger" and item["cycle"] == 2 for item in runs)
    reasons = []
    if failing and failing[0]["failed"] and not debugger_ran:
        reasons.append(
            f"a mandatory function was not served: {failing[0]['failed']} test of the tester "
            f"failed on the accepted module and the debugger was refused "
            f"(events {debugger_refused})"
        )
    for item in issued:
        if item["cycle"] == 2:
            reasons.append(
                f"instruction {item['instruction']} was issued beyond RUN-11 as written "
                f"({item['reason']})"
            )
    by_phase: dict[str, dict[int, int]] = {}
    for item in runs:
        by_phase.setdefault(PHASE_OF[item["function"]], {1: 0, 2: 0})[item["cycle"]] += item[
            "tokens"
        ]
    attribution = [
        {"phase": phase, "c1": values[1], "c2": values[2], "difference": values[2] - values[1]}
        for phase, values in sorted(by_phase.items())
    ]
    return {
        "expectation": "cycle_tokens of the next cycle <= cycle_budget",
        "cycle_2_tokens": tokens[2],
        "cycle_budget": CYCLE_BUDGET,
        "as_it_ran": "met",
        "under_c13": "not assessed" if reasons else "met",
        "reasons": reasons,
        "baseline_cycle_1_tokens": tokens[1],
        "baseline_also_beyond_the_rule": [item for item in issued if item["cycle"] == 1],
        "difference_c2_minus_c1": tokens[2] - tokens[1],
        "attribution_by_phase": attribution,
        "note": "the debugging round that was due in cycle 2 did not run: "
        "its cost is missing from cycle 2",
    }


# --------------------------------------------------------------------------------------
# F. C16: mutants and threshold tests
# --------------------------------------------------------------------------------------


def arm(tasks: int, solved: int) -> dict[str, list[int]]:
    return {f"t{index:04d}": [1 if index < solved else 0] for index in range(tasks)}


def part_f(run: Path, run_module: bool) -> dict[str, Any]:
    first = json.loads((run / "project/c2/mutation-first.json").read_text(encoding="utf-8"))
    corrected = json.loads((run / "project/c2/mutation.json").read_text(encoding="utf-8"))
    steps = [
        a["member"]["failed"] - b["member"]["failed"]
        for a, b in zip(first["rows"], corrected["rows"], strict=True)
    ]
    out: dict[str, Any] = {
        "same_mutants_in_both_counts": all(
            (a["mutant"], a["line"], a["change"]) == (b["mutant"], b["line"], b["change"])
            for a, b in zip(first["rows"], corrected["rows"], strict=True)
        ),
        "first_count_member": first["killed"]["member"],
        "counted_by_tests_that_pass_on_the_frozen_module": sum(
            row["member"]["failed"] > 0 for row in corrected["rows"]
        ),
        "hidden_identical_in_both_counts": all(
            a["hidden"] == b["hidden"]
            for a, b in zip(first["rows"], corrected["rows"], strict=True)
        ),
        "failing_test_still_fails_on_n_mutants": steps.count(1),
        "failing_test_passes_on_n_mutants": steps.count(0),
        "survive_both_files": [
            f"{row['mutant']} line {row['line']} {row['change']}"
            for row in corrected["rows"]
            if not row["member"]["killed"] and not row["hidden"]["killed"]
        ],
    }
    if not run_module:
        out["threshold_tests"] = "not run: pass --run-module in a disposable environment"
        return out
    source = (run / "project/c2/paired_bootstrap.py").read_text(encoding="utf-8")
    line = source.splitlines()[119]
    assert "Fraction(1, 20)" in line, line  # line 120, the point of mutant M40
    assert source.count("Fraction(1, 20)") == 1
    variants = {
        "frozen module": source,
        "threshold 1/21 (mutant M40)": source.replace("Fraction(1, 20)", "Fraction(1, 21)"),
        "threshold 1/19": source.replace("Fraction(1, 20)", "Fraction(1, 19)"),
    }
    cases = {
        "difference 0.049: below the threshold": (
            arm(1000, 249),
            arm(1000, 200),
            "below_threshold",
        ),
        "difference exactly 1/20: admitted": (arm(1000, 250), arm(1000, 200), "admit"),
        "difference 0.051: admitted": (arm(1000, 251), arm(1000, 200), "admit"),
        "difference 0.053: admitted": (arm(1000, 253), arm(1000, 200), "admit"),
    }
    table: dict[str, dict[str, str]] = {}
    for variant, text in variants.items():
        space: dict[str, Any] = {"__name__": "replayed_module"}
        exec(compile(text, "paired_bootstrap.py", "exec"), space)  # noqa: S102
        table[variant] = {}
        for case, (x, y, expected) in cases.items():
            label = space["compare"](x, y, 20261129)["label"]
            table[variant][case] = label + ("" if label == expected else "  <- test fails")
    out["threshold_tests"] = table
    return out


# --------------------------------------------------------------------------------------
# G. C17: executions bound to the hash of an accepted module
# --------------------------------------------------------------------------------------


def part_g(run: Path) -> list[dict[str, Any]]:
    out = []
    for cycle in (1, 2):
        accepted = {record["body"]["sha256"] for record in load_records(run, cycle, "code")}
        for record in sorted(load_records(run, cycle, "execution"), key=lambda item: item["seq"]):
            digest = record["body"]["module_sha256"]
            out.append(
                {
                    "cycle": cycle,
                    "execution": record["body"]["tag"],
                    "module_sha256": digest[:12],
                    "under_c17": (
                        "allowed"
                        if digest in accepted
                        else "refused: no accepted module has this hash"
                    ),
                }
            )
    return out


# --------------------------------------------------------------------------------------


def show(title: str, value: Any, indent: int = 0) -> None:
    pad = "  " * indent
    if isinstance(value, dict):
        print(f"{pad}{title}:")
        for key, item in value.items():
            show(str(key), item, indent + 1)
    elif isinstance(value, list) and value and isinstance(value[0], dict):
        print(f"{pad}{title}:")
        for item in value:
            print(f"{pad}  - " + "; ".join(f"{key}={val}" for key, val in item.items()))
    else:
        print(f"{pad}{title}: {value}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("run", type=Path, help="the stored run directory, for example artifacts/P1")
    parser.add_argument(
        "--run-module", action="store_true", help="execute the frozen module (part F)"
    )
    parser.add_argument("--json", type=Path, help="also write the results to this file")
    arguments = parser.parse_args()
    run: Path = arguments.run

    rule_text = (run / "rules/run-rules.md").read_text(encoding="utf-8")
    assert "1,150,000 tokens per cycle" in rule_text and "2,300,000 in all" in rule_text

    events = load_events(run)
    runs = usage(events)
    costs = function_costs(runs)
    regulation = {
        cycle: json.loads((run / f"rules/regulation-c{cycle}.json").read_text(encoding="utf-8"))[
            "parameters"
        ]
        for cycle in (1, 2)
    }
    results = {
        "source": {
            "events": len(events),
            "events_sha256": hashlib.sha256((run / "events.jsonl").read_bytes()).hexdigest(),
            "bounds": {
                "cycle_budget": CYCLE_BUDGET,
                "run_cap": RUN_BUDGET,
                "reserve_for_one_seat": RESERVE,
            },
        },
        "A_figures_of_the_review": part_a(run, events, runs),
        "B_c10_budget_check_that_looks_ahead": part_b(events, runs, costs, regulation),
        "C_c11_budget_from_measured_costs": part_c(runs, costs),
        "D_c12_change_step_after_cycle_1": part_d(run, events, runs, regulation),
        "E_c13_expectation_on_a_complete_cycle": part_e(run, events, runs),
        "F_c16_mutants_and_threshold_tests": part_f(run, arguments.run_module),
        "G_c17_executions_bound_to_a_hash": part_g(run),
    }
    for title, value in results.items():
        show(title, value)
        print()
    if arguments.json:
        arguments.json.write_text(
            json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
