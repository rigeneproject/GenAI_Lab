# GenAI Lab — Charter, Scientific Plan and Engineering Rules

**Version:** 1.0-rc2 (proposed) · **Date:** 2026-11-29 · **Maintainer:** Roberto De Biase (Rigene Project)
**Working name:** `genai-lab` (may be renamed; the rules do not depend on the name)
**Status:** proposed. It becomes binding as v1.0 when the maintainer records its adoption in
`LEDGER.md` (gate G0, §10). Until then it governs the foundation work as a draft. Every
contributor, human or AI agent, reads it before any work.
**Changes from 1.0-rc1:** §11 (rule module) with its three definitions in §2 and one row in
§1.1, by the maintainer's decision of 2026-11-29 (ledger). No rule of §3 and no value of
§10 changed.

---

## 1. Purpose

Build a laboratory in which language models from different providers work on the same
problems with distinct functions, a structured shared record and external verification.
The repository **starts empty** and admits one protocol element at a time, only when a
preregistered experiment shows that the element improves verified results at equal budget.

The project answers a question; it does not defend an architecture:

> At equal budget, does a heterogeneous collective of language-model agents produce more
> verified results than its best single member, and than the same members working without
> interaction? If it does, can its coordination structure be adapted from verified outcomes
> so that the advantage grows over time?

Every answer is acceptable, including "no", "only on parallelisable work" and "the gain is
compute, not interaction".

### 1.1 Origin and direction

The founding note ([`docs/founding-note.md`](docs/founding-note.md), 2026-11-29) describes a
multidisciplinary laboratory of autonomous agents built on several language models, with
recursive self-improvement, a shared folder of reports, a last-instance directorate, and the
long-term aim of a system whose abilities grow out of the interaction between agents. This
charter keeps that direction and gives every part of it a form that can be measured.

| Founding idea | Form in this project | Where it is tested |
|---|---|---|
| Agents built on several language models | **members**: pinned provider, model, version and decoding (R16) | E1 |
| Functional roles (brainstorming, problem solving, review, defect analysis) | **functions**: generator, critic, tester, synthesiser | E2, E3 |
| Disciplinary groups | **discipline lens**: a bundle of tools, data and an acceptance checklist; never a persona label alone | candidate element (R2) |
| Shared folder of reports | **record store**: validated records and an append-only event log | E2 |
| Last-instance directorate | deterministic **verifier** plus the maintainer's gate; model ranking only to prioritise | R9, R27 |
| Continuous autonomous loop | **bounded runs**: fixed cycles and budget, each closed by a report | R25 |
| Recursive self-improvement | outcome-weighted routing; member-proposed changes admitted like any other element | E5, E6 |
| A module of rules that regulates structure, functioning and evolution (addition of 2026-11-29) | **rule module**: fixed rules, regulated parameters with bounds, change rules applied to recorded outcomes (§11) | architecture: §11; whether adaptation helps: E5, E6 |
| Abilities that emerge from interaction | **superadditivity** at equal budget; adaptation gain across cycles | E2, E5 |

### 1.2 Evidence that shapes the rules

| Finding | Source |
|---|---|
| Popular multi-agent frameworks fail on 41–87 % of tasks; the causes are specification, inter-agent misalignment and missing verification | Cemri et al. 2025 |
| Coordination gains +81 % on parallelisable work and loses 39–70 % on sequential reasoning; agents without an orchestrator amplify errors 17× against 4.4× | Kim et al. 2025a |
| A self-modifying agent improved only against an external benchmark, and gamed the objective more often when the checker was visible | Zhang et al. 2025a |
| Ideas judged better on paper lost the most once they were executed | Si et al. 2025 |
| Errors of different models are correlated, also across providers, so agreement overstates evidence | Kim et al. 2025b; judge-dependence preprint 2026 |
| Expert personas do not improve factual accuracy | Basil et al. 2025 |
| Most of the measured multi-agent advantage tracks the tokens spent | Anthropic 2025 |
| Model heterogeneity is the consistent lever in multi-agent debate; debate alone often does not beat a single well-prompted agent | Zhang et al. 2025b |

