"""Checks behind reports/REVIEW-GPT-LAB.md (task T0.19). No model and no network.

Part A reads stored files of this repository and checks the statements that the review
written in GenAI Lab_GPT makes about them. Part B needs a checkout of GenAI Lab_GPT at the
reviewed commit (--gpt) and recomputes the findings of the orchestrator's review of it.

Part A imports the frozen module of cycle 2 of pilot P1, which a member wrote, and part B
runs the code of the other repository: use a disposable environment. Nothing is written
into either repository; part B works on a temporary copy.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from types import ModuleType
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
REVIEWED = "5cbfbf3"  # this repository as the review read it
REGISTER_TEST = "tests/test_repository_documents.py"


def load(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def lines_with(path: Path, needle: str, first: int = 1, last: int = 10**9) -> list[int]:
    text = path.read_text(encoding="utf-8").splitlines()
    return [n for n, line in enumerate(text, 1) if first <= n <= last and needle in line]


def number(text: str) -> int:
    return int(text.replace(",", ""))


def circular_register(module: ModuleType) -> list[str]:
    items = [module.Item("T9.1", ("T9.2",), "todo"), module.Item("T9.2", ("T9.1",), "todo")]
    return list(module.register_problems(items))


def manifest(directory: Path) -> dict[str, Any]:
    entries = (directory / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    pairs = [line.split(None, 1) for line in entries if line.strip()]
    matching = sum(
        hashlib.sha256((directory / name.strip().lstrip("*")).read_bytes()).hexdigest() == digest
        for digest, name in pairs
    )
    own = hashlib.sha256((directory / "SHA256SUMS").read_bytes()).hexdigest()
    ledger = (ROOT / "LEDGER.md").read_text(encoding="utf-8")
    return {"entries": len(pairs), "matching": matching, "manifest_hash_in_ledger": own in ledger}


def part_a() -> dict[str, Any]:
    out: dict[str, Any] = {}
    frozen = load("frozen_paired_bootstrap", ROOT / "artifacts/P1/project/c2/paired_bootstrap.py")
    equal = {"t1": [0.5], "t2": [0.5]}
    try:
        verdict = repr(frozen.meets_rule_against_both(equal, equal, {"t1": [], "t2": [0.5]}, 1))
    except ValueError as error:
        verdict = f"error: {error}"
    out["A1 superadditivity check, first comparison negative, third arm invalid"] = verdict
    few = frozen.compare(
        {"a": [1.0], "b": [0.8], "c": [0.6]}, {"a": [0.0], "b": [0.0], "c": [0.0]}, 42
    )
    out["A2 compare on 3 tasks with 1 run each"] = {
        key: few[key] for key in ("label", "observed", "lower", "upper")
    }
    evaluate = ROOT / "artifacts/P1/tooling/evaluate.py"
    out["A3 evaluate.py"] = {
        "lines where E-s2 is the constant 6": lines_with(evaluate, '"E-s2": 6'),
        "lines where no hidden test gives 0 defects": lines_with(evaluate, "if hidden else 0"),
    }
    tooling = ROOT / "artifacts/P1/tooling/lab.py"
    start = lines_with(tooling, "def add_record")[0]
    end = lines_with(tooling, "def all_records")[0]
    verify = lines_with(tooling, "def verify")[0]
    body = tooling.read_text(encoding="utf-8").splitlines()[verify : verify + 16]
    out["A4 lab.py"] = {
        "add_record saves the counter at line": lines_with(
            tooling, "save_state(state)", start, end
        ),
        "writes the record file at line": lines_with(tooling, ".write_text(content", start, end),
        "appends the event at line": lines_with(tooling, 'log("record"', start, end),
        "verify loops over the records": any("for record in all_records()" in x for x in body),
        "verify loops over the record events": any(
            re.search(r"for \w+(, \w+)? in logged", x) for x in body
        ),
    }
    shown = subprocess.run(
        ["git", "-C", str(ROOT), "show", f"{REVIEWED}:{REGISTER_TEST}"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if shown.returncode == 0:
        with tempfile.TemporaryDirectory() as directory:
            old = Path(directory) / "register_reviewed.py"
            old.write_text(shown.stdout, encoding="utf-8")
            reviewed = circular_register(load("register_reviewed", old))
        out[f"A5 circular dependency, problems reported at {REVIEWED}"] = reviewed
    else:
        out[f"A5 circular dependency at {REVIEWED}"] = "not checked: git could not show the file"
    plan = (ROOT / "reports/PILOT-P2-PLAN.md").read_text(encoding="utf-8")
    allocation = number(re.search(r"\*\*Allocation\.\*\* ([\d,]+) tokens", plan).group(1))  # type: ignore[union-attr]
    reserved = number(re.search(r"Together ([\d,]+), inside", plan).group(1))  # type: ignore[union-attr]
    out["A6 P2 plan"] = {
        "allocation per cycle": allocation,
        "reserved": reserved,
        "margin": allocation - reserved,
        "margin percent": round(100 * (allocation - reserved) / allocation, 2),
    }
    report = (ROOT / "reports/REPORT-P1.md").read_text(encoding="utf-8")
    spent = number(re.search(r"24 agent runs, ([\d,]+) tokens", report).group(1))  # type: ignore[union-attr]
    cap = number(re.search(r"cap was ([\d,]+) tokens", report).group(1))  # type: ignore[union-attr]
    out["A7 P1 tokens"] = {
        "spent": spent,
        "cap": cap,
        "over": spent - cap,
        "over percent": round(100 * (spent - cap) / cap, 2),
    }
    out["A8 manifests"] = {
        name: manifest(ROOT / "artifacts" / name) for name in ("P0", "P1", "P1-review")
    }
    return out


PROBE = r"""
import json, subprocess, sys, tempfile
from pathlib import Path
from lab.__main__ import rules
from lab.bench import run_trial
from lab.engine import run_cycle
from lab.providers import ModelClient

