# Roadmap

The order of the work, the gates between phases, and what the maintainer provides at each
gate. Questions, arms and criteria of the experiments are in
[`CHARTER.md`](CHARTER.md) §5.4 and are not repeated here. There are no dates: the pace is
set by gates, one experiment at a time (R28). Tasks are detailed in [`TASKS.md`](TASKS.md)
for the open phase and the next one only.

## Overview

```mermaid
flowchart TD
    P0[Phase 0 · Foundation] --> G0{G0 · charter adopted}
    G0 --> G1{G1 · PREREG-E0 approved}
    G1 --> P1[Phase 1 · E0 harness soundness]
    P1 --> G2{G2 · E0 passed}
    G2 --> P2[Phase 2 · E1 baselines · first spend]
    P2 --> G3{G3 · baselines informative}
    G3 --> P3[Phase 3 · E2 superadditivity]
    P3 --> G4{G4 · protocol admitted?}
    G4 -- yes --> P4[Phase 4 · E3 element effects]
    G4 -- no, after one redesign --> N[Negative result published · product: harness and baselines]
    P4 --> P5[Phase 5 · E4 scope]
    P5 --> P6[Phase 6 · E5 adaptation]
    P6 --> P7[Phase 7 · E6 member-proposed changes]
    P7 --> P8[Phase 8 · E7 replication]
    G4 -- yes --> APP[Application track · client projects]
```

## Phases

| Phase | Goal | Delivers | The maintainer provides | Exit | Cost |
|---|---|---|---|---|---|
| 0 Foundation | rules, documents and checks in place | charter, documentation, roadmap, task register, structural tests, `PREREG-E0` proposed | adoption of the charter with the values of its §10; approval of `PREREG-E0` | G0, G1 | none |
| 1 E0 | a harness proven sound | sandbox, verifier, budget meter, statistics, `REPORT-E0` | WSL2; a reviewer session | G2: every acceptance check passes | none |
| 2 E1 | baselines measured; suite, members and budget fixed | member adapters, baselines A, B and C, `PREREG-E1`, `REPORT-E1` | choice of members and suite; keys or local models; cap in currency | G3: baselines reproducible, neither at floor nor at ceiling | first spend |
| 3 E2 | an answer on superadditivity | record store, protocol D, `REPORT-E2` | approval and cap; the admission decision | G4 | full |
| 4 E3 | the elements that matter | null versions, `REPORT-E3` | approval and cap; a decision per element | ledger decisions | full, the largest |
| 5 E4 | the scope statement | adapter to a sequential suite, `REPORT-E4` | approval and cap | scope statement in the README | full |
| 6 E5 | an answer on adaptation | routing with its update rule, `REPORT-E5` | approval and cap | ledger decision | full |
| 7 E6 | an answer on member-proposed changes | proposal cycle, `REPORT-E6` | approval and cap; every merge | ledger decision | low, then full per proposal |
| 8 E7 | replication | replication package, `REPORT-E7` | an independent rerun | "replicated" or "not replicated" | full |
| Application | the laboratory used on a real problem | a client project with its own verifier | the choice of the project | per project | per project |

Phases 4 to 8 and the application track open only if E2 admits a protocol
(charter §5.6). Cost classes are explained in
[`docs/science/04-experiment-plan.md`](docs/science/04-experiment-plan.md).

Pilot P0 (2026-11-29) ran outside this sequence, at the maintainer's request: one
exploratory cycle with agents of a single provider, before the harness exists. It admits
nothing and replaces no gate. Its report proposes corrections to the documents:
[`reports/REPORT-P0.md`](reports/REPORT-P0.md).

Pilot P1 (2026-11-29) also ran outside this sequence, at the maintainer's request: two
cycles under a rule module (fixed rules, regulated parameters, change rules), with the
corrections of P0 that could be applied without the harness. It admits nothing and replaces
no gate. Its report proposes twelve more corrections and lists the questions that its two
builds found open in the charter, the method and `PREREG-E0`:
[`reports/REPORT-P1.md`](reports/REPORT-P1.md).