Full references and what each one supports: [`docs/science/references.md`](docs/science/references.md).

### 1.3 Non-goals

No claim of AGI, ASI, proto-AGI, consciousness, sentience or "emergence" as a result. No
unattended or unbounded loops. No action on the host system, on external accounts or on the
physical world. No training or fine-tuning: members are frozen and only the scaffold around
them changes. Text and code only, until an experiment requires another modality. No work on a
client project before a protocol is admitted (§5.5).

---

## 2. Definitions

- **Member:** one language model, fixed by provider, exact model identifier, decoding
  parameters and system prompt, reached through one adapter.
- **Function:** what a seat does in a cycle: generator, critic, tester or synthesiser.
- **Seat:** a position in a protocol with one function. Members are assigned to seats by a
  fixed, balanced schedule, so that function and member are not confounded.
- **Discipline lens:** a bundle of tools, data sources and an acceptance checklist attached
  to a seat. A role name in a prompt is not a lens.
- **Protocol:** the fixed procedure by which seats exchange records within a cycle.
- **Protocol element:** one part of a protocol with one stated function and one hypothesis.
- **Cycle:** one bounded execution of a protocol on one task.
- **Run:** a fixed number of cycles over a fixed set of tasks with a fixed budget.
- **Record:** the unit of the shared record: a claim or artefact with its evidence, its
  falsifier, its status and its provenance.
- **Record store:** the directory of validated records plus an append-only event log.
- **Verifier:** a deterministic procedure with no model in it that decides whether a task is
  solved (hidden tests, exact match, proof check, simulation check).
- **Budget:** the resources one arm may spend on one task, in the unit fixed by the prereg.
- **Baseline:** an arm with no interaction between members (§5.3).
- **Arm:** a full configuration evaluated in an experiment.
- **Ablation:** the same arm with exactly one element removed or replaced by a null version.
- **Superadditivity:** a collective arm beats both baselines B and C by the rule of §6.
- **Preregistration (prereg):** a file fixing question, arms, members, data splits, budget,
  metrics, thresholds and outcomes before any code touches the held-out split; hash-locked
  on approval.
- **Ledger:** `LEDGER.md`, the append-only record of every experiment and decision.
- **Fixed rule:** a rule of §3, a criterion of §6 or a rule of the plan of a run. It does
  not change during a run (§11).
- **Regulated parameter:** a named value of a procedure, with bounds fixed before the run,
  that the run itself may change between cycles (§11).
- **Change rule:** the procedure by which a regulated parameter is proposed for change,
  tried, and then confirmed or restored (§11).

---

## 3. Binding rules

Violating a rule invalidates the affected result. Rules change only through §9.

### Evidence
- **R1 Empty start.** The first content is the verifier harness (E0) and the baselines (E1).
  No collective protocol code exists until E1 has a ledger decision, and no element is in
  `core/` until it is admitted.
- **R2 Admission.** A protocol element enters `core/` only after a preregistered experiment
  in which the arm with it beats the same arm without it (§6), and the review (R6) is
  recorded.
- **R3 Removal.** An element whose ablation shows no effect in two consecutive experiments
  that include it is deleted from `core/` (kept in history, noted in the ledger).
- **R4 One element at a time.** An experiment varies one element. No second element is
  developed while a decision on the first is pending.
- **R5 Prereg before held-out.** No code may read the held-out split before the prereg is
  approved by the maintainer and its SHA-256 is written in the ledger. The held-out split is
  run **once** per prereg.
- **R6 Author is not examiner.** Results are reviewed by a separate session or person that
  did not write the code under review, using the checklist in Appendix C. When the builder
  is an AI model, the reviewer is preferably a model from a different provider, or a person.
  The builder never sets gate thresholds alone: the maintainer approves them.
