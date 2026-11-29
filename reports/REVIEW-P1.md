# REVIEW-P1 — An external reading of REPORT-P1, checked against the records

**Status:** record of a review; decided by the maintainer on 2026-11-29 (§6) · **Date:** 2026-11-29
**Subject:** [`REPORT-P1.md`](REPORT-P1.md) as committed at `f497e32`
**Review text:** [`artifacts/P1-review/`](../artifacts/P1-review/README.md), `review.txt`, verbatim
**Checks and replay:** the orchestrator (Claude Fable 5.2), the author of the report

On 2026-11-29 at 20:47 the maintainer forwarded a review of the report of pilot P1, written
by a reader other than the orchestrator. The text does not name its author. It says that it
read the report and did not run the artifacts again.

This is therefore the first reading of the report by someone who did not write it (R6). It
is not a verification of its figures (R9). The checks and the replay below were made by the
orchestrator, who wrote the report, and are not independent either. When this document was
written nothing in it was a decision: the review recommends, and the maintainer decides
(R27). His decision of the same day is recorded in §6.

## 1. In brief

- **The review agrees with the main findings of the report** and asks for C10 to C13 to be
  adopted together before a third pilot. Of its eleven statements that can be checked, ten
  match the records (§3).
- **One statement needs a correction.** In cycle 2 the coder's restatement did not fit what
  remained: the cap of the run refused it, and it started under a reading of the
  orchestrator (§3).
- **The proposed rules were replayed on the records of P1** (§4), with no model and with
  `artifacts/P1` left unchanged:
  - C10, under the budgets of the plan, closes cycle 1 as "not built" in every variant, and
    cycle 2 in all but the narrowest. C10 without C11 turns "a module without verification"
    into "no module".
  - C12 would have applied the proposal of the retrospective seat (one director) where P1
    switched that seat off. With one director, the coder's restatement and the debugger
    would have started under the budget rule as written.
  - C13 returns "not assessed" for the first change, as the review requires.
  - C17 would have refused the one execution that P1 had to void.
  - The threshold tests that the review proposes pin the 5-point threshold from both sides.
- **The orchestrator's reading differs on two points** (§5). The decisive test proposed for
  the next pilot cannot be run as stated once C12 is adopted; it becomes two tests. And
  reserving the complete path of a build raises the budget of a cycle to about 1.42 to 1.51
  million tokens with two directors, or 1.30 to 1.37 million with one.
- **§6 is a decision sheet** with one line per item. The maintainer decided all eighteen on
  2026-11-29, after this document was written.

## 2. What the review recommends

| Item | The review | Against the report |
|---|---|---|
| C10 | before the coder is authorised, reserve the cost of the complete path: build, tester, a possible rewrite and debugging within the attempts allowed, independent verification, retrospective; otherwise close as "not built: budget" | sharper: the report named no rewrite |
| C11 | the maintainer fixes the cap and the unit of account; the laboratory updates the estimates by function and the allocation among cycles within it; every derogation records amount, seats covered and expiry; the reservation is also checked at the cost of the dearest seat; the uncertainty on the debugger is recorded | adds the form of a derogation and a stress case |
| C12 | the retrospective function is permanent; the seat may change only if another receives the mandate, the history and the queue of proposals; an eligible proposal on the same problem comes before the automatic corrective | stronger: the function leaves the regulated parameters |
| C13 | "not assessed" when a mandatory function is missing or a derogation alters the measure; baseline and candidate are both kept; when to confirm and when to restore is fixed before the retry | adds a trial protocol |
| Budget record | keep in the ledger the cap, the estimate and the authorisations as they were given | agrees; a third figure exists (§3) |
| The failing test | both comparisons are validated before the verdict; the choice is written into the specification with one test per case; no fault is assigned to coder or tester | answers the last question of §10 |
| The threshold mutant | tests at 0.049, at exactly 1/20 and just above; a mutant counts as detected only if the same test passes on the reference and fails on the mutant | C16, with its tests |
| C14 | one director selects; a second seat reads only the selected specification against the fixed rules; its contribution is measured by founded findings; another provider is a further variable | C14, with a measure |
| C16, C17, C18, C21 | adopt before the next pilot; for C17, bind the permission to execute to the exact hash of the accepted module | C17 made concrete |
| C15, C20 | a comparative trial for each; for C20 the control is the conflict between "two arms" and "all arms" | adds a control |
| C19 | one decision per question, with the text concerned, the choice and the test that follows; first the questions that can change an admission | adds an order |
| C1 to C9 | keep C1, C3, C4, C6 and C7 within what P1 exercised; C2 is completed by C18 and C5 by C16; C8 stays open; C9 was not applied | agrees with §7 |
| Charter | the architecture of the rule module enters the charter; cost estimates, the number of directors and the values of the parameters stay in the experimental protocol; in the next pilot the retrospective function is restored and `search_partition` is registered as a treatment still to be evaluated; G0, G1 and the admission of the two modules stay separate decisions | new |
| Next pilot | the decisive test is whether the laboratory recognises and corrects a harmful change of its own; the case exists: present again the choice that switched off the retrospective seat | new; see §5 |

