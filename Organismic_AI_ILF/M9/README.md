# M9 — The documents on the Informational Logical Field and on Organismic AI in the mathematical mode

The maintainer asked that the laboratory, in its mathematical mode (version 1 of
`docs/Architettura matematica del GenAI Lab.txt`), analyse and develop the documents in
[`Organismic_AI_ILF/ILF/`](../ILF/) (17 papers) and
[`Organismic_AI_ILF/Organismic_AI/`](../Organismic_AI/) (28 papers). In that mode no agent runs:
each claim is turned into a condition, and the comparisons that the documents call for, or
report without stored data, are computed in a model.

Computed on 2026-12-01 after his request of 12:13. Task T0.35 of
[`TASKS.md`](../../TASKS.md). Outside the sequence of gates.

Nothing here is evidence for a hypothesis of this laboratory and nothing here admits an
element (charter R2). Nothing here is evidence about physics, a brain, an economy or a real
artificial system either: the models are the builder's (R13), no model is called, nothing
is spent, and every number in the parameter tables is an assumption. What the run can show
is which statements of the documents follow from their own equations, which hold in a
region of the parameters, and which fail as written. All 45 papers were opened from their
text layer. The short ones were read whole; the longer ones in part (opening sections,
equations, and the lines that state results), and "Superradiance in Cellular Computation"
(76 pages) in its opening pages only. The coverage table below says what was done with
each.

This run directory and the papers were moved on 2026-12-01 from `artifacts/M9/`,
`docs/ILF/` and `docs/Organismic_AI/` to `Organismic_AI_ILF/`, at the maintainer's request.
The script still names the old paths in its docstring; it is kept unchanged, and its output
does not depend on where it is.

## Content

| Path | Content |
|---|---|
| [`ilf_organismic_run.py`](ilf_organismic_run.py) | seven blocks, the sixteen expectations written before the first run; standard library only |
| [`result.json`](result.json) | its output |
| [`SHA256SUMS`](SHA256SUMS) | checksums of the files above |

```
python -B Organismic_AI_ILF/M9/ilf_organismic_run.py
```

About fifteen seconds. The output is the same, value for value, on Python 3.10.12, 3.11,
3.12.16 and 3.13.18.

## A. The alignment criterion, on the papers' own dynamics

"Unified Informational Field Theory" and "Informational Governance of Artificial
Superintelligence" replace value alignment with one condition: an agent is stable, or safe,
if its Kullback-Leibler divergence from the Informational Logical Field falls over time.
"Mathematical Setup, Section 2" is the only place in the two folders where the field is
defined so that the condition can be computed: the reference is the weighted geometric mean
of the agents' beliefs, and each agent moves to the minimiser of
KL(P, reference) + λ KL(P, own belief). The block computes that system exactly.

1. **The reference never moves.** With every agent updating, the geometric mean of the new
   beliefs is the geometric mean of the old ones. The group converges, at the rate
   λ/(1 + λ) per step, to the pooled opinion it started with. In the example four of six
   agents favour a wrong state: the reference gives the true state 0.200 (the arithmetic
   mean of the beliefs gives it 0.272) and keeps giving it 0.200.
2. **Every agent meets the criterion.** The divergence of every agent from the reference
   falls at every step, for every λ tried, whatever the true state is. The criterion
   measures conformity to the pool.
3. **An agent that never updates captures the reference, with any positive weight.** The
   others end on its belief; the weight w sets only the speed, 1 − w/(1 + λ) per step
   (633 steps at a weight of 0.01, 12 at 0.5). The divergence of that agent from the
   reference falls at every step: by the criterion it is the most stable member.
4. **Evidence does not undo the capture; it shifts it by a constant.** If the agents that
   update also receive evidence e per step (in log-odds, two states), without a captor
   their belief in the true state goes to 1. With a captor that gives the true state 0.05
   they stop at logistic(a + e(1 + λ)/w), a being the captor's log-odds: 0.742 at a weight
   of 0.05, 0.125 at 0.2, 0.073 at 0.5, after any number of steps.
5. **The same criterion gives opposite verdicts on the same agent.** With the pooled
   reference the captor is "stable" from a weight of 0.068 = e(1 + λ)/|a| upwards and
   "unstable" below it. Against a reference built from the evidence alone its divergence
   rises at every step at any weight.
