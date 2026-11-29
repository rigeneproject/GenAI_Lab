# ADR-0001 — Toolchain

**Status:** proposed · **Date:** 2026-11-29

## Context
The laboratory is built by AI sessions and by the maintainer, on a Windows notebook with
WSL2, and is checked by CI. The maintainer's other project, `speace-core`, already uses a
toolchain that was verified on both platforms.

## Decision
Python 3.12 managed with uv. Formatting with black, linting with ruff, static typing with
mypy in strict mode checked for Linux and for Windows, tests with pytest. CI runs the same
commands on Ubuntu and on Windows. No runtime dependency at the start: the standard library
is used until a ledger line justifies an addition (charter R21). `uv.lock` is the package
lock required by R23.

## Consequences
- One toolchain across the maintainer's projects: the same commands, the same CI.
- Anything Linux-only (the sandbox) must sit behind an interface with a stub, so that the
  Windows job stays meaningful.
- Standard library first means writing small pieces by hand (argument parsing, JSON
  validation, bootstrap). They count against the size budget of R20, which keeps them small.

## Alternatives considered
- **A different language for the sandbox runner.** Rejected for now: one language keeps the
  project within reach of a single maintainer.
- **An agent framework as a dependency.** Rejected: frameworks bring their own orchestration,
  which is exactly what this project measures one element at a time.
