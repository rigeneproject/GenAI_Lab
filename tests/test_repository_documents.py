"""Consistency of the repository's documents (task T0.7; dependency cycles, task T0.21).

Checks the task register (TASKS.md), the hash lock of approved preregistrations (CHARTER.md
R5) and the relative links between Markdown documents. Every check has a companion test
proving that it fails on a violation (CHARTER.md section 7.3).
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKIPPED_DIRECTORIES = frozenset(
    {".git", ".venv", "__pycache__", ".mypy_cache", ".ruff_cache", ".pytest_cache"}
)

ITEM_ID = re.compile(r"^(?:T\d+\.\d+|G\d+)$")
NO_DEPENDENCY = frozenset({"", "—"})
STATUSES = frozenset({"todo", "in progress", "done", "blocked", "dropped", "waiting"})
STARTED = frozenset({"in progress", "done"})

LOCK_LINE = re.compile(r"^([0-9a-f]{64})  (\S+)$")
PREREG_STATUS = re.compile(r"^\*\*Status:\*\*\s*(\w+)", re.MULTILINE)

MARKDOWN_LINK = re.compile(r"\]\(([^)\s]+)\)")
URL_SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*:")


@dataclass(frozen=True)
class Item:
    identifier: str
    depends_on: tuple[str, ...]
    status: str


def parse_register(text: str) -> list[Item]:
    """Rows of the register tables: | ID | Task | Depends on | Done when | Status |."""
    items: list[Item] = []
    for line in text.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 5 or not ITEM_ID.match(cells[0]):
            continue
        dependencies = (part.strip() for part in cells[2].split(","))
        depends_on = tuple(part for part in dependencies if part not in NO_DEPENDENCY)
        items.append(Item(cells[0], depends_on, cells[4]))
    return items


def dependency_cycles(by_id: dict[str, Item]) -> list[tuple[str, ...]]:
    """Cycles among the dependencies, each listed once from its first identifier."""
    cycles: set[tuple[str, ...]] = set()
    finished: set[str] = set()

    def visit(identifier: str, path: tuple[str, ...]) -> None:
        if identifier in path:
            cycle = path[path.index(identifier) :]
            start = cycle.index(min(cycle))
            cycles.add(cycle[start:] + cycle[:start])
            return
        if identifier in finished or identifier not in by_id:
            return
        for dependency in by_id[identifier].depends_on:
            visit(dependency, (*path, identifier))
        finished.add(identifier)

    for identifier in sorted(by_id):
        visit(identifier, ())
    return sorted(cycles)


def register_problems(items: list[Item]) -> list[str]:
    problems: list[str] = []
    by_id: dict[str, Item] = {}
    for item in items:
        if item.identifier in by_id:
            problems.append(f"{item.identifier}: listed more than once")
        by_id[item.identifier] = item
    for item in items:
        if item.status not in STATUSES:
            problems.append(f"{item.identifier}: unknown status '{item.status}'")
        for dependency in item.depends_on:
            if dependency not in by_id:
                problems.append(f"{item.identifier}: depends on unknown item {dependency}")
            elif item.status in STARTED and by_id[dependency].status != "done":
                problems.append(f"{item.identifier}: started before {dependency} is done")
    for cycle in dependency_cycles(by_id):
        problems.append(f"{cycle[0]}: dependency cycle {' -> '.join((*cycle, cycle[0]))}")
    return problems


def lock_problems(prereg_dir: Path) -> list[str]:
    """An approved prereg is locked, a locked prereg is approved, and its content is intact."""
    problems: list[str] = []
    locked: dict[str, str] = {}
    for line in (prereg_dir / "LOCK").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        match = LOCK_LINE.match(line)
        if match is None:
            problems.append(f"LOCK: malformed line '{line}'")
            continue
        locked[match.group(2)] = match.group(1)
    for name, expected in sorted(locked.items()):
        path = prereg_dir / name
        if not path.is_file():
            problems.append(f"{name}: locked but missing")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            problems.append(f"{name}: content does not match its locked hash")
    for path in sorted(prereg_dir.glob("PREREG-*.md")):
        status = PREREG_STATUS.search(path.read_text(encoding="utf-8"))
        if status is None:
            problems.append(f"{path.name}: no status line")
        elif status.group(1) == "approved" and path.name not in locked:
            problems.append(f"{path.name}: approved but not locked")
        elif status.group(1) != "approved" and path.name in locked:
            problems.append(f"{path.name}: locked but its status is '{status.group(1)}'")
    return problems


def is_run_record(relative: Path) -> bool:
    """A file of a stored run directory other than that directory's README.

    A run directory under artifacts/ is kept byte for byte. Its Markdown files are the
    instructions and records of the run: they quote other documents, with links written for
    the place of the original. Only its README is a document of the repository.
    """
    parts = relative.parts
    return len(parts) > 2 and parts[0] == "artifacts" and parts[2:] != ("README.md",)


def markdown_files(root: Path) -> list[Path]:
    return sorted(
        path
        for path in root.rglob("*.md")
        if not SKIPPED_DIRECTORIES.intersection(path.relative_to(root).parts)
        and not is_run_record(path.relative_to(root))
    )


def broken_links(root: Path) -> list[str]:
    """Relative link targets that do not exist; fenced code blocks are not read."""
    broken: list[str] = []
    for document in markdown_files(root):
        in_code_block = False
        for line in document.read_text(encoding="utf-8").splitlines():
            if line.lstrip().startswith("```"):
                in_code_block = not in_code_block
                continue
            if in_code_block:
                continue
            for target in MARKDOWN_LINK.findall(line):
                if URL_SCHEME.match(target) or target.startswith("#"):
                    continue
                if not (document.parent / target.split("#", 1)[0]).exists():
                    broken.append(f"{document.relative_to(root).as_posix()} -> {target}")
    return broken


def test_task_register_is_consistent() -> None:
    items = parse_register((REPO_ROOT / "TASKS.md").read_text(encoding="utf-8"))
    assert items, "TASKS.md lists no item"
    problems = register_problems(items)
    assert not problems, problems


def test_prereg_lock_matches_the_files() -> None:
    problems = lock_problems(REPO_ROOT / "prereg")
    assert not problems, problems


def test_relative_links_resolve() -> None:
    assert len(markdown_files(REPO_ROOT)) > 10, "the documents were not found"
    broken = broken_links(REPO_ROOT)
    assert not broken, broken


REGISTER_WITH_PROBLEMS = """\
| ID | Task | Depends on | Done when | Status |
|---|---|---|---|---|
| T1.1 | first | — | x | done |
| T1.1 | repeated | — | x | done |
| T1.2 | early start | T1.3 | x | in progress |
| T1.3 | not started | T9.9 | x | todo |
| T1.4 | odd status | T1.1 | x | finished |
| G1 | gate | T1.1, T1.3 | x | waiting |
"""


def test_register_checker_detects_each_kind_of_problem() -> None:
    items = parse_register(REGISTER_WITH_PROBLEMS)
    assert [item.identifier for item in items] == ["T1.1", "T1.1", "T1.2", "T1.3", "T1.4", "G1"]
    assert items[-1].depends_on == ("T1.1", "T1.3")
    assert register_problems(items) == [
        "T1.1: listed more than once",
        "T1.2: started before T1.3 is done",
        "T1.3: depends on unknown item T9.9",
        "T1.4: unknown status 'finished'",
    ]


REGISTER_WITH_CYCLES = """\
| ID | Task | Depends on | Done when | Status |
|---|---|---|---|---|
| T2.1 | first | T2.3 | x | todo |
| T2.2 | second | T2.1 | x | todo |
| T2.3 | third | T2.2 | x | todo |
| T2.4 | on itself | T2.4 | x | todo |
| T2.5 | outside the cycles | T2.1 | x | todo |
| T2.6 | no dependency | — | x | todo |
"""


def test_register_checker_detects_dependency_cycles() -> None:
    items = parse_register(REGISTER_WITH_CYCLES)
    assert register_problems(items) == [
        "T2.1: dependency cycle T2.1 -> T2.3 -> T2.2 -> T2.1",
        "T2.4: dependency cycle T2.4 -> T2.4",
    ]
    assert register_problems([item for item in items if item.identifier != "T2.4"]) == [
        "T2.1: dependency cycle T2.1 -> T2.3 -> T2.2 -> T2.1",
    ]
    assert register_problems(items[4:]) == ["T2.5: depends on unknown item T2.1"]


def test_lock_checker_detects_each_kind_of_problem(tmp_path: Path) -> None:
    for number, status in ((1, "approved"), (2, "approved"), (3, "approved"), (4, "proposed")):
        (tmp_path / f"PREREG-E{number}.md").write_text(
            f"# PREREG-E{number}\n\n**Status:** {status} · 2026-11-29\n", encoding="utf-8"
        )
    intact = hashlib.sha256((tmp_path / "PREREG-E1.md").read_bytes()).hexdigest()
    early = hashlib.sha256((tmp_path / "PREREG-E4.md").read_bytes()).hexdigest()
    (tmp_path / "LOCK").write_text(
        "# comment\n"
        f"{intact}  PREREG-E1.md\n"
        f"{'0' * 64}  PREREG-E2.md\n"
        f"{early}  PREREG-E4.md\n"
        f"{intact}  PREREG-E9.md\n"
        "not a lock line\n",
        encoding="utf-8",
    )
    assert lock_problems(tmp_path) == [
        "LOCK: malformed line 'not a lock line'",
        "PREREG-E2.md: content does not match its locked hash",
        "PREREG-E9.md: locked but missing",
        "PREREG-E3.md: approved but not locked",
        "PREREG-E4.md: locked but its status is 'proposed'",
    ]


def test_link_checker_detects_a_broken_link(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "present.md").write_text("# Present\n", encoding="utf-8")
    (tmp_path / "index.md").write_text(
        "[ok](docs/present.md#top) [web](https://example.org/x) [anchor](#here)\n"
        "[gone](docs/absent.md)\n"
        "```\n[ignored](inside/code.md)\n```\n",
        encoding="utf-8",
    )
    assert broken_links(tmp_path) == ["index.md -> docs/absent.md"]


def test_link_checker_reads_only_the_readme_of_a_run_directory(tmp_path: Path) -> None:
    run = tmp_path / "artifacts" / "P9"
    (run / "prompts").mkdir(parents=True)
    (run / "README.md").write_text("[gone](../../absent.md)\n", encoding="utf-8")
    (run / "digest.md").write_text("[quoted](docs/elsewhere.md)\n", encoding="utf-8")
    (run / "prompts" / "01.md").write_text("[quoted](docs/elsewhere.md)\n", encoding="utf-8")
    (tmp_path / "artifacts" / "README.md").write_text("[gone](absent.md)\n", encoding="utf-8")
    assert broken_links(tmp_path) == [
        "artifacts/P9/README.md -> ../../absent.md",
        "artifacts/README.md -> absent.md",
    ]