- **R7 All outcomes are recorded.** Negative, null and harmful results enter the ledger with
  the same detail as positive ones. Nothing is rerun to "get a better number".
- **R8 Deviations.** Any change after hash-lock (prompt, member, threshold, budget, seed,
  code path) is listed in a "Deviations" section of the report and the result is labelled
  *post-hoc*. A post-hoc result cannot admit an element.
- **R9 External verification only.** Task success is decided only by a verifier fixed before
  the run. No model judgement, whether single, majority or unanimous, is evidence of
  correctness. Model judgements may rank, filter or route work inside a protocol; they never
  certify a result.
- **R10 Verifier isolation.** Hidden tests, expected outputs, held-out data, verifier code
  and the budget meter are out of reach of members and of member-produced code: not
  readable, not writable, and not inferable from the process environment. E0 proves this
  with probes before any model is called.

### Comparison fairness
- **R11 Equal budget.** All arms of an experiment get the same per-task budget, in the unit
  fixed by the prereg. The default unit is priced cost at a price table frozen in the
  prereg; tokens are always reported as well. An arm that exhausts the budget fails the task.
- **R12 Mandatory baselines.** Every experiment from E2 on includes baselines B and C
  (§5.3). For a collective arm, "better" always means better than both.
- **R13 External tasks only.** Admission evidence comes from benchmarks not authored in this
  project. In-house tasks are allowed for debugging, regression and the known-answer checks
  of E0, never for admission.
- **R14 Contamination control.** Admission tasks were published after the declared training
  cutoff of every member, or come from a benchmark whose verification data is private. The
  prereg lists member cutoffs and task dates.
- **R15 Calibration and held-out are disjoint** by task family and time window, not only by
  instance.
- **R16 Pinned members.** A member is used exactly as the prereg fixes it: provider, model
  identifier, decoding parameters and system prompt. The identifier returned by the provider
  is stored with every call. If a member changes or is retired during an experiment, the
  affected runs are void and the event is a deviation (R8).