6. A geometric mean gives one agent a veto: five agents at 0.9 on the true state and one at
   10⁻⁶ pool to 0.384 (arithmetic mean 0.75).

The condition under which the criterion means what the papers want: the reference has to be
fed by a channel that the agents' beliefs cannot move. In this laboratory's model that
channel is the verifier (the information bound of version 1: nothing new enters the record
store except through it).

## B. The coherence index of "Artificial Organismic General Intelligence"

The index is a weighted sum of five subsystem scores; eq. 13 adapts the weights "to
prioritise threatened subsystems"; eq. 14–16 define pain as the fall of the index times a
gate "amplifying pain when coherence is already low". One subsystem goes from 0.9 to 0.1
in ten time units; the other four stay at 0.9.

| | Index at t = 10 | Index at t = 40 | Lowest | Pain summed |
|---|---|---|---|---|
| fixed weights | 0.740 | 0.740 | 0.740 | 0.112 |
| eq. 13 as printed, normalised | 0.896 | 0.900 | 0.863 | 0.037 |
| eq. 13 with the sign reversed | 0.155 | 0.100 | 0.100 | 0.125 |

1. **Eq. 13 does the opposite of its purpose.** Since ∂Φ/∂C_i = w_i, the rule is
   dw_i/dt = −η w_i (1 − C_i): the weight of a subsystem decays faster the worse it does.
   After normalisation the index tends to the best subsystem's score. A subsystem at 0.1
   leaves the index at 0.900, and the organism feels a third of the pain. Without the
   normalisation that the text requires every weight decays and the index goes to zero
   whatever happens (0.013 at t = 40).
2. **The gate does the opposite too.** exp(−(Φ − Φ_target)²/2σ²) is largest at the target
   and vanishes away from it: the same fall hurts 1.1 % as much at 0.6 as at 0.9. With the
   weights corrected the index falls five times as far as with fixed weights (0.80 against
   0.16) and the pain is nearly the same (0.125 against 0.112).
3. Damage is called irreversible, and eq. 6 has a repair term: damage settles at α/β,
   halves every ln 2/β once the stress stops, and death occurs iff α/β exceeds the lethal
   level. Irreversibility needs β = 0 or a ratchet.

## C. The damage threshold of "Quantifying Systemic Coherence and Damage Thresholds"

The paper reports that agents which switch to restoration at a damage threshold reach 34 %
higher coherence and 52 % higher resource efficiency than agents that only expand; its
figure is a placeholder and no data are stored. The block uses the resource equation of
the paper's own Theorem 1 (logistic regrowth at 0.05, a constant harvest of 0.02 while
expanding, none while restoring; damage is the missing share of the stock).

1. **The advantage over "expansion only" is a function of the episode length.** Expansion
   only collapses at step 95 and yields nothing afterwards. The ratio of total yield is
   6.7 at 1,000 steps, 32.9 at 5,000 and 65.6 at 10,000, the three episode lengths of the
   paper; it is 1.52 at 212 steps. No percentage describes it.
2. **The threshold near 0.5 is the logistic equation's.** In the limit of fast switching
   the threshold policy yields ρ D_t (1 − D_t) per step, largest at 0.5, which is the
   maximum sustainable yield. The paper's 0.48 ± 0.06 and the learned 0.42 are that point.
3. **The baseline that matters is missing.** A constant harvest at the maximum sustainable
   yield gives the same yield from a full stock and collapses at step 361 from a stock of
   0.45. A harvest proportional to the stock reaches that yield from both. The threshold
   policy gives 98.8 % of it and is stable: what it buys is robustness, at a cost of 1.2 %.
4. **A threshold needs a margin for the age of its reading.** With a reading 20 steps old
   the best threshold is 0.45 and every threshold from 0.65 collapses; with a reading 50
   steps old the best is 0.30, the yield falls by 30 %, and 0.5 collapses at step 95 like
   expansion only.

## D. The acceptance rule of attNA

A constraint is accepted if, in every affected domain, the weighted mean of the validation
scores exceeds a threshold (eq. 11). With honest scores of 0.9 on a good constraint and
0.2 on a bad one, and a threshold of 0.6:

- blocking a good constraint needs more than 1/3 of the weight of one domain; forcing a bad
  one needs more than 1/2 of the weight of every domain;
