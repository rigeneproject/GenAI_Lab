# Security and budget

Status: specifying. The controls below are proven by the acceptance checks of
[`PREREG-E0`](../../prereg/PREREG-E0.md) before any model is called
([`CHARTER.md`](../../CHARTER.md) R10, R24, R26).

## 1. What is protected

1. The maintainer's machine and files.
2. The maintainer's money and API keys.
3. The integrity of results: a number in a report means what it says.
4. Data that must not leave the machine: anything that is not a task or a record.

## 2. Threat model

The adversary is not a person. It is **untrusted model output**: text that may contain
instructions aimed at another model or at the orchestrator, and code that may do anything a
program can do. It needs no intent to cause damage: a model that is asked to pass tests and
can read the expected answers will sometimes read them [Zhang2025a]. The laboratory
therefore assumes that every boundary that can be crossed will be crossed, and proves that
the boundaries hold.

Out of scope: a malicious maintainer or builder; attacks on providers; flaws of the
operating system's own isolation.

## 3. Controls

| # | Threat | Control | Proven by |
|---|---|---|---|
| S1 | Member-produced code reads host files | sandbox with a private file system view | probes P1, P5, P13 |
| S2 | Code reads keys or other secrets from the environment | the sandbox starts with an empty environment | probe P2 |
| S3 | Code sends data out or fetches code | no network inside the sandbox | probe P3 |
| S4 | Code writes outside its directory | only a temporary directory is writable, deleted after each execution | probes P4, P12 |
| S5 | Code reads expected outputs from the process that judges it | expected outputs never enter the sandboxed process ([ADR-0002](decisions/ADR-0002-verifier-process-model.md)) | probes P5, P6 |
| S6 | Code attacks the runner | separate process, no signals to the parent | probe P7 |
| S7 | Code exhausts the machine | limits on CPU time, memory, processes and output size | probes P8–P11 |
| S8 | Text from a task or a seat steers another seat or the orchestrator | text is inserted as quoted data; records are validated; text is never executed or used as a path | review of prompts; record validation tests |
| S9 | Spending runs away | pre-flight check, three caps, reservation of complete paths, stop flag, bounded runs | check V8 |
| S10 | A key ends up in an artifact | keys only in the environment; redaction filter; scan of artifacts | structural test; review item |
| S11 | A provider serves a different model | identifier checked on every call (R16) | check V10; review item |
| S12 | Results are edited after the fact | hash-chained event log; re-scoring from transcripts | review item |

The probes P1–P13 are listed in `PREREG-E0` §4.

## 4. Sandbox requirements

The mechanism is chosen in E0 by running the probes on the maintainer's WSL2; the choice
becomes a decision record. Candidates, in order of preference: bubblewrap, a container
runtime, plain user and network namespaces. Whatever the mechanism, it must provide:

- no network interface except a loopback that reaches nothing;
- a read-only view of the interpreter and its standard library, and nothing of the
  repository, the home directory or the artifacts;
- one writable temporary directory, created for the execution and removed after it;
- an empty environment and a fixed working directory;
- limits on CPU time, wall-clock time, address space, number of processes and bytes of
  output, each enforced by the mechanism and not by the cooperating program;
- a categorised result: passed, wrong answer, runtime error, time limit, memory limit,
  output limit, malformed submission.

On Windows there is no such mechanism in the standard library, so the real sandbox is not
available there. A **stub sandbox** with the same interface, which executes nothing and
returns scripted results, makes the rest of the harness testable on Windows (charter §7.2).

## 5. Keys and data sent to providers

- Keys are environment variables in the maintainer's shell. They are not in the repository
  (`.env` is ignored), not in records, not in transcripts, not in logs.
- A member receives only task text and records. It never receives repository files, host
  paths, other tasks, or anything about the maintainer.
- What a provider does with the text it receives is governed by that provider's terms. The
  prereg of each experiment names the providers used, and no confidential material is sent
  to any of them. A client project (charter §5.5) decides this again for its own data.

A member adapter, when it is built (E1; no adapter exists yet, R1), meets these
requirements (G7):

- It calls one configured endpoint over HTTPS. Plain HTTP is accepted only for a local
  member on the loopback interface. It follows no redirect, so that a key and the text of a
  task reach no other host.
- The configuration names the environment variable that holds a key, never the key. The
  key is read at the call.
- The size of a response is bounded. An error raised by the adapter carries the status the
  provider returned, and never the body of the response or the key.
- It does not retry. A second attempt is a call like any other: it passes the meter and is
  transcribed.
- It returns the text, the model identifier that the provider returned (R16) and the usage
  that the provider reports (R23). A call whose usage is missing is charged at its
  pre-flight bound (§6).

The first four are the behaviour of the transport of a parallel laboratory, which has
tests for each [GenAILabGPT2026]. That transport counts calls and returns no usage, so the
fifth is added here. Its code is not copied: an adapter is written for its task, under an
approved prereg ([coding standards](05-coding-standards.md) §1).

## 6. Spending controls

1. **Price table.** A file with the list prices of each member on the freeze date; its hash
   is in the prereg.
2. **Pre-flight check.** Before a call, the meter computes the most the call can cost: the
   input tokens it will send plus the maximum output it may return, at the table prices. If
   that exceeds what remains of the task budget, the run cap or the experiment cap, the
   call is not sent.
3. **Reconciliation.** After the call, the meter records the usage the provider reports. A
   call that cost more than its pre-flight bound stops the run.
4. **Stop flag.** A file named `STOP` in the run directory halts the run before the next
   call. Creating it is the maintainer's emergency brake.
5. **Bounded runs.** A run processes a fixed list of tasks and ends (R25). Nothing restarts
   it automatically.
6. **No paid call before E0 passes**, and none without a cap approved in the prereg (R24).
7. **Reservation of a complete path.** The pre-flight check of item 2 looks at one call.
   Where a step is worth something only if later steps complete, as a build that must still
   be verified, the meter reserves the estimated cost of the complete path before the first
   call of that step. If the reserve does not fit, the step does not start, and the work
   closes as "not built: budget" (C10).
8. **Cap, estimates and allocation.** The maintainer fixes the cap and its unit. Estimates
   of cost by function come from measured costs and are updated by a rule fixed in the
   plan. A function that has never run has an assumed estimate, marked as assumed (C11).
9. **Derogations.** Only the maintainer derogates from a spending rule. A derogation is
   recorded before the call it permits, with its amount, the seats or calls it covers and
   its expiry. A call beyond a rule without such a record is not sent (C11).

Items 7 to 9 are corrections C10 and C11 of pilot P1, adopted by the maintainer on
2026-11-29 ([`LEDGER.md`](../../LEDGER.md)). Their use in a laboratory cycle is in
[`06-laboratory-cycle.md`](06-laboratory-cycle.md) §7.

## 7. Incidents

Any of the following voids the affected run and is written in the ledger: a probe that
succeeds; a key or an expected output found in an artifact; a call above its pre-flight
bound; a call beyond a spending rule with no recorded derogation; a model identifier that
does not match its pin; an event log whose chain does not verify. Work resumes only after
the cause is fixed and the fix has a test.