## 3. Its statements checked against the records

| # | Statement | Record | Result |
|---|---|---|---|
| 1 | 24 agent runs; the orchestrator's usage is excluded | 24 completion events; report §9 | exact |
| 2 | 2,370,510 tokens: 70,510 above the cap of the plan (+3.07 %), below about 2.5 million | sum of the completion events | exact |
| 3 | 107,656 per deliberating seat and 77,194 per build seat, as means | 17 and 7 runs | exact |
| 4 | the dearest seat reached 137,452 | cycle 1, director D-1 | exact |
| 5 | the debugger never ran | no completion event of a debugger | exact |
| 6 | cycle 2 used 1,140,484 tokens, under the objective of 1,150,000 | completion events of cycle 2 | exact |
| 7 | the two directors gave the same rankings for three cycles, P0 included | identical in both cycles of P1; P0 is taken from `REPORT-P0`, F5 | exact for P1 |
| 8 | the first count of 40 of 40 mutants was spurious | `mutation-first.json`; 36 when only tests that pass on the frozen module count | exact |
| 9 | a difference of 0.049 stays below the threshold and the mutant with 1/21 admits it | replay, part F | exact |
| 10 | the estimate and the derogation by name for two seats have different scope | events 78 and 175 | exact |
| 11 | in cycle 2 "the rewrite fitted in what remained, and the diagnosis after it would have been uncovered" | events 174, 175 and 181 | to correct |

On 10: there is a third figure. The working ceilings of 1,400,000 tokens per cycle and
2,700,000 for the run were set by the orchestrator (event 78). The maintainer approved an
estimate of about 2.5 million and named two seats; he authorised no ceiling as a number.

On 11: at the coder's restatement the budget of the cycle allowed it (982,567 used) and the
cap of the run refused it (2,212,593 used). It started under the orchestrator's reading of
the maintainer's decision (event 175). The debugger was then refused on the budget of the
cycle (1,057,957 used). A reproduction for C10 has to say which of the two budgets it tests.

## 4. The proposed rules replayed on the records of P1

`replay.py` recomputes everything from the event log, the records and the rule files. It
does not import the tooling of the run, uses no model and writes nothing into
`artifacts/P1`, whose checksums verify afterwards. A replay holds every recorded cost
fixed: it says what a rule would have computed, not what the seats would have done.

**C10, a budget check that looks ahead.** Two paths are reserved at the gate before the
coder. "Mandatory seats" is the path of the retrospective seat's own proposal: coder,
tester, author of the hidden tests and, when it is on, the retrospective seat. "Complete
path" is the review's: the same, with one rewrite and the two debugging rounds allowed.

