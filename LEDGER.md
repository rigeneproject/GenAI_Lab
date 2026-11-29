# Ledger

Append-only record of every experiment and decision (CHARTER.md section 2, R7).
Entries are never edited or removed; a correction is a new entry that cites the old one.

Format (Appendix D):

`date | experiment | prereg sha256 | commit | arms | primary result (delta, 95 % CI) | spend | review by | decision | notes`

A dash marks a field that does not apply to the entry.

---

2026-11-29 | — | — | root commit | — | — | 0 | — | Charter 1.0-rc1 proposed by the builder | Not yet binding. Adoption by the maintainer is gate G0; the values to confirm are listed in section 10 of the charter.

2026-11-29 | E0 | — (not locked) | bootstrap/foundation | — | — | 0 | — | PREREG-E0 proposed by the builder | Awaiting approval by the maintainer (gate G1), with seven open points listed in its section 9. Its hash is written here and in `prereg/LOCK` when it is approved.
