#!/usr/bin/env python3
"""Tooling of pilot P0.

Assembles the instruction of each seat, validates drafts, keeps a hash-chained record store,
applies the selection rule and runs tests. Written for one exploratory run: it is not the
record store or the harness of the laboratory, which do not exist yet (CHARTER.md R1).
"""

from __future__ import annotations

import argparse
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

RUN = Path(os.environ.get("PILOT_RUN", "/home/claude/pilot-p0"))
PARTS, PROMPTS, OUT, REC, WORK = (RUN / n for n in ("parts", "prompts", "outputs", "records", "work"))
EVENTS, STATE, SPEC = RUN / "events.jsonl", RUN / "state.json", RUN / "project" / "spec.md"
PY = "/home/claude/venv-genailab/bin/python"
SEED = 20261129
TOOL_FUNCTIONS = {"coder", "tester", "debugger", "reference", "verifier"}
SEATS = {  # seat: (function, lens, model)
    "G-S": ("generator", "S", "opus"),
    "G-H": ("generator", "H", "sonnet"),
    "C-S": ("critic", "S", "sonnet"),
    "C-H": ("critic", "H", "opus"),
    "D-1": ("director", None, "fable"),
    "D-2": ("director", None, "opus"),
    "K": ("coder", None, "sonnet"),
    "T": ("tester", None, "opus"),
    "X": ("debugger", None, "opus"),
    "B": ("reference", None, "sonnet"),
    "V": ("verifier", None, "fable"),
    "R-S": ("retrospective", "S", "sonnet"),
    "R-H": ("retrospective", "H", "opus"),
}
PUBLIC = ("title", "claim", "serves", "specification", "estimated_lines", "risks", "falsifier")
WATCHED = ("/home/claude/pilot-p0", "/mnt/user-data/outputs/genai-lab", "/home/claude/scratch")


class Invalid(Exception):
    """A draft that does not have the required form."""


def canonical(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_events() -> list[dict]:
    if not EVENTS.exists():
        return []
    return [json.loads(line) for line in EVENTS.read_text(encoding="utf-8").splitlines()]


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


def load_state() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"counters": {}, "labels": {}, "reviewers": {}, "prompts": 0}


def save_state(state: dict) -> None:
    STATE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def add_record(rtype, seat, claim, body, falsifier, parents=(), status="proposed", draft=""):
    state = load_state()
    number = state["counters"].get(rtype, 0) + 1
    state["counters"][rtype] = number
    save_state(state)
    record = {
        "schema_version": 0,
        "id": f"P0/c1/{rtype}-{number:02d}",
        "type": rtype,
        "task_id": "P0",
        "cycle": 1,
        "seat": seat,
        "parents": list(parents),
        "claim": claim,
        "body": body,
        "evidence": [],
        "falsifier": falsifier,
        "status": status,
        "call": {"model": SEATS[seat][2] if seat in SEATS else "none", "draft": draft},
        "seq": len(read_events()),
    }
    record["hash"] = sha(canonical(record))
    REC.mkdir(parents=True, exist_ok=True)
    text = json.dumps(record, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    (REC / f"{rtype}-{number:02d}.json").write_text(text, encoding="utf-8")
    log("record", record["id"], record["hash"])
    return record


def all_records(rtype: str | None = None) -> list[dict]:
    records = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(REC.glob("*.json"))]
    records.sort(key=lambda r: r["seq"])
    return [r for r in records if rtype is None or r["type"] == rtype]


# ---- validation -----------------------------------------------------------------------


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


def check_proposal(proposal, where):
    for key in ("title", "claim", "serves", "falsifier"):
        text(proposal, key, where)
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
    for risk in items(proposal, "risks", where, 1):
        if not isinstance(risk, str) or not risk.strip():
            raise Invalid(f"{where}: every risk must be non-empty text")