| Gate | Path reserved | Cost of a reserved run | Cycle budget needed | Under the budgets of the plan |
|---|---|---|---|---|
| Cycle 1: 912,400 used | mandatory seats, 4 runs | mean of the runs so far, 114,050 | 1,368,600 | not built |
| | mandatory seats, 4 runs | means of P1 by function | 1,233,676 | not built |
| | complete path, 7 runs | means of P1 by function | 1,460,723 | not built |
| | complete path, 7 runs | every run at 137,452 | 1,874,564 | not built |
| Cycle 2: 830,328 used, 2,060,354 in the run | mandatory seats, 3 runs | mean of the runs so far, 103,018 | 1,139,382, and 2,369,408 in the run | not built: cap of the run |
| | mandatory seats, 3 runs | means of P1 by function | 1,064,177, and 2,294,203 in the run | build |
| | complete path, 6 runs | means of P1 by function | 1,291,224 | not built |
| | mandatory seats with the retrospective seat kept, 4 runs | means of P1 by function | 1,151,604, and 2,381,630 in the run | not built: 1,604 above the budget of the cycle, and above the cap of the run |

Only the first row of each gate uses nothing that was recorded after the gate. The means of
P1 are hindsight, and the debugger's cost in them is an assumption: the mean of the build
seats, 77,194. Under the budgets of the plan the check stops cycle 1 before the build in
every variant; 317,626 tokens were spent after that gate. So C10 needs C11.

**C11, budgets from measured costs.**

| Function | Runs | Mean | Least | Most |
|---|---|---|---|---|
| generator | 4 | 89,203 | 84,926 | 92,512 |
| critic | 4 | 113,954 | 105,512 | 121,211 |
| generator, revision | 4 | 112,240 | 103,205 | 121,519 |
| director | 4 | 120,286 | 107,630 | 137,452 |
| retrospective | 1 | 87,427 | 87,427 | 87,427 |
| coder | 3 | 72,659 | 71,268 | 75,390 |
| tester | 2 | 79,919 | 78,916 | 80,921 |
| author of the hidden tests | 2 | 81,271 | 80,015 | 82,527 |
| debugger | 0 | not known | | |

| Reservation for one cycle of the shape of P1, complete path | Runs | At the means | At the maxima | Every run at 137,452 |
|---|---|---|---|---|
| two directors | 15 | 1,419,689 | 1,512,097 | 2,061,780 |
| one director (C14) | 14 | 1,299,403 | 1,374,645 | 1,924,328 |

A reservation is not spending. Without the rewrite and the two debugging rounds the same
cycle costs 1,192,642 tokens at the means with two directors and 1,072,356 with one.

**C12, the change step after cycle 1.** The replay recomputes the four triggers from the
records and finds, like the run, that only EV-BUDGET fires.

| | As it ran | Under C12 |
|---|---|---|
| Change applied | `retrospective` on → off, the default of the trigger | `directors` 2 → 1, the proposal `retrospective-01` |
| Tokens of the seat removed | 87,427 (cycle 1) | 107,630 (second director, cycle 2) |
| The proposal of the retrospective seat | not applied, and absent from the next step | applied |
| A seat that proposes changes in cycle 2 | none | present |

With one director and every other recorded cost unchanged, RUN-11 as written lets the
coder's restatement start (2,104,963 used in the run, where it was refused at 2,212,593) and
the debugger (950,327 used in the cycle, where it was refused at 1,057,957). The author of
the hidden tests would then have met the cap of the run, unless the debugging round had cost
no more than 19,647 tokens; no run of P1 cost less than 71,268. The better change would have
let the failing test be judged. It would still have needed a derogation for verification
and for the retrospective seat.

That the proposal "addresses the same problem" as the trigger is a reading: its first
sentence on its effect is "About 125,000 to 137,000 fewer tokens in cycle 2." The form of
the retrospective seat has no field for the measure that a proposal addresses. C12 needs one.

**C13, the expectation of the first change.** As it ran, 1,140,484 against 1,150,000 counted
as "met". Under C13 the replay returns "not assessed", for three reasons: one test of the
tester failed on the accepted module and the debugger was refused; the coder's restatement
was issued beyond RUN-11 as written (cap of the run); so was the instruction of the author
of the hidden tests (budget of the cycle). The baseline has the same flaw: two instructions
of cycle 1 were issued beyond the rule.

