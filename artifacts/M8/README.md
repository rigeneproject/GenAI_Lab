# M8 — Industry P–Q–B and Paradigm 6.0 in the mathematical mode

The maintainer asked that the laboratory, in its mathematical mode (version 1 of
`docs/Architettura matematica del GenAI Lab.txt`),
analyse and develop the industrial model "Industry P–Q–B" and "Paradigm 6.0" as described
in [`docs/industrypqb_paradigm6/`](../../docs/industrypqb_paradigm6/): the T002 framework
note, the T007 publication edition (read from its page images; the PDF has no text layer)
and the Manifesto v2.0. In that mode no agent runs: each claim is turned into a condition,
and the comparisons that the documents call for and do not contain are computed in a model.

Computed on 2026-12-01 after his request of 11:50. Task T0.34 of
[`TASKS.md`](../../TASKS.md). Outside the sequence of gates.

Nothing here is evidence for a hypothesis of this laboratory and nothing here admits an
element (charter R2). Nothing here is evidence about a real plant, a real quantum device or
a real biosensor either: the model is the builder's (R13), no model is called, nothing is
spent, and every number in the parameter tables is an assumption. What the run can show is
which statements of the documents hold for every value of the parameters, which hold in a
region, and which fail as written.

## Content

| Path | Content |
|---|---|
| [`pqb_p6_run.py`](pqb_p6_run.py) | five blocks, the twelve expectations written before the first run; standard library only |
| [`result.json`](result.json) | its output |
| [`SHA256SUMS`](SHA256SUMS) | checksums of the files above |

```
python -B artifacts/M8/pqb_p6_run.py
```

A few seconds. The output is the same, value for value, on Python 3.10.12 and 3.13.18.

## A. The four-way ablation of T002 §3

T002 asks whether the triad yields a net benefit over `P-only`, `P+Q` and `P+B` and says
that this is an empirical question. The block computes what the answer depends on.

