#!/usr/bin/env python3
"""Transcribes the fixed rules of pilot P1 from the documents of the repository.

Every section is copied without change from its source file; only the heading line is
replaced by a labelled heading, so that a seat can cite it. The rules of the run itself are
appended from `run-rules.md`. The output is hash-locked when the run is initialised.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
OUT = Path(sys.argv[2])
# label, file, heading prefix, functions in which the section is expressed
SECTIONS = [
    ("CHARTER 1.3", "CHARTER.md", "### 1.3 ", "deliberation"),
    ("CHARTER 2", "CHARTER.md", "## 2. ", "deliberation"),
    ("CHARTER 3", "CHARTER.md", "## 3. ", "deliberation"),
    ("CHARTER 5.4", "CHARTER.md", "### 5.4 ", "deliberation"),
    ("CHARTER 6", "CHARTER.md", "## 6. ", "deliberation"),
    ("METHOD 2", "docs/science/03-method.md", "## 2. ", "deliberation"),
    ("METHOD 6", "docs/science/03-method.md", "## 6. ", "deliberation"),
    ("PREREG-E0 2", "prereg/PREREG-E0.md", "## 2. ", "deliberation"),
    ("PREREG-E0 4", "prereg/PREREG-E0.md", "## 4. ", "deliberation"),
    ("PREREG-E0 5", "prereg/PREREG-E0.md", "## 5. ", "deliberation"),
    ("PREREG-E0 9", "prereg/PREREG-E0.md", "## 9. ", "deliberation"),
    ("ROADMAP phases", "ROADMAP.md", "## Phases", "deliberation"),
    ("TASKS phase 1", "TASKS.md", "## Phase 1 ", "deliberation"),
]


def level(line: str) -> int:
    return len(line) - len(line.lstrip("#")) if line.startswith("#") else 0


def section(path: Path, prefix: str) -> tuple[str, str, int, int]:
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(prefix))
    depth = level(lines[start])
    end = len(lines)
    fenced = False
    for i in range(start + 1, len(lines)):
        if lines[i].startswith("```"):
            fenced = not fenced
        if fenced:
            continue
        if (0 < level(lines[i]) <= depth) or lines[i].strip() == "---":
            end = i
            break
    body = lines[start + 1 : end]
    while body and not body[-1].strip():
        body.pop()
    while body and not body[0].strip():
        body.pop(0)
    return lines[start].lstrip("# ").strip(), "\n".join(body), start + 2, end


def main() -> None:
    head = (
        "# Fixed rules\n\n"
        "The sections below are copied without change from the documents of the laboratory's\n"
        "repository (branch `phase0/pilot-p0`, commit 0e69856). `CHARTER.md` is version 1.0-rc1,\n"
        "**proposed** and not yet adopted by the maintainer; `PREREG-E0` is **proposed** and not\n"
        "yet approved. The label in square brackets names a section when you cite it. The last\n"
        "section holds the rules of this run.\n"
    )
    parts, index = [head], []
    for label, name, prefix, where in SECTIONS:
        title, body, first, last = section(REPO / name, prefix)
        parts.append(f"## [{label}] {title}\n\n{body}\n")
        source_hash = hashlib.sha256((REPO / name).read_bytes()).hexdigest()
        index.append(
            {"label": label, "file": name, "lines": [first, last], "file_sha256": source_hash,
             "body_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(), "expressed_in": [where]}
        )  # fmt: skip
    run_rules = (OUT / "run-rules.md").read_text(encoding="utf-8").strip()
    parts.append(run_rules + "\n")
    index.append(
        {"label": "RUN", "file": "rules/run-rules.md", "lines": [], "file_sha256": "",
         "body_sha256": hashlib.sha256(run_rules.encode("utf-8")).hexdigest(),
         "expressed_in": ["deliberation", "build"]}
    )  # fmt: skip
    (OUT / "fixed-rules.md").write_text("\n".join(parts), encoding="utf-8")
    build = (
        "# Fixed rules\n\n"
        "The rules of this run that apply to your function. They are part of a longer text\n"
        "that the other seats of the run receive in full.\n\n" + run_rules + "\n"
    )
    (OUT / "fixed-rules-build.md").write_text(build, encoding="utf-8")
    (OUT / "sections.json").write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
    for entry in index:
        print(f"{entry['label']:16s} {entry['file']:28s} lines {entry['lines']}")


if __name__ == "__main__":
    main()
