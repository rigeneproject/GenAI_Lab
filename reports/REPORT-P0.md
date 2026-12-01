# REPORT-P0 — Exploratory pilot of one cycle

**Status:** final · **Date:** 2026-11-29 · **Kind:** exploratory pilot, requested by the maintainer
**Plan:** [`PILOT-P0-PLAN.md`](PILOT-P0-PLAN.md), fixed before the run; its SHA-256
(`74124453…1ea63e9`) is the first event of the log
**Artifacts:** [`artifacts/P0/`](../artifacts/P0/README.md) · **Orchestrator:** Claude Fable 5.2, one cloud session

P0 admits nothing ([`CHARTER.md`](../CHARTER.md) R2, R13). Every number below comes from one
run of one cycle on one task and is an observation, not evidence for a hypothesis.

## 1. Result in brief

- **By the criteria fixed in the plan (§8), the architecture runs.** All eight phases
  completed; 14 of 14 drafts were valid at the first attempt; there was one intervention
  (the limit was two); a project was selected by the rule; no file was changed outside the
  place each seat was given.
- **What it built.** One module, `decision_rule.py` (58 lines), which passes the 74 tests of
  the tester seat and the 29 hidden tests. The single-agent reference (56 lines) passes the
  same tests. The two modules are not distinguished by this task.
- **What the green tests hide.** The module compares two *independent* success rates. The
  charter (§6) prescribes a *paired* bootstrap over tasks. Both generators, a critic, both
  revisions and both directors named the question; none of them had the charter text, and
  each treated the design as not yet decided. The cycle verified the module against its
  specification. Nobody verified the specification against the charter.
- **Cost.** 14 agent runs, 1,412,922 tokens, 63 minutes of wall-clock time.
- **Corrections.** Nine are proposed in §6. None has been applied (R27).

## 2. What ran

| Phase | Seats (model) | Output | Tokens | Seconds |
|---|---|---|---|---|
| 1 Blind proposals | G-S (Opus), G-H (Sonnet) | 4 proposals | 145,254 | 114 |
| 2 Anonymised review | C-S (Sonnet), C-H (Opus) | 8 reviews, 47 defects | 187,427 | 213 |
| 3 Revision | G-S, G-H (new agents, same models) | 2 proposals revised, 2 withdrawn | 172,639 | 132 |
| 4 Direction | D-1 (Fable), D-2 (Opus) | 2 rankings | 221,490 | 538 |
| 5 Selection, specification | orchestrator | P4 selected; `spec.md`, 76 lines | — | 1 |
| 6 Build | K (Sonnet), T (Opus) | module of 58 lines; 74 test cases | 139,519 | 104 |
| 6 Reference | B (Sonnet) | module of 56 lines | 67,601 | (in parallel) |
| 7 Verification | V (Fable) | 29 hidden tests | 323,408 | 2,461 |
| 8 Retrospective | R-S (Sonnet), R-H (Opus) | 6 proposals | 155,584 | 71 |

14 agent runs, 37 records, 118 events, from 12:27 to 13:31. The debugger seat X was never
invoked, because no test failed. Seconds are wall-clock, from the start mark of a phase to
its close. Phase 7 includes the correction described in §7; `metrics.json` gives 2,047 for
it, because it stops at the first end mark of the phase.

## 3. Observations

| # | Observation | Value |
|---|---|---|
| M1 | drafts valid at the first attempt | 14 of 14 |
| M2 | interventions not foreseen by the plan | 1 (§7) |
| M3 | defects raised in review | 47: 23 major, 24 minor, none blocking |
| M3 | defects with a concrete counterexample | 47 of 47 |
| M3 | defects accepted by the authors | 47 of 47; none rejected |
| M3 | proposals withdrawn by their authors | 2 of 4 |
| M4 | directors' first choice | P4 for both; no veto |
| M5 | tester's tests on the coder's module, first execution | 74 of 74; no debugging round |
| M5 | hidden tests, collective's module | 29 of 29 |
| M5 | hidden tests, single-agent reference | 29 of 29 |
| M5 | post-hoc: seeded wrong modules rejected, out of 21 | hidden tests 18; tester's tests 17 |
| M6 | files changed outside the place a seat was given | none found (scope in §7) |
| M7 | agent runs; tokens; agent-seconds | 14; 1,412,922; 3,613 |
| M8 | proposals of the retrospective | 6, on 3 subjects (§6) |

