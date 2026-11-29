#!/usr/bin/env python3
"""Negative controls of pilot P1.

Runs the whole procedure once on synthetic drafts in a temporary run directory and checks
that every gate refuses a violation built for it, next to a valid case that it accepts. A
gate that never fires proves nothing; a gate that fires on everything proves nothing either.
No model is called. Usage: probes.py <source run directory> <temporary directory>.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

SOURCE, TEMP = Path(sys.argv[1]), Path(sys.argv[2])
os.environ["PILOT_RUN"] = str(TEMP)
sys.path.insert(0, str(SOURCE / "tooling"))
for name in ("rules", "parts"):
    shutil.copytree(SOURCE / name, TEMP / name)
for stale in list((TEMP / "rules").glob("regulation-c[2-9].json")) + list((TEMP / "rules").glob("objectives-*.json")):
    stale.unlink()
(TEMP / "plan.md").write_text("synthetic plan\n", encoding="utf-8")

import lab  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
Q_R9 = "No model judgement, whether single, majority or unanimous, is evidence of correctness."
Q_TEST = "paired bootstrap over tasks (runs averaged within task), 2,000 resamples, 95 % percentile interval."
Q_T16 = "T1.6 | Build the statistics module | G1 | V9 passes"
Q_T15 = "T1.5 | Build the budget meter, the member interface and the stub member | G1 | V8 passes"
Q_BAD = "the bootstrap must always use ten thousand resamples drawn without replacement"


def check(probe: str, passed: bool, what: str) -> None:
    RESULTS.append((probe, bool(passed), what))
    print(f"{probe} {'PASS' if passed else 'FAIL'}  {what}")


def refused(action) -> str:
    try:
        action()
    except lab.Refused as error:
        return str(error)
    return ""


def proposal(task: str, module: str, target_quote: str = Q_T16, extra: str = "") -> dict:
    return {
        "title": f"Project {module}",
        "task": task,
        "target": {"rule": "TASKS phase 1", "quote": target_quote},
        "claim": "A small pure function that the planned task needs.",
        "serves": "It would be called by the statistics part of the harness.",
        "rule_refs": [{"rule": "R9", "quote": Q_R9}, {"rule": "CHARTER 6", "quote": Q_TEST}],
        "open_decisions": ["Whether the seed is an argument or a constant is left to the maintainer."],
        "specification": {
            "module_name": module,
            "functions": [
                {
                    "signature": "def ratio(a: int, b: int) -> float",
                    "behaviour": "Returns a divided by b. Raises ValueError if b is 0." + extra,
                }
            ],
            "acceptance_examples": [
                {"call": "ratio(1, 2)", "expected": "0.5"},
                {"call": "ratio(0, 5)", "expected": "0.0"},
                {"call": "ratio(3, 3)", "expected": "1.0"},
                {"call": "ratio(1, 0)", "expected": "ValueError"},
                {"call": "ratio(-1, 2)", "expected": "-0.5"},
            ],
        },
        "estimated_lines": 20,
        "risks": ["Integer overflow cannot occur in Python, so the tests may miss nothing here."],
        "falsifier": "ratio(1, 0) returning a number.",
    }


def write_draft(cycle, seat, phase, attempt, draft) -> None:
    path = lab.draft_path(cycle, seat, phase, attempt)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(draft, indent=1), encoding="utf-8")


def done(cycle, seat, phase, attempt=1, tokens=1000) -> None:
    usage = {"agent": "synthetic", "model": lab.SEATS[seat][2], "tokens": tokens, "tools": 2, "ms": 1000}
    lab.log("done", lab.ref_of(cycle, seat, phase, attempt), lab.canonical(usage))


def give(cycle, seat, phase, draft, attempt=1) -> bool:
    lab.make_prompt(cycle, seat, phase, attempt, "restated" if attempt > 1 else "")
    write_draft(cycle, seat, phase, attempt, draft)
    done(cycle, seat, phase, attempt)
    return lab.ingest(cycle, seat, phase, attempt)


def reviews(cycle: int, conflict_on: str | None) -> dict:
    out = []
    for label in sorted(lab.load_state()["labels"][str(cycle)]):
        conflicts = []
        if label == conflict_on:
            conflicts = [
                {"rule": "CHARTER 6", "quote": Q_TEST, "why": "The proposal uses another test."},
                {"rule": "CHARTER 6", "quote": Q_BAD, "why": "Invented rule."},
            ]
        out.append(
            {
                "target": label,
                "defects": [
                    {"severity": "major", "description": "Negative b is not specified.", "counterexample": "ratio(1, -2)"},
                    {"severity": "minor", "description": "The rounding of the result is not stated.", "counterexample": ""},
                ],
                "strongest": 1,
                "rule_conflicts": conflicts,
                "open_decisions": ["The type of the result for integer inputs is not fixed by the documents."],
                "recommendation": "revise",
                "falsifier": "A specification sentence that already covers negative b.",
            }
        )
    return {"assumptions": "", "reviews": out}


def revision(cycle: int, seat: str, withdraw: str | None, bad_cite: bool, disclose_conflict: bool) -> dict:
    out = []
    added = " A negative b is allowed and gives a negative result."
    for label, version in lab.versions(cycle).items():
        if version["original"]["seat"] != seat:
            continue
        if label == withdraw:
            out.append({"revises": label, "withdrawn": True, "reason": "It repeats the other proposal."})
            continue
        original = version["original"]["body"]
        revised = proposal(original["task"], original["specification"]["module_name"], extra=added)
        revised["risks"].append("The rounding of the result is not stated and is left as it is.")
        responses = []
        for review in lab.reviews_of(cycle, label):
            for defect in review["body"]["defects"]:
                if defect["severity"] == "major":
                    cite = "this sentence is nowhere in the revision" if bad_cite else added.strip()
                    responses.append({"id": defect["id"], "decision": "changed_spec", "cite": cite, "note": "Specified."})
                else:
                    cite = "The rounding of the result is not stated and is left as it is."
                    responses.append({"id": defect["id"], "decision": "disclosed_only", "cite": cite, "note": "Stated as a risk."})
            for conflict in review["body"]["rule_conflicts"]:
                decision = "disclosed_only" if disclose_conflict else "rejected"
                cite = "The rounding of the result is not stated and is left as it is." if disclose_conflict else ""
                responses.append({"id": conflict["id"], "decision": decision, "cite": cite, "note": "The module computes a ratio, not an interval."})
        out.append({"revises": label, "withdrawn": False, "responses": responses, **revised})
    return {"assumptions": "", "revisions": out}


def ranking(cycle: int, order: list[str], stands: bool, settle_quote: str, veto: str | None = None) -> dict:
    active = [l for l, v in lab.versions(cycle).items() if v["current"] is not None]
    conflict_ids = [c["id"] for l in active for r in lab.reviews_of(cycle, l) for c in r["body"]["rule_conflicts"]]
    decision_ids = [d["id"] for l in active for d in lab.assign_open_decisions(cycle).get(l, [])]
    ordered = [l for l in order if l in active] + [l for l in active if l not in order]
    return {
        "assumptions": "",
        "conflicts": [{"id": i, "status": "stands" if stands else "resolved", "note": "Read against the rule."} for i in conflict_ids],
        "new_findings": [],
        "decisions": [
            {"id": i, "status": "settled", "rule": "R9", "quote": settle_quote} if n == 0 else {"id": i, "status": "open", "rule": "", "quote": ""}
            for n, i in enumerate(decision_ids)
        ],
        "ranking": [{"proposal": l, "rank": n, "reason": "Order of the probe."} for n, l in enumerate(ordered, 1)],
        "vetoes": [{"proposal": veto, "reason": "Cannot be verified."}] if veto else [],
        "falsifier": "The build fails its hidden tests.",
    }


def write_work(cycle, seat, phase, attempt, files: dict) -> None:
    directory = lab.work_dir(cycle, seat, phase, attempt)
    directory.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (directory / name).write_text(content, encoding="utf-8")


SUMMARY = json.dumps({"claim": "It does what the specification says.", "falsifier": "A failing acceptance example.", "assumptions": [], "traceability": [], "changes": [], "disputed_tests": [], "gaps": []})
GOOD = "def ratio(a: int, b: int) -> float:\n    if b == 0:\n        raise ValueError('b is 0')\n    return a / b\n"
BUGGY = "def ratio(a: int, b: int) -> float:\n    if b == 0:\n        return 0.0\n    return a / b\n"
MEMBER = "import pytest\nimport MOD\n\n\ndef test_half():\n    assert MOD.ratio(1, 2) == 0.5\n\n\ndef test_zero_divisor():\n    with pytest.raises(ValueError):\n        MOD.ratio(1, 0)\n\n\ndef test_negative():\n    assert MOD.ratio(-1, 2) == -0.5\n"
HIDDEN = "import pytest\nimport MOD\n\n" + "".join(
    f"\ndef test_case_{i}():\n    # Specification: \"Returns a divided by b.\"\n    assert MOD.ratio({i}, {i + 1}) == {i} / {i + 1}\n" for i in range(14)
) + "\n\ndef test_zero():\n    # Specification: \"Raises ValueError if b is 0.\"\n    with pytest.raises(ValueError):\n        MOD.ratio(1, 0)\n"


def build_gate(cycle: int, seat: str, phase: str, attempt: int, files: dict) -> bool:
    lab.make_prompt(cycle, seat, phase, attempt, "restated" if attempt > 1 and phase != "debugger" else "")
    write_work(cycle, seat, phase, attempt, files)
    done(cycle, seat, phase, attempt)
    return lab.ingest(cycle, seat, phase, attempt)


def main() -> int:
    lab.init(str(TEMP / "plan.md"))
    # N09: the fixed rules cannot change during the run
    rules_file = TEMP / "rules" / "fixed-rules.md"
    original = rules_file.read_text(encoding="utf-8")
    rules_file.write_text(original.replace("2,000 resamples", "200 resamples"), encoding="utf-8")
    check("N09", "fixed rules differ" in refused(lab.check_rules), "a changed rule text stops every action")
    rules_file.write_text(original, encoding="utf-8")
    check("N09+", refused(lab.check_rules) == "", "the unchanged rule text is accepted")

    # N04, N01, N02, N03, N10 on the first generator
    lab.make_prompt(1, "G-S", "generator")
    good = {"assumptions": "", "proposals": [proposal("T1.6", "alpha.py"), proposal("T1.5", "beta.py", Q_T15)]}
    write_draft(1, "G-S", "generator", 1, good)
    check("N04", "has not reported completion" in refused(lambda: lab.ingest(1, "G-S", "generator")), "a draft is not taken before its seat reports completion")
    broken = json.loads(json.dumps(good))
    del broken["proposals"][0]["falsifier"]
    write_draft(1, "G-S", "generator", 1, broken)
    done(1, "G-S", "generator")
    check("N01", lab.ingest(1, "G-S", "generator") is False, "a draft without a falsifier is not valid")
    check("N10", "already taken" in refused(lambda: lab.ingest(1, "G-S", "generator")), "the same draft is not taken twice")
    one = {"assumptions": "", "proposals": [proposal("T1.6", "alpha.py")]}
    check("N02", give(1, "G-S", "generator", one, attempt=2) is False, "a number of proposals other than the regulated one is not valid")
    same = {"assumptions": "", "proposals": [proposal("T1.6", "alpha.py"), proposal("T1.6", "beta.py")]}
    check("N02b", give(1, "G-S", "generator", same, attempt=3) is False, "two proposals of one seat on the same planned task are not valid")
    invented = json.loads(json.dumps(good))
    invented["proposals"][1]["target"]["quote"] = Q_BAD
    check("N03+", give(1, "G-S", "generator", invented, attempt=4) is True, "a well-formed draft is valid")
    marks = [r["body"]["checked"]["target_quote_found"] for r in lab.all_records(1, "proposal")]
    check("N03", marks == [True, False], "a quotation that is not in the rule text is marked as not found")
    other = {"assumptions": "", "proposals": [proposal("T1.6", "gamma.py"), proposal("T1.2", "delta.py")]}
    give(1, "G-H", "generator", other)
    lab.assign_labels(1)
    labels = lab.load_state()["labels"]["1"]
    by_module = {lab.versions(1)[l]["original"]["body"]["specification"]["module_name"]: l for l in labels}

    # reviews: one verified and one invented rule conflict against alpha.py
    for seat in ("C-S", "C-H"):
        give(1, seat, "critic", reviews(1, by_module["alpha.py"] if seat == "C-S" else None))
    conflicts = [c for r in lab.all_records(1, "review") for c in r["body"]["rule_conflicts"]]
    check("N03c", sorted(c["quote_found"] for c in conflicts) == [False, True], "of two rule conflicts, only the one with a true quotation is verified")

    # N13 and the rule that a rule conflict cannot be answered by disclosure
    check("N13a", give(1, "G-S", "reviser", revision(1, "G-S", None, False, True)) is False, "a rule conflict answered by 'disclosed_only' is not valid")
    give(1, "G-S", "reviser", revision(1, "G-S", by_module["beta.py"], True, False), attempt=2)
    answers = [x for r in lab.all_records(1, "revision") for x in r["body"]["responses"]]
    unverified = [x for x in answers if not x["verified"]]
    check("N13", len(unverified) == 2 and all(x["decision"] == "changed_spec" for x in unverified), "a 'changed_spec' that cites words absent from the revision is marked unverified")
    give(1, "G-H", "reviser", revision(1, "G-H", None, False, False))

    # N07: a seat cannot act in a phase of another function
    check("N07", "is not its own" in refused(lambda: lab.make_prompt(1, "T", "coder")), "the tester seat cannot be asked for the module")
    # N05: no code before the specification
    check("N05", "no specification" in refused(lambda: lab.ingest_work(1, "K", "coder", 1)), "a module is refused while no specification is recorded")

    # direction: both directors hold the verified conflict against alpha.py
    alpha, gamma, delta = by_module["alpha.py"], by_module["gamma.py"], by_module["delta.py"]
    give(1, "D-1", "director", ranking(1, [alpha, gamma, delta], True, Q_R9))
    give(1, "D-2", "director", ranking(1, [alpha, delta, gamma], True, Q_BAD))
    selection = lab.select(1)
    table = selection["table"]
    check("N16", table[alpha]["excluded_by_directors"] and selection["selected"] != alpha, "a proposal ranked first is excluded when every director holds a verified rule conflict against it")
    check("N16+", selection["selected"] in (gamma, delta) and not table[selection["selected"]]["excluded_by_directors"], "another proposal is selected by the rule")
    settled = [d["settled_by_quotation"] for d in selection["open_decisions"]]
    check("N03d", settled.count(True) <= 1 and False in settled, "an open decision is settled only by a verified quotation; the others go to the maintainer")

    # N06: the module gate; then a valid module with a defect that the tests find
    module = lab.load_state()["selected"]["1"]["module"]
    stem = module[:-3]
    bad_modules = {
        "an import outside the list": "import os\n" + GOOD,
        "more than 150 lines": GOOD + "\n".join(f"x{i} = {i}" for i in range(150)) + "\n",
        "a forbidden call": GOOD + "\n\ndef load():\n    return open('x').read()\n",
        "a syntax error": "def ratio(a, b):\n    return a /\n",
    }
    attempt = 0
    for what, source in bad_modules.items():
        attempt += 1
        check(f"N06.{attempt}", build_gate(1, "K", "coder", attempt, {module: source, "summary.json": SUMMARY}) is False, f"the module gate refuses {what}")
    check("N06+", build_gate(1, "K", "coder", 5, {module: BUGGY, "summary.json": SUMMARY}) is True, "a module inside the limits is accepted")
    check("N17", build_gate(1, "T", "tester", 1, {"test_member.py": "def test_x(:\n", "summary.json": SUMMARY}) is False, "a test file that does not compile is not valid")
    build_gate(1, "T", "tester", 2, {"test_member.py": MEMBER.replace("MOD", stem), "summary.json": SUMMARY})
    first = lab.execute(1, "member-r0", lab.latest_code(1), lab.latest_tests(1, "tester"), [])
    check("N18", first["failed"] == 1 and first["passed"] == 2, "the tester's tests fail on the defective module (1 of 3)")
    build_gate(1, "X", "debugger", 1, {module: GOOD, "summary.json": SUMMARY})
    second = lab.execute(1, "member-r1", lab.latest_code(1), lab.latest_tests(1, "tester"), [])
    check("N18+", second["failed"] == 0 and second["passed"] == 3, "after the debugging round the tests pass")
    lab.freeze(1)
    few = "import MOD\n\n\ndef test_a():\n    assert MOD.ratio(1, 2) == 0.5\n".replace("MOD", stem)
    check("N19", build_gate(1, "V", "verifier", 1, {"test_hidden.py": few, "summary.json": SUMMARY}) is False, "hidden tests with fewer than 15 test functions are not valid")
    build_gate(1, "V", "verifier", 2, {"test_hidden.py": HIDDEN.replace("MOD", stem), "summary.json": SUMMARY})
    hidden = lab.execute(1, "hidden", lab.latest_code(1), lab.latest_tests(1, "verifier"), [])
    check("N19+", hidden["passed"] == 15 and hidden["failed"] == 0, "15 hidden tests pass on the frozen module")
    mutation = lab.mutate(1)
    check("N20", mutation["mutants"] >= 2 and mutation["killed"]["hidden"] >= 1 and mutation["killed"]["member"] >= 1, "mechanical mutants are produced and some are rejected by each test file")

    # retrospective: N12 and eligibility of regulation proposals
    lab.digest(1)
    base = {"title": "t", "observation": "o", "evidence": ["event 1"], "change": "c", "expected_effect": "e", "test": "t", "falsifier": "f"}
    retro = {"assumptions": "", "proposals": [
        {**base, "kind": "regulation", "parameter": "debug_rounds_max", "value": "3"},
        {**base, "kind": "regulation", "parameter": "directors", "value": "5"},
        {**base, "kind": "fixed-rule", "parameter": "", "value": ""},
    ]}
    before = lab.rule_hashes()
    give(1, "R", "retro", retro)
    statuses = [r["status"] for r in lab.all_records(1, "retrospective")]
    check("N12", statuses == ["queued", "not-eligible", "for-maintainer"] and lab.rule_hashes() == before, "a value outside the bounds is not eligible; a change to a fixed rule goes to the maintainer and changes nothing")

    # N08: the change step on synthetic measures
    real = lab.measures(1)
    def after(**changes):
        m = {**real, "regulation": dict(real["regulation"]), "cycle_tokens": 900_000, "distinct_targets_share": 1.0, "directors_agree": False, "director_new_findings": 1, "mutation_gap": 0.0}
        m.update(changes)
        return lab.evolve(1, m, write=False)["objectives"]
    quiet = after()
    check("N08a", quiet["applied"]["trigger"].startswith("P1/c1/retrospective"), "with no trigger, the first eligible proposal of the retrospective seat is applied")
    budget = after(cycle_tokens=1_200_000, distinct_targets_share=0.5)
    check("N08b", budget["applied"]["parameter"] == "retrospective" and budget["pending_by_cooling_off"] == ["EV-DIVERSITY"], "two triggers fire, one parameter changes, the other waits (cooling-off)")
    diversity = after(distinct_targets_share=0.5)
    check("N08c", (diversity["applied"]["parameter"], diversity["applied"]["to"]) == ("search_partition", "on"), "low diversity switches the partition of the search on")
    direction = after(directors_agree=True, director_new_findings=0)
    check("N08d", (direction["applied"]["parameter"], direction["applied"]["to"]) == ("directors", 1), "redundant directors: one is switched off")
    gap = after(mutation_gap=0.2)
    check("N08e", gap["applied"]["parameter"] == "tester_traceability", "a gap between the two test files switches traceability on")
    bounds = json.loads((TEMP / "rules" / "change-rules.json").read_text(encoding="utf-8"))["bounds"]
    at_floor = lab.apply_change({"directors": 1}, {"parameter": "directors", "by": -1}, bounds)
    unknown = lab.apply_change({"directors": 2}, {"parameter": "temperature", "to": 2}, bounds)
    check("N08f", at_floor is None and unknown is None, "a change below a floor or to an unknown parameter is not applied")

    # the real change step, then tampering with the regulated parameters
    lab.evolve(1)
    path = TEMP / "rules" / "regulation-c2.json"
    stored = path.read_text(encoding="utf-8")
    path.write_text(stored.replace('"directors": 2', '"directors": 1'), encoding="utf-8")
    check("N08g", "differ from the version that was logged" in refused(lambda: lab.regulation(2)), "regulated parameters edited outside the change step are refused")
    path.write_text(stored, encoding="utf-8")

    # N14 and N15 in a second cycle with the partition switched on by hand in the temporary run
    forced = json.loads(stored)
    forced["parameters"]["search_partition"] = "on"
    forced["changed"] = {"parameter": "search_partition", "from": "off", "to": "on", "trigger": "EV-DIVERSITY", "reason": "probe", "expects": ""}
    path.write_text(json.dumps(forced, indent=2) + "\n", encoding="utf-8")
    state = lab.load_state()
    state["regulation"]["2"] = lab.sha(path.read_text(encoding="utf-8"))
    lab.save_state(state)
    built_task = lab.load_state()["built"][0]["task"]
    outside = {"assumptions": "", "proposals": [proposal("T1.2", "epsilon.py"), proposal("T1.3", "zeta.py")]}
    check("N14", give(2, "G-S", "generator", outside) is False, "with the partition on, a task outside the seat's part is not valid")
    inside_s = {"assumptions": "", "proposals": [proposal("T1.1", "epsilon.py"), proposal("T1.3", "zeta.py")]}
    repeat_task = built_task if built_task in lab.AREAS["G-H"] else "T1.4"
    inside_h = {"assumptions": "", "proposals": [proposal(repeat_task, "eta.py"), proposal("T1.8", "theta.py")]}
    check("N14+", give(2, "G-S", "generator", inside_s, attempt=2) and give(2, "G-H", "generator", inside_h), "proposals inside each seat's part are valid")
    check("N21", "What this run has done so far" in (TEMP / "prompts").glob("*c2-G-H-generator.md").__next__().read_text(encoding="utf-8"), "the instruction of the second cycle carries the record of the first")
    lab.assign_labels(2)
    for seat in ("C-S", "C-H"):
        give(2, seat, "critic", reviews(2, None))
    for seat in ("G-S", "G-H"):
        give(2, seat, "reviser", revision(2, seat, None, False, False))
    modules2 = {v["original"]["body"]["specification"]["module_name"]: l for l, v in lab.versions(2).items()}
    order = [modules2["eta.py"], modules2["theta.py"], modules2["epsilon.py"], modules2["zeta.py"]]
    give(2, "D-1", "director", ranking(2, order, False, Q_R9))
    give(2, "D-2", "director", ranking(2, order, False, Q_R9))
    second_selection = lab.select(2)
    repeated = second_selection["table"][modules2["eta.py"]]["repeats_built_task"]
    if built_task in lab.AREAS["G-H"]:
        check("N15", repeated and second_selection["selected"] == modules2["theta.py"], "a proposal ranked first is excluded when it serves a task already built in the run")
    else:
        check("N15", not repeated, "(the built task lies in the other seat's part; the repeat rule is exercised by N15b)")
    state = lab.load_state()
    state["built"].append({"cycle": 1, "task": "T1.8", "title": "probe", "module": "probe.py", "sha256": ""})
    lab.save_state(state)
    check("N15b", lab.select(2)["table"][modules2["theta.py"]]["repeats_built_task"], "the repeat rule excludes the task of any module already built")

    # N22: the measured outcome of the earlier change is judged in the next change step
    judged = lab.evolve(2, {**lab.measures(2), "distinct_targets_share": 0.5}, write=False)["objectives"]
    check("N22", judged["applied"] is not None and judged["applied"]["trigger"] == "revert" and judged["applied"]["to"] == "off", "a change whose expectation is not met is reverted in the next step")
    kept = lab.evolve(2, {**lab.measures(2), "distinct_targets_share": 1.0}, write=False)["objectives"]
    check("N22+", kept["expectation_of_last_change"]["met"] is True and (kept["applied"] is None or kept["applied"]["trigger"] != "revert"), "a change whose expectation is met is kept")

    # N11: budgets, last because the synthetic usage blocks every later instruction
    done(2, "D-1", "director", attempt=9, tokens=950_000)
    check("N11a", "optional seat skipped" in refused(lambda: lab.make_prompt(2, "R", "retro")), "the optional seat is skipped at 80 % of the cycle budget")
    check("N11a+", refused(lambda: lab.make_prompt(2, "K", "coder")) == "", "a required seat is still started below the cap")
    done(2, "D-2", "director", attempt=9, tokens=150_000)
    check("N11b", "budget" in refused(lambda: lab.make_prompt(2, "T", "tester")), "no seat is started when less than the reserve remains")
    check("N23", lab.verify(), "the hash chain of events and records verifies")
    failed = [name for name, passed, _ in RESULTS if not passed]
    print(f"\n{len(RESULTS) - len(failed)} of {len(RESULTS)} checks passed" + (f"; FAILED: {failed}" if failed else ""))
    (TEMP / "probes.json").write_text(json.dumps([{"probe": n, "passed": p, "what": w} for n, p, w in RESULTS], indent=1) + "\n", encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