def load_draft(path: Path) -> dict:
    if not path.is_file():
        raise Invalid(f"no draft at {path}")
    try:
        draft = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise Invalid(f"the file is not one JSON object: {error}") from error
    if not isinstance(draft, dict):
        raise Invalid("the file is not one JSON object")
    return draft


# ---- views ----------------------------------------------------------------------------


def versions() -> dict:
    """For each label: the original proposal, its revision if any, and the current version."""
    records = all_records()
    by_id = {r["id"]: r for r in records}
    result = {}
    for label, record_id in sorted(load_state()["labels"].items()):
        revision = next(
            (r for r in records if r["type"] == "revision" and r["body"]["revises"] == label), None
        )
        if revision is None:
            current = by_id[record_id]
        else:
            current = None if revision["body"]["withdrawn"] else revision
        result[label] = {"original": by_id[record_id], "revision": revision, "current": current}
    return result


def reviews_of(label: str) -> list[dict]:
    found = [r for r in all_records("review") if r["body"]["target"] == label]
    return sorted(found, key=lambda r: r["body"]["reviewer"])


def block(obj: object) -> str:
    return "```json\n" + json.dumps(obj, indent=2, ensure_ascii=False) + "\n```\n"


def reviews_text(label: str) -> str:
    parts = []
    for review in reviews_of(label):
        body = review["body"]
        parts.append(f"Reviewer {body['reviewer']} (recommendation: {body['recommendation']})\n")
        parts.append(block({"defects": body["defects"], "strongest_objection": review["claim"]}))
    return "\n".join(parts) if parts else "No review was received.\n"


def view_critic() -> str:
    parts = ["# Proposals to review\n"]
    for label, version in versions().items():
        parts.append(f"## {label}\n\n" + block({k: version["original"]["body"][k] for k in PUBLIC}))
    return "\n".join(parts)


def view_reviser(seat: str) -> str:
    parts = ["# The proposals of this seat and their reviews\n"]
    for label, version in versions().items():
        if version["original"]["seat"] != seat:
            continue
        parts.append(f"## {label}\n\n" + block({k: version["original"]["body"][k] for k in PUBLIC}))
        parts.append(f"### Reviews of {label}\n\n" + reviews_text(label))
    return "\n".join(parts)


def view_director() -> str:
    parts = ["# Proposals to rank\n"]
    for label, version in versions().items():
        if version["current"] is None:
            continue
        current = version["current"]
        parts.append(f"## {label}\n\n" + block({k: current["body"][k] for k in PUBLIC}))
        parts.append(f"### Reviews {label} received before revision\n\n" + reviews_text(label))
        if version["revision"] is None:
            parts.append("The author did not revise this proposal.\n")
        else:
            responses = version["revision"]["body"]["responses"]
            parts.append("### The author's responses\n\n" + block(responses))
    return "\n".join(parts)


def make_prompt(seat: str, phase: str, view: str = "") -> Path:
    function, lens, _model = SEATS[seat]
    uses_tools = function in TOOL_FUNCTIONS
    parts = [(PARTS / ("rules-tools.md" if uses_tools else "rules-text.md")).read_text("utf-8")]
    if not uses_tools:
        parts.append((PARTS / "brief.md").read_text("utf-8"))
    if lens:
        parts.append((PARTS / f"lens-{lens}.md").read_text("utf-8"))
    part = (PARTS / f"fn-{phase}.md").read_text("utf-8")
    if uses_tools:
        spec_text = SPEC.read_text("utf-8")
        module = re.search(r"^Module: `([^`]+)`", spec_text, re.MULTILINE).group(1)
        part = part.replace("MODULE_NAME", module)
        view = "# The specification\n\n" + spec_text
        directory = WORK / seat
        directory.mkdir(parents=True, exist_ok=True)
        tail = f"# Your working directory\n\n`{directory}`\n"
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        tail = f"# Your output path\n\n`{OUT / f'{seat}.{phase}.json'}`\n"
    parts += [part, view, tail]
    state = load_state()
    state["prompts"] += 1
    save_state(state)
    PROMPTS.mkdir(parents=True, exist_ok=True)
    path = PROMPTS / f"{state['prompts']:02d}-{seat}-{phase}.md"
    content = "\n".join(p.rstrip("\n") + "\n" for p in parts if p)
    path.write_text(content, encoding="utf-8")
    log("prompt", path.name, sha(content), note=f"model={SEATS[seat][2]}")
    return path