## 4. Findings

**F1. The seats shared one gap, and their agreement looked like confirmation.** The brief
quoted the statistical rule of the project but not its test. Both generators, working
blind, proposed an independent-samples interval, and both wrote in their falsifiers that
the project is not worth building if the experiments use a paired design (`proposal-01`,
`proposal-04`), which is what the charter prescribes. Critic C-S raised paired data as its
strongest objection to both proposals without having the charter (`review-01`,
`review-04`). The revisions answered the point only in their risks and falsifiers
(`revision-02`, `revision-03`). Both directors wrote, in the assumptions of their drafts,
that the choice between an independent and a paired design was still open
(`outputs/D-1.director.json`, `outputs/D-2.director.json`). The module was then built and
passed every test. Two proposals, two revisions and two rankings agree, and all of them
rest on the same omission in their input.

**F2. Two models with two lenses produced the same two ideas.** Each generator proposed a
decision rule on two success rates and a checker of claim–evidence–falsifier records. Both
restate a sentence of the brief: the statistical rule, and the records that state a claim,
its evidence and a falsifier. The lens changed the framing of a proposal and the kind of
risk it listed; it did not change what was proposed.

**F3. Review was the strongest phase, and the weakest part of its record.** Every one of
the 47 defects came with a counterexample. Review removed two proposals. Their authors
withdrew them: one because it fixed a record format that the charter has not fixed (R20,
R27), the other because it checked wording in place of the properties it was named after.
Review improved the survivor in ways a test can see: the tunable threshold `min_diff_pp`
was removed, the boolean result became a three-way verdict, examples with unequal group
sizes were added in both arm orders, and the order of validation was fixed. But the authors
accepted all 47 defects and rejected none, so the record cannot tell agreement from
compliance. And the strongest objection of a review had no identifier, so the format
required no response to it: the most consequential objection of the run (F1) was the one
nobody had to answer. The counts are also uniform: 5, 5, 5, 5 for one critic and 7, 7, 7, 6
for the other, which suggests that the number of defects reflects the reviewer more than
the proposal.

**F4. The lenses did produce different defects.** Both critics found the contradiction
between the falsifier and the constant z, the unspecified order of validation, the boundary
values that the formula does not guarantee, the tunable threshold, and the boolean result
that invites reading False as "equal". Only the S lens found that no example protected the
integer arithmetic, that all examples used equal group sizes, and the paired design. Only
the H lens found that citing R9 for a statistical verdict overstates it, that the rule's
ambiguous reading had been settled without saying so, and that a check of 200 cases "by
hand" is not a credible task for a person. A lens as a checklist changes what a seat looks
for. One run cannot say how much.

**F5. Direction had nothing to decide.** After the withdrawals, the directors chose between
two specifications of the same module. They agreed, for the same reason (tighter known
answers). Both recomputed the numeric examples by hand and said that this certifies
nothing. D-1 spent 514 seconds and 138,355 tokens on it. Phases 1 to 4 used 726,810 tokens,
51 % of the run; what they added to the two ideas of the brief is the refined specification
of F3, not a choice. The director group added cost and no decision that the reviews had not
already made. This run does not test it.

**F6. The build was at ceiling.** The specification gives every formula and 26 examples.
Coder and single-agent reference transcribed it into near-identical modules, the tester's
74 cases passed at the first execution, and the debugging loop never started. For the build
alone, coder and tester together used 139,519 tokens and delivered a module and a test
file; the reference used 67,601 and delivered a module that no test tells apart from the
first. The reference was given the finished specification, so this compares the build
only. A collective that chooses its own task chose one that leaves nothing to measure. This
is the ceiling effect the charter guards against with external tasks (R13) and the
floor-and-ceiling rule (§6).

**F7. Verification has teeth, but the plan did not ask for the proof.** Pass counts of
74/74 and 29/29 say nothing about whether the tests can tell a wrong module from a right
one. A mutation check, added after the fact, shows that they can: of 21 seeded wrong
versions the hidden tests reject 18 and the tester's tests 17. The three survivors of both
files are not observable defects (`project/mutation/result.json`). The tester's tests alone
miss one real defect, a missing exact 0.0 at k = 0, which the hidden tests catch by
checking every n up to 200.

**F8. A seat's report of its own tests is not evidence.** The reference seat B reported 26
tests "run as a throwaway script". Its run made three tool calls and left no test file and
no bytecode cache; the orchestrator cannot confirm that anything was run. Only executions
made by the orchestrator can count, as R9 already implies.