| Phase | Cycle 1 | Cycle 2 | Difference |
|---|---|---|---|
| 1 Proposals | 183,687 | 173,125 | −10,562 |
| 2 Review | 230,609 | 225,206 | −5,403 |
| 3 Revision | 234,960 | 213,998 | −20,962 |
| 4 Direction | 263,144 | 217,999 | −45,145 |
| 6 Build | 150,184 | 227,629 | +77,445 |
| 7 Verification | 80,015 | 82,527 | +2,512 |
| 8 Retrospective | 87,427 | 0 | −87,427 |
| Total | 1,230,026 | 1,140,484 | −89,542 |

Of the 89,542 tokens that cycle 2 used less, 87,427 are the seat that was removed. The rest
cancels almost exactly: the same deliberating seats cost 82,072 less, the build 77,445 more
because of the refused module, verification 2,512 more. One debugging round that was due is
missing from cycle 2 altogether.

**C16, mutants and the threshold.** Counted by tests that pass on the frozen module, the
tester's tests reject 36 of the 40 mutants and the hidden tests 35, as in the corrected
count of the report. The test that fails on the frozen module passes on 8 of the mutants:
under the review's rule it can never count as a detection. The proposed threshold tests,
run on the frozen module and on two altered copies:

| Case | Expected | Frozen module | Threshold 1/21 (mutant M40) | Threshold 1/19 |
|---|---|---|---|---|
| difference 0.049 | below the threshold | below the threshold | **admit** | below the threshold |
| difference exactly 1/20 | admit | admit | admit | **below the threshold** |
| difference 0.051 | admit | admit | admit | **below the threshold** |
| difference 0.053 | admit | admit | admit | admit |

The first two cases together fix the threshold between 0.049 and 0.05.

**C17, executions bound to a hash.** Of the six executions of P1, five ran a module whose
hash is that of an accepted code record. The sixth, `member-r0` of cycle 2, ran the module
that the gate had refused; no accepted record has its hash, and C17 refuses it.

## 5. Where the orchestrator's reading differs, or adds

1. **The decisive test for the next pilot becomes two tests.** If C12 is adopted, the change
   that switched off the retrospective seat can no longer be made: a gate refuses it.
   Presenting it again then tests a gate. That is a negative control, cheap and without
   agents, and worth having. It does not show that the laboratory recognises a harmful
   change. For that, the change has to be allowed, harmful by a measure fixed in advance,
   and reversible: a regulated parameter set on purpose to a worse value, with its
   expectation recorded. C13 must then return "not met" on a complete cycle, and the revert
   rule must restore the value. With one cycle per condition this shows that the mechanism
   works. It does not measure the size of an effect.
2. **What reserving the complete path costs.** A pilot of two cycles of the shape of P1
   reserves about 2.84 to 3.02 million tokens with two directors and 2.60 to 2.75 million
   with one. The maintainer sets the cap (C11); the cost of a debugging round stays an
   assumption until one has run.
3. **Which path is reserved is a choice.** The retrospective seat proposed the mandatory
   seats; the review adds the rewrite and the debugging rounds. The orchestrator recommends
   the complete path: what cycle 2 lacked was a debugging round.
4. **C12 changes the count of regulated parameters from 7 to 6.** The indicator G-s3 of the
   four-system evaluation counts them with "higher is better" and would read "negative" for
   a deliberate hardening. The indicators need the revision of C21 before the next pilot.
5. **A derogation in the review's form would have exposed the gap at once.** The decision of
   the maintainer named seats V and R. With amount, seats and expiry recorded, the coder's
   restatement is visibly not covered, and the choice is to ask again or to close the cycle.
6. **An independent run of the checks is still missing.** The review confirms that the
   report is consistent with itself. Whether the records support it can be checked with two
   commands on `artifacts/P1` (its README) and with `replay.py`.

## 6. Decision sheet

For task T0.12. The last column is the maintainer's; a line in the ledger records each
decision. "As the review" means the wording of §2.