# ---- ingestion ------------------------------------------------------------------------


def ingest_generator(seat: str, draft: dict, name: str) -> None:
    proposals = items(draft, "proposals", "draft", 2)
    if len(proposals) != 2:
        raise Invalid("draft: exactly two proposals are required")
    for i, proposal in enumerate(proposals, 1):
        check_proposal(proposal, f"proposal {i}")
    for proposal in proposals:
        body = {k: proposal[k] for k in PUBLIC}
        add_record("proposal", seat, proposal["claim"], body, proposal["falsifier"], draft=name)


def assign_labels() -> None:
    state = load_state()
    ids = [r["id"] for r in all_records("proposal")]
    rng = random.Random(SEED)
    rng.shuffle(ids)
    state["labels"] = {f"P{i}": record_id for i, record_id in enumerate(ids, 1)}
    critics = ["C-S", "C-H"]
    rng.shuffle(critics)
    state["reviewers"] = {critics[0]: "A", critics[1]: "B"}
    save_state(state)
    mapping = {"labels": state["labels"], "reviewers": state["reviewers"]}
    log("labels", "proposals", sha(canonical(mapping)), note=canonical(mapping))


def ingest_critic(seat: str, draft: dict, name: str) -> None:
    labels = load_state()["labels"]
    tag = load_state()["reviewers"][seat]
    reviews = items(draft, "reviews", "draft", 1)
    targets = [text(r, "target", "review") for r in reviews]
    if sorted(targets) != sorted(labels):
        raise Invalid(f"draft: one review is required for each of {sorted(labels)}, got {targets}")
    for review in reviews:
        where = f"review of {review['target']}"
        for i, defect in enumerate(items(review, "defects", where), 1):
            one_of(defect, "severity", f"{where}, defect {i}", {"blocking", "major", "minor"})
            text(defect, "description", f"{where}, defect {i}")
            text(defect, "counterexample", f"{where}, defect {i}", empty_ok=True)
        text(review, "strongest_objection", where)
        one_of(review, "recommendation", where, {"keep", "revise", "drop"})
        text(review, "falsifier", where)
    for review in reviews:
        label = review["target"]
        defects = [
            {"id": f"{label}-{tag}-{i}", **{k: d[k] for k in ("severity", "description", "counterexample")}}
            for i, d in enumerate(review["defects"], 1)
        ]
        body = {
            "target": label,
            "reviewer": tag,
            "defects": defects,
            "recommendation": review["recommendation"],
        }
        add_record(
            "review", seat, review["strongest_objection"], body, review["falsifier"],
            parents=[labels[label]], draft=name,
        )  # fmt: skip