A campaign draws candidate materials from a large pool. A candidate meets the target iff
its affinity (a, prior 0.30) and its kinetics at the specified flow (k, prior 0.60) both
hold. P has a free signal on a, wrong 25 % of the time. Q sells a second, independent
signal on a, wrong 10 % of the time, at 0.05 per candidate (a full trial costs 1). With B
a failing trial is flagged early and then costs 0.40, unless B misses it (10 %); B flags a
good candidate 5 % of the time; a flag can be confirmed by a reference assay (0.15) or
trusted. After a failure one rescue trial (lower flow and redesign: the "kinetic
hypothesis" of the document) succeeds with probability 0.80 iff a holds. P minimises the
expected cost per qualified material; the policy is exact.

| Base case, per qualified material | Cost | Physical trials | Trial time |
|---|---|---|---|
| `P-only` | 2.963 | 2.96 | 2.96 |
| `P+B` | 2.034 | 3.12 | 1.97 |
| `P+Q` | 1.817 | 1.71 | 1.71 |
| `P+Q+B` | 1.491 | 1.75 | 1.34 |

1. **The triad is the cheapest arm, and its two additions are substitutes.** Q saves 1.146,
   B saves 0.929, together 1.472: 0.603 less than the sum. In closed form, with n trials at
   unit cost c: the interaction of "fewer trials" (Q) with "cheaper trials" (B) is
   −(n − n′)(c − c′). The triad beats the best partial arm (by 0.326 here) whenever each
   addition pays for itself beside the other; it is super-additive only if a reading of
   one layer changes what the other is asked, by more than that product.
2. **The primary outcome of T002 does not see B.** Counted in physical trials, `P+B` is
   5.3 % worse than `P-only` (false flags stop good candidates), while its cost is 31 %
   lower and its trial time 33 % lower. On that outcome the triad (1.75) loses to `P+Q`
   (1.71). One utility, value minus priced cost and time, is needed to compare the arms:
   the same reading as M0 for this laboratory.
3. **The cross-scale loop needs Q.** The rescue trial is never bought in `P-only` and
   `P+B` (the affinity is too uncertain to tell a kinetic failure from an affinity one)
   and is bought in `P+Q` and `P+Q+B` after a failure with both signals positive.
4. **A discrepancy between Q and B has three explanations, not two.** T002 names the
   kinetic and the affinity hypothesis; the third is that B is wrong. In the model the
   reference assay on a flag is never bought at these prices: what protects against false
   flags is the rescue trial, which Q unlocks. With B's false positives at 0.20 and
   believed at 0.05, `P+B` loses 29 % of its advantage over `P-only` (0.269); `P+Q+B`
   loses 22 % of its advantage over `P+Q` (0.072), and its policy is already the one that
   is optimal with the rate known.
5. **What Q is worth is a price, and B lowers it.** The largest marginal price at which a
   Q estimate still pays: 0.584 per candidate at an error of 10 %, 0.179 at 35 %; beside
   B, 0.301 and 0.101. This rests on Q's errors being independent of P's: a Q estimate
   that errs where the classical surrogate errs is worth less at the same error rate, and
   the dequantisation gate H4 should test that dependence, not the error rate alone.
6. Where B does not shorten a failing trial (phi = 1) it has negative value and the triad
   is below `P+Q`.

## B. Clause 5.1 (C6) along a sequence

The clause is a rule on one transition. With assumed limits (axis floor 0.40, mean floor
0.50, largest sacrifice 0.05 per transition):

1. Eight transitions, each accepted, take ecology from 0.80 to the floor 0.40: eight times
   the sacrifice limit. The clause bounds the speed of a sacrifice; the total is bounded
   by the floor only.
2. A state that starts with one axis below its floor (0.30) has every transition rejected,
   the one that raises that axis to 0.34 included, and so has standing still. Fail-closed
   here blocks recovery. Clause 5.2 has the exception for its own case ("or worsens an
   already above-ceiling baseline"); clause 5.1 as printed has none.
3. The mean floor binds only if it is above the axis floor.

## C. Clause 5.2 (C7) and the horizon

The map is monotone (non-negative coupling, clipping), so collateral harm can come only
from the positive part of the forcing, and in the linear regime the harm in domain q at
step t is the q-th entry of the sum of A^k u for k < t, with A = diag(1 − γ) + W. Its
limit is (Γ − W)^-1 u. The clause allows any H ≥ 1.

With an assumed coupling (spectral radius 0.956) a proposal that relieves the economic
domain (−0.25 per step) and adds 0.01 per step to the climatic one (damping 0.05) is
accepted by rule 1 for every horizon up to 8 and rejected from 9 on; its collateral tends
to 0.207, 4.1 times the limit of 0.05. At H = 1 the rule sees the forcing alone and no
propagation. A horizon has to cover the slowest mode (about 67 steps here for 95 %), and
the slowest domain is the one the clause is meant to protect.

## D. Requirement R4 and the resonance band of the Manifesto

R4 asks that the hexagonal partition equal or beat a hub-and-spoke baseline on the giant
component under removal, on the algebraic connectivity and on the time to recover.

| Algebraic connectivity | 37 cells | 127 cells | 271 cells |
|---|---|---|---|
| hexagonal patch | 0.458 | 0.139 | 0.066 |
| star | 1 | 1 | 1 |
| two-level hub-and-spoke (tree) | 0.146 | 0.046 | 0.022 |
| random graph of degree 6 | 2.07 | 1.66 | 1.65 |

| 127 cells, 30 % removed | Random: survivors in largest component | By degree: share of original | Row cut: share of original |
|---|---|---|---|
| hexagonal patch | 98.6 % | 70.1 % | 18.9 % |
| star | 71.0 % | 0.8 % | — |
| two-level hub-and-spoke | 55.4 % | 0.8 % | — |
| random graph of degree 6 | 99.9 % | 69.3 % | — |

1. **R4 fails as written against a star and holds against a tree.** A star has algebraic
   connectivity 1 at any size; a planar lattice falls as 1/N. On the largest component the
   hexagonal patch wins under every removal tried.
2. **The weak removal for a lattice is a cut, not the high degrees.** One row (10 % of the
   cells) leaves 45 %; three rows (26 %) leave 19 %. A graph of degree 6 with long links
   has no such cut; the hexagonal partition pays for locality. The time to recover is not
   computed (it needs a flow model); a single failed cell is absorbed by its six
   neighbours up to a utilisation of 6/7.
3. **The band on R says nothing for few cells.** Independent phases give a mean R of
   0.886/√N: 0.34 at 7 cells, 0.30 at 9. In the mean-field model the band 0.3–0.7 is a
   coupling between 1.10 and 1.96 times the critical one. A controller told to maximise
   the standard deviation of R inside the band does best by switching between its edges
   (0.2): the index should be measured with the controller frozen.

## E. Clause 5.3 (C8) and belief pooling

- The factor κ = 1.25 equals "N+2" only with ten or more equal units: with m units the
  loss of two needs κ = m/(m − 2) (2 with four units, 1.5 with six).
- Log-linear pooling of n beliefs with error correlation ρ is calibrated when the weights
  sum to n/(1 + (n − 1)ρ): 1.71 for six agents at ρ = 0.5. Weights that sum to 1 are
  under-confident and the confidence gate then drops advisories that should pass.

## Across the documents

- `Sevo` is a floor in T007 (dispatch if `Sevo ≥ 1.5`) and a ceiling in the Manifesto
  (§E.5 rejects if `sevo > sevo_max`). It is called dimensionless, which it is only with
  an exchange rate between utility and entropy.
- The Manifesto (Art. IV, R5) keeps monetary and token mechanisms out of scope and admits
  no single composite index as a target. T007 Part I §3 indexes tax credits and credit
  weights to `J_c` and settles public procurement with `DAT`.
- The three fixed gates of T007 (`Sevo ≥ 1.5`, `u_Q ≤ 0.35`, `δ_B,ref ≤ 0.15`) are
  special cases of one rule, correction 12 of this laboratory's model: use an instrument
  iff the expected value after its reading, less its priced cost, exceeds the value of
  deciding now. Block A.5 is that rule for Q.

## Expectations and outcomes

| | Expectation, written before the first run | Outcome |
|---|---|---|
| X1 | cost: P > P+B > P+Q > P+Q+B; triad at least 40 % below P | met (49.7 %) |
| X2 | savings sub-additive | met (−0.603) |
| X3 | trials of P+B within 5 % of P; cost at least 25 % lower | in part: trials 5.3 % higher; cost 31.4 % lower |
| X4 | P+Q+B confirms a flag when P and Q say "binds"; P+B never | not met: no arm confirms a flag |
| X5 | false positives unknown: P+B loses at least half its advantage; P+Q+B less than a quarter | in part: 29 %; 22 % |
| X6 | Q at 35 % error not worth 0.02; at 10 % worth more than 0.5 | in part: 0.179; 0.584 |
| X7 | rescue never in P and P+B; bought in P+Q and P+Q+B | met |
| X8 | hexagonal patch below the star on algebraic connectivity; random graph above 1 | met |
| X9 | random removal: hexagonal at least 90 %; star 70 % | met (98.6 %; 71.0 % ± 1.0) |
| X10 | by degree at least 60 %; row cut at most 25 %; star and tree one cell | met (70.1 %; 18.9 %; one cell) |
| X11 | mean R within 5 % of 0.886/√N from 19; above 0.3 at 7 | met |
| X12 | proposal accepted at H = 6, rejected at H = 48; limit at least twice the bound | met (first rejection at 9; 4.1 times) |

Eight met, three in part, one not met.

**Deviation.** The first execution stopped on a division by zero before any figure was
produced: at the optimum the best response is indifferent to skipping every candidate.
The iteration now keeps the last policy that lowered the ratio. Mechanisms, values and
expectations were not touched; the stored run is the first that completed.

## Not assessed

Whether a quantum estimate has any of the accuracy assumed, whether a cell-free sensor has
these error rates, the time to recover of R4, clause 5.3 beyond its redundancy factor, and
every legal or policy statement of T007 Part I and Part III.