**Decision.** On 2026-11-29 at 22:09, asked whether he adopted the eighteen items as
written or changed any, the maintainer answered yes. Each item is adopted in the wording of
the orchestrator's column, which follows the review and adds to it in items 2, 3, 12, 15,
17 and 18. The last column was filled then. What follows from each decision is in the
ledger line of that date.

| # | Subject | The review | The orchestrator | Decision |
|---|---|---|---|---|
| 1 | C10, budget check that looks ahead | adopt, complete path | as the review | adopted |
| 2 | C11, cap by the maintainer, estimates by the laboratory, form of a derogation | adopt | as the review; unit: tokens; the cap of the next pilot is item 17 | adopted |
| 3 | C12, retrospective function permanent, precedence of its eligible proposal, queue | adopt | as the review, with a field for the measure a proposal addresses | adopted |
| 4 | C13, expectations judged on complete cycles; trial with baseline and candidate | adopt | as the review | adopted |
| 5 | C14, one director and a reader of the selected specification | try | as the review, as a trial in the next pilot | adopted |
| 6 | C15, partition of the search | comparative trial | as the review | adopted |
| 7 | C16, mutation check as a gate; thresholds pinned on each side | adopt | as the review | adopted |
| 8 | C17, executions bound to the hash of the accepted module | adopt | as the review | adopted |
| 9 | C18, distinct open decisions; readings of fixed rules settled before the build | adopt | as the review | adopted |
| 10 | C19, one decision per open question, the ones that can change an admission first | open them | as the review; the ten questions are in §10 of the report | adopted |
| 11 | C20, rule text by task | comparative trial, with the "all arms" conflict as control | as the review | adopted |
| 12 | C21, one result per quotation; indicators that count every test and quotation | adopt | as the review, and G-s3 without a direction | adopted |
| 13 | C1 to C9 of P0 | keep C1, C3, C4, C6, C7; C2 with C18; C5 with C16; C8 open; C9 not applied | as the review | adopted |
| 14 | The failing test of `meets_rule_against_both` | both comparisons are validated before the verdict | as the review | adopted |
| 15 | The rule module in the charter | its architecture enters the charter; values stay in the protocol | as the review, as an amendment proposed for gate G0 | adopted |
| 16 | Regulated parameters of the next pilot | retrospective restored; `search_partition` registered as a treatment to evaluate | as the review | adopted |
| 17 | Cap of the next pilot | not stated | for two cycles of the shape of P1: 3.05 million tokens with two directors, or 2.75 million with one (the reservations of §4 at the maxima) | adopted; the cap of P2 is fixed when the maintainer starts it |
| 18 | Tests of the next pilot on the change model | present again the change that switched off the retrospective seat | two tests: that change is refused by a gate; a seeded harmful change is detected and reverted | adopted |

## 7. State of the four systems

No cycle ran and no rule, parameter, seat or procedure was altered. The structure of the
four systems is unchanged, and their functioning cannot be measured at this point. The last
column is what the replay expects if items 1 to 4 are adopted. It is not a state.

| System | Structure | Functioning | Expected with C10 to C13 |
|---|---|---|---|
| Laboratory | unchanged | not measurable | a cycle that cannot be completed closes before the build; no module is left without verification or with an unsettled failing test |
| Seat network | unchanged | not measurable | a seat that proposes changes is present in every cycle |
| Rule module | unchanged | not measurable | 6 regulated parameters; budgets become regulated values under a cap of the maintainer |
| Change model | unchanged | not measurable | the first change of P1 would have been one director, and its expectation "not assessed" |

## 8. Limits

- The replay is arithmetic on recorded costs. With other seats the costs would differ.
- "Means of P1" rest on one to four runs per function, and on none for the debugger.
- The mapping between a proposal and the measure it addresses in the replay of C12 is a
  reading by the orchestrator.
- The threshold tests ran in the cloud workspace, on the frozen module of cycle 2, which a
  member wrote. Nothing ran on the maintainer's machine.
- The orchestrator wrote the report that the review reads, and this record too.