def ingest_reviser(seat: str, draft: dict, name: str) -> None:
    own = {label: v for label, v in versions().items() if v["original"]["seat"] == seat}
    revisions = items(draft, "revisions", "draft", 1)
    if sorted(text(r, "revises", "revision") for r in revisions) != sorted(own):
        raise Invalid(f"draft: one entry is required for each of {sorted(own)}")
    for revision in revisions:
        label = revision["revises"]
        where = f"revision of {label}"
        if not isinstance(revision.get("withdrawn"), bool):
            raise Invalid(f"{where}: 'withdrawn' must be true or false")
        expected = sorted(d["id"] for r in reviews_of(label) for d in r["body"]["defects"])
        responses = items(revision, "responses", where)
        if sorted(text(r, "defect", where) for r in responses) != expected:
            raise Invalid(f"{where}: one response is required for each defect of {expected}")
        for response in responses:
            one_of(response, "decision", where, {"accepted", "rejected"})
            text(response, "note", where)
        if revision["withdrawn"]:
            text(revision, "reason", where)
        else:
            check_proposal(revision, where)
    for revision in revisions:
        label = revision["revises"]
        body = {k: revision[k] for k in ("revises", "withdrawn", "responses")}
        parents = [own[label]["original"]["id"]] + [r["id"] for r in reviews_of(label)]
        if revision["withdrawn"]:
            body["reason"] = revision["reason"]
            add_record(
                "revision", seat, revision["reason"], body, "", parents=parents,
                status="withdrawn", draft=name,
            )  # fmt: skip
        else:
            body.update({k: revision[k] for k in PUBLIC})
            add_record(
                "revision", seat, revision["claim"], body, revision["falsifier"],
                parents=parents, draft=name,
            )  # fmt: skip


def ingest_director(seat: str, draft: dict, name: str) -> None:
    active = sorted(label for label, v in versions().items() if v["current"] is not None)
    ranking = items(draft, "ranking", "draft", 1)
    if sorted(text(r, "proposal", "ranking") for r in ranking) != active:
        raise Invalid(f"draft: every proposal of {active} must be ranked exactly once")
    ranks = [r.get("rank") for r in ranking]
    if any(isinstance(r, bool) or not isinstance(r, int) for r in ranks) or sorted(ranks) != list(
        range(1, len(active) + 1)
    ):
        raise Invalid(f"draft: ranks must be 1 to {len(active)} without ties, got {ranks}")
    for entry in ranking:
        text(entry, "reason", f"ranking of {entry['proposal']}")
    for veto in items(draft, "vetoes", "draft"):
        one_of(veto, "proposal", "veto", set(active))
        text(veto, "reason", "veto")
    text(draft, "falsifier", "draft")
    current = versions()
    first = next(r["proposal"] for r in ranking if r["rank"] == 1)
    body = {"ranking": ranking, "vetoes": draft["vetoes"]}
    add_record(
        "ranking", seat, f"first choice: {first}", body, draft["falsifier"],
        parents=[current[label]["current"]["id"] for label in active], draft=name,
    )  # fmt: skip


def ingest_retrospective(seat: str, draft: dict, name: str) -> None:
    proposals = items(draft, "proposals", "draft", 1)
    if len(proposals) > 3:
        raise Invalid("draft: at most three proposals")
    keys = ("title", "observation", "change", "expected_effect", "test", "falsifier")
    for i, proposal in enumerate(proposals, 1):
        for key in keys:
            text(proposal, key, f"proposal {i}")
        for evidence in items(proposal, "evidence", f"proposal {i}", 1):
            if not isinstance(evidence, str) or not evidence.strip():
                raise Invalid(f"proposal {i}: every item of 'evidence' must be non-empty text")
    for proposal in proposals:
        body = {k: proposal[k] for k in (*keys[:-1], "evidence")}
        add_record("retrospective", seat, proposal["change"], body, proposal["falsifier"], draft=name)


INGEST = {
    "generator": ingest_generator,
    "critic": ingest_critic,
    "reviser": ingest_reviser,
    "director": ingest_director,
    "retro": ingest_retrospective,
}


def ingest(seat: str, phase: str) -> bool:
    path = OUT / f"{seat}.{phase}.json"
    try:
        draft = load_draft(path)
        text(draft, "assumptions", "draft", empty_ok=True)
        INGEST[phase](seat, draft, path.name)
    except Invalid as error:
        log("draft-invalid", f"{seat}.{phase}", note=str(error))
        print(f"INVALID {seat}.{phase}: {error}")
        return False
    log("draft-valid", f"{seat}.{phase}", sha(path.read_text(encoding="utf-8")))
    print(f"VALID {seat}.{phase}")
    return True


