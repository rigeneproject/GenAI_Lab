# Experiment plan

Status: specifying. The authoritative table of questions, arms and gates is in
[`CHARTER.md`](../../CHARTER.md) §5.4; this document adds, for each experiment, what is
built, what calibration decides, what the report must show and what the maintainer provides.
An experiment is designed in full only in its prereg, when the previous one has a decision.

Cost classes: **none** (no model call), **low** (calibration-sized), **full** (a held-out
run under the cost model of [`03-method.md`](03-method.md) §8).

## E0 — Is the harness sound?

- **Purpose.** Prove, before any model is called, that the verifier gives the right verdict,
  that member-produced code cannot reach what judges it, that the budget meter stops
  spending, and that the statistics code behaves as specified.
- **Built.** Sandbox runner; verifier with the process model of
  [ADR-0002](../engineering/decisions/ADR-0002-verifier-process-model.md); task loader;
  budget meter with stub member and stop flag; paired bootstrap with the decision rule;
  artifact writer.
- **Inputs.** In-house fixtures (reference, wrong, null and hostile submissions) and a
  public benchmark with canonical solutions as known answers.
- **Report must show.** Every acceptance check of
  [`PREREG-E0`](../../prereg/PREREG-E0.md) with its result in two independent executions;
  the probes added by the reviewer; the number of instrument tasks left out by the
  eligibility rule; every attempt, including failed ones.
- **Maintainer provides.** Approval of `PREREG-E0`; a reviewer session.
- **Cost class.** None.
- **Main risk.** A sandbox mechanism that cannot be made to pass the probes on WSL2. Then
  the next mechanism in the preference order is tried; the choice is a decision record.

## E1 — Baselines

- **Purpose.** Measure what single members and a non-interacting ensemble achieve, and fix
  everything the later comparisons depend on.
- **Built.** Member adapters; baselines A, B and C; the selection rule; the price table.
- **Calibration decides.** The admission suite and its families; the members; the per-task
  budget; the best single member; the parameters of the selection rule; the number of
  held-out tasks from the discordance between B and C.
- **Report must show.** S(A) per member on calibration; S(B) and S(C) on held-out in two
  runs with their agreement; the error correlation between members; spend per arm; the
  strength of the suite's hidden tests, measured as the share of seeded wrong solutions
  they reject on a sample.
- **Maintainer provides.** The choice of members and suite; keys in the environment of the
  machine that runs the experiment, or local models; the cap in currency.
- **Cost class.** Low for calibration, full for the held-out run. First spend of the project.
- **Main risks.** Scores at ceiling with strong members; too few tasks after the latest
  cutoff (03-method §4). Both are handled by the choice of members.
- **Note for the choice of members (G8).** An open-weight member can be served without
  spend by a local inference server on the loopback interface, on the notebook or on a CI
  runner, with the weights and the runtime pinned by SHA-256, a stronger pin than an
  identifier returned by a provider (R16) [GenAILabGPT2026]. In the pilots of that
  laboratory a model of 1.5 billion parameters served every seat. On six keyed dossiers,
  each read in two conditions by three seats, its decisions matched the key in 7 ballots of
  36, and 28 of the 36 declared a confidence of 90 or more. Such a member is fixed in
  `PREREG-E1` only if baseline A shows it above the floor of charter §6 on calibration.

## E2 — Superadditivity (H1)

- **Purpose.** Test whether interaction adds to what members and diversity already give.
- **Built.** Record store; the minimal protocol D as a candidate.
- **Calibration decides.** Prompts per function; the budget share of each phase; the seat
  schedule seed.
- **Report must show.** The four-row reading of [`02-hypotheses.md`](02-hypotheses.md) H1
  with both differences and intervals; the number of reviews that led to a corrected and to
  a damaged candidate; spend per phase.
- **Maintainer provides.** Approval of `PREREG-E2` and its cap; the admission decision.
- **Cost class.** Full.
- **Expectation recorded before any data.** C will be hard to beat: the shared selection
  rule already uses the diversity of the members, and D pays for its reviews with fewer
  candidates. H1 is more likely to hold on the hard families than overall.

## E3 — Element effects (H2)

- **Purpose.** Find which elements of D carry its effect, and remove the others.
- **Built.** The three null versions described in
  [`03-cycle-protocol.md`](../engineering/03-cycle-protocol.md) §6.
- **Report must show.** D against each null with interval and decision; the elements kept
  and removed.
- **Cost class.** Full, the most expensive experiment (six arms). The prereg may test the
  three elements in sequence, most doubtful first, and stop when the budget cap is reached;
  untested elements stay in the protocol and are marked untested in the ledger.

## E4 — Scope (H3)

- **Purpose.** Establish whether the admitted protocol should be used outside
  parallelisable work.
- **Built.** An adapter between the protocol and a sequential planning suite.
- **Report must show.** D against B on that suite, and the scope statement that follows.
- **Cost class.** Full, on a suite whose tasks are long; the prereg sizes it accordingly.
- **Dependency.** A sequential suite with a sound harness. The candidate is the TextWorld
  harness of `speace-core`, used as a tagged copy once that project has passed its own E0.

## E5 — Adaptation (H4)

- **Purpose.** Test whether routing learned from verified outcomes improves later cycles.
- **Built.** Routing weights with an update rule; the permuted null.
- **Design note.** Tasks are processed in a fixed order in blocks; weights learned on
  earlier blocks are applied to later ones; the comparison is made on the later blocks only.
  The verifier's outcome reaches the update rule as one bit per task and never reaches a
  member.
- **Cost class.** Full.

## E6 — Member-proposed changes (H5)

- **Purpose.** Test the measurable form of self-improvement: members propose changes to the
  scaffold, a builder implements them as candidates, R2 decides.
- **Built.** A cycle in which members read the public design documents and results of
  earlier experiments and write element proposals (charter Appendix A) as records.
- **Report must show.** Every proposal received; which were implemented and why; their
  results under R2; the reviewer's isolation audit.
- **Safety.** Members see documents, never the verifier's data. Nothing they write is
  executed outside the sandbox or merged without the maintainer (R26, R27).
- **Cost class.** Low for the proposals, full for each proposal that is evaluated.

## E7 — Replication

- **Purpose.** Check that the best admitted configuration reproduces.
- **Built.** A replication package: commit, lock file, prereg, price table, run commands.
- **Report must show.** The original and the rerun side by side, against the tolerance.
- **Maintainer provides.** A rerun started from the package alone, ideally by another person
  or on another machine.
- **Cost class.** Full.
