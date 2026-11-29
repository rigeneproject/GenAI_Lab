"""Structural rules of CHARTER.md that can be checked mechanically (task T0.7).

Covers the layout and the import boundaries of section 7.1, the size budget of R20, the
naming rule of R17 for modules and the ban on keys in the repository of R24. Every check has
a companion test proving that it fails on a violation (section 7.3).
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PACKAGES = ("lab", "evals", "core", "candidates")
REQUIRED_DIRECTORIES = (*PACKAGES, "docs", "prereg", "reports", "artifacts", "tests")
REQUIRED_FILES = (
    "CHARTER.md",
    "LEDGER.md",
    "README.md",
    "ROADMAP.md",
    "TASKS.md",
    "pyproject.toml",
    "prereg/LOCK",
)

# Section 7.1: the project packages each package may import.
ALLOWED_IMPORTS: dict[str, frozenset[str]] = {
    "lab": frozenset({"lab"}),
    "core": frozenset({"core", "lab"}),
    "candidates": frozenset({"candidates", "lab"}),
    "evals": frozenset({"evals", "lab", "core", "candidates"}),
}
PROJECT_MODULES = frozenset({*PACKAGES, "tests"})

INFRASTRUCTURE_LINE_BUDGET = 3000  # lab/ and evals/ together (R20)
ELEMENT_LINE_BUDGET = 800  # each element directory under core/ or candidates/ (R20)

# R20: a budget may be exceeded only with an approved ledger entry. Map the directory
# (relative to the repository root, POSIX style; "lab+evals" for the infrastructure) to its
# approved limit and cite the entry.
APPROVED_BUDGET_EXCEPTIONS: dict[str, int] = {}

# R17: module and package names are never bio-inspired.
BIO_INSPIRED_NAME = re.compile(r"neur|synap|brain|cortex|cortic|plastic|dendrit|axon", re.I)

# R24: nothing shaped like a provider key enters the repository.
KEY_LIKE = re.compile(
    r"\b(?:sk|pk|rk)-[A-Za-z0-9_-]{20,}|\bAIza[0-9A-Za-z_-]{30,}|\bxai-[A-Za-z0-9]{20,}"
)
SKIPPED_DIRECTORIES = frozenset(
    {".git", ".venv", "__pycache__", ".mypy_cache", ".ruff_cache", ".pytest_cache"}
)


def python_files(directory: Path) -> list[Path]:
    return sorted(p for p in directory.rglob("*.py") if "__pycache__" not in p.parts)


def imported_modules(path: Path) -> set[str]:
    """Absolute module names imported by a file (relative imports stay inside the package)."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            modules.add(node.module)
    return modules


def top_level(module: str) -> str:
    return module.split(".", 1)[0]


def boundary_violations(package: str, files: list[Path], root: Path) -> list[str]:
    allowed = ALLOWED_IMPORTS[package]
    return [
        f"{path.relative_to(root).as_posix()} imports {module}"
        for path in files
        for module in sorted(imported_modules(path))
        if top_level(module) in PROJECT_MODULES and top_level(module) not in allowed
    ]


def element_directories(parent: Path) -> list[Path]:
    return sorted(p for p in parent.iterdir() if p.is_dir() and p.name != "__pycache__")


def cross_candidate_violations(candidates_dir: Path, root: Path) -> list[str]:
    violations: list[str] = []
    for candidate in element_directories(candidates_dir):
        own_prefix = f"candidates.{candidate.name}"
        for path in python_files(candidate):
            for module in sorted(imported_modules(path)):
                if top_level(module) != "candidates":
                    continue
                if module == own_prefix or module.startswith(own_prefix + "."):
                    continue
                violations.append(f"{path.relative_to(root).as_posix()} imports {module}")
    return violations


def line_count(directory: Path) -> int:
    return sum(len(p.read_text(encoding="utf-8").splitlines()) for p in python_files(directory))


def budget_for(directory: Path, default: int) -> int:
    key = directory.relative_to(REPO_ROOT).as_posix()
    return APPROVED_BUDGET_EXCEPTIONS.get(key, default)


def bio_inspired_names(root: Path) -> list[str]:
    return [
        path.relative_to(root).as_posix()
        for package in PACKAGES
        for path in sorted((root / package).rglob("*"))
        if "__pycache__" not in path.parts and BIO_INSPIRED_NAME.search(path.name)
    ]


def key_like_findings(root: Path) -> list[str]:
    findings: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or SKIPPED_DIRECTORIES.intersection(path.relative_to(root).parts):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if KEY_LIKE.search(text):
            findings.append(path.relative_to(root).as_posix())
    return findings


