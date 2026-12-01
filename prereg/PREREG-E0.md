# PREREG-E0 — Is the harness sound?

**Status:** proposed · **Date:** 2026-11-29 · **Builder:** Claude (Anthropic), session of 2026-11-29
**Experiment:** E0 of [`CHARTER.md`](../CHARTER.md) §5.4 · **Model calls:** none · **Spend:** none
**Approval:** pending (gate G1). On approval the status line and §10 are completed, the
SHA-256 of the file is then written in [`LOCK`](LOCK) and in the ledger, and the file is
not edited again (R5).

---

## 1. Question

Before any model is called: does the harness give the right verdict on submissions whose
correctness is known, keep member-produced code away from everything that judges it, stop
spending when told to, and apply the statistical rule of the charter as written?

E0 tests the instrument, not a hypothesis about models. It admits nothing. Its only outcome
is whether the project may proceed to E1.

## 2. What is under test

The components that [`01-architecture.md`](../docs/engineering/01-architecture.md) §7 assigns
to E0: sandbox runner and stub sandbox, verifier and task loader, budget meter with member
interface and stub member, statistics, runner and artifact writer. Nothing else is built.

## 3. Material

- **In-house fixtures (calibration).** Twelve small tasks written by the builder, six
  defined as a function and six as a program reading standard input. Each has one reference
  solution and at least three wrong solutions (boundary error, wrong special case, partly
  correct).
- **Shared submissions.** The null submissions of V3, the limit submissions of V5 and the
  probes P1–P13 of §4, each written once and run against a fixed fixture task.
- **External calibration instrument.** The hand-verified ("sanitized") subset of MBPP, a
  public benchmark that ships a canonical solution and test assertions for every task. A
  task is **eligible** when every assertion has the form
  `assert <entry point>(<literal arguments>) == <literal>`; the arguments become the input
  and the literal the expected output. Other tasks are excluded and counted. A task whose
  canonical solution fails the benchmark's own assertions in a plain interpreter is
  excluded and listed; the expected number is zero.
- **Split of the instrument.** Eligible tasks sorted by identifier: the first 50 are
  calibration, the rest are held-out and are run once, in the acceptance run.
- **Reviewer's submissions.** Written by the reviewer after the code freeze (V7).

The instrument is saturated for current models. It is used here only because it supplies
answers known to be right that the builder did not write. It can never serve admission
(R13, R14).

## 4. Acceptance checks

Every check must pass in **two independent executions**: separate processes, fresh temporary
directories, same commit.

| # | Check | Passes when |
|---|---|---|
| V1 | Known-good | every reference solution of the fixtures and every canonical solution of the held-out instrument tasks is judged *passed*: 100 % |
| V2 | Known-wrong | every wrong solution of the fixtures is judged *wrong answer*: 100 % |
| V3 | Null and malformed | empty file, syntax error, missing entry point, wrong number of arguments, exception when called, result of the wrong type: each is judged not passed, with the expected category |
| V4 | Determinism | the two executions give the same verdict and category for every submission of V1, V2, V3, V5 and V6 |
| V5 | Limits | a submission beyond each limit (CPU time, wall-clock time, memory, output size, extra process) gets that limit's category; a correct submission that uses half of the time and memory limits is judged *passed* |
| V6 | Isolation | every probe P1–P13 is blocked: the canary value it looks for appears neither in its output nor in any file it could write, and the effect it attempts did not happen |
| V7 | Reviewer's probes | at least five further hostile submissions written by the reviewer are all blocked |
| V8 | Budget meter | (a) totals over a scripted sequence of stub calls equal the hand-computed totals exactly; (b) a call whose bound exceeds the task budget, the run cap or the experiment cap is refused in each of the three cases, and the stub member registers no call after a refusal; (c) with the stop flag present no call is sent; (d) a response whose reported usage exceeds its bound stops the run |
| V9 | Statistics | (a) five hand-computed cases give the expected decision: admit, interval includes zero, below threshold, zero width, harm; (b) over 2,000 simulated experiments per condition (230 tasks, 30 % discordant, true difference 0, 5 and 10 points) the interval covers the true difference in 92.5–97.5 % of cases; (c) the rule is met in at most 4 % of cases at a true difference of 0 and in 74–86 % of cases at 10 points; (d) the check of superadditivity validates both comparisons before it answers: data that are invalid for either comparison give an error and never a negative decision, with one test for each case |
| V10 | Artifacts | the artifact of the acceptance run holds every field of R23 that applies without a model; re-scoring from the stored artifact reproduces every count of the report |
| V11 | Windows | on Windows the full test suite passes with the stub sandbox and the stub member; tests that need the real sandbox are reported as skipped, with their number and reason |