def ingest_work(seat: str, files: list[str], rtype: str) -> bool:
    directory = WORK / seat
    try:
        summary = load_draft(directory / "summary.json")
        claim, falsifier = text(summary, "claim", "summary"), text(summary, "falsifier", "summary")
        missing = [name for name in files if not (directory / name).is_file()]
        if missing:
            raise Invalid(f"missing deliverable(s): {missing}")
    except Invalid as error:
        log("draft-invalid", f"{seat}.work", note=str(error))
        print(f"INVALID {seat}.work: {error}")
        return False
    delivered = {}
    for name in files:
        content = (directory / name).read_text(encoding="utf-8")
        delivered[name] = {"sha256": sha(content), "lines": len(content.splitlines())}
    body = {"files": delivered, "summary": summary}
    add_record(rtype, seat, claim, body, falsifier, draft=f"work/{seat}/summary.json")
    log("draft-valid", f"{seat}.work", sha(canonical(delivered)))
    print(f"VALID {seat}.work {json.dumps(delivered)}")
    return True


# ---- selection, specification, execution ----------------------------------------------


def aggregate() -> None:
    active = sorted(label for label, v in versions().items() if v["current"] is not None)
    rankings = all_records("ranking")
    if not rankings or not active:
        raise SystemExit("nothing to aggregate")
    table = {}
    for label in active:
        ranks = [next(e["rank"] for e in r["body"]["ranking"] if e["proposal"] == label) for r in rankings]
        vetoes = sum(any(v["proposal"] == label for v in r["body"]["vetoes"]) for r in rankings)
        table[label] = {
            "ranks": ranks,
            "sum": sum(ranks),
            "best": min(ranks),
            "vetoes": vetoes,
            "excluded": vetoes == len(rankings),
        }
    eligible = [label for label in active if not table[label]["excluded"]]
    rule = (
        "a proposal vetoed by every director is excluded; the lowest sum of ranks wins; "
        "ties go to the better single rank, then to the lower identifier"
    )
    selected = None
    if eligible:
        selected = min(eligible, key=lambda x: (table[x]["sum"], table[x]["best"], int(x[1:])))
    body = {"rule": rule, "table": table, "selected": selected}
    add_record(
        "selection", "orchestrator", f"{selected} is selected by the rule of the plan", body,
        "applying the rule to the ranking records gives another proposal",
        parents=[r["id"] for r in rankings], status="selected" if selected else "rejected",
    )  # fmt: skip
    print(json.dumps(body, indent=2))
    if selected:
        render_spec(selected)