out, seen, config = {}, {}, rules("genome")

class Spy(ModelClient):
    def generate(self, agent, task, attachments):
        reply = super().generate(agent, task, attachments)
        context = task["context"]
        if task["phase"] == "test":
            seen["candidate in the tester's context"] = context.get("candidate")
            seen["phases the tester reads"] = sorted({r["phase"] for r in context["reports"]})
        if task["phase"] == "review":
            seen.setdefault("earlier reviews each reviewer reads", []).append(
                sum(r["phase"] == "review" for r in context["reports"]))
        if task["phase"] == "evaluate":
            seen["council vote in the evaluator's context"] = "council_vote" in context
        return reply

with tempfile.TemporaryDirectory() as d:
    cycle = run_cycle(config, Spy(config, demo=True), d, config["objective"], [], max_calls=16)
out["B4 what a seat is shown"] = seen
out["B10 calls used, cap 16"] = cycle["calls"]
loose = [{"values": [0, 100], "expected": 0, "tolerance": 1000000}]
out["B4 tester's cases passed with tolerance 1,000,000"] = {
    c: run_trial("mean(values)", c, loose)["agent_cases_passed"]
    for c in ("median(values)", "min(values)", "0*median(values)")}
with tempfile.TemporaryDirectory() as d:
    first = run_cycle(config, ModelClient(config, demo=True), Path(d) / "demo",
                      config["objective"], [], max_calls=2)
    later = [subprocess.run([sys.executable, "-m", "lab", "--workspace", d],
                            capture_output=True, text=True) for _ in range(2)]
    out["B3 after one failed cycle"] = {
        "first cycle": first["status"],
        "exit codes of the next two starts": [p.returncode for p in later],
        "cycle folders": len(list((Path(d) / "demo" / "r").iterdir()))}
with tempfile.TemporaryDirectory() as d:
    runs = [subprocess.run([sys.executable, "-m", "lab", "--workspace", d, "--research",
                            "Any question"], capture_output=True, text=True) for _ in range(2)]
    project = next((Path(d) / "demo" / "projects").iterdir())
    out["B5 research track, two starts"] = {
        "exit codes": [p.returncode for p in runs],
        "decision of the first": runs[0].stdout.split()[3] if runs[0].stdout else "",
        "output of the second": runs[1].stdout.strip(),
        "cycle folders": len(list((project / "r").iterdir()))}
