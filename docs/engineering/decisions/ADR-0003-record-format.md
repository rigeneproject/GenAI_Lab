# ADR-0003 — Record format

**Status:** proposed; implemented in E2 · **Date:** 2026-11-29

## Context
The record store ([`02-record-store.md`](../02-record-store.md)) must be validated on
write, readable by a person, diffable in git, reproducible byte for byte, and auditable
after the run. It holds thousands of small records per experiment, not millions.

## Decision
One JSON file per record and one JSON Lines event log per task, under the artifact directory
of the run. Canonical form for hashing: UTF-8, sorted keys, no insignificant whitespace.
Each log line carries the hash of the previous line. No database and no YAML.

## Consequences
- A reviewer can read any record with a text editor and verify the chain with a few lines of
  code.
- Queries across records are file scans. At the expected volume this is fast enough; if it
  stops being so, an index is derived from the files and never replaces them.
- The schema is validated by hand-written code, since the standard library has no schema
  validator (charter R21). The schema carries a version number from the first record.

## Alternatives considered
- **SQLite.** Good queries, but a binary file that does not diff and hides edits.
- **Markdown reports with front matter**, the closest form to the founding note's shared
  folder. Rejected: free text cannot be validated, and structured state is what keeps long
  runs coherent ([Mitchener2025] in the [references](../../science/references.md)).