def test_layout_directories_and_files_exist() -> None:
    for name in REQUIRED_DIRECTORIES:
        assert (REPO_ROOT / name).is_dir(), f"missing directory required by section 7.1: {name}"
    for name in REQUIRED_FILES:
        assert (REPO_ROOT / name).is_file(), f"missing file required by section 7.1: {name}"


def test_import_boundaries() -> None:
    violations = [
        violation
        for package in PACKAGES
        for violation in boundary_violations(package, python_files(REPO_ROOT / package), REPO_ROOT)
    ]
    assert not violations, violations


def test_candidates_do_not_import_each_other() -> None:
    violations = cross_candidate_violations(REPO_ROOT / "candidates", REPO_ROOT)
    assert not violations, violations


def test_infrastructure_size_budget() -> None:
    limit = APPROVED_BUDGET_EXCEPTIONS.get("lab+evals", INFRASTRUCTURE_LINE_BUDGET)
    used = line_count(REPO_ROOT / "lab") + line_count(REPO_ROOT / "evals")
    assert used <= limit, f"lab/ and evals/ use {used} lines, over the budget of {limit} (R20)"


def test_element_size_budget() -> None:
    over = [
        f"{element.relative_to(REPO_ROOT).as_posix()}: {line_count(element)} lines"
        for parent in ("core", "candidates")
        for element in element_directories(REPO_ROOT / parent)
        if line_count(element) > budget_for(element, ELEMENT_LINE_BUDGET)
    ]
    assert not over, over


def test_module_names_are_not_bio_inspired() -> None:
    names = bio_inspired_names(REPO_ROOT)
    assert not names, names


def test_no_key_like_strings_in_repository() -> None:
    findings = key_like_findings(REPO_ROOT)
    assert not findings, findings


def test_boundary_checker_detects_a_violation(tmp_path: Path) -> None:
    """Guard against a checker that passes because it sees nothing."""
    offender = tmp_path / "core" / "offender.py"
    offender.parent.mkdir()
    offender.write_text(
        "import evals.harness\nfrom candidates.other import thing\nfrom lab import meter\n"
        "from . import sibling\nimport json\n",
        encoding="utf-8",
    )
    assert imported_modules(offender) == {"evals.harness", "candidates.other", "lab", "json"}
    assert boundary_violations("core", [offender], tmp_path) == [
        "core/offender.py imports candidates.other",
        "core/offender.py imports evals.harness",
    ]


def test_cross_candidate_checker_detects_a_violation(tmp_path: Path) -> None:
    first = tmp_path / "candidates" / "first"
    second = tmp_path / "candidates" / "second"
    first.mkdir(parents=True)
    second.mkdir()
    (first / "a.py").write_text(
        "from candidates.second import b\nfrom candidates.first import c\n", encoding="utf-8"
    )
    (second / "b.py").write_text("x = 1\n", encoding="utf-8")
    assert cross_candidate_violations(tmp_path / "candidates", tmp_path) == [
        "candidates/first/a.py imports candidates.second"
    ]


def test_line_counter_counts_python_lines_only(tmp_path: Path) -> None:
    (tmp_path / "a.py").write_text("x = 1\ny = 2\n", encoding="utf-8")
    (tmp_path / "notes.md").write_text("ignored\n" * 50, encoding="utf-8")
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "b.py").write_text("z = 3\n" * 900, encoding="utf-8")
    assert line_count(tmp_path) == 902
    assert line_count(nested) > ELEMENT_LINE_BUDGET


def test_name_rule_detects_a_bio_inspired_module(tmp_path: Path) -> None:
    for package in PACKAGES:
        (tmp_path / package).mkdir()
    (tmp_path / "lab" / "router.py").write_text("", encoding="utf-8")
    (tmp_path / "core" / "synaptic_weights.py").write_text("", encoding="utf-8")
    assert bio_inspired_names(tmp_path) == ["core/synaptic_weights.py"]


def test_key_scan_detects_a_key(tmp_path: Path) -> None:
    fake_key = "sk-" + "A1b2C3d4" * 4  # assembled here so that this file itself stays clean
    (tmp_path / "transcript.json").write_text(f'{{"authorization": "{fake_key}"}}', "utf-8")
    (tmp_path / "clean.md").write_text("risk-averse use of task-budgets\n", encoding="utf-8")
    ignored = tmp_path / ".venv"
    ignored.mkdir()
    (ignored / "cache.txt").write_text(fake_key, encoding="utf-8")
    assert key_like_findings(tmp_path) == ["transcript.json"]
