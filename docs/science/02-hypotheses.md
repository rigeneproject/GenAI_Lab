# Hypotheses

Status: specifying. Each hypothesis is tested by the experiment named beside it
([`CHARTER.md`](../../CHARTER.md) §5.4) with the criteria of §6. Notation: S(X) is the
fraction of held-out tasks solved by arm X; Δ(X, Y) = S(X) − S(Y); "X > Y" is the rule of
§6 (interval of the difference excludes 0 and difference ≥ 5 percentage points). The arms
A, B, C and D are defined in [`03-method.md`](03-method.md) §3.

## H1 — Superadditivity (E2)

**Statement.** At equal per-task budget, the minimal protocol D solves more held-out tasks
than the best single member using the full budget (B) and than the non-interacting ensemble
(C): D > B and D > C.

**Why it could be true.** Members err differently, so a defect that one member cannot see
in its own answer may be visible to another; tests written without seeing a solution probe
it from outside; a revision informed by a concrete failing input is better aimed than a
resample.

**Why it could be false.** Errors of strong models are correlated; the budget spent on
reading and reviewing is taken from fresh attempts; a wrong review can damage a correct
answer; the selection rule may already extract most of the benefit of diversity without any
interaction.

| D vs B | D vs C | Reading |
|---|---|---|
| D > B | D > C | superadditivity: interaction adds to what members and diversity give |
| D > B | not D > C | the gain comes from having several members, not from their interaction; the product is the ensemble |
| not D > B | D > C | interaction helps a weak ensemble but a single strong member is the better use of the budget |
| not D > B | not D > C | no evidence for the protocol |

Only the first row admits D. Every row is recorded.

## H2 — Element effects (E3)

Each sub-hypothesis replaces one element of D with its null version at equal budget.

- **H2a Heterogeneity.** D with the best single member in every seat (different sampling
  seeds) solves fewer tasks than D with different members. If it does not, the laboratory
  needs one model, not several.
- **H2b Independence.** D with open reading, where each proposal is written after reading
  the previous ones, solves fewer tasks than D with blind proposals. If it does not, the
  blind phase is removed.
- **H2c Test writing.** D without the tester phase, its budget given to additional
  proposals, solves fewer tasks than D. If it does not, the budget is better spent on
  proposals.

An element stays only if its null version lowers D by the rule of §6.

## H3 — Scope (E4)

**Statement.** On a sequential planning suite, the best admitted protocol does not beat the
best single member: not (D > B). The prediction follows from [Kim2025a]: when each step
depends on the previous one, the cost of coordination outweighs its benefit.

This experiment has no gate. If the prediction holds, the scope statement of the laboratory
says "parallelisable work". If D > B also holds here, the scope is wider than predicted and
the prediction is recorded as wrong.

## H4 — Adaptation (E5)

**Statement.** A protocol whose routing weights (which seat reviews which, and which
proposals are revised first) are updated from verifier outcomes solves more tasks in later
cycles than the same protocol with a fixed topology, and than the same protocol with the
learned weights randomly permuted.

The permuted arm is the null: it has the same distribution of weights without their
meaning. Adaptive > fixed alone could come from any change in topology; adaptive > permuted
shows that what was learned matters.

## H5 — Member-proposed changes (E6)

**Statement.** At least one change to the scaffold that was proposed by a member, implemented
by a builder as a candidate and evaluated under R2 with the verifier out of reach, is
admitted, and the review finds no isolation breach.

This is the measurable form of "recursive self-improvement": members propose, deterministic
checks decide, the maintainer merges (R27). Members never modify the laboratory themselves.

## What is deliberately not a hypothesis

| Phrase in the founding note | Why it is not tested as stated | What is tested instead |
|---|---|---|
| "abilities that emerge from the interactions" | no observation could contradict it | H1: superadditivity at equal budget |
| "a neuroplastic digital brain" | names an analogy, not a measurable property | H4: adaptation gain against a permuted null |
| "towards a potential AGI-ASI" | no accepted test; outside what this project can show (CHARTER.md §1.3) | nothing; reports state benchmark, baselines, delta and interval (R18) |
| "novel, unconventional ideas" | novelty judged by models is unreliable [Si2025] | verified results; novelty is assessed by people, in a client project (§5.5) |

## Candidate elements (not scheduled)

Each needs a proposal (CHARTER.md Appendix A) and an experiment added by amendment (§9).

- **Discipline lens:** a seat equipped with a retrieval corpus, domain tools and an
  acceptance checklist for one field. Hypothesis: on tasks of that field it solves more
  than the same seat without the bundle.
- **Ranking committee:** models rank proposals before execution to save budget. Hypothesis:
  equal success at ≥ 10 % lower priced cost. It prioritises; it never certifies (R9).
- **Failure memory:** a store of past verified failures shown to generators. Hypothesis:
  fewer repeated defects across cycles.
- **Literature-grounded critic:** a critic that must cite a retrieved source for each
  objection. Relevant only once a client project works on research questions.

Four more come from pilot P1 and the maintainer's decision of 2026-11-29. They are tried
in pilots first, which admit nothing; each still needs its proposal and its experiment.

- **Regulated parameters with change rules** (charter §11): the parameters of a procedure
  change between cycles by rule, from recorded outcomes. Hypothesis: more accepted builds
  per token than the same procedure with fixed parameters. Null version: the same number of
  changes, drawn at random inside the bounds.
- **Rule reader:** one director selects, and a second seat reads only the selected
  specification against the fixed rules. Hypothesis: it raises founded findings, each with
  a verified quotation, that change a specification, stop a wrong build or settle an open
  decision, where a second director added none in three cycles. First trial: pilot P2.
- **Partition of the search:** each generator searches one part of the planned work.
  Hypothesis: more distinct subjects among the proposals, with no fewer accepted builds. On
  trial since the last change step of pilot P1.
- **Rule text by task:** a deliberating seat receives every binding rule, and only the
  governing sections of the tasks in scope. Hypothesis: a lower cost per seat with no rule
  conflict missed. Control: the conflict between "two arms" and "all arms" that both
  directors found in pilot P1 must still be found.
