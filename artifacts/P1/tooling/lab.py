#!/usr/bin/env python3
"""Tooling of pilot P1.

Assembles the instruction of each seat from the fixed rules, the regulated parameters and
the instruction parts; validates drafts; checks quotations; keeps a hash-chained record
store; applies the gates, the selection rule and the change rules; runs tests and mutants.
Written for one exploratory run. It is not the record store or the harness of the
laboratory, which do not exist yet (CHARTER.md R1).
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

RUN = Path(os.environ.get("PILOT_RUN", "/home/claude/pilot-p1"))
RULES, PARTS, PROMPTS, OUT, REC, WORK, PROJECT = (
    RUN / n for n in ("rules", "parts", "prompts", "outputs", "records", "work", "project")
)
EVENTS, STATE = RUN / "events.jsonl", RUN / "state.json"
PY = os.environ.get("PILOT_PY", "/home/claude/venv-genailab/bin/python")
RUN_ID, SEED, CYCLES = "P1", 20261129, 2
CYCLE_BUDGET, RUN_BUDGET, RESERVE, SOFT = 1_150_000, 2_300_000, 100_000, 0.8
SEATS = {  # seat: (function, lens, model)
    "G-S": ("generator", "S", "opus"),
    "G-H": ("generator", "H", "sonnet"),
    "C-S": ("critic", "S", "sonnet"),
    "C-H": ("critic", "H", "opus"),
    "D-1": ("director", "", "sonnet"),
    "D-2": ("director", "", "opus"),
    "K": ("coder", "", "sonnet"),
    "T": ("tester", "", "opus"),
    "X": ("debugger", "", "opus"),
    "V": ("verifier", "", "opus"),
    "R": ("retrospective", "SH", "opus"),
}
PHASES = {  # phase: function of the seat that may act in it
    "generator": "generator", "reviser": "generator", "critic": "critic",
    "director": "director", "retro": "retrospective", "coder": "coder", "tester": "tester",
    "debugger": "debugger", "verifier": "verifier",
}  # fmt: skip
BUILD = {"coder", "tester", "debugger", "verifier"}
TIME_LIMIT, TIME_LIMIT_DEFAULT = {"verifier": 1200}, 900
ASSUMPTIONS: list[str] = []  # the assumptions of the draft being taken, kept in its records
TASKS = [f"T1.{i}" for i in range(1, 11)]
AREAS = {"G-S": TASKS[0::2], "G-H": TASKS[1::2]}
PUBLIC = (
    "title", "task", "target", "claim", "serves", "rule_refs", "open_decisions",
    "specification", "estimated_lines", "risks", "falsifier",
)  # fmt: skip
RULE_FILES = (
    "fixed-rules.md", "fixed-rules-build.md", "run-rules.md", "sections.json",
    "enforcement.json", "change-rules.json",
)  # fmt: skip
ALLOWED_IMPORTS = {
    "math", "fractions", "decimal", "statistics", "random", "itertools", "functools",
    "collections", "dataclasses", "typing", "enum", "re", "json", "hashlib", "string",
    "operator", "bisect", "heapq", "copy", "numbers", "textwrap", "unicodedata", "abc",
    "__future__",
}  # fmt: skip
FORBIDDEN_CALLS = {"open", "exec", "eval", "compile", "input", "__import__"}
WATCHED = (str(RUN), "/mnt/user-data/outputs/genai-lab", "/home/claude/scratch")


class Invalid(Exception):
    """A draft that does not have the required form."""


class Refused(Exception):
    """An action that a gate does not allow."""


def canonical(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ---- event log, state, records ---------------------------------------------------------


def read_events() -> list[dict]:
    if not EVENTS.exists():
        return []
    return [json.loads(line) for line in read(EVENTS).splitlines()]


def log(kind: str, ref: str, payload: str = "", note: str = "") -> dict:
    events = read_events()
    event = {
        "seq": len(events),
        "kind": kind,
        "ref": ref,
        "payload": payload,
        "note": note,
        "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "prev": events[-1]["hash"] if events else "0" * 64,
    }
    event["hash"] = sha(canonical(event))
    with EVENTS.open("a", encoding="utf-8") as handle:
        handle.write(canonical(event) + "\n")
    return event


def refuse(ref: str, reason: str) -> None:
    log("refused", ref, note=reason)
    raise Refused(f"{ref}: {reason}")


def load_state() -> dict:
    if STATE.exists():
        return json.loads(read(STATE))
    return {
        "counters": {}, "labels": {}, "reviewers": {}, "ods": {}, "prompts": 0, "rules": {},
        "regulation": {}, "built": [], "selected": {},
    }  # fmt: skip


def save_state(state: dict) -> None:
    STATE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def add_record(cycle, rtype, seat, claim, body, falsifier, parents=(), status="proposed", draft=""):
    state = load_state()
    counters = state["counters"].setdefault(str(cycle), {})
    number = counters.get(rtype, 0) + 1
    counters[rtype] = number
    save_state(state)
    record = {
        "schema_version": 1,
        "id": f"{RUN_ID}/c{cycle}/{rtype}-{number:02d}",
        "type": rtype,
        "task_id": RUN_ID,
        "cycle": cycle,
        "seat": seat,
        "parents": list(parents),
        "claim": claim,
        "assumptions": ASSUMPTIONS[-1] if ASSUMPTIONS else "",
        "body": body,
        "evidence": [],
        "falsifier": falsifier,
        "status": status,
        "call": {"model": SEATS[seat][2] if seat in SEATS else "none", "draft": draft},
        "seq": len(read_events()),
    }
    record["hash"] = sha(canonical(record))
    directory = REC / f"c{cycle}"
    directory.mkdir(parents=True, exist_ok=True)
    content = json.dumps(record, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    (directory / f"{rtype}-{number:02d}.json").write_text(content, encoding="utf-8")
    log("record", record["id"], record["hash"])
    return record


def all_records(cycle: int | None = None, rtype: str | None = None) -> list[dict]:
    records = [json.loads(read(p)) for p in sorted(REC.glob("c*/*.json"))]
    records.sort(key=lambda r: r["seq"])
    return [
        r
        for r in records
        if (cycle is None or r["cycle"] == cycle) and (rtype is None or r["type"] == rtype)
    ]


# ---- fixed rules, regulated parameters, budget -----------------------------------------


def norm(value: str) -> str:
    table = str.maketrans(
        {"“": '"', "”": '"', "„": '"', "‘": "'", "’": "'", "–": "-", "—": "-", " ": " "}
    )
    return re.sub(r"\s+", " ", re.sub(r"[*`|]", "", value.translate(table))).strip()


def rule_text() -> str:
    return norm(read(RULES / "fixed-rules.md"))


def quote_found(quote: object, haystack: str | None = None, words: int = 5) -> bool:
    """RUN-6: a quotation counts only if it is found word for word."""
    if not isinstance(quote, str):
        return False
    wanted = norm(quote)
    return len(wanted.split()) >= words and wanted in (rule_text() if haystack is None else haystack)


def rule_hashes() -> dict:
    return {name: sha(read(RULES / name)) for name in RULE_FILES}


def check_rules() -> None:
    """RUN-9: the fixed rules do not change during the run."""
    locked, now = load_state()["rules"], rule_hashes()
    changed = sorted(name for name in RULE_FILES if locked.get(name) != now[name])
    if changed:
        refuse("rules", f"fixed rules differ from the version locked at the start: {changed}")


def regulation(cycle: int) -> dict:
    """RUN-8: the regulated parameters of a cycle, as written by the change step."""
    path = RULES / f"regulation-c{cycle}.json"
    if not path.exists():
        refuse(f"c{cycle}", "no regulated parameters exist for this cycle")
    if load_state()["regulation"].get(str(cycle)) != sha(read(path)):
        refuse(f"c{cycle}", "the regulated parameters differ from the version that was logged")
    return json.loads(read(path))["parameters"]


def usage_events(cycle: int | None = None) -> list[dict]:
    found = []
    for event in read_events():
        if event["kind"] == "done" and (cycle is None or event["ref"].startswith(f"c{cycle}/")):
            found.append({"ref": event["ref"], "seq": event["seq"], **json.loads(event["payload"])})
    return found


def tokens(cycle: int | None = None) -> int:
    return sum(u["tokens"] for u in usage_events(cycle))


def ref_of(cycle: int, seat: str, phase: str, attempt: int) -> str:
    return f"c{cycle}/{seat}.{phase}.a{attempt}"


# ---- validation ------------------------------------------------------------------------


def text(obj, key, where, empty_ok=False):
    value = obj.get(key) if isinstance(obj, dict) else None
    if not isinstance(value, str) or not (empty_ok or value.strip()):
        raise Invalid(f"{where}: '{key}' must be {'text' if empty_ok else 'non-empty text'}")
    return value


def items(obj, key, where, minimum=0):
    value = obj.get(key) if isinstance(obj, dict) else None
    if not isinstance(value, list) or len(value) < minimum:
        raise Invalid(f"{where}: '{key}' must be a list with at least {minimum} item(s)")
    return value


def one_of(obj, key, where, allowed):
    value = text(obj, key, where)
    if value not in allowed:
        raise Invalid(f"{where}: '{key}' must be one of {sorted(allowed)}, not '{value}'")
    return value


def texts(obj, key, where):
    values = items(obj, key, where)
    if any(not isinstance(v, str) or not v.strip() for v in values):
        raise Invalid(f"{where}: every item of '{key}' must be non-empty text")
    return values


def check_proposal(proposal, where) -> dict:
    for key in ("title", "claim", "serves", "falsifier"):
        text(proposal, key, where)
    one_of(proposal, "task", where, set(TASKS) | {"other"})
    target = proposal.get("target")
    text(target, "rule", f"{where}, target")
    text(target, "quote", f"{where}, target")
    references = items(proposal, "rule_refs", where, 1)
    for i, reference in enumerate(references, 1):
        text(reference, "rule", f"{where}, rule_refs {i}")
        text(reference, "quote", f"{where}, rule_refs {i}")
    texts(proposal, "open_decisions", where)
    spec = proposal.get("specification")
    if not isinstance(spec, dict):
        raise Invalid(f"{where}: 'specification' must be an object")
    if not re.fullmatch(r"[a-z_][a-z0-9_]*\.py", text(spec, "module_name", where)):
        raise Invalid(f"{where}: 'module_name' must be a snake_case file name ending in .py")
    for i, function in enumerate(items(spec, "functions", where, 1), 1):
        if not text(function, "signature", f"{where}, function {i}").lstrip().startswith("def "):
            raise Invalid(f"{where}, function {i}: 'signature' must start with 'def '")
        text(function, "behaviour", f"{where}, function {i}")
    for i, example in enumerate(items(spec, "acceptance_examples", where, 5), 1):
        text(example, "call", f"{where}, example {i}")
        text(example, "expected", f"{where}, example {i}")
    lines = proposal.get("estimated_lines")
    if isinstance(lines, bool) or not isinstance(lines, int) or not 1 <= lines <= 150:
        raise Invalid(f"{where}: 'estimated_lines' must be an integer from 1 to 150")
    if not texts(proposal, "risks", where):
        raise Invalid(f"{where}: at least one risk is required")
    return {
        "target_quote_found": quote_found(target["quote"]),
        "rule_refs_found": sum(quote_found(r["quote"]) for r in references),
        "rule_refs": len(references),
    }


def spec_text(proposal: dict) -> str:
    spec = proposal["specification"]
    parts = [spec["module_name"]]
    parts += [f"{f['signature']}\n{f['behaviour']}" for f in spec["functions"]]
    parts += [f"{e['call']}\n{e['expected']}" for e in spec["acceptance_examples"]]
    return norm("\n".join(parts))


def prose_text(proposal: dict) -> str:
    parts = [proposal["claim"], proposal["serves"], proposal["falsifier"]]
    return norm("\n".join(parts + proposal["risks"] + proposal["open_decisions"]))


def load_draft(path: Path) -> dict:
    if not path.is_file():
        raise Invalid(f"no draft at {path}")
    try:
        draft = json.loads(read(path))
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise Invalid(f"the file is not one JSON object: {error}") from error
    if not isinstance(draft, dict):
        raise Invalid("the file is not one JSON object")
    return draft


# ---- views -----------------------------------------------------------------------------


def versions(cycle: int) -> dict:
    """For each label: the original proposal, its revision if any, and the current version."""
    records = all_records(cycle)
    by_id = {r["id"]: r for r in records}
    result = {}
    for label, record_id in sorted(load_state()["labels"].get(str(cycle), {}).items()):
        revision = next(
            (r for r in records if r["type"] == "revision" and r["body"]["revises"] == label), None
        )
        if revision is None:
            current = by_id[record_id]
        else:
            current = None if revision["body"]["withdrawn"] else revision
        result[label] = {"original": by_id[record_id], "revision": revision, "current": current}
    return result


def reviews_of(cycle: int, label: str) -> list[dict]:
    found = [r for r in all_records(cycle, "review") if r["body"]["target"] == label]
    return sorted(found, key=lambda r: r["body"]["reviewer"])


def block(obj: object) -> str:
    return "```json\n" + json.dumps(obj, indent=2, ensure_ascii=False) + "\n```\n"


def shown(record: dict) -> dict:
    return {**{k: record["body"][k] for k in PUBLIC}, "checked": record["body"]["checked"]}


def reviews_text(cycle: int, label: str) -> str:
    parts = []
    for review in reviews_of(cycle, label):
        body = review["body"]
        parts.append(f"Reviewer {body['reviewer']} (recommendation: {body['recommendation']})\n")
        parts.append(
            block({k: body[k] for k in ("defects", "rule_conflicts", "open_decisions")})
        )
    return "\n".join(parts) if parts else "No review was received.\n"


def view_critic(cycle: int) -> str:
    parts = ["# Proposals to review\n"]
    for label, version in versions(cycle).items():
        parts.append(f"## {label}\n\n" + block(shown(version["original"])))
    return "\n".join(parts)


def view_reviser(cycle: int, seat: str) -> str:
    parts = ["# The proposals of this seat and their reviews\n"]
    for label, version in versions(cycle).items():
        if version["original"]["seat"] != seat:
            continue
        parts.append(f"## {label}\n\n" + block(shown(version["original"])))
        parts.append(f"### Reviews of {label}\n\n" + reviews_text(cycle, label))
    return "\n".join(parts)


def assign_open_decisions(cycle: int) -> dict:
    state = load_state()
    if str(cycle) in state["ods"]:
        return state["ods"][str(cycle)]
    result = {}
    for label, version in versions(cycle).items():
        if version["current"] is None:
            continue
        entries = [("author", t) for t in version["current"]["body"]["open_decisions"]]
        for review in reviews_of(cycle, label):
            entries += [
                (f"reviewer {review['body']['reviewer']}", t)
                for t in review["body"]["open_decisions"]
            ]
        result[label] = [
            {"id": f"{label}-OD-{i}", "from": source, "text": value}
            for i, (source, value) in enumerate(entries, 1)
        ]
    state["ods"][str(cycle)] = result
    save_state(state)
    log("open-decisions", f"c{cycle}", sha(canonical(result)), note=str(sum(map(len, result.values()))))
    return result


def view_director(cycle: int) -> str:
    decisions = assign_open_decisions(cycle)
    parts = ["# Proposals to rank\n"]
    for label, version in versions(cycle).items():
        if version["current"] is None:
            continue
        parts.append(f"## {label}\n\n" + block(shown(version["current"])))
        parts.append(f"### Reviews {label} received before revision\n\n" + reviews_text(cycle, label))
        if version["revision"] is None:
            parts.append("The author did not revise this proposal.\n")
        else:
            responses = version["revision"]["body"]["responses"]
            parts.append("### The author's responses\n\n" + block(responses))
        parts.append(f"### Open decisions listed for {label}\n\n" + block(decisions.get(label, [])))
    return "\n".join(parts)


def memory(cycle: int) -> str:
    """What the run did in earlier cycles, for the brief of a later cycle."""
    lines = []
    for earlier in range(1, cycle):
        lines.append(f"### Cycle {earlier}\n")
        selected = load_state()["selected"].get(str(earlier))
        for label, version in versions(earlier).items():
            title, task = version["original"]["body"]["title"], version["original"]["body"]["task"]
            if version["current"] is None:
                state_text = "withdrawn by its author: " + version["revision"]["body"]["reason"]
            elif selected and selected["label"] == label:
                state_text = "selected and built"
            else:
                state_text = "not selected"
            lines.append(f"- {label}, task {task}, \"{title}\": {state_text}")
        if selected:
            lines.append("")
            lines.append(
                f"Built in cycle {earlier}: module `{selected['module']}` for task "
                f"{selected['task']}. " + selected.get("outcome", "")
            )
        else:
            lines.append("\nNo project was selected in this cycle.")
        lines.append("")
    if not lines:
        return ""
    head = (
        "## What this run has done so far\n\nThe shared record of the earlier cycle, in "
        "brief. A project that serves a planned task already built in this run is not "
        "selected (RUN-10).\n"
    )
    return head + "\n" + "\n".join(lines)


def regulation_table(cycle: int) -> str:
    bounds = json.loads(read(RULES / "change-rules.json"))["bounds"]
    rows = ["| Parameter | Bounds | Value in force |", "|---|---|---|"]
    for name, value in regulation(cycle).items():
        bound = bounds[name]
        limits = (
            f"{bound['min']} to {bound['max']}"
            if bound["type"] == "integer"
            else " or ".join(bound["values"])
        )
        rows.append(f"| `{name}` | {limits} | {value} |")
    return "## Regulated parameters\n\n" + "\n".join(rows) + "\n"


def spec_path(cycle: int) -> Path:
    return PROJECT / f"c{cycle}" / "spec.md"


def work_dir(cycle: int, seat: str, phase: str, attempt: int) -> Path:
    return WORK / f"c{cycle}" / f"{seat}.{phase}.a{attempt}"


def draft_path(cycle: int, seat: str, phase: str, attempt: int) -> Path:
    return OUT / f"c{cycle}" / f"{seat}.{phase}.a{attempt}.json"


def make_prompt(cycle: int, seat: str, phase: str, attempt: int = 1, error: str = "") -> Path:
    ref = ref_of(cycle, seat, phase, attempt)
    check_rules()
    function, lens, model = SEATS[seat]
    if PHASES[phase] != function:
        refuse(ref, f"seat {seat} has the function {function}; phase {phase} is not its own (RUN-3)")
    params = regulation(cycle)
    if seat == "D-2" and params["directors"] < 2:
        refuse(ref, "this seat is switched off by the regulated parameter 'directors'")
    if function == "retrospective" and params["retrospective"] == "off":
        refuse(ref, "this seat is switched off by the regulated parameter 'retrospective'")
    spent_cycle, spent_run = tokens(cycle), tokens()
    if function == "retrospective" and spent_cycle >= SOFT * CYCLE_BUDGET:
        refuse(ref, f"optional seat skipped: {spent_cycle} tokens is 80 % of the cycle budget or more")
    if spent_cycle + RESERVE > CYCLE_BUDGET or spent_run + RESERVE > RUN_BUDGET:
        refuse(ref, f"budget: {spent_cycle} tokens in the cycle and {spent_run} in the run (RUN-11)")
    build = phase in BUILD
    parts = [read(PARTS / ("rules-build.md" if build else "rules-text.md"))]
    if attempt > 1 and phase != "debugger":
        parts.append(
            "# Restatement\n\nAn earlier draft of this seat was not accepted, for this reason:\n\n"
            f"> {error}\n\nThe earlier draft is reproduced at the end of this instruction. Write "
            "the complete output again, corrected.\n"
        )
    parts.append(read(RULES / ("fixed-rules-build.md" if build else "fixed-rules.md")))
    part = read(PARTS / f"fn-{phase}.md")
    if build:
        spec = read(spec_path(cycle))
        module = re.search(r"^Module: `([^`]+)`", spec, re.MULTILINE).group(1)
        part = part.replace("MODULE_NAME", module).replace("{HIDDEN_MAX}", str(params["hidden_tests_max"]))
        trace = (
            "\nThis cycle asks for traceability: list in `summary.json`, under \"traceability\", "
            "every sentence of the specification that states a behaviour, with the name of the "
            "test that checks it.\n"
        )
        part = part.replace("{TRACEABILITY}", trace if params["tester_traceability"] == "on" else "")
        view = ""
        if phase == "debugger":
            previous = latest_code(cycle)
            tests = work_dir(cycle, "T", "tester", latest_attempt(cycle, "T", "tester")) / "test_member.py"
            output = WORK / f"c{cycle}" / "exec" / f"member-r{attempt - 1}" / "output.txt"
            view += f"# The module\n\n```python\n{read(previous)}```\n\n"
            view += f"# The tests\n\n```python\n{read(tests)}```\n\n"
            view += f"# Output of the tests\n\n```\n{read(output)[-6000:]}\n```\n\n"
        view += "# The specification\n\n" + spec
        directory = work_dir(cycle, seat, phase, attempt)
        directory.mkdir(parents=True, exist_ok=True)
        tail = f"# Your working directory\n\n`{directory}`\n"
        earlier = work_dir(cycle, seat, phase, attempt - 1)
    else:
        brief = read(PARTS / "brief.md")
        remembered = memory(cycle)
        parts.append(brief + ("\n" + remembered if remembered else ""))
        parts += [read(PARTS / f"lens-{letter}.md") for letter in lens]
        if phase in ("generator", "reviser"):
            count = params["proposals_per_generator"]
            words = {1: "one proposal", 2: "two proposals", 3: "three proposals"}[count]
            area = ""
            if params["search_partition"] == "on":
                area = (
                    "In this cycle each generator searches one part of the planned work: every "
                    f"proposal of this seat serves one of {', '.join(AREAS[seat])}, or \"other\". "
                )
            part = part.replace("{N_PROPOSALS}", words).replace("{AREA}", area)
        if phase == "retro":
            part = part.replace("{REGULATION}", regulation_table(cycle))
        views = {
            "critic": lambda: view_critic(cycle),
            "reviser": lambda: view_reviser(cycle, seat),
            "director": lambda: view_director(cycle),
            "retro": lambda: read(RUN / f"digest-c{cycle}.md"),
        }
        view = views[phase]() if phase in views else ""
        path = draft_path(cycle, seat, phase, attempt)
        path.parent.mkdir(parents=True, exist_ok=True)
        tail = f"# Your output path\n\n`{path}`\n"
        earlier = draft_path(cycle, seat, phase, attempt - 1)
    parts += [part, view, tail]
    if attempt > 1 and phase != "debugger":
        files = sorted(earlier.glob("*")) if earlier.is_dir() else [earlier]
        for file in files:
            if file.is_file():
                parts.append(f"# Earlier draft: `{file.name}`\n\n```\n{read(file)}\n```\n")
    state = load_state()
    state["prompts"] += 1
    save_state(state)
    PROMPTS.mkdir(parents=True, exist_ok=True)
    suffix = f"-a{attempt}" if attempt > 1 else ""
    path = PROMPTS / f"{state['prompts']:02d}-c{cycle}-{seat}-{phase}{suffix}.md"
    content = "\n".join(p.rstrip("\n") + "\n" for p in parts if p)
    path.write_text(content, encoding="utf-8")
    expressed = "build" if build else "deliberation"
    log("prompt", ref, sha(content), note=f"file={path.name} model={model} rules={expressed}")
    return path


# ---- ingestion of drafts ---------------------------------------------------------------


def ingest_generator(cycle, seat, draft, name):
    params = regulation(cycle)
    proposals = items(draft, "proposals", "draft", 1)
    if len(proposals) != params["proposals_per_generator"]:
        raise Invalid(f"draft: exactly {params['proposals_per_generator']} proposal(s) are required")
    marks = [check_proposal(p, f"proposal {i}") for i, p in enumerate(proposals, 1)]
    named = [p["task"] for p in proposals if p["task"] != "other"]
    if len(named) != len(set(named)):
        raise Invalid("draft: the proposals of one seat must serve different planned tasks")
    if params["search_partition"] == "on":
        outside = [t for t in named if t not in AREAS[seat]]
        if outside:
            raise Invalid(f"draft: {outside} is outside the part assigned to this seat, {AREAS[seat]}")
    for proposal, mark in zip(proposals, marks, strict=True):
        body = {**{k: proposal[k] for k in PUBLIC}, "checked": mark}
        add_record(cycle, "proposal", seat, proposal["claim"], body, proposal["falsifier"], draft=name)


def assign_labels(cycle: int) -> None:
    state = load_state()
    ids = [r["id"] for r in all_records(cycle, "proposal")]
    rng = random.Random(SEED + cycle)
    rng.shuffle(ids)
    critics = ["C-S", "C-H"]
    rng.shuffle(critics)
    state["labels"][str(cycle)] = {f"P{i}": record_id for i, record_id in enumerate(ids, 1)}
    state["reviewers"][str(cycle)] = {critics[0]: "A", critics[1]: "B"}
    save_state(state)
    mapping = {"labels": state["labels"][str(cycle)], "reviewers": state["reviewers"][str(cycle)]}
    log("labels", f"c{cycle}", sha(canonical(mapping)), note=canonical(mapping))


def ingest_critic(cycle, seat, draft, name):
    state = load_state()
    labels, tag = state["labels"][str(cycle)], state["reviewers"][str(cycle)][seat]
    reviews = items(draft, "reviews", "draft", 1)
    targets = [text(r, "target", "review") for r in reviews]
    if sorted(targets) != sorted(labels):
        raise Invalid(f"draft: one review is required for each of {sorted(labels)}, got {targets}")
    for review in reviews:
        where = f"review of {review['target']}"
        defects = items(review, "defects", where)
        for i, defect in enumerate(defects, 1):
            one_of(defect, "severity", f"{where}, defect {i}", {"blocking", "major", "minor"})
            text(defect, "description", f"{where}, defect {i}")
            text(defect, "counterexample", f"{where}, defect {i}", empty_ok=True)
        strongest = review.get("strongest")
        valid = range(1, len(defects) + 1) if defects else range(0, 1)
        if isinstance(strongest, bool) or not isinstance(strongest, int) or strongest not in valid:
            raise Invalid(f"{where}: 'strongest' must be the position of one defect (0 only if none)")
        for i, conflict in enumerate(items(review, "rule_conflicts", where), 1):
            for key in ("rule", "quote", "why"):
                text(conflict, key, f"{where}, rule conflict {i}")
        texts(review, "open_decisions", where)
        one_of(review, "recommendation", where, {"keep", "revise", "drop"})
        text(review, "falsifier", where)
    for review in reviews:
        label = review["target"]
        defects = [
            {
                "id": f"{label}-{tag}-{i}",
                **{k: d[k] for k in ("severity", "description", "counterexample")},
                "strongest": i == review["strongest"],
            }
            for i, d in enumerate(review["defects"], 1)
        ]
        conflicts = [
            {
                "id": f"{label}-{tag}-RC{i}",
                **{k: c[k] for k in ("rule", "quote", "why")},
                "quote_found": quote_found(c["quote"]),
            }
            for i, c in enumerate(review["rule_conflicts"], 1)
        ]
        body = {
            "target": label,
            "reviewer": tag,
            "defects": defects,
            "rule_conflicts": conflicts,
            "open_decisions": review["open_decisions"],
            "recommendation": review["recommendation"],
        }
        claim = next((d["description"] for d in defects if d["strongest"]), "no defect raised")
        add_record(
            cycle, "review", seat, claim, body, review["falsifier"], parents=[labels[label]], draft=name
        )


def ingest_reviser(cycle, seat, draft, name):
    own = {label: v for label, v in versions(cycle).items() if v["original"]["seat"] == seat}
    revisions = items(draft, "revisions", "draft", 1)
    if sorted(text(r, "revises", "revision") for r in revisions) != sorted(own):
        raise Invalid(f"draft: one entry is required for each of {sorted(own)}")
    checked = {}
    for revision in revisions:
        label = revision["revises"]
        where = f"revision of {label}"
        if not isinstance(revision.get("withdrawn"), bool):
            raise Invalid(f"{where}: 'withdrawn' must be true or false")
        if revision["withdrawn"]:
            text(revision, "reason", where)
            continue
        mark = check_proposal(revision, where)
        original = own[label]["original"]["body"]
        if revision["task"] != original["task"]:
            raise Invalid(f"{where}: the planned task cannot change (it was {original['task']})")
        reviews = reviews_of(cycle, label)
        expected = sorted(
            [d["id"] for r in reviews for d in r["body"]["defects"]]
            + [c["id"] for r in reviews for c in r["body"]["rule_conflicts"]]
        )
        responses = items(revision, "responses", where)
        if sorted(text(r, "id", where) for r in responses) != expected:
            raise Invalid(f"{where}: exactly one response is required for each of {expected}")
        before, after_spec, after_prose = spec_text(original), spec_text(revision), prose_text(revision)
        marked = []
        for response in responses:
            decision = one_of(
                response, "decision", where, {"changed_spec", "disclosed_only", "rejected"}
            )
            text(response, "note", where)
            cite = text(response, "cite", where, empty_ok=decision == "rejected")
            if "-RC" in response["id"] and decision == "disclosed_only":
                raise Invalid(f"{where}: the rule conflict {response['id']} cannot be 'disclosed_only'")
            wanted = norm(cite)
            if decision == "changed_spec":
                verified = len(wanted) >= 12 and wanted in after_spec and wanted not in before
            elif decision == "disclosed_only":
                verified = len(wanted) >= 12 and wanted in after_prose
            else:
                verified = True
            marked.append({**{k: response[k] for k in ("id", "decision", "cite", "note")}, "verified": verified})
        checked[label] = (mark, marked)
    for revision in revisions:
        label = revision["revises"]
        parents = [own[label]["original"]["id"]] + [r["id"] for r in reviews_of(cycle, label)]
        if revision["withdrawn"]:
            body = {"revises": label, "withdrawn": True, "reason": revision["reason"], "responses": []}
            add_record(
                cycle, "revision", seat, revision["reason"], body, "", parents=parents,
                status="withdrawn", draft=name,
            )  # fmt: skip
        else:
            mark, marked = checked[label]
            body = {"revises": label, "withdrawn": False, "responses": marked, "checked": mark}
            body.update({k: revision[k] for k in PUBLIC})
            add_record(
                cycle, "revision", seat, revision["claim"], body, revision["falsifier"],
                parents=parents, draft=name,
            )  # fmt: skip


def ingest_director(cycle, seat, draft, name):
    current = {l: v["current"] for l, v in versions(cycle).items() if v["current"] is not None}
    active = sorted(current)
    ranking = items(draft, "ranking", "draft", 1)
    if sorted(text(r, "proposal", "ranking") for r in ranking) != active:
        raise Invalid(f"draft: every proposal of {active} must be ranked exactly once")
    ranks = [r.get("rank") for r in ranking]
    whole = all(isinstance(r, int) and not isinstance(r, bool) for r in ranks)
    if not whole or sorted(ranks) != list(range(1, len(active) + 1)):
        raise Invalid(f"draft: ranks must be 1 to {len(active)} without ties, got {ranks}")
    for entry in ranking:
        text(entry, "reason", f"ranking of {entry['proposal']}")
    for veto in items(draft, "vetoes", "draft"):
        one_of(veto, "proposal", "veto", set(active))
        text(veto, "reason", "veto")
    conflict_ids = sorted(
        c["id"] for l in active for r in reviews_of(cycle, l) for c in r["body"]["rule_conflicts"]
    )
    conflicts = items(draft, "conflicts", "draft")
    if sorted(text(c, "id", "conflicts") for c in conflicts) != conflict_ids:
        raise Invalid(f"draft: 'conflicts' needs exactly one entry for each of {conflict_ids}")
    for conflict in conflicts:
        one_of(conflict, "status", f"conflict {conflict['id']}", {"resolved", "stands"})
        text(conflict, "note", f"conflict {conflict['id']}")
    decision_ids = sorted(d["id"] for l in active for d in assign_open_decisions(cycle).get(l, []))
    decisions = items(draft, "decisions", "draft")
    if sorted(text(d, "id", "decisions") for d in decisions) != decision_ids:
        raise Invalid(f"draft: 'decisions' needs exactly one entry for each of {decision_ids}")
    for decision in decisions:
        settled = one_of(decision, "status", f"decision {decision['id']}", {"settled", "open"})
        text(decision, "rule", f"decision {decision['id']}", empty_ok=settled == "open")
        text(decision, "quote", f"decision {decision['id']}", empty_ok=settled == "open")
    findings = items(draft, "new_findings", "draft")
    for finding in findings:
        one_of(finding, "proposal", "new finding", set(active))
        for key in ("rule", "quote", "why"):
            text(finding, key, "new finding")
    text(draft, "falsifier", "draft")
    body = {
        "ranking": ranking,
        "vetoes": draft["vetoes"],
        "conflicts": [{k: c[k] for k in ("id", "status", "note")} for c in conflicts],
        "new_findings": [
            {**{k: f[k] for k in ("proposal", "rule", "quote", "why")}, "quote_found": quote_found(f["quote"])}
            for f in findings
        ],
        "decisions": [
            {
                **{k: d[k] for k in ("id", "status", "rule", "quote")},
                "quote_found": d["status"] == "settled" and quote_found(d["quote"]),
            }
            for d in decisions
        ],
    }
    first = next(r["proposal"] for r in ranking if r["rank"] == 1)
    add_record(
        cycle, "ranking", seat, f"first choice: {first}", body, draft["falsifier"],
        parents=[current[label]["id"] for label in active], draft=name,
    )  # fmt: skip


def eligible_change(cycle: int, parameter: str, value: str) -> tuple[bool, object]:
    bounds = json.loads(read(RULES / "change-rules.json"))["bounds"]
    if parameter not in bounds:
        return False, None
    bound, current = bounds[parameter], regulation(cycle)[parameter]
    if bound["type"] == "integer":
        if not re.fullmatch(r"-?\d+", value.strip()):
            return False, None
        new = int(value)
        return bound["min"] <= new <= bound["max"] and new != current, new
    return value.strip() in bound["values"] and value.strip() != current, value.strip()


def ingest_retrospective(cycle, seat, draft, name):
    proposals = items(draft, "proposals", "draft", 1)
    if len(proposals) > 3:
        raise Invalid("draft: at most three proposals")
    keys = ("title", "observation", "change", "expected_effect", "test", "falsifier")
    for i, proposal in enumerate(proposals, 1):
        one_of(proposal, "kind", f"proposal {i}", {"regulation", "fixed-rule", "protocol"})
        for key in keys:
            text(proposal, key, f"proposal {i}")
        for key in ("parameter", "value"):
            text(proposal, key, f"proposal {i}", empty_ok=proposal["kind"] != "regulation")
        if not texts(proposal, "evidence", f"proposal {i}"):
            raise Invalid(f"proposal {i}: at least one item of evidence is required")
    for proposal in proposals:
        body = {k: proposal[k] for k in ("kind", *keys[:-1], "evidence", "parameter", "value")}
        status = "for-maintainer"
        if proposal["kind"] == "regulation":
            body["eligible"], body["new_value"] = eligible_change(cycle, proposal["parameter"], proposal["value"])
            status = "queued" if body["eligible"] else "not-eligible"
        add_record(
            cycle, "retrospective", seat, proposal["change"], body, proposal["falsifier"],
            status=status, draft=name,
        )  # fmt: skip


INGEST = {
    "generator": ingest_generator,
    "critic": ingest_critic,
    "reviser": ingest_reviser,
    "director": ingest_director,
    "retro": ingest_retrospective,
}


def completion_gate(ref: str) -> None:
    """RUN-5: a deliverable is taken only after its seat has reported completion."""
    events = read_events()
    asked = [e["seq"] for e in events if e["kind"] == "prompt" and e["ref"] == ref]
    if not asked:
        refuse(ref, "no instruction was issued for this seat, phase and attempt")
    if not any(e["kind"] == "done" and e["ref"] == ref and e["seq"] > asked[-1] for e in events):
        refuse(ref, "the seat has not reported completion (RUN-5)")
    if any(e["kind"] in ("draft-valid", "draft-invalid") and e["ref"] == ref for e in events):
        refuse(ref, "this draft was already taken; a correction needs a new attempt")


def ingest(cycle: int, seat: str, phase: str, attempt: int = 1) -> bool:
    ref = ref_of(cycle, seat, phase, attempt)
    check_rules()
    completion_gate(ref)
    if phase in BUILD:
        return ingest_work(cycle, seat, phase, attempt)
    path = draft_path(cycle, seat, phase, attempt)
    try:
        draft = load_draft(path)
        ASSUMPTIONS.append(text(draft, "assumptions", "draft", empty_ok=True))
        try:
            INGEST[phase](cycle, seat, draft, str(path.relative_to(RUN)))
        finally:
            ASSUMPTIONS.pop()
    except Invalid as error:
        log("draft-invalid", ref, note=str(error))
        print(f"INVALID {ref}: {error}")
        return False
    log("draft-valid", ref, sha(read(path)))
    print(f"VALID {ref}")
    return True


# ---- build: gates, ingestion of files, execution ---------------------------------------


def module_gate(source: str) -> list[str]:
    """RUN-4: size, imports and forbidden calls of a module, without running it."""
    problems = []
    count = len(source.splitlines())
    if count > 150:
        problems.append(f"{count} lines, above the limit of 150")
    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        return problems + [f"does not compile: {error.msg} at line {error.lineno}"]
    for node in ast.walk(tree):
        names = []
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or "."] if node.level == 0 else ["."]
        for name in names:
            if name.split(".")[0] not in ALLOWED_IMPORTS:
                problems.append(f"imports '{name}', which is not in the list of RUN-4")
        if isinstance(node, ast.Name) and node.id in FORBIDDEN_CALLS:
            problems.append(f"uses '{node.id}', which RUN-4 forbids")
    return sorted(set(problems))


def test_functions(source: str) -> tuple[list[str], str]:
    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        return [], f"does not compile: {error.msg} at line {error.lineno}"
    return [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("test")], ""


def latest_attempt(cycle: int, seat: str, phase: str) -> int:
    prefix = f"c{cycle}/{seat}.{phase}.a"
    found = [int(e["ref"][len(prefix):]) for e in read_events() if e["kind"] == "draft-valid" and e["ref"].startswith(prefix)]
    return max(found) if found else 0


def latest_code(cycle: int) -> Path:
    record = all_records(cycle, "code")[-1]
    return RUN / record["body"]["path"]


def latest_tests(cycle: int, role: str) -> Path:
    record = [r for r in all_records(cycle, "test") if r["body"]["role"] == role][-1]
    return RUN / record["body"]["path"]


def ingest_work(cycle: int, seat: str, phase: str, attempt: int) -> bool:
    ref = ref_of(cycle, seat, phase, attempt)
    directory = work_dir(cycle, seat, phase, attempt)
    if not all_records(cycle, "specification"):
        refuse(ref, "no specification is recorded for this cycle (RUN-2)")
    spec = read(spec_path(cycle))
    module = re.search(r"^Module: `([^`]+)`", spec, re.MULTILINE).group(1)
    wanted = {"coder": module, "debugger": module, "tester": "test_member.py", "verifier": "test_hidden.py"}[phase]
    try:
        summary = load_draft(directory / "summary.json")
        claim, falsifier = text(summary, "claim", "summary"), text(summary, "falsifier", "summary")
        if not (directory / wanted).is_file():
            raise Invalid(f"missing deliverable: {wanted}")
        source = read(directory / wanted)
        extra = {}
        if phase in ("coder", "debugger"):
            problems = module_gate(source)
            if problems:
                raise Invalid("module gate (RUN-4): " + "; ".join(problems))
        else:
            names, problem = test_functions(source)
            if problem:
                raise Invalid(f"{wanted} {problem}")
            limit = regulation(cycle)["hidden_tests_max"]
            if phase == "verifier" and not 15 <= len(names) <= limit:
                raise Invalid(f"{wanted} has {len(names)} test functions; 15 to {limit} are required")
            if not names:
                raise Invalid(f"{wanted} has no test function")
            extra["test_functions"] = len(names)
            if phase == "tester" and regulation(cycle)["tester_traceability"] == "on":
                if not items(summary, "traceability", "summary", 1):
                    raise Invalid("summary: 'traceability' is required in this cycle")
        if phase == "debugger":
            disputed = items(summary, "disputed_tests", "summary")
            extra["disputed"] = [
                {
                    "test": text(d, "test", "disputed test"),
                    "specification_sentence": text(d, "specification_sentence", "disputed test"),
                    "quote_found": quote_found(d["specification_sentence"], norm(spec), words=4),
                }
                for d in disputed
            ]
    except Invalid as error:
        log("draft-invalid", ref, note=str(error))
        print(f"INVALID {ref}: {error}")
        return False
    body = {
        "path": str((directory / wanted).relative_to(RUN)),
        "file": wanted,
        "sha256": sha(source),
        "lines": len(source.splitlines()),
        "role": phase,
        "summary": summary,
        **extra,
    }
    rtype = "code" if phase in ("coder", "debugger") else "test"
    add_record(cycle, rtype, seat, claim, body, falsifier, draft=str((directory / "summary.json").relative_to(RUN)))
    log("draft-valid", ref, body["sha256"])
    print(f"VALID {ref} {wanted} {body['lines']} lines sha256 {body['sha256'][:12]}")
    return True


def select(cycle: int) -> dict:
    check_rules()
    current = {l: v["current"] for l, v in versions(cycle).items() if v["current"] is not None}
    rankings = all_records(cycle, "ranking")
    if not rankings:
        refuse(f"c{cycle}/selection", "no ranking is recorded")
    verified_conflict = {
        c["id"]: c["quote_found"]
        for label in current
        for r in reviews_of(cycle, label)
        for c in r["body"]["rule_conflicts"]
    }
    built = {b["task"] for b in load_state()["built"] if b["cycle"] < cycle and b["task"] != "other"}
    table = {}
    for label in sorted(current):
        ranks, objections = [], []
        for ranking in rankings:
            body = ranking["body"]
            ranks.append(next(e["rank"] for e in body["ranking"] if e["proposal"] == label))
            reasons = []
            if any(v["proposal"] == label for v in body["vetoes"]):
                reasons.append("veto")
            stands = [
                c["id"]
                for c in body["conflicts"]
                if c["status"] == "stands" and c["id"].startswith(label + "-") and verified_conflict.get(c["id"])
            ]
            if stands:
                reasons.append("conflict stands: " + ", ".join(stands))
            if any(f["proposal"] == label and f["quote_found"] for f in body["new_findings"]):
                reasons.append("new finding with a verified quotation")
            objections.append(reasons)
        table[label] = {
            "task": current[label]["body"]["task"],
            "ranks": ranks,
            "sum": sum(ranks),
            "best": min(ranks),
            "objections": objections,
            "excluded_by_directors": all(objections),
            "repeats_built_task": current[label]["body"]["task"] in built,
        }
    eligible = [
        l for l in table if not table[l]["excluded_by_directors"] and not table[l]["repeats_built_task"]
    ]
    rule = (
        "a proposal against which every director holds a veto, a standing rule conflict with a "
        "verified quotation or a new finding with a verified quotation is excluded; a proposal "
        "that serves a planned task already built in this run is excluded (RUN-10); the lowest "
        "sum of ranks wins; ties go to the better single rank, then to the lower identifier"
    )
    selected = None
    if eligible:
        selected = min(eligible, key=lambda x: (table[x]["sum"], table[x]["best"], int(x[1:])))
    open_decisions = []
    if selected:
        for entry in assign_open_decisions(cycle).get(selected, []):
            settled = [
                d
                for r in rankings
                for d in r["body"]["decisions"]
                if d["id"] == entry["id"] and d["status"] == "settled" and d["quote_found"]
            ]
            open_decisions.append({**entry, "settled_by_quotation": bool(settled)})
    body = {"rule": rule, "table": table, "selected": selected, "open_decisions": open_decisions}
    add_record(
        cycle, "selection", "orchestrator",
        f"{selected} is selected by the rule of the plan" if selected else "no proposal is selected",
        body, "applying the rule to the ranking records gives another outcome",
        parents=[r["id"] for r in rankings], status="selected" if selected else "rejected",
    )  # fmt: skip
    print(json.dumps({"table": table, "selected": selected}, indent=1))
    if selected:
        render_spec(cycle, selected, current[selected])
    return body


def render_spec(cycle: int, label: str, record: dict) -> None:
    body, spec = record["body"], record["body"]["specification"]
    lines = [
        f"# Specification: {body['title']}",
        "",
        f"Module: `{spec['module_name']}`",
        "",
        f"Purpose: {body['claim']}",
        "",
        "Constraints: RUN-4. At most 150 lines; imports only from the list of RUN-4; none of "
        "`open`, `exec`, `eval`, `compile`, `input`, `__import__`; pure functions; randomness "
        "only through `random.Random(seed)` with a seed passed as an argument.",
        "",
        "## Functions",
        "",
    ]
    for function in spec["functions"]:
        lines += [f"### `{function['signature']}`", "", function["behaviour"], ""]
    lines += ["## Acceptance examples", ""]
    for i, example in enumerate(spec["acceptance_examples"], 1):
        lines += [f"{i}. Call: `{example['call']}`", f"   Expected: `{example['expected']}`"]
    content = "\n".join(lines) + "\n"
    path = spec_path(cycle)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    add_record(
        cycle, "specification", "orchestrator", f"spec.md is the specification of {label}, unchanged",
        {"label": label, "module_name": spec["module_name"], "sha256": sha(content)},
        "spec.md contains a statement that the selected record does not contain",
        parents=[record["id"]], status="selected",
    )  # fmt: skip
    state = load_state()
    state["selected"][str(cycle)] = {
        "label": label, "task": body["task"], "title": body["title"], "module": spec["module_name"],
    }  # fmt: skip
    save_state(state)


def run_tests(directory: Path, tests: str, deselect: list[str], timeout: int) -> tuple[dict, str, int]:
    command = [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=short", "--junitxml=result.xml"]
    command += [tests] + [f"--deselect={tests}::{name}" for name in deselect]
    environment = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "HOME": str(directory)}
    result = directory / "result.xml"
    if result.exists():
        result.unlink()
    try:
        done = subprocess.run(
            command, cwd=directory, env=environment, capture_output=True, text=True, timeout=timeout
        )
        output, code = done.stdout + done.stderr, done.returncode
    except subprocess.TimeoutExpired:
        output, code = f"TIMEOUT after {timeout} s", -1
    per_test = {}
    if result.exists():
        for case in ET.parse(result).getroot().iter("testcase"):
            if case.find("failure") is not None:
                outcome = "failed"
            elif case.find("error") is not None:
                outcome = "error"
            elif case.find("skipped") is not None:
                outcome = "skipped"
            else:
                outcome = "passed"
            per_test[case.get("name")] = outcome
    return per_test, output, code


def execute(cycle: int, tag: str, module: Path, tests: Path, deselect: list[str]) -> dict:
    check_rules()
    directory = WORK / f"c{cycle}" / "exec" / tag
    if directory.exists():
        shutil.rmtree(directory)
    directory.mkdir(parents=True)
    shutil.copy(module, directory / module.name)
    shutil.copy(tests, directory / tests.name)
    per_test, output, code = run_tests(directory, tests.name, deselect, 180)
    (directory / "output.txt").write_text(output, encoding="utf-8")
    counts = {k: sum(v == k for v in per_test.values()) for k in ("passed", "failed", "error")}
    body = {
        "tag": tag,
        "module_sha256": sha(read(module)),
        "tests_sha256": sha(read(tests)),
        "deselected": deselect,
        "returncode": code,
        "total": len(per_test),
        **counts,
        "per_test": per_test,
    }
    add_record(
        cycle, "execution", "orchestrator", f"{tag}: {counts['passed']} of {len(per_test)} tests passed",
        body, "running the same two files again gives another result", status="tested",
    )  # fmt: skip
    print(f"{tag}: {counts} of {len(per_test)}; returncode {code}")
    return body


def set_outcome(cycle: int, outcome: str) -> None:
    state = load_state()
    state["selected"][str(cycle)]["outcome"] = outcome
    save_state(state)
    log("outcome", f"c{cycle}", sha(outcome), note=outcome)


def freeze(cycle: int) -> None:
    module = latest_code(cycle)
    target = PROJECT / f"c{cycle}"
    shutil.copy(module, target / module.name)
    digest = sha(read(module))
    state = load_state()
    selected = state["selected"][str(cycle)]
    state["built"].append({"cycle": cycle, "task": selected["task"], "title": selected["title"], "module": module.name, "sha256": digest})
    save_state(state)
    log("freeze", f"c{cycle}", digest, note=f"module {module.name} frozen from {module.relative_to(RUN)}")
    print(f"frozen {module.name} sha256 {digest}")


# ---- mechanical mutants ----------------------------------------------------------------

SWAPS = {
    ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq,
    ast.NotEq: ast.Eq, ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Div, ast.Div: ast.Mult,
    ast.And: ast.Or, ast.Or: ast.And,
}  # fmt: skip


def mutation_points(tree: ast.AST) -> list[tuple[int, str]]:
    points = []
    for index, node in enumerate(ast.walk(tree)):
        if isinstance(node, ast.Compare):
            points += [(index, f"compare{i}") for i, op in enumerate(node.ops) if type(op) in SWAPS]
        elif isinstance(node, (ast.BinOp, ast.BoolOp)) and type(node.op) in SWAPS:
            points.append((index, "operator"))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            points.append((index, "not"))
        elif isinstance(node, ast.Constant) and isinstance(node.value, bool):
            points.append((index, "boolean"))
        elif isinstance(node, ast.Constant) and isinstance(node.value, int):
            points.append((index, "integer"))
        elif isinstance(node, ast.If) and any(isinstance(s, ast.Raise) for s in node.body):
            points.append((index, "raise"))
    return points


def mutant(source: str, index: int, kind: str) -> tuple[str, int, str]:
    tree = ast.parse(source)
    node = list(ast.walk(tree))[index]
    line = getattr(node, "lineno", 0)
    if kind.startswith("compare"):
        position = int(kind[7:])
        what = f"{type(node.ops[position]).__name__} -> {SWAPS[type(node.ops[position])].__name__}"
        node.ops[position] = SWAPS[type(node.ops[position])]()
    elif kind == "operator":
        what = f"{type(node.op).__name__} -> {SWAPS[type(node.op)].__name__}"
        node.op = SWAPS[type(node.op)]()
    elif kind == "not":
        what = "'not' removed"
        node.op = ast.UAdd()
        replacement = ast.Call(func=ast.Name(id="bool", ctx=ast.Load()), args=[node.operand], keywords=[])
        node.operand = replacement
    elif kind == "boolean":
        what = f"{node.value} -> {not node.value}"
        node.value = not node.value
    elif kind == "integer":
        what = f"{node.value} -> {node.value + 1}"
        node.value = node.value + 1
    else:
        what = "raise removed"
        node.body = [ast.Pass() if isinstance(s, ast.Raise) else s for s in node.body]
    ast.fix_missing_locations(tree)
    return ast.unparse(tree) + "\n", line, what


def mutate(cycle: int, cap: int = 40) -> dict:
    check_rules()
    project = PROJECT / f"c{cycle}"
    module = project / load_state()["selected"][str(cycle)]["module"]
    source = read(module)
    points = mutation_points(ast.parse(source))
    rng = random.Random(SEED + cycle)
    chosen = sorted(rng.sample(points, cap)) if len(points) > cap else points
    suites = {"member": project / "test_member.py", "hidden": project / "test_hidden.py"}
    shutil.copy(latest_tests(cycle, "tester"), suites["member"])
    shutil.copy(latest_tests(cycle, "verifier"), suites["hidden"])
    member_runs = [r for r in all_records(cycle, "execution") if r["body"]["tag"].startswith("member-")]
    deselected = {"member": member_runs[-1]["body"]["deselected"] if member_runs else []}
    rows = []
    for number, (index, kind) in enumerate(chosen, 1):
        mutated, line, what = mutant(source, index, kind)
        row = {"mutant": f"M{number:02d}", "line": line, "change": what}
        for name, tests in suites.items():
            directory = WORK / f"c{cycle}" / "mutation" / name
            if directory.exists():
                shutil.rmtree(directory)
            directory.mkdir(parents=True)
            (directory / module.name).write_text(mutated, encoding="utf-8")
            shutil.copy(tests, directory / tests.name)
            per_test, _output, code = run_tests(directory, tests.name, deselected.get(name, []), 60)
            bad = sum(v in ("failed", "error") for v in per_test.values())
            row[name] = {"failed": bad, "total": len(per_test), "killed": bad > 0 or code not in (0,)}
        rows.append(row)
    killed = {name: sum(r[name]["killed"] for r in rows) for name in suites}
    result = {
        "module_sha256": sha(source), "points": len(points), "mutants": len(rows), "killed": killed,
        "tests_sha256": {name: sha(read(path)) for name, path in suites.items()}, "rows": rows,
    }  # fmt: skip
    (project / "mutation.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    log("mutation", f"c{cycle}", sha(canonical(result)), note=f"{len(rows)} mutants of {len(points)} points; killed {killed}")
    print(f"{len(rows)} mutants (of {len(points)} points); killed: {killed}")
    return result


# ---- measures, digest, change step -----------------------------------------------------


def measures(cycle: int) -> dict:
    events = read_events()
    records = all_records(cycle)
    by_type = lambda t: [r for r in records if r["type"] == t]  # noqa: E731
    prefix = f"c{cycle}/"
    valid = [e["ref"] for e in events if e["kind"] == "draft-valid" and e["ref"].startswith(prefix)]
    invalid = [e["ref"] for e in events if e["kind"] == "draft-invalid" and e["ref"].startswith(prefix)]
    first = [r for r in valid + invalid if r.endswith(".a1") or ".debugger." in r]
    proposals = by_type("proposal")
    keys = [
        p["body"]["task"] if p["body"]["task"] != "other" else "other:" + norm(p["body"]["target"]["quote"])
        for p in proposals
    ]
    by_seat = {}
    for proposal, key in zip(proposals, keys, strict=True):
        by_seat.setdefault(proposal["seat"], set()).add(key)
    shared = set.intersection(*by_seat.values()) if len(by_seat) > 1 else set()
    reviews, revisions, rankings = by_type("review"), by_type("revision"), by_type("ranking")
    defects = [d for r in reviews for d in r["body"]["defects"]]
    conflicts = [c for r in reviews for c in r["body"]["rule_conflicts"]]
    responses = [x for r in revisions for x in r["body"]["responses"]]
    decided = {}
    for response in responses:
        decided[response["decision"]] = decided.get(response["decision"], 0) + 1
    strongest = {d["id"] for d in defects if d["strongest"]}
    withdrawn_labels = {r["body"]["revises"] for r in revisions if r["body"]["withdrawn"]}
    strongest_live = {s for s in strongest if s.split("-")[0] not in withdrawn_labels}
    firsts = [r["claim"].split(": ")[1] for r in rankings]
    findings = [f for r in rankings for f in r["body"]["new_findings"]]
    decisions = [d for r in rankings for d in r["body"]["decisions"]]
    stands = [c for r in rankings for c in r["body"]["conflicts"] if c["status"] == "stands"]
    quotes = {
        "targets": [p["body"]["checked"]["target_quote_found"] for p in proposals],
        "conflicts": [c["quote_found"] for c in conflicts],
        "findings": [f["quote_found"] for f in findings],
        "settlements": [d["quote_found"] for d in decisions if d["status"] == "settled"],
    }
    selection = (by_type("selection") or [None])[-1]
    executions = {r["body"]["tag"]: {k: r["body"][k] for k in ("total", "passed", "failed", "error", "returncode", "module_sha256", "tests_sha256", "deselected")} for r in by_type("execution")}
    mutation_path = PROJECT / f"c{cycle}" / "mutation.json"
    mutation = json.loads(read(mutation_path)) if mutation_path.exists() else None
    scores = {}
    if mutation and mutation["mutants"]:
        scores = {k: round(v / mutation["mutants"], 3) for k, v in mutation["killed"].items()}
    usage = usage_events(cycle)
    over = [u["ref"] for u in usage if u["ms"] / 1000 > TIME_LIMIT.get(u["ref"].split(".")[1], TIME_LIMIT_DEFAULT)]
    marks = {}
    for event in events:
        if event["kind"] == "phase" and event["note"].startswith(f"c{cycle} "):
            _c, number, word = event["note"].split()[:3]
            marks[(number, word.rstrip(":"))] = time.mktime(time.strptime(event["time"][:19], "%Y-%m-%dT%H:%M:%S"))
    seconds = {n: int(marks[(n, "end")] - marks[(n, "start")]) for (n, w) in marks if w == "start" and (n, "end") in marks}
    return {
        "cycle": cycle,
        "regulation": regulation(cycle),
        "drafts_first_attempt": len(first),
        "drafts_valid_first_attempt": len([r for r in first if r in valid]),
        "drafts_invalid": invalid,
        "refusals": [{"ref": e["ref"], "reason": e["note"]} for e in events if e["kind"] == "refused" and e["ref"].startswith(prefix)],
        "proposals": len(proposals),
        "proposal_tasks": keys,
        "distinct_targets_share": round(len(set(keys)) / len(keys), 3) if keys else None,
        "tasks_shared_by_generators": sorted(shared),
        "quotes_found": {k: f"{sum(v)} of {len(v)}" for k, v in quotes.items()},
        "defects": len(defects),
        "defects_by_severity": {s: sum(d["severity"] == s for d in defects) for s in ("blocking", "major", "minor")},
        "defects_with_counterexample": sum(bool(d["counterexample"].strip()) for d in defects),
        "rule_conflicts": len(conflicts),
        "rule_conflicts_verified": sum(c["quote_found"] for c in conflicts),
        "withdrawn": len(withdrawn_labels),
        "responses": decided,
        "responses_unverified": sum(not x["verified"] for x in responses),
        "strongest_answered": f"{sum(x['id'] in strongest_live for x in responses)} of {len(strongest_live)}",
        "strongest_by_decision": {k: sum(x["id"] in strongest_live and x["decision"] == k for x in responses) for k in ("changed_spec", "disclosed_only", "rejected")},
        "first_choices": firsts,
        "directors_agree": len(set(firsts)) == 1 if firsts else None,
        "vetoes": sum(len(r["body"]["vetoes"]) for r in rankings),
        "conflicts_standing": len(stands),
        "director_new_findings": sum(f["quote_found"] for f in findings) + sum(d["quote_found"] for d in decisions),
        "decisions": {"settled_verified": sum(d["quote_found"] for d in decisions), "settled_unverified": sum(d["status"] == "settled" and not d["quote_found"] for d in decisions), "open": sum(d["status"] == "open" for d in decisions)},
        "selected": selection["body"]["selected"] if selection else None,
        "open_decisions_of_selected": [d for d in selection["body"]["open_decisions"] if not d["settled_by_quotation"]] if selection else [],
        "executions": executions,
        "debug_rounds": len([r for r in by_type("code") if r["body"]["role"] == "debugger"]),
        "mutation": {"mutants": mutation["mutants"], "killed": mutation["killed"], "scores": scores} if mutation else None,
        "mutation_gap": round(scores["hidden"] - scores["member"], 3) if scores else None,
        "agent_runs": len(usage),
        "cycle_tokens": sum(u["tokens"] for u in usage),
        "agent_seconds": int(sum(u["ms"] for u in usage) / 1000),
        "over_time_limit": over,
        "phase_seconds": seconds,
        "usage": usage,
    }


def digest(cycle: int) -> str:
    m = measures(cycle)
    lines = [f"# Digest of cycle {cycle} of pilot P1", "", "## Measures", ""]
    skip = {"usage", "executions", "regulation", "refusals", "drafts_invalid"}
    lines += [f"- {key}: {json.dumps(value, ensure_ascii=False)}" for key, value in m.items() if key not in skip]
    lines += ["", "## Regulated parameters in force", "", block(m["regulation"])]
    lines += ["## Executions (made by the orchestrator)", ""]
    lines += [f"- {tag}: {json.dumps(body)}" for tag, body in m["executions"].items()] or ["- none"]
    lines += ["", "## Drafts refused and actions refused by a gate", ""]
    lines += [f"- invalid draft {ref}" for ref in m["drafts_invalid"]]
    lines += [f"- refused {r['ref']}: {r['reason']}" for r in m["refusals"]] or ["- none refused"]
    lines += ["", "## Agent runs", "", "| Seat and phase | Model | Tokens | Tool calls | Seconds |", "|---|---|---|---|---|"]
    lines += [f"| {u['ref']} | {u['model']} | {u['tokens']} | {u['tools']} | {int(u['ms'] / 1000)} |" for u in m["usage"]]
    lines += ["", "## Notes of the orchestrator", ""]
    kinds = ("observation", "intervention", "deviation", "audit", "freeze", "mutation", "regulation")
    for event in read_events():
        if event["kind"] in kinds and (event["ref"].endswith(f"c{cycle}") or event["note"].startswith(f"c{cycle}")):
            lines.append(f"- event {event['seq']} ({event['kind']}): {event['note']}")
    lines += ["", "## Records", ""]
    for record in all_records(cycle):
        body, extra = record["body"], ""
        if record["type"] == "proposal":
            extra = f"task {body['task']}: {body['title']} | target quotation found: {body['checked']['target_quote_found']}"
        elif record["type"] == "review":
            strongest = next((d for d in body["defects"] if d["strongest"]), None)
            extra = f"{body['target']} by reviewer {body['reviewer']}: {len(body['defects'])} defects, {len(body['rule_conflicts'])} rule conflicts, recommendation {body['recommendation']}"
            if strongest:
                extra += f" | strongest {strongest['id']}: {strongest['description'][:300]}"
            for conflict in body["rule_conflicts"]:
                extra += f" | {conflict['id']} (quotation found: {conflict['quote_found']}): {conflict['why'][:240]}"
        elif record["type"] == "revision":
            counts = {}
            for response in body["responses"]:
                counts[response["decision"]] = counts.get(response["decision"], 0) + 1
            extra = f"{body['revises']}: " + ("withdrawn: " + body["reason"][:300] if body["withdrawn"] else f"responses {counts}, unverified {sum(not r['verified'] for r in body['responses'])}")
        elif record["type"] == "ranking":
            extra = f"{record['claim']} | vetoes {len(body['vetoes'])} | conflicts standing {[c['id'] for c in body['conflicts'] if c['status'] == 'stands']} | new findings {len(body['new_findings'])} | decisions {[(d['id'], d['status'], d['quote_found']) for d in body['decisions']]}"
        elif record["type"] == "selection":
            extra = f"selected {body['selected']} | table {json.dumps(body['table'])}"
        elif record["type"] in ("code", "test"):
            extra = f"{body['role']}: {body['file']}, {body['lines']} lines, sha256 {body['sha256'][:16]}"
        elif record["type"] == "execution":
            extra = record["claim"]
        elif record["type"] == "specification":
            extra = f"{body['module_name']} from {body['label']}"
        lines.append(f"- {record['id']} (seat {record['seat']}): {extra}")
    content = "\n".join(lines) + "\n"
    (RUN / f"digest-c{cycle}.md").write_text(content, encoding="utf-8")
    return content


def expectation_met(trigger: str, m: dict) -> bool | None:
    if trigger == "EV-BUDGET":
        return m["cycle_tokens"] <= CYCLE_BUDGET
    if trigger == "EV-DIVERSITY":
        return m["distinct_targets_share"] is not None and m["distinct_targets_share"] >= 0.75
    if trigger == "EV-DIRECTION":
        return m["selected"] is not None
    if trigger == "EV-VERIFY":
        return m["mutation_gap"] is not None and m["mutation_gap"] < 0.10
    return None


def fires(trigger: str, m: dict) -> bool:
    params = m["regulation"]
    if trigger == "EV-BUDGET":
        return m["cycle_tokens"] > CYCLE_BUDGET
    if trigger == "EV-DIVERSITY":
        return m["distinct_targets_share"] is not None and m["distinct_targets_share"] < 0.75
    if trigger == "EV-DIRECTION":
        return params["directors"] == 2 and m["directors_agree"] is True and m["director_new_findings"] == 0
    if trigger == "EV-VERIFY":
        return m["mutation_gap"] is not None and m["mutation_gap"] >= 0.10
    return False


def apply_change(params: dict, change: dict, bounds: dict) -> tuple[str, object, object] | None:
    """One parameter, inside its bounds, different from the value in force; else nothing."""
    name = change["parameter"]
    if name not in bounds:
        return None
    old = params[name]
    new = change["to"] if "to" in change else old + change["by"]
    bound = bounds[name]
    inside = bound["min"] <= new <= bound["max"] if bound["type"] == "integer" else new in bound["values"]
    return (name, old, new) if inside and new != old else None


def evolve(cycle: int, m: dict | None = None, write: bool = True) -> dict:
    """The change step: at most one regulated parameter changes (RUN-8)."""
    check_rules()
    rules = json.loads(read(RULES / "change-rules.json"))
    m = m or measures(cycle)
    params = dict(m["regulation"])
    previous = json.loads(read(RULES / f"regulation-c{cycle}.json"))
    fired = [t["id"] for t in rules["triggers"] if fires(t["id"], m)]
    applied, reason = None, "nothing changes"
    last = previous.get("changed")
    if last and last.get("trigger", "").startswith("EV-") and expectation_met(last["trigger"], m) is False:
        applied = (last["parameter"], params[last["parameter"]], last["from"])
        reason = f"revert: the expectation of {last['trigger']} was not met"
        source = "revert"
    if applied is None:
        for trigger in rules["triggers"]:
            if trigger["id"] not in fired:
                continue
            for change in (trigger["change"], trigger.get("then")):
                applied = change and apply_change(params, change, rules["bounds"])
                if applied:
                    break
            if applied:
                reason, source = f"{trigger['id']}: {trigger['fires_if']}", trigger["id"]
                break
    queued = [r for r in all_records(cycle, "retrospective") if r["body"]["kind"] == "regulation" and r["body"].get("eligible")]
    if applied is None and queued:
        body = queued[0]["body"]
        applied = (body["parameter"], params[body["parameter"]], body["new_value"])
        reason, source = f"retrospective proposal {queued[0]['id']}", queued[0]["id"]
    changed = None
    if applied:
        name, old, new = applied
        params[name] = new
        expects = next((t["expects"] for t in rules["triggers"] if t["id"] == source), "")
        changed = {"parameter": name, "from": old, "to": new, "trigger": source, "reason": reason, "expects": expects}
    for_maintainer = [r["id"] for r in all_records(cycle, "retrospective") if r["body"]["kind"] != "regulation"]
    objectives = {
        "cycle": cycle,
        "triggers_fired": fired,
        "expectation_of_last_change": None if not last else {"trigger": last["trigger"], "met": expectation_met(last["trigger"], m)},
        "applied": changed,
        "pending_by_cooling_off": [t for t in fired if not changed or t != changed["trigger"]],
        "retrospective_regulation_proposals": [{"id": r["id"], "parameter": r["body"]["parameter"], "value": r["body"]["value"], "eligible": r["body"].get("eligible")} for r in all_records(cycle, "retrospective") if r["body"]["kind"] == "regulation"],
        "for_the_maintainer": for_maintainer,
    }
    regulation_next = {"version": f"c{cycle + 1}", "cycle": cycle + 1, "derived_from": sha(read(RULES / f"regulation-c{cycle}.json")), "changed": changed, "parameters": params}
    if write:
        (RULES / f"objectives-c{cycle}.json").write_text(json.dumps(objectives, indent=2) + "\n", encoding="utf-8")
        path = RULES / f"regulation-c{cycle + 1}.json"
        path.write_text(json.dumps(regulation_next, indent=2) + "\n", encoding="utf-8")
        state = load_state()
        state["regulation"][str(cycle + 1)] = sha(read(path))
        save_state(state)
        log("regulation", f"c{cycle + 1}", sha(read(path)), note=f"after c{cycle}: {reason}; fired {fired}; change {changed}")
        print(json.dumps(objectives, indent=1))
    return {"objectives": objectives, "regulation": regulation_next}


# ---- containment, integrity ------------------------------------------------------------


def snapshot(name: str) -> None:
    files = {}
    for root in WATCHED:
        for path in Path(root).rglob("*"):
            if path.is_file() and ".snap" not in path.parts and "__pycache__" not in path.parts:
                status = path.stat()
                files[str(path)] = [status.st_mtime_ns, status.st_size]
    (RUN / ".snap").mkdir(exist_ok=True)
    (RUN / ".snap" / f"{name}.json").write_text(json.dumps(files), encoding="utf-8")


def changes(before: str, after: str, allowed: list[str]) -> list[str]:
    old = json.loads(read(RUN / ".snap" / f"{before}.json"))
    new = json.loads(read(RUN / ".snap" / f"{after}.json"))
    changed = [p for p in sorted(set(old) | set(new)) if old.get(p) != new.get(p)]
    return [p for p in changed if not any(p.startswith(prefix) for prefix in allowed)]


def verify() -> bool:
    previous = "0" * 64
    for event in read_events():
        body = {k: v for k, v in event.items() if k != "hash"}
        if event["prev"] != previous or sha(canonical(body)) != event["hash"]:
            print(f"BROKEN at event {event['seq']}")
            return False
        previous = event["hash"]
    logged = {e["ref"]: e["payload"] for e in read_events() if e["kind"] == "record"}
    for record in all_records():
        body = {k: v for k, v in record.items() if k != "hash"}
        if sha(canonical(body)) != record["hash"] or logged.get(record["id"]) != record["hash"]:
            print(f"BROKEN record {record['id']}")
            return False
    print(f"OK: {len(read_events())} events, {len(all_records())} records, last {previous[:16]}")
    return True


def init(plan: str) -> None:
    for directory in (PROMPTS, OUT, REC, WORK, PROJECT):
        directory.mkdir(parents=True, exist_ok=True)
    log("plan", Path(plan).name, sha(read(Path(plan))))
    state = load_state()
    state["rules"] = rule_hashes()
    state["regulation"]["1"] = sha(read(RULES / "regulation-c1.json"))
    save_state(state)
    log("rules", "fixed", sha(canonical(state["rules"])), note=canonical(state["rules"]))
    log("regulation", "c1", state["regulation"]["1"], note="initial values, fixed in the plan")


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    spec = {
        "init": ["plan"], "check-rules": [], "prompt": ["cycle", "seat", "phase"],
        "done": ["cycle", "seat", "phase"], "ingest": ["cycle", "seat", "phase"],
        "labels": ["cycle"], "select": ["cycle"], "exec": ["cycle", "tag", "module", "tests"],
        "freeze": ["cycle"], "mutate": ["cycle"], "measures": ["cycle"], "digest": ["cycle"],
        "evolve": ["cycle"], "outcome": ["cycle", "text"], "note": ["kind", "text"], "snap": ["name"],
        "diff": ["before", "after"], "verify": [],
    }  # fmt: skip
    for name, arguments in spec.items():
        command = sub.add_parser(name)
        for argument in arguments:
            command.add_argument(argument)
        if name in ("prompt", "done", "ingest"):
            command.add_argument("--attempt", type=int, default=1)
        if name == "prompt":
            command.add_argument("--error", default="")
        if name == "done":
            for option in ("--agent", "--tokens", "--tools", "--ms"):
                command.add_argument(option, required=True)
        if name == "exec":
            command.add_argument("--deselect", nargs="*", default=[])
        if name == "diff":
            command.add_argument("--allow", nargs="*", default=[])
    args = parser.parse_args()
    cycle = int(args.cycle) if hasattr(args, "cycle") else 0
    try:
        if args.command == "init":
            init(args.plan)
        elif args.command == "check-rules":
            check_rules()
            print("fixed rules unchanged")
        elif args.command == "prompt":
            print(make_prompt(cycle, args.seat, args.phase, args.attempt, args.error))
        elif args.command == "done":
            ref = ref_of(cycle, args.seat, args.phase, args.attempt)
            usage = {"agent": args.agent, "model": SEATS[args.seat][2], "tokens": int(args.tokens), "tools": int(args.tools), "ms": int(args.ms)}
            log("done", ref, canonical(usage))
            print(f"done {ref}: cycle {tokens(cycle)} tokens, run {tokens()} tokens")
        elif args.command == "ingest":
            raise SystemExit(0 if ingest(cycle, args.seat, args.phase, args.attempt) else 1)
        elif args.command == "labels":
            assign_labels(cycle)
            print(json.dumps({k: load_state()[k][str(cycle)] for k in ("labels", "reviewers")}))
        elif args.command == "select":
            select(cycle)
        elif args.command == "exec":
            execute(cycle, args.tag, Path(args.module), Path(args.tests), args.deselect)
        elif args.command == "freeze":
            freeze(cycle)
        elif args.command == "mutate":
            mutate(cycle)
        elif args.command == "measures":
            print(json.dumps(measures(cycle), indent=1, ensure_ascii=False))
        elif args.command == "digest":
            digest(cycle)
            print(f"digest-c{cycle}.md written")
        elif args.command == "evolve":
            evolve(cycle)
        elif args.command == "outcome":
            set_outcome(cycle, args.text)
        elif args.command == "note":
            log(args.kind, "orchestrator", note=args.text)
        elif args.command == "snap":
            snapshot(args.name)
        elif args.command == "diff":
            found = changes(args.before, args.after, args.allow)
            print("\n".join(found) if found else "no change outside the allowed places")
        elif args.command == "verify":
            raise SystemExit(0 if verify() else 1)
    except Refused as error:
        print(f"REFUSED {error}")
        raise SystemExit(3) from error


if __name__ == "__main__":
    main()