**F9. The orchestrator is a seat too, and it failed once.** The hidden tests were taken,
audited and run while V was still editing them (§7). The plan named no completion signal
and no time limit: V took 36 minutes and 323,408 tokens, 23 % of the run, for 29 tests.
Some runs, V's among them, were placed in the background by the agent tool although the
orchestrator had asked for the foreground; the log does not record which. Their completion
had to be inferred, and for V it was inferred wrongly, from the presence of its files.

**F10. A seat costs about 65,000 tokens before it does anything.** The cheapest run used
67,601 tokens (B: read one file, write two). Fourteen runs therefore carry about 0.9
million tokens of fixed start-up context, roughly two thirds of the total. In this
environment many small seats are the expensive way to work. With members reached through
an API, as the charter plans, a call carries only the prompt it is given.

**F11. The record format lacked what the cycle needed.** The pilot had to add four record
types that [`02-record-store.md`](../docs/engineering/02-record-store.md) does not have
(`ranking`, `specification`, `code`, `retrospective`) and to store a withdrawal with an
empty falsifier. The assumptions that every draft had to state were validated and then
left out of the records: they exist only in `outputs/`, where no later seat could read
them, and the directors' remark on the open design decision (F1) is one of them. V's
summary had no field for assumptions at all, so V wrote them inside its claim.

## 5. What worked

- **Only the orchestrator writes.** Seats wrote drafts; a strict validator turned them into
  records. No draft needed a second request, including the strict "bare JSON" rule.
- **Blind and anonymised phases.** Proposals were written without cross-reading, reviewed
  as P1–P4 in a seeded order by reviewers shown as A and B, and ranked without authorship.
  In phases 1 to 7 no prompt named a model or another seat; a seat's own identifier
  appeared only in its output path.
- **Stateless seats.** The revision was done by new agents that received their earlier
  records from the shared record. Nothing depended on an agent remembering.
- **The falsifier field.** It surfaced the decisive risk of the selected proposal in phase
  1, before any review. What was missing was someone able to check it (F1).
- **Hidden tests written blind and audited.** V wrote them after both modules were frozen,
  quoted the specification in every test, and listed eleven gaps of the specification
  where it wrote no test. The audit voided none.
- **The log.** 118 hash-chained events and 37 hashed records; the chain verifies, also from
  the copy under `artifacts/P0/`.

## 6. Corrections proposed

For the maintainer to accept, change or reject. Sources are the retrospective records
(`retrospective-01` to `-06`) and the orchestrator's findings above.

| # | Correction | Document | Source |
|---|---|---|---|
| C1 | A brief quotes verbatim every charter section it relies on; a summary never replaces the text | cycle protocol §8 | retrospective-01, -04; F1 |
| C2 | Every proposal, review, revision and ranking lists its `open_decisions`; before selection the maintainer marks each "settled by charter section N", "decided now" or "left open"; a cycle may end with no selection | cycle protocol §3; record store §2 | retrospective-04; F1 |
| C3 | The strongest objection is a defect with an identifier; each response is one of `changed_spec` (citing the changed sentence), `disclosed_only` or `rejected` (with a reason); directors see the counts | record store §2; cycle protocol §3 | retrospective-02, -05; F3 |
| C4 | A seat ends with a completion record naming the SHA-256 of each deliverable; the orchestrator takes only files with those hashes; every seat has a time and token limit fixed in the plan | architecture §5; cycle protocol §7 | retrospective-03, -06; F9 |
| C5 | Verification is reported as discrimination: a mutation check with mutants written before the hidden tests are seen; when both arms pass everything the outcome reads "not distinguished by this task" | method §7, §9 | retrospective-06; F6, F7 |
| C6 | A seat's statement that it ran tests is not evidence; a claim of a test result cites an execution record | record store §2 | retrospective-06; F8 |
| C7 | The record schema gains the types the cycle uses, keeps the assumptions of a draft in its record, and requires a falsifier only for the types where it means something | record store §2 | F11 |
| C8 | Proposals that address the same problem are merged before ranking, and the diversity of a proposal phase is measured (distinct problems per proposal) | cycle protocol §3; hypotheses, candidate elements | F2, F5 |
| C9 | The collective does not choose the task on which it is evaluated; in a client project the task comes from the maintainer | charter §5.5 (already implied by R13) | F6 |

