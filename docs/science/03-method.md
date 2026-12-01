# Method

Status: specifying. It details how the criteria of [`CHARTER.md`](../../CHARTER.md) §6 are
applied. Values marked "prereg" are fixed in the preregistration of each experiment.

## 1. Unit of analysis and outcome

The unit is the **task**. For each arm and each run, a task has one outcome: solved (1) or
not solved (0). A task is solved when the single answer selected by the arm passes the
verifier and the arm stayed within the per-task budget. The score of a task in an arm is
the mean of its outcomes over the runs. The primary metric of an arm is the mean of its
task scores on the held-out split.

## 2. Budget accounting

- **Unit.** Default: priced cost. The cost of a call is
  `input_tokens × price_in + output_tokens × price_out`, with the prices of that member in
  the **price table** frozen in the prereg (list prices on the freeze date, stored as a file
  whose SHA-256 is in the prereg). If any member of the experiment is local, a call has no
  list price and the unit is total tokens instead.
- **What counts.** Every call made for the task: retries, refused and truncated calls
  included, at the usage the provider reports. Output tokens include reasoning tokens when
  the provider bills them. Discounts for cached input are ignored, so that no arm gains
  from the order in which calls happen to be made.
- **Per-task budget.** One value for all arms (R11), set on calibration so that baseline B
  is neither at floor nor at ceiling, then fixed in the prereg. An arm that would exceed it
  cannot make the call (R24) and answers with what it has.
- **Sandbox executions** cost no money but are capped per task at the same number for all
  arms, so that no arm buys accuracy with unmetered compute.
- **Caps in currency** for the run and for the experiment are separate from the per-task
  budget and are approved by the maintainer in the prereg.

## 3. Arms

All arms share the same execution service and the same **selection rule** (prereg): given a
set of candidate solutions and a set of tests, it returns one candidate using execution
results only. Arms differ only in who writes candidates and tests, and in who may read
what.

| Arm | Who writes | Who reads what | Purpose |
|---|---|---|---|
| A | one member: one candidate, no tests | nothing | calibration only: best single member, floor and ceiling |
| B | the best single member: candidates and tests, then repairs of failing candidates, until the budget is spent | its own earlier output and execution results | what one strong member does with the whole budget |
| C | every member, independently: candidates and tests, with equal shares of the budget | only its own output; the orchestrator pools candidates and tests for selection | what several members give without interaction |
| D | every member: blind candidates and tests, then anonymised reviews of others' candidates, then one revision | others' candidates and execution results, without authorship, after the blind phase | interaction ([`03-cycle-protocol.md`](../engineering/03-cycle-protocol.md)) |

D and C differ only in the review and revision phases, which D pays for with fewer initial
candidates. B and C differ in whether the budget goes to one model or to several.

## 4. Splits and contamination

- **Calibration split:** used freely to set budgets, prompts, rule parameters and the best
  single member. **Held-out split:** read once, after the prereg is locked (R5).
- The two are disjoint by **family** (source platform and difficulty band) and by **time
  window** (R15).
- Every held-out task was published after the declared training cutoff of every member
  (R14). The prereg lists each member's cutoff and the date range of the split.
- **Risk.** With recent members the window after the latest cutoff can be short, and it may
  not contain the number of tasks that §6 requires. The options, in order of preference:
  choose members with earlier cutoffs; use a benchmark with private verification data;
  amend the sample minimum before the prereg is opened (§9 of the charter).

## 5. Members and runs

- A member is used exactly as pinned (R16). The identifier returned by the provider is
  checked on every call; a mismatch stops the run.
- Each task is run at least twice per arm, in independent executions. Where a provider
  accepts a sampling seed, the seed is fixed per run and stored; where it does not, this is
  stated in the report.
- The assignment of members to seats follows a balanced schedule generated from a seed in
  the prereg, so that each member occupies each function equally often across tasks.

## 6. Statistics

### 6.1 Procedure
1. For each task t, compute the score in each arm (mean over runs) and the paired
   difference d_t between the two arms compared.
2. The observed difference is the mean of d_t over held-out tasks.
3. Resample tasks with replacement 2,000 times, keeping each task's paired scores together;
   the 2.5th and 97.5th percentiles of the resampled means give the 95 % interval.
4. Apply the rule: "X > Y" when the interval excludes 0 **and** the observed difference is
   at least 5 percentage points.
5. Superadditivity requires the rule against B and against C. Requiring both is
   conservative, so no correction for two comparisons is applied.

The random generator of the bootstrap is seeded with a value fixed in the prereg, and the
statistics code is validated on synthetic data in E0 before it sees real results.

### 6.2 What the rule can detect
The rule asks the *observed* difference to reach the threshold. A true effect of exactly 5
points is therefore admitted at most about half the time, however many tasks are used. The
threshold is a floor for what is worth admitting; it is not the effect the experiment is
designed to detect. The design effect is twice the threshold (charter §6).

Probability that one comparison meets the rule, for n held-out tasks, when 30 % of the tasks
are solved by exactly one of the two arms (normal approximation, one outcome per task):

| n tasks | standard error | true 0 | true 5 pp | true 7.5 pp | true 10 pp | true 15 pp |
|---|---|---|---|---|---|---|
| 100 | 5.3 pp | 2.5 % | 15 % | 28 % | 46 % | 81 % |
| 200 | 3.7 pp | 2.5 % | 25 % | 50 % | 75 % | 98 % |
| 300 | 3.0 pp | 2.5 % | 36 % | 67 % | 90 % | 100 % |
| 400 | 2.6 pp | 2.5 % | 45 % | 79 % | 96 % | 100 % |
| 600 | 2.2 pp | 1.3 % | 50 % | 87 % | 99 % | 100 % |

