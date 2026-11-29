# Architecture

Status: specifying. Nothing described here exists as code until the experiment that needs
it is preregistered ([`CHARTER.md`](../../CHARTER.md) R1). Section 7 gives the build order.

## 1. Overview

```mermaid
flowchart LR
    M[Maintainer] -->|starts a bounded run| RUN[Runner]
    subgraph T[Deterministic code]
        RUN --> TL[Task loader]
        RUN --> ARM[Arm: baseline or protocol]
        ARM --> BM[Budget meter]
        BM --> AD[Member adapters]
        ARM --> RS[Record store]
        ARM --> EX[Execution service]
        RUN --> VER[Verifier]
        RUN --> ART[Artifacts]
    end
    AD -->|text only| P[(Provider APIs or local models)]
    EX --> SB[[Sandbox]]
    VER --> SB
```

The runner executes one **arm** on one task at a time. An arm is a baseline or a protocol.
It can do three things: ask a member for text, ask the execution service to run code, and
write records. It then returns one answer, and the runner hands that answer to the verifier.

## 2. Trust boundaries

Everything inside the box above is deterministic code written by a builder and reviewed.
Three kinds of thing come from outside it, and each has exactly one door.

| Untrusted thing | Door | What the door enforces |
|---|---|---|
| Text returned by a member | member adapter, then parser | the text is parsed into a record and validated; it is never evaluated and never used as a path, a command or a prompt for a privileged action |
| Code written by a member | execution service | the code runs only in the sandbox, against inputs chosen by the arm |
| The hidden data of a task | verifier | hidden data stays in the runner's process; an arm receives a *task view* that does not contain it |

Two consequences follow. An arm cannot reach the verifier: the import boundaries of the
charter (§7.1) give protocol code no path to it. And a member cannot act: it has no tools
of its own, and anything it asks for is carried out by the arm under the rules above (R26).

## 3. Components

| Component | Package | Responsibility | First needed |
|---|---|---|---|
| Runner | `evals` | read a run configuration, check the prereg lock, iterate tasks and arms, enforce caps, write artifacts | E0 |
| Task loader | `evals` | load tasks and splits; build task views | E0 |
| Sandbox runner | `evals` | execute code under limits and report a categorised result | E0 |
| Verifier | `evals` | decide solved or not solved, with a failure category | E0 |
| Statistics | `evals` | paired bootstrap and the decision rule of the charter §6 | E0 |
| Budget meter | `lab` | price each call, pre-flight check against caps, stop flag | E0 |
| Member interface, stub member | `lab` | one call signature for every model; a deterministic offline member for tests | E0 |
| Member adapters | `lab` | one module per provider behind the member interface | E1 |
| Baselines A, B, C | `evals` | the arms without interaction | E1 |
| Record store | `lab` | validate, store and serve records; event log | E2 |
| Protocol D | `candidates`, then `core` | the minimal collective procedure | E2 |
| Routing | `candidates`, then `core` | choose who reviews whom from learned weights | E5 |

## 4. One task in arm D

```mermaid
sequenceDiagram
    participant R as Runner
    participant A as Arm D
    participant B as Budget meter
    participant M as Member
    participant X as Execution service
    participant S as Record store
    participant V as Verifier
    R->>A: solve(task view, seats, services)
    loop each phase and seat
        A->>B: may I spend up to n?
        B-->>A: yes, or refusal
        A->>M: request
        M-->>A: text, usage, model identifier
        A->>S: validated record
    end
    A->>X: run candidates against public examples and member tests
    X-->>A: categorised results
    A-->>R: one selected answer
    R->>V: verify(task, answer)
    V-->>R: verdict
    R->>R: write artifact
```

The verdict goes to the artifact. It does not go back to the arm during the run, with one
exception defined in E5: one bit per finished task reaches the routing update rule, which
is deterministic code, and never a member.

## 5. Interfaces

Sketches of the contracts between components. The binding signatures are fixed when each
component is built, in the task that builds it.

```python
class Member(Protocol):
    def complete(self, request: Request) -> Response: ...

@dataclass(frozen=True)
class Request:
    system: str
    messages: tuple[Message, ...]
    max_output_tokens: int

@dataclass(frozen=True)
class Response:
    text: str
    model_id: str        # as returned by the provider (R16)
    input_tokens: int
    output_tokens: int   # reasoning tokens included when billed
    finish_reason: str

class Arm(Protocol):
    def solve(self, task: TaskView, seats: Sequence[Seat], services: Services) -> Answer: ...

class Services(Protocol):
    def ask(self, seat: Seat, request: Request) -> Response: ...       # metered
    def execute(self, code: str, inputs: Sequence[str]) -> Sequence[Execution]: ...
    def record(self, draft: RecordDraft) -> RecordId: ...

class Verifier(Protocol):
    def verify(self, task: Task, answer: Answer) -> Verdict: ...
```

`Task` holds hidden data; `TaskView` does not. `Services.ask` is the only way to reach a
member, so every call is metered and transcribed. An arm never holds a member adapter, a
key or a file handle.

**Completion and limits (C4).** `Services.ask` returns only when the member's response is
complete, and that response is the seat's deliverable. Where a seat is an agent that writes
files, its deliverable is the set of files named, with their SHA-256, in its completion
record. The orchestrator takes nothing before that record and nothing that it does not
name. Every call has a time limit and an output limit fixed in the prereg.

**Executions bound to what was accepted (C17).** `Services.execute` runs only code that the
record store has accepted. The code is addressed by the hash of a stored record, never by a
path, so the orchestrator cannot run a draft that a gate refused. A step that depends on
the result of a gate reads that result first. C4 and C17 were adopted by the maintainer on
2026-11-29 ([`LEDGER.md`](../../LEDGER.md)).

## 6. Configuration, secrets and processes

- A **run configuration** names the experiment, the prereg and its hash, the arms, the
  members, the budgets, the caps and the seeds. The runner refuses a held-out run whose
  prereg hash is not in `prereg/LOCK` (R5), and refuses any paid call when the configuration
  has no approved cap (R24).
- **Keys** are read from environment variables by the adapters only. They exist only in the
  shell from which the maintainer starts a paid run, so a builder session without them
  cannot spend. Keys are never written to a record, a transcript or a log, and the sandbox
  starts with an empty environment.
- **Processes.** The runner, the arm and the verifier share one process. Every execution of
  member-produced code is a separate sandboxed child process. The verifier keeps expected
  outputs in the parent and sends only inputs to the child
  ([ADR-0002](decisions/ADR-0002-verifier-process-model.md)).

## 7. Build order

Nothing is built ahead of its experiment (R1).

| Experiment | Built for it | Not yet built |
|---|---|---|
| E0 | sandbox runner, verifier, task loader, statistics, budget meter, member interface, stub member, runner, artifacts | adapters, baselines, record store, protocols |
| E1 | member adapters, baselines A, B and C, selection rule, price table | record store, protocols |
| E2 | record store, protocol D | routing |
| E3 | the three null versions of D's elements | — |
| E4 | adapter to a sequential planning suite | — |
| E5 | routing weights and update rule | — |
| E6 | proposal cycle | — |
