# ADR-0004 — Budget unit

**Status:** proposed; one of the values the maintainer confirms at gate G0 · **Date:** 2026-11-29

## Context
"Equal budget" (charter R11) needs a unit. Members differ in price by large factors, so the
unit decides what the comparison means. Equal tokens treats a token of a small model like a
token of a large one. Equal priced cost asks the practical question: what is the best use
of the same money?

## Decision
The default unit is **priced cost**: tokens multiplied by the list prices in a table frozen
and hashed in the prereg. Tokens are always reported beside it. Discounts for cached input
are ignored. When any member of an experiment is local, a call has no list price and the
unit for that experiment is **total tokens**
([`03-method.md`](../../science/03-method.md) §2).

## Consequences
- An arm built from inexpensive members may make many more calls than an arm built from one
  expensive member. This is intended: it is the trade the laboratory exists to evaluate.
- Results depend on the price table of the freeze date. A report states that date, and a
  conclusion about cost-effectiveness holds for those prices.
- Experiments with local members and experiments with remote members are not directly
  comparable, because their units differ.

## Alternatives considered
- **Tokens always.** Simple and price-independent, but it compares arms on a quantity nobody
  pays for.
- **Wall-clock time.** Depends on provider load and on the machine.