The smallest n giving 80 % at a true difference of 10 points is about 150 when 20 % of the
tasks are discordant, 230 at 30 %, and 310 at 40 %. Discordance is estimated on calibration
and the computation is repeated in each prereg. Superadditivity needs two comparisons to
succeed, so its probability is lower than each figure above.

### 6.3 Degenerate and harmful outcomes
A zero-width interval, results at floor or at ceiling, and harm are defined in the charter
(§6) and each has a fixed consequence in the outcomes table of the prereg.

## 7. Threats to validity

| Threat | Kind | Mitigation |
|---|---|---|
| Tasks seen in training | internal | date-tagged tasks after every cutoff (R14) |
| Weak hidden tests accept wrong answers | construct | mutation check with mutants fixed before the hidden tests are seen; a mutant counts as rejected only if a test that passes on the reference fails on it; every threshold of a decision rule has a test case on each side; families with weak tests excluded in the prereg (C5, C16) |
| The task does not tell the arms apart | construct | when every arm passes everything, the outcome reads "not distinguished by this task" (C5) |
| Tuning on the held-out split | internal | hash-locked prereg, single run (R5), deviations labelled post-hoc (R8) |
| Unequal budgets hidden in retries or caching | internal | accounting of §2; pre-flight check (R24); review item |
| A provider changes a model during the experiment | internal | identifier checked on every call (R16) |
| The builder judges its own work | internal | separate reviewer, preferably another provider (R6) |
| Function confounded with member | internal | balanced seat schedule (§5) |
| The benchmark differs from real work | external | scope statement; client projects only after admission (charter §5.5) |
| Too few tasks for the minimum effect | statistical | sample size from calibration (§6.2); never below the charter minimum |
| Non-deterministic APIs | statistical | repeated runs; re-scoring from stored transcripts (R23) |
| A seat repeats a number it was shown | construct | a seat that judges receives records, and never an aggregate of the judgements of other seats, before its own judgement is taken; where a procedure shows one, the report says so and the judgements are not read as independent (G11) |
| A weak member does not use the decision labels as they are defined | construct | known-answer items for every member on calibration; a member at floor on them is not seated in a function that judges (charter §6; G11) |
| Agreement among seats served by one model is read as independent agreement | internal | members from at least three providers (charter §5.2); the error correlation between members is reported (charter §6); a pilot served by one model says so among its limits (G11) |

## 8. Cost model

Number of task executions on held-out: `T × R × K`, with T tasks, R runs and K arms. Each
costs at most the per-task budget b. Calibration adds a share c, typically 0.2–0.4.

`spend ≤ T × R × K × b × (1 + c)`

| Experiment | K on held-out | Executions at T = 230, R = 2 |
|---|---|---|
| E1 | 2 (B, C) | 920 |
| E2 | 3 (B, C, D) | 1,380 |
| E3 | 6 (B, C, D and three nulls) | 2,760 |

At 1,380 executions, a per-task budget of 0.02 currency units caps E2 at about 28, a budget
of 0.10 at about 138, and a budget of 0.50 at about 690, before calibration. These are
upper bounds from the formula, not price quotes: actual prices are frozen in each prereg.

Three levers reduce the cost, and each is the maintainer's choice in `PREREG-E1`:

- **Members.** Mid-tier and open-weight members cost a fraction of frontier ones, and a
  lower single-member baseline leaves more room for coordination to help [Kim2025a].
- **Local members.** Models that fit the notebook cost nothing per call. They are slower,
  one runs at a time, and the budget unit becomes tokens (§2).
- **Sample.** A larger minimum effect needs fewer tasks. It is a charter value (§10) and
  cannot change while a prereg is open.

## 9. Reporting

Every report (`reports/REPORT-E<n>.md`) contains: the prereg hash; one table with S(X) per
arm, each difference with its interval, and the decision by the rule; spend per arm in
currency and tokens; per-family results; the deviations section, even if empty; and the
list of every run, including failed and interrupted ones. Negative and null results are
reported in the same form as positive ones (R7). Verification is reported as what the tests
can tell apart, not as a count of passed tests: the mutants each test file rejects, those
that survive, and why (C5, C16).

**State of the four systems.** By the maintainer's instruction of 2026-11-29
([founding note](../founding-note.md), additions), the report of every development, pilots
included, also says whether the state of four systems is better or worse than at the
development before, in structure and in functioning: the laboratory as a whole; the network
of seats (the "brain system" of the note); the rule module (its "genetic-epigenetic
system"); the model by which the rules change (its "evolutionary model"). The indicators and
the rule that turns them into "positive", "negative", "mixed" or "unchanged" are fixed
before the run, and the values are computed from the records. A reading that differs from
the computed word is given beside it and marked as a reading. The first use is
[`PILOT-P1-PLAN.md`](../../reports/PILOT-P1-PLAN.md) §14 and
[`REPORT-P1.md`](../../reports/REPORT-P1.md) §6. Such an evaluation describes two points in
time. It is not evidence for a hypothesis and admits nothing (R2, R18). An indicator on
quotations counts every kind of quotation, and an indicator on builds counts a module only
when no test is left failing and unsettled (C21).

An indicator whose measure was not produced is "not assessable". It is reported with what
was missing, never as zero, and it counts neither as an improvement nor as a worsening; a
cell with no assessable directed indicator reads "not assessable". A safeguard is counted
as declared, as exercised and as derogated, and only the count of those exercised has a
direction. Every evaluation names its term of comparison, and keeps a result that is
insufficient apart from one that is measured as worse than that term (G3).

**Constant policies.** Where a result is a count of correct decisions against a key, such
as adopt or keep, the report gives beside it the score of each constant policy on the same
items. A procedure that does no better than "always keep" has shown nothing on those
items, whatever its count (G10; [GenAILabGPT2026]).