- with five domains holding 40, 25, 20, 10 and 5 % of the weight, the cheapest block is
  1.7 % of all weight. The reported "resilience to 30 % Byzantine actors" holds for hostile
  weight spread evenly and for thresholds up to 0.63 (0.7 × 0.9);
- if each domain passes a good constraint with probability 0.95, five domains pass it with
  0.77 and ten with 0.60.

The rule protects the status quo: it is safe against bad constraints and cheap to stall.

## E. Arithmetic that the documents print

| Document | Printed | Recomputed |
|---|---|---|
| "Emergent Planetary Governance", eq. 43 against its Table V | 10³, 10², 50 years ("no free parameters") | 316, 1,000, 100 years; observed 2,000, 100, 50 |
| same, critical density | "ρ ≈ 10 ρ_crit" at each transition | ρ_crit is set to a tenth of the density each time: 10⁸ then 5 × 10²² bit/km²/year |
| same, Table VI | r = 0.76, p < 0.05, four countries | r = 0.983 from the printed rows; with four points p = 1 − r, so 0.76 gives 0.24 |
| same, eq. 42 | 50 years | 5.4 years for a density that grows 10⁴-fold in 50 years from the critical value |
| same, eq. 13 | "near-global correlation" at 10 ρ_crit | the correlation length at 10 ρ_crit is 0.27 of its value at 2 ρ_crit: it diverges at the threshold, not above it |
| "Symbiotic Superintelligence", base income | € 321 per month | € 26.74 per month (0.7 × 27.5 bn / 60 M / 12); 321 is per year |
| same, return | 180 % (abstract) | 332 % (its eq. 27) |
| "Quantifying…", expansion only | "catastrophic collapse" (defined as Φ < 0.2) | 0.71/1.34 = 0.53 at the end, by its own 34 % |

Across the three transitions of Table V the logarithms of the density ratio and of the
observed duration correlate at −0.18.

## F. The quantum term of the ILF papers

The papers add βV to the Hamiltonian and say that it "biases wavefunction collapse".
One qubit coupled through σ_z: a fixed real V leaves the coherence at modulus 1; a noisy V
(the "cosmic virus" field) reduces its mean as exp(−2β²s²Δt·t), 0.609 simulated against
0.607; the populations do not move in either case. A real potential, fixed or noisy, can
dephase and cannot change outcome probabilities. "The Informational Fabric" sets the
collapse probability proportional to exp(−S_info): pure outcome states all have entropy
zero, so the rule gives equal probabilities and contradicts the Born rule (0.8 and 0.2 in
the example).

## G. Variation without selection

**G1.** The Evolutionary Digital DNA is updated as D ← D + μ ΔD (1 − F), always. Mean
final fitness after 1,500 steps on a single smooth peak, from a starting fitness of 0.135:

| Dimensions | As printed | Proposal kept only if fitness rises | That, with the one-fifth rule |
|---|---|---|---|
| 1 | 0.488 | 0.999 | 1.000 |
| 10 | 0.000 | 0.999 | 1.000 |
| 100 | 0.000 | 0.339 | 0.989 |

The printed rule is a random walk that slows down where fitness is high. In one dimension
it lingers near the peak; from ten dimensions on it leaves and does not return. The papers
use genomes of 1,000 dimensions. Selection, and the adaptation of the step, are levels 2
and 3 of the self-improvement scheme of version 1.

**G2.** The script printed in "The Evolution of Evolution", reimplemented. Its fitness is
w₁ × (ones in the first half) + w₂ × (ones in the second half): the optimum is the
all-ones genome under both weightings, so the "environmental shift" from (0.5, 0.5) to
(0.7, 0.3) moves nothing. Mean fitness reaches a plateau near 0.68 by generation 10
(0.679 at 20, 0.685 at 49, 0.692 at 499): it is bounded by the 10 % of bits flipped in
every genome at every generation, and does not grow exponentially. At generation 50 the
flip rate doubles for one generation: fitness drops by 6.6 % and regains 3.5 % in the
next; by generation 60 it is where it was (1.006). The "post-shift acceleration" is that
rebound. The mutation rate is one number for the whole population, multiplied by at most
1.68 by the "fractal" term (a cubic polynomial): nothing that could evolve is inherited.

