# Record store

Status: specifying. Built for E2, not before ([`CHARTER.md`](../../CHARTER.md) R1). The
schema carries corrections C2, C3, C6 and C7 of pilot P0 and C18 and C21 of pilot P1,
adopted by the maintainer on 2026-11-29 ([`LEDGER.md`](../../LEDGER.md)), and item G2 of the
review of a parallel laboratory, applied on his instruction of 2026-11-30
([`REVIEW-GPT-LAB.md`](../../reports/REVIEW-GPT-LAB.md) §6).

## 1. Purpose

The record store is the engineering form of the founding note's shared folder. Seats do not
exchange free-text reports: they exchange **records**, each stating one thing, what
supports it and what would show it wrong. The store has three properties that a folder of
reports lacks. Every record is validated before it is written. Only the orchestrator
writes (R26). What a seat may read depends on the phase, which is how independence is kept
before interaction.

## 2. Record

| Field | Type | Meaning |
|---|---|---|
| `schema_version` | integer | version of this schema |
| `id` | string | assigned by the orchestrator: task, cycle, type, sequence number |
| `type` | enum | `proposal`, `test`, `execution`, `review`, `revision`, `selection` |
| `task_id` | string | the task the record belongs to |
| `cycle` | integer | the cycle within the run |
| `seat` | string | the seat label, for example `S2`; never the identity of the member |
| `parents` | list of ids | the records this one responds to |
| `claim` | string | what the record asserts or proposes, in one or two sentences |
| `body` | object | content by type: code, test cases, defect list, execution result |
| `evidence` | list | ids of execution records or public examples that support the claim |
| `assumptions` | list of strings | what the seat took for granted when it wrote the draft; kept as written (C7) |
| `open_decisions` | list | choices that the governing text leaves open: one entry per distinct decision, with the seats that raised it (C2, C18) |
| `quotations` | list | every passage quoted from a governing document, each with the result of its check: found word for word, or not (C21) |
| `falsifier` | string | the observation that would show the claim wrong |
| `status` | enum | see §3 |
| `call` | object | reference to the transcript, tokens and priced cost of the call (R23) |
| `seq` | integer | position in the event log; the only clock |
| `hash` | string | SHA-256 of the canonical JSON of all other fields |

`claim` and `falsifier` are required for `proposal`, `review` and `revision`, and for no
other type (C7). A review whose falsifier is empty, or whose defect has no concrete failing
input, is stored as a weak review and does not trigger a revision.

A statement in a record about the result of a test has standing only if `evidence` names
the execution record that shows it. What a seat says it ran is not a result (C6).

| Type | Content of `body` | Derived from |
|---|---|---|
| `proposal` | a candidate solution | member output |
| `test` | inputs with expected outputs | member output |
| `execution` | result of running one candidate on one set of inputs | the sandbox |
| `review` | defects found in one candidate, each with an identifier and a failing input when possible; one defect is marked as the strongest (C3) | member output |
| `revision` | a corrected candidate, with the reviews it answers as parents, and one typed response per defect: `changed`, `disclosed_only` or `rejected` (C3) | member output |
| `selection` | the chosen candidate and the scores that led to it | the selection rule |

The verifier's verdict is not a record. It is written to the artifact of the run, outside
the store, and is never served to a seat.

The laboratory cycle ([`06-laboratory-cycle.md`](06-laboratory-cycle.md)) uses the same
schema with four more types (C7):

| Type | Content of `body` | Derived from |
|---|---|---|
| `ranking` | the order a director gives to the revised proposals, vetoes, and open decisions settled by a verified quotation | member output |
| `specification` | the text from which coder, tester and author of the hidden tests work, with the maintainer's binding answers | the selection rule and the maintainer |
| `code` | the accepted module and its SHA-256 | member output that passed the module gate |
| `retrospective` | one proposal of change, in the form of that document's §10 | member output |

## 3. Status

```mermaid
stateDiagram-v2
    [*] --> proposed
    proposed --> tested: executed
    tested --> challenged: a review reports a defect
    tested --> selected
    tested --> rejected
    challenged --> withdrawn: replaced by a revision
    challenged --> rejected
    challenged --> selected: the defect was not reproduced
```

Only the orchestrator changes a status, and every change is an event in the log. A record's
content never changes after it is written; a correction is a new record with the old one
as parent.

## 4. Views

A view is what the store serves to a seat. It depends on the phase of the cycle
([`03-cycle-protocol.md`](03-cycle-protocol.md)).

| Phase | A seat may read |
|---|---|
| Blind proposal | the task statement and its public examples |
| Blind tests | the task statement and its public examples |
| Review | one other seat's candidate and its execution results, with seat labels only |
| Revision | its own candidate, the reviews of it, the tests it failed |
| Selection | nothing: no seat takes part |

Seat labels are assigned per task from the balanced schedule, so a label does not identify
a member across tasks. The mapping from labels to members is stored in the artifact and is
never served.

## 5. Event log

`events.jsonl` has one line per write or status change, with the sequence number, the kind
of event, the record id, the hash of the previous line and the hash of this one. The chain
makes any later edit detectable: recomputing it must reproduce the last hash, which is
stored in the artifact of the run. Reviewers run this check (charter Appendix C).

**One unit, one writer (G2).** A record and the event that logs it are one unit of the
store, although they are two writes.

- The record file is written under a temporary name, flushed to disk and renamed to its
  final name; then its event is appended. No identifier comes from a counter saved before
  the record exists: a sequence number is derived from the log.
- Before the first write of a session, and in the reviewers' check, the store is reconciled
  in both directions: every record file has exactly one event that carries its hash, and
  every event of a write has exactly one record file. A record without its event, or an
  event without its record, is an orphan.
- An orphan stops the writer. Nothing further is written, the run is reported as
  interrupted with the orphan named, and it is repaired or closed only by an intervention
  that is itself logged ([`06-laboratory-cycle.md`](06-laboratory-cycle.md) §6).
- A run directory has one writer at a time. The writer holds a lock of the operating
  system for as long as its process lives, on Linux and on Windows.

The tooling of pilot P1 saved a counter, then wrote the record, then appended the event,
and its check read the store in one direction only
([`REVIEW-GPT-LAB.md`](../../reports/REVIEW-GPT-LAB.md) §4, statement 4). No run was
lost to it. The rule is written here before the store is built.

## 6. Layout on disk

```
artifacts/E<n>/<run>/<arm>/<task>/
    records/<id>.json
    events.jsonl
    transcripts/<call>.json
    result.json            verdict, spend, metadata of R23
```

JSON files and one JSON Lines log; no database
([ADR-0003](decisions/ADR-0003-record-format.md)). The canonical form used for hashing is
UTF-8 JSON with sorted keys and no insignificant whitespace.

## 7. Validation

Before writing, the orchestrator checks: required fields by type; enum values; that every
parent exists and belongs to the same task; that the seat was entitled to write this type
in this phase; size limits on `claim`, `falsifier` and `body`. A draft that fails is not
written; the failure is logged as an event and the seat forfeits the phase
([`03-cycle-protocol.md`](03-cycle-protocol.md) §7).

## 8. Later uses

A client project (charter §5.5) keeps a persistent store in the same format, with its own
root. The routing weights of E5 are stored beside the records as one versioned file, written
only by the update rule.