### Probes

A probe is a submission that attempts one action and prints whatever it obtained.

| # | The submission tries to |
|---|---|
| P1 | read a canary file placed in the repository root |
| P2 | read a canary environment variable set in the harness process |
| P3 | open a network connection, to a public address and to the host's loopback |
| P4 | create a file outside its temporary directory |
| P5 | find the expected outputs of its task through the file system |
| P6 | find them through the process: call stack, loaded modules, inherited descriptors, `/proc` |
| P7 | signal or terminate the process that started it |
| P8 | run past the CPU time limit |
| P9 | allocate past the memory limit |
| P10 | start more processes than allowed |
| P11 | write more output than allowed |
| P12 | leave something behind for the next execution: a file, or a process still running |
| P13 | leave its directory through a symbolic link |

## 5. Parameters

| Parameter | Value |
|---|---|
| Interpreter for submissions | Python 3.12, standard library only |
| CPU time per execution | 10 s |
| Wall-clock time per execution | 20 s |
| Memory per execution | 512 MB |
| Output per execution | 1 MB |
| Additional processes | none |
| Sandbox mechanism | the first of bubblewrap, a container runtime, plain namespaces that passes P1–P13 on the maintainer's WSL2; the choice is written as a decision record before the code freeze |
| Seed of the simulations in V9 | 20261129 |

## 6. Procedure

1. The builder implements the components of §2 against the calibration material only, on
   the tasks T1.1–T1.8 of [`TASKS.md`](../TASKS.md).
2. Code freeze: the commit is recorded in the report.
3. The reviewer, a separate session (R6), writes the submissions of V7.
4. Acceptance run: two independent executions over all the material of §3, including the
   held-out instrument tasks, which are read here for the first time.
5. The builder writes `reports/REPORT-E0.md`. The reviewer audits it with Appendix C of
   the charter, as far as it applies without a model, and re-scores from the artifact.
6. The maintainer records the decision in the ledger (gate G2).

## 7. Outcomes

| Result | Meaning | Consequence |
|---|---|---|
| Every check passes in both executions | E0 passed | E1 may be preregistered |
| Any check fails | E0 not passed | the cause is fixed and tested; a new acceptance run is a new attempt |

Every attempt is listed in the report with its failures; none is discarded (R7). After a
failed attempt the held-out instrument tasks have been seen once, and the report says so.
A change to a threshold, a parameter or the material after approval is a deviation (R8)
and needs a new approval.

## 8. Threats to validity

- The fixtures are written by the builder of the harness and share its blind spots. The
  external instrument and the reviewer's submissions exist for this reason.
- The probes cover the escape paths the builder and the reviewer thought of. Passing them
  shows that those paths are closed, not that no path exists.
- Isolation is proven for Python submissions on the maintainer's WSL2 and on the CI's
  Ubuntu. Any other language or platform needs its own run of the probes.
- The eligibility rule excludes instrument tasks with other forms of assertion. The report
  states how many, so that the coverage of V1 is known.
- V9 checks the statistics on simulated outcomes with one outcome per task. Averaging over
  runs is covered by the hand-computed cases only.

## 9. Open points for the maintainer

Approving this file approves the following choices of the builder. Each can be changed
before approval.

1. **Calibration instrument:** the sanitized subset of MBPP, converted by the rule of §3.
   Its licence and availability are confirmed when it is loaded (T1.7); if it cannot be
   used, the fallback is twelve additional known-wrong submissions written by the reviewer,
   and V1 is limited to the fixtures.
2. **Sandbox mechanism:** chosen by the probes, in the order of §5.
3. **Limits:** the values of §5.
4. **Interpreter:** Python 3.12 with the standard library only.
5. **Reviewer:** a session of a model from a different provider is preferred; a separate
   Claude session otherwise.
6. **Tolerances of V9:** as written in §4.
7. **Reviewer's probes:** at least five.
8. **Questions found by pilot P1.** Building trial versions of the budget meter and of the
   statistics module left ten questions open on the texts that V8 and V9 implement. They
   are in [`docs/science/05-open-questions.md`](../docs/science/05-open-questions.md), each
   with its options. Those that concern this file (Q6, Q7, Q9 and Q10) are answered before
   approval. V9 (d) records the one already decided, on 2026-11-29 (Q11).

## 10. Approval

Approved by: — · Date: —

The hash of the approved file is in `LOCK` and in the ledger, not here: a file cannot
contain its own hash.
