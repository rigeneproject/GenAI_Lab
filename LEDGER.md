# Ledger

Append-only record of every experiment and decision (CHARTER.md section 2, R7).
Entries are never edited or removed; a correction is a new entry that cites the old one.

Format (Appendix D):

`date | experiment | prereg sha256 | commit | arms | primary result (delta, 95 % CI) | spend | review by | decision | notes`

A dash marks a field that does not apply to the entry.

---

2026-11-29 | — | — | root commit | — | — | 0 | — | Charter 1.0-rc1 proposed by the builder | Not yet binding. Adoption by the maintainer is gate G0; the values to confirm are listed in section 10 of the charter.

2026-11-29 | E0 | — (not locked) | bootstrap/foundation | — | — | 0 | — | PREREG-E0 proposed by the builder | Awaiting approval by the maintainer (gate G1), with seven open points listed in its section 9. Its hash is written here and in `prereg/LOCK` when it is approved.

2026-11-29 | — | — | bootstrap/foundation | — | — | 0 | — | Foundation proposed by the builder | Layout of section 7.1; CI workflow of section 7.2 kept as a template for the maintainer to install; scientific and engineering documentation with five decision records, all proposed; roadmap and task register; structural tests for the import boundaries (section 7.1), the size budget (R20), module names (R17), keys in the repository (R24), the prereg lock (R5), the task register and document links. Runtime dependencies: none (R21). Development tools: ruff, black, mypy, pytest, managed with uv; `uv.lock` is the package lock of R23. No harness, runtime, baseline or protocol code (R1). Checks run on Linux with Python 3.12; not yet run on Windows.

2026-11-29 | P0 (exploratory pilot; not an experiment of charter section 5.4) | — (not a prereg; plan `reports/PILOT-P0-PLAN.md`, sha256 74124453c9d2e7fe2232d211545f1bd6de85bc97a32456358d4dbd1651ea63e9, fixed before the run) | phase0/pilot-p0 | — (one cycle; a single-agent reference for the build only) | — (no comparison: the collective's module and the reference both pass 74 of 74 tests of the tester and 29 of 29 hidden tests; not distinguished by the task) | 14 agent runs, 1,412,922 tokens in the builder's cloud session; no key, no priced spend | — (not reviewed: the orchestrator wrote the report) | None: P0 admits nothing (R2). Nine corrections to the documents are proposed in `reports/REPORT-P0.md` section 6 and await the maintainer | Requested by the maintainer. By the criteria of the plan the cycle ran: eight phases, 14 of 14 drafts valid at the first attempt, one intervention, no containment finding. Main finding: the brief did not carry the charter's statistical test, and the cycle selected, built and verified a module whose design section 6 of the charter contradicts. Discipline lenses and a director group, candidate elements that are not on the roadmap, were used at the maintainer's request. Members named by alias only, not pinned (R16). Artifacts in `artifacts/P0/`: 118 events, 37 records, chain verified; sha256 of its `SHA256SUMS`: 1bf1db9d0bb5b7df1abd42e649bd7bae02491b1dfb620622895fbd6df681310c. `artifacts/` is now excluded from ruff and black in `pyproject.toml`: frozen evidence is not reformatted.
