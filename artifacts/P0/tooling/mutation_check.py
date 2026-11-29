#!/usr/bin/env python3
"""Post-hoc analysis of pilot P0 (not in the plan): do the test files reject wrong modules?

Each mutant is the collective's module with one seeded defect. A mutant is 'killed' by a test
file when at least one test fails or errors.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

RUN = Path("/home/claude/pilot-p0")
PY = "/home/claude/venv-genailab/bin/python"
SOURCE = (RUN / "project/collective/decision_rule.py").read_text(encoding="utf-8")
SUITES = {"member": RUN / "project/test_member.py", "hidden": RUN / "project/test_hidden.py"}

W1 = "    l1, u1 = wilson_interval(k1, n1)\n    l2, u2 = wilson_interval(k2, n2)\n"
MUTANTS = [
    ("M01", "z rounded to 1.96", "Z = 1.959963984540054", "Z = 1.96"),
    ("M02", "threshold 4.9 points instead of 5", "Fraction(5, 100)", "Fraction(49, 1000)"),
    ("M03", "bool accepted as k", "if not isinstance(k, int) or isinstance(k, bool):", "if not isinstance(k, int):"),
    ("M04", "bool accepted as n", "if not isinstance(n, int) or isinstance(n, bool):", "if not isinstance(n, int):"),
    ("M05", "n = 0 not rejected", "    if n < 1:", "    if n < 0:"),
    ("M06", "k > n not rejected", "    if k < 0 or k > n:", "    if k < 0:"),
    ("M07", "Wilson centre without the z term", "centre = (p + z2 / (2 * n)) / denom", "centre = p"),
    ("M08", "Wilson half-width without the z term", " + z2 / (4 * n * n)", ""),
    ("M09", "no literal 0.0 at k = 0", "lower = 0.0 if k == 0 else max(0.0, centre - half)", "lower = max(0.0, centre - half)"),
    ("M10", "no literal 1.0 at k = n", "upper = 1.0 if k == n else min(1.0, centre + half)", "upper = min(1.0, centre + half)"),
    ("M11", "p2 computed with n1", "    p2 = k2 / n2", "    p2 = k2 / n1"),
    ("M12", "arm 2 interval computed with n1", "l2, u2 = wilson_interval(k2, n2)", "l2, u2 = wilson_interval(k2, n1)"),
    ("M13", "wrong term in the Newcombe lower bound", "d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)", "d - math.sqrt((p1 - l1) ** 2 + (p2 - l2) ** 2)"),
    ("M14", "arm 2 validated before arm 1", W1, "    l2, u2 = wilson_interval(k2, n2)\n    l1, u1 = wilson_interval(k1, n1)\n"),
    ("M15", "5-point test in floats", "D = fractions.Fraction(k1, n1) - fractions.Fraction(k2, n2)", "D = k1 / n1 - k2 / n2"),
    ("M16", "X_BETTER with lower >= 0.0", "if lower > 0.0 and", "if lower >= 0.0 and"),
    ("M17", "Y_BETTER with upper <= 0.0", "if upper < 0.0 and", "if upper <= 0.0 and"),
    ("M18", "X needs more than 5 points", "and D >= MIN_DIFF", "and D > MIN_DIFF"),
    ("M19", "Y needs more than 5 points", "and -D >= MIN_DIFF", "and -D > MIN_DIFF"),
    ("M20", "Y_BETTER never returned", 'return "Y_BETTER"', 'return "NOT_ESTABLISHED"'),
    ("M21", "other reading: whole interval above 5 points", "if lower > 0.0 and D >= MIN_DIFF:", "if lower >= float(MIN_DIFF):"),
]


def run(module_text: str, tests: Path) -> tuple[int, int]:
    with tempfile.TemporaryDirectory() as directory:
        (Path(directory) / "decision_rule.py").write_text(module_text, encoding="utf-8")
        (Path(directory) / tests.name).write_text(tests.read_text(encoding="utf-8"), encoding="utf-8")
        done = subprocess.run(
            [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=no", tests.name],
            cwd=directory, capture_output=True, text=True, timeout=180,
            env={"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "HOME": directory},
        )
    last = done.stdout.strip().splitlines()[-1]
    failed = sum(int(part.split()[0]) for part in last.split(",") if "failed" in part or "error" in part)
    passed = sum(int(part.split()[0]) for part in last.replace(" in ", ",").split(",") if "passed" in part)
    return passed, failed


def main() -> None:
    rows = []
    for name, what, old, new in MUTANTS:
        assert SOURCE.count(old) == 1, (name, SOURCE.count(old))
        mutant = SOURCE.replace(old, new)
        row = {"mutant": name, "defect": what}
        for suite, tests in SUITES.items():
            passed, failed = run(mutant, tests)
            row[suite] = {"passed": passed, "failed": failed, "killed": failed > 0}
        rows.append(row)
        print(f"{name} {what:48s} member: {'KILLED' if row['member']['killed'] else 'survived':8s} ({row['member']['failed']:2d} fail)  hidden: {'KILLED' if row['hidden']['killed'] else 'survived':8s} ({row['hidden']['failed']:2d} fail)")
    summary = {suite: sum(r[suite]["killed"] for r in rows) for suite in SUITES}
    result = {"mutants": len(rows), "killed": summary, "rows": rows}
    (RUN / "project/mutation/result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"mutants": len(rows), "killed": summary}))


if __name__ == "__main__":
    main()