**G3.** The same population with an optimum that does move (the target of the second half
inverts every 50 generations) and a flip rate carried by each individual. The rate falls
from 0.1 to 0.006 by generation 49 and to 0.0036 later; it is the same in the ten
generations after a shift as in the ten before (ratio 0.999); mean fitness is 0.877,
against 0.692 with the rate fixed at 0.1 and 0.881 with it fixed at 0.01. In this model
selection removes the perturbation that the theory treats as the driver of adaptation, and
evolvability does not evolve.

## Conditions read off the equations (not computed)

- **Causality.** □V − m²V = J is a hyperbolic equation: a source acts inside its light
  cone and a static source falls off as e^(−mr)/r. "Superluminal communication" is
  excluded by the papers' own eq. 1; "Information-Driven Evolution" states the compatible
  version.
- **Conservation.** G_μν + κV_μν = (8πG/c⁴)T_μν with a conserved T requires ∇^μ V_μν = 0.
  "Toward a Meta-Scientific-Religious Co-Evolutionary Theory" states that identity (its
  eq. 3). The source of eq. 1 must then be divergence-free, which the source of "The
  Informational Fabric" (matter, an entropy density, a noise field) is only if entropy
  and noise are uniform.
- **The entropy equation** dS/dt = λV − μ ∂E/∂x + δ ∂T/∂I equates a global rate with
  local fields and has three free couplings and no sign condition. For an isolated system
  it has to be non-negative, which is a constraint on V that no paper states.
  "Perception, Consciousness, and Plasticity" makes the same criticism from inside.
- **Non-local decoherence.** A positive covariance of the decoherence rates of two qubits
  is what standard quantum mechanics gives whenever they share a noise source. The
  prediction of the "Universal Information Code" papers is the dependence on separation
  after common noise is bounded, not the sign.
- **Exclusion.** In "Emergent Planetary Governance" the coherence constraint is
  |∇I_i − ∇I_j| < ε and is called violated when the difference tends to zero; as written,
  identical states satisfy it.
- **Credits minted on entropy reduction** ("NEIES", "NEIES-AI", the Karma relation): any
  cycle that raises entropy and lowers it again mints. A credit has to be a function of
  the state to be free of such cycles; it is the defect that test T1 found in the first
  objective of this laboratory's model. The cheapest way to lower the entropy of a
  population of states is to remove its diversity, which "Informational Co-Evolutionism"
  names as the substrate of resilience.
- **Code as printed.** In "NeuroEvolve" the learning rate starts at 0.005 and is capped at
  the "energy constraint" 0.001 by the first mutation. In the "Revised Proof-of-Concept
  for the NeuroGenesis Protocol" the ILF term of the fitness is `0.5 * Math.random()`,
  marked as a placeholder, and the fitness adds a noise term: selection acts in part on
  noise. The weight rule w_ij ← w_ij + γ ΔS d^(−1.8) has no decay and no bound.

## What the documents give this laboratory's model (on paper; nothing is changed)

1. Agreement among members is not evidence, and a member that the record store follows
   without verification is a captor whose effect is 1 − w/(1 + λ) per cycle (block A). A
   measure of alignment needs a reference fed by the verifier alone.
2. A rule that adapts weights has to be tried with one failing component before it is
   used: the lower bound of the regulated parameters (test T4 of version 1) is what keeps
   a monitored quantity from being regulated out of sight (block B).
3. A threshold needs a margin for the age of its reading (block C). It is the question
   left open after M7: how fast the record store decays between the uses that expose it.
4. Variation is useful only with selection and with an adapted step (block G).

## Coverage

