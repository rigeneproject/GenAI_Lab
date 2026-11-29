# Decision records

One file per design decision with lasting consequences
([`CHARTER.md`](../../../CHARTER.md) §7.5). A record is written when the decision is made. It
is never rewritten: a decision that changes gets a new record that supersedes the old one.

Format: **Status** (proposed, accepted, superseded by …) · **Date** · **Context** ·
**Decision** · **Consequences** · **Alternatives considered**.

A record is *proposed* until the maintainer accepts it, or until the experiment that
implements it has a ledger decision.

| Record | Decision | Status |
|---|---|---|
| [ADR-0001](ADR-0001-toolchain.md) | Python 3.12 with uv, ruff, black, mypy and pytest; standard library first | proposed |
| [ADR-0002](ADR-0002-verifier-process-model.md) | Expected outputs never enter the process that runs a submission | proposed |
| [ADR-0003](ADR-0003-record-format.md) | Records are JSON files with a hash-chained JSON Lines log; no database | proposed |
| [ADR-0004](ADR-0004-budget-unit.md) | Budget in priced cost at a frozen price table; tokens when a member is local | proposed |
| [ADR-0005](ADR-0005-git-workflow.md) | Charter on `main`; work on phase branches; merges by the maintainer | proposed |