def render_spec(label: str) -> None:
    current = versions()[label]["current"]
    body, spec = current["body"], current["body"]["specification"]
    lines = [
        f"# Specification: {body['title']}",
        "",
        f"Module: `{spec['module_name']}`",
        "",
        f"Purpose: {body['claim']}",
        "",
        "Constraints: at most 150 lines; standard library only; pure functions (no network, no "
        "model calls, no reading or writing of files, no clock, no unseeded randomness).",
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
    SPEC.parent.mkdir(parents=True, exist_ok=True)
    SPEC.write_text(content, encoding="utf-8")
    body = {"label": label, "module_name": spec["module_name"], "sha256": sha(content)}
    add_record(
        "specification", "orchestrator", f"spec.md is the specification of {label}, unchanged",
        body, "spec.md contains a statement that the selected record does not contain",
        parents=[current["id"]], status="selected",
    )  # fmt: skip


def execute(tag: str, module: Path, tests: Path, deselect: list[str]) -> dict:
    directory = WORK / "exec" / tag
    if directory.exists():
        shutil.rmtree(directory)
    directory.mkdir(parents=True)
    shutil.copy(module, directory / module.name)
    shutil.copy(tests, directory / tests.name)
    command = [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=short", "--junitxml=result.xml"]
    command += [tests.name] + [f"--deselect={tests.name}::{name}" for name in deselect]
    environment = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "HOME": str(directory)}
    try:
        done = subprocess.run(
            command, cwd=directory, env=environment, capture_output=True, text=True, timeout=180
        )
        output, code = done.stdout + done.stderr, done.returncode
    except subprocess.TimeoutExpired:
        output, code = "TIMEOUT after 180 s", -1
    (directory / "output.txt").write_text(output, encoding="utf-8")
    per_test = {}
    if (directory / "result.xml").exists():
        for case in ET.parse(directory / "result.xml").getroot().iter("testcase"):
            if case.find("failure") is not None:
                outcome = "failed"
            elif case.find("error") is not None:
                outcome = "error"
            elif case.find("skipped") is not None:
                outcome = "skipped"
            else:
                outcome = "passed"
            per_test[case.get("name")] = outcome
    counts = {k: sum(v == k for v in per_test.values()) for k in ("passed", "failed", "error")}
    body = {
        "tag": tag,
        "module_sha256": sha(module.read_text(encoding="utf-8")),
        "tests_sha256": sha(tests.read_text(encoding="utf-8")),
        "deselected": deselect,
        "returncode": code,
        "total": len(per_test),
        **counts,
        "per_test": per_test,
    }
    add_record(
        "execution", "orchestrator", f"{tag}: {counts['passed']} of {len(per_test)} tests passed",
        body, "running the same two files again gives another result", status="tested",
    )  # fmt: skip
    print(f"{tag}: {counts} of {len(per_test)}; returncode {code}")
    return body


# ---- containment, integrity -----------------------------------------------------------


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
    old = json.loads((RUN / ".snap" / f"{before}.json").read_text(encoding="utf-8"))
    new = json.loads((RUN / ".snap" / f"{after}.json").read_text(encoding="utf-8"))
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


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    for name, arguments in {
        "init": ["plan"],
        "prompt": ["seat", "phase"],
        "ingest": ["seat", "phase"],
        "ingest-work": ["seat", "rtype", "files"],
        "labels": [],
        "aggregate": [],
        "exec": ["tag", "module", "tests"],
        "note": ["kind", "text"],
        "snap": ["name"],
        "diff": ["before", "after"],
        "verify": [],
    }.items():
        command = sub.add_parser(name)
        for argument in arguments:
            command.add_argument(argument)
        if name == "exec":
            command.add_argument("--deselect", nargs="*", default=[])
        if name == "diff":
            command.add_argument("--allow", nargs="*", default=[])
    args = parser.parse_args()
    if args.command == "init":
        for directory in (PROMPTS, OUT, REC, WORK):
            directory.mkdir(parents=True, exist_ok=True)
        log("plan", Path(args.plan).name, sha(Path(args.plan).read_text(encoding="utf-8")))
    elif args.command == "prompt":
        views = {"critic": view_critic, "director": view_director}
        if args.phase == "reviser":
            view = view_reviser(args.seat)
        elif args.phase == "retro":
            view = (RUN / "digest.md").read_text(encoding="utf-8")
        else:
            view = views[args.phase]() if args.phase in views else ""
        print(make_prompt(args.seat, args.phase, view))
    elif args.command == "ingest":
        raise SystemExit(0 if ingest(args.seat, args.phase) else 1)
    elif args.command == "ingest-work":
        raise SystemExit(0 if ingest_work(args.seat, args.files.split(","), args.rtype) else 1)
    elif args.command == "labels":
        assign_labels()
        print(json.dumps(load_state(), indent=2))
    elif args.command == "aggregate":
        aggregate()
    elif args.command == "exec":
        execute(args.tag, Path(args.module), Path(args.tests), args.deselect)
    elif args.command == "note":
        log(args.kind, "orchestrator", note=args.text)
    elif args.command == "snap":
        snapshot(args.name)
    elif args.command == "diff":
        found = changes(args.before, args.after, args.allow)
        print("\n".join(found) if found else "no change outside the allowed places")
    elif args.command == "verify":
        raise SystemExit(0 if verify() else 1)


if __name__ == "__main__":
    main()
