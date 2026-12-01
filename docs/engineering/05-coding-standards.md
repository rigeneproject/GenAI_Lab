# Coding standards

Status: specifying. These standards exist to keep one promise of the founding note: no
useless code. They apply to every builder, human or AI ([`CHARTER.md`](../../CHARTER.md) §4).

## 1. When code may be written

1. Code is written only for a task in [`TASKS.md`](../../TASKS.md), and a task that builds
   harness, runtime or protocol code exists only under an approved prereg (R1, R5).
2. Every module starts with a docstring that names the experiment and the task that require
   it. A module nobody can trace to a task is deleted.
3. Nothing is built for a later experiment. An interface is written when its second user
   appears, not before.
4. Code that an experiment shows to be unnecessary is deleted, not commented out (R3). The
   history keeps it.

## 2. Language and tools

Python 3.12, managed with uv. Formatting with black, linting with ruff, typing with mypy in
strict mode for Linux and for Windows, tests with pytest. The exact commands are in the
[`README`](../../README.md) and are the ones CI runs
([ADR-0001](decisions/ADR-0001-toolchain.md)).

## 3. Style

- Engineering names only for modules, classes, functions and metrics (R17).
- Functions do one thing and are short enough to read without scrolling. No metaprogramming,
  no dynamic imports, no global mutable state.
- Types on every function. Data crossing a component boundary is a frozen dataclass.
- Errors fail closed: when in doubt, a check refuses and a verdict is "not solved".
- No wall-clock time in logic. Order comes from sequence numbers; randomness from a
  generator seeded by the run configuration.
- No hard-coded user paths. Paths come from the run configuration.
- Standard library first. A new runtime dependency needs its ledger line before the merge
  (R21).

## 4. Size

The budget of R20 is measured as physical lines of `.py` files, tests excluded: 3,000 for
`lab/` and `evals/` together, 800 for each element directory under `candidates/` or
`core/`. The structural tests enforce it. An exception is a ledger entry approved before
the merge and mirrored in the test's table of exceptions.

## 5. Tests

- Every module has unit tests. Every element also has a test that fails when the element is
  replaced by its null version, and a cold-start test if it persists state (charter §7.3).
- A check that guards a rule has a companion test proving that it fails on a violation. A
  checker that has never been seen to fail is not trusted.
- No test calls a network API. Tests that need the real sandbox carry the marker
  `linux_sandbox` and are skipped elsewhere with a visible reason.
- Tests do not depend on timing, on the order of files in a directory, or on the machine.

## 6. Commits and branches

- One task per commit where possible. Message: `T<id>: <summary in the imperative>`, with a
  body that says why when the reason is not obvious.
- Work happens on a branch named `phase<n>/<slug>`. `main` changes only as R22 says.
- Before asking for a merge: all checks green; `TASKS.md` updated; ledger line added if the
  change is a decision, an exception or a dependency.

## 7. Documents

- The charter rules; documents under `docs/` explain and specify (charter §7.5).
- A decision with lasting consequences gets a record in
  [`decisions/`](decisions/README.md) when it is made, not afterwards.
- Documents say what is, not what is hoped. A component that does not exist is described as
  not built.

## 8. Definition of done for a task

The acceptance criterion written in `TASKS.md` is met and can be checked by someone else;
all checks are green; the task's status is updated in the same commit; nothing was added
that the task did not need.