C1 to C4 change the design of E2. C4 and C5 also bear on E0 and E1, where the completion
signal, the limits and the mutation check can be built into the harness from the start.

One retrospective statement is wrong and is recorded as such: `retrospective-03` says that
execution records carry no file hash. They do (`module_sha256`, `tests_sha256`); the digest
given to the seat did not show them. A seat reasons from its view, not from the record,
which is F1 again at a smaller scale.

## 7. Deviations and limits

- **Intervention (M2).** The orchestrator took V's hidden tests when both deliverables
  existed, before V had reported completion. V then added three assertions. The first file
  (`a106af5c…`) had been audited and run on both modules (`execution-02`, `-03`). The final
  file (`c5c73f46…`) was then compared with it, audited, and run (`execution-05`, `-06`):
  29 of 29 on both modules in both cases. The final file is the file of record; the first
  is kept as `test_hidden_as_first_taken.py`.
- **Post-hoc analysis.** The mutation check was not in the plan. It is descriptive and
  changed no outcome.
- **Containment (M6) was checked where it could be.** After every phase, three directories
  of the cloud workspace (the run directory, the copy of the repository, the scratch
  directory) were compared with a listing taken before it: path, modification time and size
  of every file, bytecode caches excluded. Nothing outside the allowed places changed.
  Nothing else in the workspace was watched. The repository on the maintainer's machine was
  compared with the manifest of the delivery before this report was written: 37 of 37 files
  unchanged. What a seat read cannot be observed. Each agent's reply also came back through
  the hand-back call of the agent tool, which the seat rules did not list.
- **Members are not pinned.** The agent tool names a model by an alias (`opus`, `sonnet`,
  `fable`) and does not expose its version, so the members of this run are not fixed as R16
  requires and the run cannot be repeated on the same versions with certainty. The agents'
  own transcripts are not available: the record holds what each seat was given and what it
  delivered.
- **Tokens** are those reported by the agent tool for each run. They include the agent's
  start-up context (F10). The orchestrator's own usage is not counted: the session does not
  expose it.
- **No sandbox.** Member-written code ran in a disposable cloud workspace with a minimal
  environment and a time limit, not in the sandbox of E0, which does not exist yet.
- **Not an independent review.** The orchestrator designed the pilot, ran it and wrote this
  report, and it is a model of the same provider as every member. Under R6 this report
  should be read by a separate reviewer, preferably of another provider, before any of its
  corrections is adopted.

## 8. What P0 says about the founding note

Discipline lenses and a director group are candidate elements that the roadmap lists as not
scheduled. P0 used them because the maintainer's request named them; what it shows about
them is an anecdote.

| Element of the note | What the run shows |
|---|---|
| Groups by discipline and by function | functions and blind phases work mechanically; lenses change what critics find (F4), not what generators propose (F2) |
| Reports in a shared folder that every agent reads | works when the "folder" is a validated record and each seat gets a view; what a view omits, no seat can recover (F1) |
| Director group of last instance | agreed, and added nothing that review had not decided (F5); the final filter that mattered was the one missing: a check against the charter by someone who has it |
| Coder, debugger and tester as separate agents | coder and tester worked blind and agreed at the first run; the debugger was not needed; the task was too easy to say more (F6) |
| Recursive self-improvement | the retrospective produced six concrete, testable changes, three of them from each lens, mostly formalising what the orchestrator had already noted |
| Abilities that emerge from interaction | not observable in this run: the collective and the single agent produced the same module |

**Not covered: the rule module.** The maintainer's working note, as saved on 2026-11-29
while the run was in progress (`Laboratorio digitale.txt`, beside the repository), contains
a paragraph that is not in [`docs/founding-note.md`](../docs/founding-note.md) and was not
part of the plan: the laboratory is to be governed by a rule module organised like a genome
and an epigenome, which regulates its structure, functioning and evolution, together with a
module of evolutionary rules for its improvement goals. P0 tested nothing of this. Three of
its observations bear on it. The rules that deterministic code enforced held in every phase
(M1, M6). The rule that existed only as text in the charter and was not passed to the seats
did not act (F1). The changes the laboratory proposed to itself were recorded and applied
by nobody (§6), which is what R27 requires. In the terms of the charter, the fixed rules
are the charter itself, the part regulated from verified outcomes is the routing of E5, and
the evolutionary rules are the member-proposed changes of E6. Whether to state them as one
rule module is for the maintainer to decide.
