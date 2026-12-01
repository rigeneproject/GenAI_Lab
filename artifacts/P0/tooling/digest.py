#!/usr/bin/env python3
"""Tooling of pilot P0: the digest given to the retrospective seats, and the run's metrics.

Everything is derived from the records and the event log; nothing is typed by hand.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

RUN = Path("/home/claude/pilot-p0")
LENS = {"G-S": "S", "G-H": "H", "C-S": "S", "C-H": "H", "R-S": "S", "R-H": "H"}


def load() -> tuple[list[dict], list[dict], dict]:
    records = [json.loads(p.read_text(encoding="utf-8")) for p in (RUN / "records").glob("*.json")]
    records.sort(key=lambda r: r["seq"])
    events = [json.loads(line) for line in (RUN / "events.jsonl").read_text("utf-8").splitlines()]
    state = json.loads((RUN / "state.json").read_text(encoding="utf-8"))
    return records, events, state


def usage(events: list[dict]) -> list[dict]:
    rows = []
    for event in events:
        if event["kind"] != "usage":
            continue
        match = re.match(
            r"(\S+) (\S+): model=(\S+) agent=\S+ tokens=(\d+) tool_uses=(\d+) duration_ms=(\d+)",
            event["note"],
        )
        seat, phase, model, tokens, tools, duration = match.groups()
        rows.append(
            {
                "seat": seat,
                "phase": phase,
                "model": model,
                "tokens": int(tokens),
                "tool_uses": int(tools),
                "seconds": round(int(duration) / 1000),
            }
        )
    return rows


def phase_times(events: list[dict]) -> dict[str, int]:
    marks = {}
    for event in events:
        if event["kind"] == "phase":
            number, word = event["note"].split()[:2]
            marks[(number, word.rstrip(":"))] = datetime.strptime(event["time"], "%Y-%m-%dT%H:%M:%S%z")
    return {
        number: round((marks[(number, "end")] - start).total_seconds())
        for (number, word), start in marks.items()
        if word == "start" and (number, "end") in marks
    }


def metrics() -> dict:
    records, events, state = load()
    by_type = Counter(r["type"] for r in records)
    drafts = [e for e in events if e["kind"] in ("draft-valid", "draft-invalid")]
    first = {}
    for event in drafts:
        first.setdefault(event["ref"], event["kind"])
    reviews = [r for r in records if r["type"] == "review"]
    defects = [d for r in reviews for d in r["body"]["defects"]]
    responses = [x for r in records if r["type"] == "revision" for x in r["body"]["responses"]]
    rankings = [r for r in records if r["type"] == "ranking"]
    firsts = [r["claim"].split(": ")[1] for r in rankings]
    executions = {r["body"]["tag"]: r["body"] for r in records if r["type"] == "execution"}
    rows = usage(events)
    return {
        "records": dict(by_type),
        "M1_drafts": len(first),
        "M1_valid_first_attempt": sum(kind == "draft-valid" for kind in first.values()),
        "M2_interventions": [e["note"] for e in events if e["kind"] == "intervention"],
        "M3_defects": len(defects),
        "M3_by_severity": dict(Counter(d["severity"] for d in defects)),
        "M3_with_counterexample": sum(bool(d["counterexample"].strip()) for d in defects),
        "M3_responses": dict(Counter(x["decision"] for x in responses)),
        "M3_withdrawn": sum(r["type"] == "revision" and r["body"]["withdrawn"] for r in records),
        "M4_first_choices": firsts,
        "M4_same_first_choice": len(set(firsts)) == 1,
        "M4_vetoes": sum(len(r["body"]["vetoes"]) for r in rankings),
        "M5_executions": {
            tag: {k: body[k] for k in ("total", "passed", "failed", "error", "deselected")}
            for tag, body in executions.items()
        },
        "M6_containment": [e["note"] for e in events if e["kind"] == "containment"],
        "M7_agent_runs": len(rows),
        "M7_tokens": sum(row["tokens"] for row in rows),
        "M7_agent_seconds": sum(row["seconds"] for row in rows),
        "M7_phase_seconds": phase_times(events),
        "M7_rows": rows,
        "events": len(events),
    }


def digest() -> str:
    records, events, state = load()
    by_id = {r["id"]: r for r in records}
    m = metrics()
    out = ["# Digest of pilot P0, cycle 1\n"]
    out.append(
        "Seats: two generators (G-S with lens S, G-H with lens H), two critics (C-S, C-H), two "
        "directors (D-1, D-2), a coder (K), a tester (T), a debugger (X, only if tests fail), a "
        "single-agent reference (B) and an author of hidden tests (V). Members write drafts; only "
        "the orchestrator writes records. Identifiers below are record identifiers.\n"
    )
    out.append("## Phase 1: blind proposals\n")
    for label, record_id in sorted(state["labels"].items()):
        record = by_id[record_id]
        out.append(f"- {label} = `{record_id}` by {record['seat']}: {record['body']['title']}")
    out.append("\n## Phase 2: anonymised review\n")
    for record in (r for r in records if r["type"] == "review"):
        body = record["body"]
        severities = dict(Counter(d["severity"] for d in body["defects"]))
        concrete = sum(bool(d["counterexample"].strip()) for d in body["defects"])
        out.append(
            f"- `{record['id']}` on {body['target']} by {record['seat']} (shown as reviewer "
            f"{body['reviewer']}): {len(body['defects'])} defects {severities}, {concrete} with a "
            f"counterexample; recommendation {body['recommendation']}. Strongest objection: "
            f"{record['claim']}"
        )
    out.append("\n## Phase 3: revision\n")
    for record in (r for r in records if r["type"] == "revision"):
        body = record["body"]
        decisions = dict(Counter(x["decision"] for x in body["responses"]))
        if body["withdrawn"]:
            out.append(
                f"- `{record['id']}`: {body['revises']} withdrawn by {record['seat']}; responses "
                f"{decisions}. Reason: {body['reason']}"
            )
        else:
            out.append(
                f"- `{record['id']}`: {body['revises']} revised by {record['seat']}; responses "
                f"{decisions}. New title: {body['title']}. Falsifier: {record['falsifier']}"
            )
    out.append("\n## Phase 4: direction\n")
    for record in (r for r in records if r["type"] == "ranking"):
        for entry in sorted(record["body"]["ranking"], key=lambda e: e["rank"]):
            out.append(
                f"- `{record['id']}` by {record['seat']}: rank {entry['rank']} to "
                f"{entry['proposal']}. {entry['reason']}"
            )
        out.append(f"- `{record['id']}` vetoes: {record['body']['vetoes'] or 'none'}")
    out.append("\n## Phase 5: selection and specification\n")
    for record in (r for r in records if r["type"] in ("selection", "specification")):
        out.append(f"- `{record['id']}`: {record['claim']}")
    out.append("\n## Phases 6 and 7: build and verification\n")
    for record in (r for r in records if r["type"] in ("code", "test", "execution")):
        if record["type"] == "execution":
            body = record["body"]
            out.append(
                f"- `{record['id']}` execution `{body['tag']}`: {body['passed']} passed, "
                f"{body['failed']} failed, {body['error']} errors, of {body['total']}; "
                f"deselected {len(body['deselected'])}"
            )
        else:
            files = {name: info["lines"] for name, info in record["body"]["files"].items()}
            summary = record["body"]["summary"]
            notes = {k: v for k, v in summary.items() if k in ("tests", "own_tests", "gaps")}
            out.append(
                f"- `{record['id']}` by {record['seat']}: files and lines {files}; {notes}. "
                f"Claim: {record['claim']}"
            )
    out.append("\n## Drafts\n")
    out.append(
        f"{m['M1_valid_first_attempt']} of {m['M1_drafts']} drafts were valid at the first "
        "attempt.\n"
    )
    out.append("## Agent runs\n")
    out.append("| Seat | Phase | Model | Tokens | Tool calls | Seconds |\n|---|---|---|---|---|---|")
    for row in m["M7_rows"]:
        out.append(
            f"| {row['seat']} | {row['phase']} | {row['model']} | {row['tokens']} | "
            f"{row['tool_uses']} | {row['seconds']} |"
        )
    out.append("\n## Notes logged by the orchestrator during the run\n")
    for event in events:
        if event["kind"] in ("observation", "intervention", "deviation", "containment", "audit"):
            out.append(f"- event {event['seq']} ({event['kind']}): {event['note']}")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["metrics"]:
        print(json.dumps(metrics(), indent=2))
    else:
        (RUN / "digest.md").write_text(digest(), encoding="utf-8")
        print(f"digest.md: {len(digest())} characters")