On 2026-11-29 the maintainer decided on the corrections of both pilots
([`reports/REVIEW-P1.md`](reports/REVIEW-P1.md) §6; ledger). The documents carry them, the
procedure of the pilots is now a document of its own
([`docs/engineering/06-laboratory-cycle.md`](docs/engineering/06-laboratory-cycle.md)), and
a third pilot is planned and not started:
[`reports/PILOT-P2-PLAN.md`](reports/PILOT-P2-PLAN.md).

On 2026-11-30, also outside this sequence, the orchestrator read the parallel laboratory
GenAI Lab_GPT and checked the review of this repository that its builder wrote
([`reports/REVIEW-GPT-LAB.md`](reports/REVIEW-GPT-LAB.md)). On the maintainer's instruction
its items were carried into the documents and the structural tests. No phase, gate or
experiment changed, and the code that three of the items describe is written by the tasks
of E1, E2 and of the tooling of P2, not before (R1).

## Decisions the maintainer makes

| When | Decision | Where it is recorded |
|---|---|---|
| G0 | the seven values of charter §10; merge of the foundation branch | ledger |
| G1 | `PREREG-E0` with its seven open points | `prereg/LOCK`, ledger |
| After pilot P0 | accept, change or reject each correction C1–C9 of `REPORT-P0` (decided on 2026-11-29) | ledger |
| After pilot P1 | accept, change or reject each correction C10–C21 of `REPORT-P1` and say whether the rule module enters the charter (decided on 2026-11-29: decision sheet of [`reports/REVIEW-P1.md`](reports/REVIEW-P1.md) §6) | ledger |
| Before pilot P2 | start it and fix its cap ([`reports/PILOT-P2-PLAN.md`](reports/PILOT-P2-PLAN.md) §7, §15) | ledger |
| After the review of the parallel laboratory | change or reject any of the items G1–G12 of [`reports/REVIEW-GPT-LAB.md`](reports/REVIEW-GPT-LAB.md) §6 (their integration was instructed on 2026-11-30; the wording of each stays his to change) | ledger |
| Before T1.5 and T1.6 close | answer questions Q1 to Q10 and Q12 ([`docs/science/05-open-questions.md`](docs/science/05-open-questions.md)) | that file, ledger, and the text concerned |
| Any time | a remote repository with the CI workflow installed from its template, so that R22 runs through pull requests | ledger |
| Before phase 2 | members: which providers and models, remote or local | `PREREG-E1` |
| Before phase 2 | the admission suite | `PREREG-E1` |
| Before every paid run | the cap in currency | the prereg of that experiment |
| After every experiment | admit, reject or close the line | ledger |
| After E2 | whether to open a client project, and which | ledger |

## Risks to the roadmap

1. **Too few tasks after the latest cutoff.** Recent members leave a short window of
   uncontaminated tasks (R14). Handled by the choice of members in `PREREG-E1`.
2. **Baselines at ceiling.** Strong members on tasks that are too easy leave nothing to
   measure. Handled by the difficulty split and, again, by the choice of members.
3. **Cost of E3.** Six arms on the full sample. The prereg may test the elements in
   sequence and stop at the cap.
4. **Sandbox on WSL2.** If no mechanism passes the probes, phase 1 does not close and no
   model is ever called. This is the intended behaviour.
5. **One maintainer, two projects.** This project and `speace-core` share one maintainer
   and one notebook. The roadmap assumes that their experiments alternate and do not run at
   the same time.

## Not on the roadmap

Discipline lenses, a ranking committee, failure memory, a literature-grounded critic,
modalities other than text and code, and any client project before E2. Each is a candidate
that needs a proposal and a charter amendment
([`docs/science/02-hypotheses.md`](docs/science/02-hypotheses.md), last section).
