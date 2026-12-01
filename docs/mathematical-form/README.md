# The laboratory in mathematical form

Rigene Project. The package [`genai_lab/`](../../genai_lab/) develops the **GenAI Lab** in the form described by
*Version 1 (Fable)* of the document "Architettura matematica del GenAI Lab" (mathematical
architecture of the GenAI Lab): the multi-LLM laboratory, its neuroplastic digital brain,
the genome-epigenome module and the evolutionary model are not built with real agents, but
translated into **a stochastic dynamical system on three time scales, with an objective and
constraints**.

In this form no language model runs and nothing is spent: every statement of the
specification becomes a condition ("if… then…"), and what is computed is the behaviour of
the architecture, not the yield of a real laboratory.

> **Declared limit.** Every parameter is an assumption until somebody measures it.
> Comparisons and conditions count, levels do not. Nothing here is evidence about real agents.

## Content

| Path | Content |
|---|---|
| [`docs/SPEC.md`](../SPEC.md) | The mathematical specification: state, equation, cycle operator, theorems, tests T1–T9, self-evolution, apparatuses |
| [`docs/HISTORY.md`](../HISTORY.md) | The seven successive formulas (runs M0–M7) with their outcomes, and what each one taught |
| [`ROADMAP.md`](ROADMAP.md) | The development rules and the next steps |
| [`genai_lab/theory.py`](../../genai_lab/theory.py) | The closed forms (heterogeneity, error threshold, superadditivity, composition, drift…) |
| [`genai_lab/operators.py`](../../genai_lab/operators.py) | The terms of the cycle operator: selection (b), plasticity (c), regulation (d), gate (e) |
| [`genai_lab/evolution.py`](../../genai_lab/evolution.py) | The self-evolution of the formula: criterion Ψ, replicator-mutator, Price equation, one-fifth rule |
| [`genai_lab/apparatus.py`](../../genai_lab/apparatus.py) | The first apparatus in closed form: which observation is worth its cost |
| [`genai_lab/composition.py`](../../genai_lab/composition.py) | The first executable kernel: Monte Carlo check of the composition closure |
| [`tests/`](../../tests/) | Every worked example of the document, recomputed from the formulas |

## Usage

Only Python ≥ 3.10 is needed; there are no runtime dependencies.

```
python -m pip install pytest
python -m pytest
```

```python
from genai_lab import theory, apparatus

theory.composition(q=0.6, m=4, n=6)          # 13 % the single member, 57 % the ensemble, 98 % the collective
theory.review_superadditivity(0.2, 0.5, k=6, r=1, d0g=0.49, h=0.1)   # +9.2 points
apparatus.compare(apparatus.Parameters(), budget=16)   # fixed against chosen measurements
```

## State of the four systems

The term of comparison is the source document; for now the repository fixes its form and
recomputes its numbers, without adding new results.

| System | Structure | Functioning |
|---|---|---|
| Laboratory | positive: state, criterion and constraints are tested code | not assessable: no parameter is measured |
| Brain system | positive: plasticity rule (c) with a verified stationary point | not assessable here; negative in runs M0–M7 (the weights have no effect) |
| Genetic-epigenetic system | positive: projected regulation (d), criterion Ψ as a fixed core | not assessable here |
| Evolutionary model | positive: gate (e), exact Price equation, one-fifth rule | not assessable here; the prediction remains saturation, not unbounded growth |

## Provenance

The source document is `docs/Architettura matematica del GenAI Lab.txt`
and the runs M0–M8 (scripts, results, checksums) are under [`artifacts/`](../../artifacts/).
The package restarts from the mathematical form alone; porting the runs is the first item
of its [roadmap](ROADMAP.md). It stands outside the four packages of the charter's layout
and outside the sequence of gates: nothing here admits an element.