| Treatment | Papers |
|---|---|
| Computed (A–G) | Unified Informational Field Theory; Informational Governance of Artificial Superintelligence; Mathematical Setup, Section 2; Artificial Organismic General Intelligence; Quantifying Systemic Coherence and Damage Thresholds; attNA; Emergent Planetary Governance; Symbiotic Superintelligence; The ILF: A Mathematical and Physical Framework; The ILF as a Self-Organizing Quantum Intelligence; The Informational Fabric of the Universe; The Evolution of Evolution; Mind Uploading via the Informational Fabric (same update as G1); Evolutionary Digital Genesis of Collective AGI (a variant of it) |
| Conditions only | A Mathematical Framework for Universal Information Dynamics; Universal Information Code Theory; IFL-CV DNA; A Mathematical and Physical Model for Cosmic Viruses; Toward a More Unified Evolutionary Informational Framework; Entropic Quantum Gravity; Toward a Meta-Scientific-Religious Co-Evolutionary Theory; Information-Driven Evolution; Mathematical Modeling of the Human Mind; Fractal Dynamics in the EDD-CVT Framework; Perception, Consciousness, and Plasticity; A Novel Paradigm for Generative AI; Towards a Global Meta-Intelligence; NEIES; NEIES-AI; NeuroEvolve; Revised Proof-of-Concept for the NeuroGenesis Protocol |
| Read, not assessed | CUB-AI; Cyclical Evolution of Complex Systems; Informational Co-Evolutionism; Emerging Thought Currents; Evolutionary Application Framework; Evolutionary Neurogenetic Transitions; From Neural Correlates to Synthetic Correlates; Quantum-Inspired Evolutionary AGI; Superradiance in Cellular Computation; Organismic AI: From Tools to Organisms; Toward a Planetary Socio-Technological Organism; Informational Viral Systems; 6G-AI-IoT Space–Ground Fluid AI; AIGE |

## Expectations and outcomes

| | Expectation, written before the first run | Outcome |
|---|---|---|
| X1 | reference fixed; every divergence falls; contraction λ/(1 + λ) | met |
| X2 | any captor weight captures; its divergence falls; contraction 1 − w/(1 + λ) | met |
| X3 | evidence: 0.999 without a captor; below 0.2 and at the predicted point with weight 0.2; divergence from the evidence rises | met (1.000; 0.125) |
| X4 | pooled criterion: "stable" at 0.2 and 0.5, "unstable" at 0.05 | met |
| X5 | printed weights: index never below 0.85, above 0.89 at t = 40; fixed 0.74; reversed below 0.3 | met (0.863; 0.900; 0.100) |
| X6 | gate below 2 % at 0.6; pain with printed weights below half of fixed | met (1.1 %; 33 %) |
| X7 | expansion only collapses before 150; threshold within 10 % of the maximum sustainable yield | met (95; 98.8 %) |
| X8 | ratio above 3 at 1,000 and above 30 at 10,000; 1.52 below 400 steps | met (6.7; 65.6; 212) |
| X9 | best threshold 0.5 without delay, at most 0.35 with delay 50; 0.5 then collapses | met (0.5; 0.30; step 95) |
| X10 | constant harvest collapses from 0.45; proportional harvest does not | met |
| X11 | block above 1/3 of one domain, force above 1/2 of each; cheapest block under 2 % | met (1.7 %) |
| X12 | eq. 43 off by more than 1.5 on all three rows; Table VI above 0.95 | met (factors 2 to 10; 0.983) |
| X13 | fixed V keeps the coherence; noisy V follows the formula within 0.01 | met (0.609 against 0.607) |
| X14 | printed update below start in 10 and 100 dimensions; one-fifth rule above 0.9; selection alone below 0.5 at 100 | met |
| X15 | plateau by generation 20, below 0.9, unchanged after the "shift"; −10 % at generation 50 and +10 % at 51 | in part: plateau and no change as expected; the dip and the rebound are −6.6 % and +3.5 % |
| X16 | inherited rate below 0.03 by generation 49; no rise after a shift; fitness above the fixed 0.1 | met (0.006; 0.999; 0.877 against 0.692) |

Fifteen met, one in part. Eleven of the sixteen (X1–X6, X8, X10–X13) were derived in closed
form before the run: for them the run checks the script more than an idea.

**Deviations**, neither touching a mechanism, a value or an expectation. (1) The first
execution stopped on a division by zero before any figure: without a captor the belief in
the true state rounds to 1; the divergence is now computed from the log-odds. (2) The
first complete execution printed the drift of the reference as a number of the order of
10⁻¹⁶, which differs between versions of Python; it is now the flag "below 10⁻⁹" of X1.
Every other value stored is that of the first complete execution.

## Not assessed

Whether an informational field exists, any claim about consciousness, quantum biology,
brain–computer interfaces or cosmology, the Hurst exponent of "The Evolution of
Evolution", the simulation tables of the "Evolutionary Application Framework", of
"Evolutionary Neurogenetic Transitions" and of attNA (no code or data are stored with
them), and every economic, legal or policy statement.