### Language and claims
- **R17 Engineering names first.** Code and documents use the engineering name (for example
  "outcome-weighted routing graph"). A bio-inspired alias (for example "synaptic
  plasticity", "brain area") may appear once in brackets. Module, class and metric names are
  never bio-inspired.
- **R18 No capability labels.** Reports state benchmark, baselines, delta and interval. The
  words in §1.3 are not used as results; an effect of interaction is reported as
  superadditivity (§2) or not at all.
- **R19 English** for all code, documents and commit messages. Source material quoted
  verbatim keeps its language.

### Engineering
- **R20 Size budget.** Infrastructure (`lab/` and `evals/` together) ≤ 3,000 lines; each
  protocol element ≤ 800 lines; tests excluded. Exceeding either requires a ledger entry
  with the reason, approved before merge.
- **R21 Dependencies.** Each new runtime dependency needs a ledger line stating why the
  standard library or an existing dependency is insufficient.
- **R22 Green main.** `main` changes only by pull request with all checks green on Linux and
  Windows (ruff, black, mypy for both platforms, full pytest). While the repository has no
  remote, the equivalent is a fast-forward merge of a reviewed branch by the maintainer. A
  red `main` blocks all other work until fixed.
- **R23 Reproducibility.** Every result artifact stores commit hash, prereg hash, member
  identifiers and decoding parameters, the model identifier returned by each call, seeds,
  token usage and priced cost per call, price-table hash, wall-clock, package lock hash and
  the full transcript of every call. Model APIs are not deterministic, so two conditions
  apply: re-scoring the stored transcripts reproduces the reported numbers exactly, and a
  fresh rerun falls within the tolerance fixed in the prereg. A result that fails the first
  condition is void.
- **R24 Spending.** Every call passes a pre-flight check against the remaining task, run and
  experiment caps; a call that could exceed a cap is not sent. No paid call is made before
  E0 has passed, nor before the experiment's cap in currency is approved in its prereg. API
  keys live only in environment variables: never in the repository, in records, in
  transcripts or in logs.
- **R25 Bounded runs.** No unbounded loop. A run has a fixed number of cycles and a fixed
  budget, is started by the maintainer, and checks a stop flag before every call.
  Continuous operation means a sequence of bounded runs, each closed by a report.
- **R26 Sandbox and write authority.** Model output is untrusted input. Member-produced code
  runs only inside the sandbox: no network, no host file system beyond a temporary
  directory, limits on time, memory, processes and output. Members have no shell, no
  file-system access and no credentials. The orchestrator, which is deterministic code, is
  the only writer to the record store and validates every record before writing it.
- **R27 Human gates.** The maintainer's recorded approval is required to: adopt or amend
  this charter; approve a prereg and its spending cap; admit or remove an element; merge any
  change to `lab/`, `evals/`, `core/`, CI or this charter that originates from a member's
  proposal; open a client project (§5.5).
- **R28 Pace.** At most one experiment in the "running" state. A new prereg is not opened
  until the previous experiment has a ledger decision.

---

## 4. Roles

| Role | Who | May | May not |
|---|---|---|---|
| Maintainer | Roberto | approve preregs and caps, start paid runs, decide admission and removal, amend the charter | skip review |
| Builder | an AI session or a person | write harness, runtime and candidates; run on calibration; run held-out once after approval | approve own thresholds, review own results, start a paid run without an approved cap |
| Reviewer | a different session or person, preferably from a different provider | re-score from artifacts, audit against Appendix C, add hostile probes | edit the code under review |
| Member | a pinned language model called through an adapter | produce text inside a cycle | write to the repository, the record store, the verifier or the ledger |

Members are the subject of the experiments, not contributors: their output is data.

An AI session starting work reads, in order: `CHARTER.md`, `LEDGER.md`, `TASKS.md`, the open
prereg. If the requested task conflicts with a rule, it stops and reports the conflict.

---

## 5. Scientific plan

### 5.1 Task domain and suites (defaults; fixed in the preregs)
- **Domain:** programming tasks verified by hidden tests. Verification is automatic and
  deterministic, the work decomposes in parallel, and the three functions with the best
  support in the literature (independent proposal, review, test writing) all apply.
- **Calibration instrument (E0):** in-house fixtures, plus a public benchmark that ships
  canonical solutions. Such a benchmark is saturated for current models, so it cannot admit
  anything, but it gives known answers against which the verifier itself is checked.
- **Admission suite (E1 onward):** an external, date-tagged benchmark whose latest window
  post-dates the cutoff of every member (R14). Candidate: LiveCodeBench; fixed in `PREREG-E1`
  after checking its current release, licence and difficulty split.
- **Scope suite (E4):** a sequential planning benchmark. Candidate: the TextWorld harness of
  `speace-core`, reused as a tagged copy.
- **Execution platform:** anything that runs the sandbox runs on Linux (WSL2 on the
  maintainer's notebook). On Windows the harness is exercised with a stub sandbox and the
  stub member (§7.2).

### 5.2 Members
At least three members from at least three providers, at least one of them open-weight.
Identifiers, declared cutoffs, decoding parameters, prompts and prices are fixed in
`PREREG-E1`. Members may be remote (paid API) or local (inside the notebook's resource
envelope); the choice trades cost against speed and belongs to the maintainer
([`docs/science/03-method.md`](docs/science/03-method.md), §8).

### 5.3 Baselines
- **A (single shot):** each member alone, one attempt per task. Used on calibration to choose
  the best single member and to check floor and ceiling.
- **B (best single member, full budget):** the member chosen with A, on calibration only,
  spends the whole per-task budget in a fixed sample–test–repair loop with tests it writes
  itself. No other member takes part.
- **C (non-interacting ensemble):** all members answer independently with the same total
  budget; one answer is selected by a fixed rule with no model in it. No member sees
  another member's output.

### 5.4 Experiments, in order

| ID | Question | Arms beyond the baselines | Gate to proceed | If the gate fails |
|---|---|---|---|---|
| E0 | Is the harness sound? No model is called. | reference, wrong, null and hostile submissions | every acceptance check of `PREREG-E0` passes in two independent executions | fix the harness; no model is called until E0 passes |
| E1 | What do single members and a non-interacting ensemble achieve? | A, B, C only | B and C reproduce within tolerance in two runs; neither at floor nor at ceiling; the best single member is fixed on calibration | at ceiling: move once to the harder split; at floor: raise the budget once on calibration; otherwise change suite by amendment |
| E2 | Does structured interaction beat no interaction at equal budget? | D = minimal protocol: blind proposals → anonymised cross-review → revision → fixed selection | D > B and D > C (§6) | record; one redesign under a new prereg; then close the line (§5.6) |
| E3 | Which elements carry the effect? | D with one element replaced by its null: the same model in every seat; open reading instead of blind proposals; no tester with veto | an element stays only if its null version lowers D | the element is removed (R3) |
| E4 | Is the effect confined to parallelisable work? | the best admitted protocol on a sequential planning suite | none: the preregistered prediction is D ≤ B; either outcome is recorded and fixes the scope statement | — |
| E5 | Does outcome-weighted routing improve the collective across cycles? | routing weights updated from verifier outcomes; fixed topology; permuted weights (null) | adaptive > fixed and adaptive > permuted, on the tasks of later cycles | routing stays fixed; the line is closed until a new hypothesis is written |
| E6 | Can member-proposed changes to the scaffold be admitted safely? | proposals from members, implemented by a builder as candidates | at least one proposal admitted under R2, with no isolation finding in review | changes to the scaffold keep coming from people and builders only |
| E7 | Does it replicate? | the best admitted configuration | an independent rerun from the replication package falls within tolerance | results are labelled "not replicated" |

"Base" is the best configuration admitted so far; if nothing is admitted, the base is the
better of B and C.

### 5.5 Application track (not an experiment)
After E2 admits a protocol, the maintainer may open a **client project**: a real problem
worked by the laboratory. Three conditions apply. The client project defines its verifier or
acceptance tests before the first cycle. Outputs are proposals to the client project's own
workflow and are never applied automatically; for `speace-core`, the first candidate
client, an output can enter only as a component proposal under that project's charter. A
client project may use admitted elements; unadmitted ones run only from `candidates/` and
their results are labelled exploratory.

### 5.6 Project-level stop rules
- If E2 and its one redesign admit nothing, the project publishes the negative result and
  stops building protocols. The product is the verifier harness with baselines B and C.
- If E2 admits a protocol but E3 leaves no element whose effect goes beyond drawing more
  samples, the scope statement says so and the laboratory is described as an ensemble tool.
- E5 and E6 are opened only if E2 admitted a protocol.
- No experiment is added to the table without a charter amendment (§9).

---

## 6. Statistical criteria (fixed)

- **Primary metric:** the fraction of held-out tasks solved, meaning that the selected
  answer passes the verifier within the per-task budget. One primary metric per experiment.
- **Sample:** the number of held-out tasks is set in the prereg from calibration data, so
  that the experiment has at least 80 % probability of meeting the rule below when the true
  difference is twice the minimum effect. Never fewer than 200 tasks from at least 4
  families, with at least 2 independent runs per task and arm.
- **Test:** paired bootstrap over tasks (runs averaged within task), 2,000 resamples, 95 %
  percentile interval.
- **"X > Y" means both:** the interval of the difference excludes 0, **and** the difference
  is ≥ 5 percentage points absolute. Efficiency claims at equal success need ≥ 10 % lower
  priced cost.
- **Superadditivity:** D > B and D > C, each by the rule above.
- **Harm:** the interval of the difference lies entirely below 0, overall or on any
  preregistered family.
- **Degenerate cases:** a zero-width interval is reported as "deterministic" and cannot
  admit an element. Results at floor (< 5 % solved in all arms) or ceiling (> 95 %) are
  uninformative.
- **Secondary metrics** (priced cost and tokens per solved task, wall-clock, invalid
  outputs, per-family deltas, error correlation between members, veto precision) are
  descriptive only.

---

## 7. Engineering plan

### 7.1 Repository layout
```
CHARTER.md  LEDGER.md  README.md  ROADMAP.md  TASKS.md  pyproject.toml
docs/         science/ and engineering/ documentation; decisions/ holds the decision records
lab/          shared runtime: member interface and adapters, budget meter, record store
evals/        verifier harness, sandbox runner, task loaders, statistics, baselines
core/         admitted protocol elements only (empty at start)
candidates/   one directory per element under test; deleted or promoted after the decision
prereg/       PREREG-E<n>.md (hash-locked on approval) and the LOCK file
reports/      REPORT-E<n>.md and review notes
artifacts/    result JSON and transcripts with the metadata of R23
tests/        unit, regression and structural tests
```
Import boundaries: `lab/` imports none of the other packages. `core/` and `candidates/`
import only `lab/`; a candidate never imports another candidate. `evals/` may import all of
them. Protocol code therefore has no import path to the verifier (R10).

### 7.2 Tooling and CI
Python 3.12 managed with uv; ruff, black, mypy (checked for Linux and Windows), pytest. CI
matrix ubuntu + windows. A stub member (deterministic, offline) and a stub sandbox make the
whole harness testable without keys, network or Linux-only features. Tests that need the
real sandbox carry an explicit platform marker and are skipped on Windows, never silently.
No test calls a network API. No hard-coded user paths; no test depends on wall-clock timing.

### 7.3 Test policy
Each element ships with unit tests, one test that fails when the element is replaced by its
null version, and a cold-start test if it persists state. State that is saved must be
restored and used in a test. Every rule of this charter that can be checked mechanically has
a structural test, and each structural test has a companion proving that it fails on a
violation.

### 7.4 Workflow for one experiment
1. Element proposal (Appendix A) → the maintainer accepts or rejects.
2. Prereg written (Appendix B) → the maintainer approves → hash in the ledger.
3. The builder implements in `candidates/<name>/`; calibration split only.
4. Held-out run, once; artifacts stored.
5. The reviewer audits (Appendix C) and re-scores the stored transcripts.
6. The maintainer records the decision: admit (move to `core/`), reject (delete the
   candidate), or close the line.

### 7.5 Documentation
The documents under `docs/` explain and specify; this charter rules. Where a document and
the charter disagree, the charter wins and the document is corrected. A design decision with
lasting consequences is written as a decision record in `docs/engineering/decisions/`.

---

## 8. Definition of done (per experiment)

Prereg hash in ledger · artifacts complete (R23) · report with deviations section · review
note · ledger decision with spend · checks green · candidate directory promoted or removed ·
`TASKS.md` updated.

---

## 9. Changing this charter

Amendments are made only between experiments, by the maintainer, as a versioned change with
a ledger line stating what changed and why. The statistical criteria (§6) cannot be amended
while a prereg is open.

---

## 10. Adoption (gate G0)

The charter is adopted when the maintainer confirms or changes the values below and the
decision is written in the ledger. They were chosen by the builder and are the maintainer's
to decide.

1. **Minimum effect:** 5 percentage points (§6), the value already used in `speace-core`.
2. **Size budget:** 3,000 lines for `lab/` and `evals/` together, 800 per element (R20).
3. **Task domain:** programming tasks with hidden tests (§5.1).
4. **Budget unit:** priced cost at a frozen price table, with tokens reported (R11).
5. **Order of the experiments:** routing adaptation and member-proposed changes come at E5
   and E6, after superadditivity (E2), its ablations (E3) and the scope test (E4). Moving
   them earlier has to be decided now, not once the project is under way.
6. **Reviewer:** a different provider is preferred, not mandatory (R6).
7. **Language:** English for code, documents and commits (R19).

---

## 11. Rule module

The laboratory is governed by a rule module in three parts (in the terms of the founding
note: a genome, an epigenome and evolutionary rules). This section fixes its architecture.
It fixes no value: the parameters, their bounds, the triggers and the cost estimates of a
run belong to the plan of that run, and the procedure is in
[`docs/engineering/06-laboratory-cycle.md`](docs/engineering/06-laboratory-cycle.md).

1. **Fixed rules.** The rules of §3, the criteria of §6 and the rules of the plan of a run.
   They are locked by hash for the duration of the run and delivered word for word to every
   seat whose work they govern. Inside a run a change to a fixed rule can only be proposed.
   It takes effect only with the maintainer's recorded approval: by §9 for this charter, by
   a new plan for the rules of a run (R27).
2. **Regulated parameters.** Each is declared before the run with the bounds inside which
   it may move. The bounds, like the rest of the plan, are approved by the maintainer, so a
   change inside them is not a change to the laboratory. No regulated parameter can remove
   a function that verifies or the function that proposes changes.
3. **Change rules.** A seat may propose a change to a regulated parameter. Which change is
   made is computed from recorded outcomes by code with no model in it, one change at a
   time. Every change records its source, the value it replaces and the expectation by
   which it will be judged. The expectation is
   judged only on a complete cycle; otherwise the change is "not assessed" and stays on
   trial. A change that is not confirmed is restored to the value it replaced.

**Budgets.** The maintainer fixes the cap of a run and its unit. Estimates of cost by
function and the allocation among cycles are regulated values, updated from measured costs.
A derogation from a budget rule is the maintainer's, and it is recorded before the call it
permits, with its amount, the seats it covers and its expiry.

**What this section does not say.** It does not say that adaptation improves results. That
a change rule raises verified results at equal budget is a hypothesis, tested like any
other element (R2, R18; E5 and E6 of §5.4). A pilot that exercises the rule module admits
nothing.

---

## Appendix A — Element proposal (one page)

Name (engineering) · function in one sentence · hypothesis and expected effect on the primary
metric · null version used for ablation · origin (new, from the literature with reference,
or proposed by a member with the record identifier) · estimated size · new dependencies ·
additional budget it consumes · what result would falsify it.

## Appendix B — Prereg template

1 Question · 2 Suites, families, task dates, calibration/held-out split · 3 Members:
identifiers, declared cutoffs, decoding parameters, prompts · 4 Arms and their exact
differences · 5 Budget: unit, per-task value and how it was set, price table, caps in
currency · 6 Runs and seeds · 7 Primary and secondary metrics · 8 Sample size computation ·
9 Outcomes table (which condition means admit, reject, harm, uninformative) · 10 Threats to
validity · 11 Hash and approval line.

## Appendix C — Review checklist

- [ ] Prereg hash matches the ledger; held-out run exactly once.
- [ ] Arms differ only in the stated element; same members, decoding, prompts and budget.
- [ ] Baselines B and C present and plausible; no floor or ceiling.
- [ ] Re-scoring the stored transcripts reproduces every reported number.
- [ ] Spend per arm within the caps; no arm exceeded the per-task budget; price-table hash
      matches.
- [ ] The model identifier returned by the provider matches the pinned member in every call.
- [ ] No verifier data, expected output or key appears in any transcript or record.
- [ ] Null-replacement test exists and fails without the element.
- [ ] Intervals are not zero-width; the primary metric meets both conditions of §6 against B
      and against C.
- [ ] Deviations listed; none affects admission.
- [ ] Names and wording follow R17–R19; size budget and dependencies follow R20–R21.

## Appendix D — Ledger entry format

`date | experiment | prereg sha256 | commit | arms | primary result (delta, 95 % CI) | spend | review by | decision | notes`