print(json.dumps(out))
"""


def rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def part_b(source: Path, evidence: Path | None) -> dict[str, Any]:
    out: dict[str, Any] = {}
    environment = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    with tempfile.TemporaryDirectory() as directory:
        copy = Path(directory) / "gpt"
        shutil.copytree(source, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))

        def run(*arguments: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                [sys.executable, *arguments],
                cwd=copy,
                env=environment,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )

        tests = run("-m", "unittest", "discover", "-s", "tests")
        out["B1 unit tests"] = tests.stderr.strip().splitlines()[-3:]
        for name in ("e02", "e03"):
            folder = copy / "experiments" / name / "risultati"
            scored = run("-m", f"experiments.{name}.score", str(folder / "voti.jsonl"))
            stored = json.loads((folder / "punteggi.json").read_text(encoding="utf-8"))
            out[f"B2 {name} scores recomputed equal the stored ones"] = (
                scored.returncode == 0 and json.loads(scored.stdout) == stored
            )
        probe = run("-c", PROBE)
        out.update(json.loads(probe.stdout) if probe.returncode == 0 else {"probe": probe.stderr})
        main = (copy / "lab" / "__main__.py").read_text(encoding="utf-8")
        out["B6 lines where the regulated file is merged over the fixed one"] = [
            n
            for n, line in enumerate(main.splitlines(), 1)
            if '{**genome, **rules("epigenome")}' in line
        ]
        out["B9 evidence/ is ignored by git"] = (
            "evidence/" in (copy / ".gitignore").read_text().split()
        )

        e3 = copy / "experiments" / "e03"
        key3 = json.loads((e3 / "key.json").read_text(encoding="utf-8"))
        dossiers3 = json.loads((e3 / "dossiers.json").read_text(encoding="utf-8"))
        votes3 = rows(e3 / "risultati" / "voti.jsonl")
        sheets = [r for r in votes3 if r["arm"] == "scheda"]
        faithful = [r for r in sheets if not set(r["mismatches"]) - {"report_id"}]
        correct = Counter(r["arm"] for r in votes3 if r["ballot"]["decision"] == key3[r["case"]])
        out["B7 E03"] = {
            "sheets": len(sheets),
            "sheets whose report_id is the id of the proposal": sum(
                r["sheet"]["report_id"] == dossiers3[r["case"]]["reports"][0]["id"] for r in sheets
            ),
            "sheets faithful when report_id is set aside": len(faithful),
            "cases of those sheets": sorted({r["case"] for r in faithful}),
            "correct votes among those sheets": sum(
                r["ballot"]["decision"] == key3[r["case"]] for r in faithful
            ),
            "correct individual votes of 18, by arm": dict(correct),
            "confidence values": dict(Counter(str(r["ballot"]["confidence"]) for r in votes3)),
        }
        e2 = copy / "experiments" / "e02"
        dossiers2 = json.loads((e2 / "dossiers.json").read_text(encoding="utf-8"))
        votes2 = rows(e2 / "risultati" / "voti.jsonl")
        out["B8 E02"] = {
            "ballots": len(votes2),
            "ballots that name the id of the measurement": sum(
                bool(
                    re.search(
                        rf"\b{dossiers2[r['case']]['trial']['id']}\b", r["ballot"]["rationale"]
                    )
                )
                for r in votes2
            ),
            "ballots with confidence 95": sum(r["ballot"]["confidence"] == 95 for r in votes2),
            "longest rationale in words, limit asked 40": max(
                len(r["ballot"]["rationale"].split()) for r in votes2
            ),
        }
    if evidence is not None:
        summary = json.loads((evidence / "s.json").read_text(encoding="utf-8"))
        out["B11 E01 with a real model, from the dossier outside git"] = {
            "candidate": summary["candidate"],
            "gain": summary["trial"]["gain"],
            "tester's cases": [
                {k: case[k] for k in ("expected", "actual", "tolerance", "passed")}
                for case in summary["trial"]["agent_cases"]
            ],
            "votes to adopt": summary["evaluation_vote"]["yes"],
            "aggregate confidence of the council, shown to the evaluators": summary["council_vote"][
                "confidence"
            ],
            "confidence of each evaluator": [
                b["confidence"] for b in summary["evaluation_vote"]["ballots"]
            ],
            "decision of the cycle": summary["decision"],
        }
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gpt", type=Path, help="checkout of GenAI Lab_GPT at the reviewed commit")
    parser.add_argument("--evidence", type=Path, help="its dossier of E01 with a real model")
    arguments = parser.parse_args()
    result: dict[str, Any] = {"part A, this repository": part_a()}
    if arguments.gpt is not None:
        result["part B, GenAI Lab_GPT"] = part_b(arguments.gpt, arguments.evidence)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
