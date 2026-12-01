# Mathematical specification of the GenAI Lab

Source: "Architettura matematica del GenAI Lab" (`docs/Architettura matematica del GenAI Lab.txt`), Version 1 (Fable). This page fixes its
form; every numbered formula has an implementation in `genai_lab/` and a test in `tests/`.

The specification in words asks for: a laboratory of heterogeneous LLM agents, in groups by
discipline and by function, operating in a continuous loop with recursive self-improvement;
a shared folder of reports; a directorate of last instance; a neuroplastic digital brain in
which every agent is a node; a genome-epigenome rule module; an evolutionary module; a
system of apparatuses. The translation is a stochastic dynamical system on three time
scales. It yields conditions and thresholds, not ideas or code.

## 1. State

```math
X_t=(M_t,\;W_t,\;E_t;\;G_s),\qquad i=(m_i,d_i,f_i)\in\mathcal M\times\mathcal D\times\mathcal F
```

| Symbol | Meaning in the specification |
|---|---|
| $M_t$ | the shared folder: a set of reports that grows by addition only |
| $W_t=(w_{ij})$ | the weighted graph between agents, that is the brain; its sectors are its modules |
| $E_t$ | the epigenome: parameters regulated within the bounds $[E^-,E^+]$ |
| $G_s$ | the genome: the fixed rules, which change only on the slow scale $s$ |
| $i=(m_i,d_i,f_i)$ | an agent: model, discipline, function; the groups are the classes $N_d$, $N_f$, the directorate is $N_\Delta$ |

## 2. Criterion

Original form: verified novelty per unit of budget, with the loop stopped at the time
$\tau_B$ at which the budget $B$ runs out.

```math
\max_{G,K,\eta}\;J=\frac{\mathbb E\big[\sum_{t\le\tau_B}Y_t\big]}{\mathbb E\big[\sum_{t\le\tau_B}c_t\big]},\qquad X_{t+1}=\mathcal T_G(X_t,\xi_t),\qquad c_t=\sum_i p_{m_i}\tau_i^t
```

$V(x)\in\{0,1\}$ is the model-free verifier (test, proof, experiment). The yield is
measured as **value of information** (correction of T1: with the surprise
$-\log P(x\mid M_t)$ the optimum is a factory of random verifiable facts):

```math
Y_t=\sum_{x\in\mathrm{sel}_t}V(x)\;\mathbb E_{\pi\sim\mathcal P}\big[C(\pi\mid M_t)-C(\pi\mid M_t\cup\{x\})\big]
```

Single criterion in use since formula 3 (`theory.utility`), with $X_t=1$ if the delivered
answer is wrong and $\lambda_t=\bar Y_t/\bar c_t$ the shadow price of the budget:

```math
U_t=Y_t-\kappa\,X_t-\lambda_t\,c_t
```

At the optimum $\partial\mathbb E[Y]/\partial b_f=\lambda$ for every function $f$: the last
token yields the same in brainstorming, review, testing and direction.

## 3. Cycle operator $\mathcal T$

**Fast scale, cognition.**

```math
\text{(a)}\quad r_i^t\sim\pi_{m_i}\big(\cdot\mid\Phi_i(G_s,E_t),\,A_i(W_t,M_t)\big),\qquad M_{t+1}=M_t\cup\{r_i^t\}_i
```

```math
\text{(b)}\quad q_t(x)=\frac{e^{-\mathcal E_t(x)/T_t}}{Z_t}=\arg\min_q\big\{\langle\mathcal E_t\rangle_q-T_t\,H[q]\big\}
```

$\Phi_i$ is the phenotype (role and instructions expressed by the genome), $A_i$ the reading
of the folder weighted by the $w_{ji}$. Selection minimises a free energy: brainstorming is
high $T$, the filter of last instance is $T\to0$. → `operators.boltzmann`

**Middle scale, learning.**

```math
\text{(c)}\quad w_{ij}^{t+1}=(1-\lambda)\,w_{ij}^t+\eta\,a_{ij}^t\,(Y_t-\bar Y),\qquad w_{ij}^\ast=\frac{\eta}{\lambda}\,\mathrm{Cov}(a_{ij},Y)
```

```math
\text{(d)}\quad E_{t+1}=\Pi_{[E^-,E^+]}\big(E_t+K\,(I^\ast-I_t)\big)
```

(c) is three-factor Hebbian plasticity: the brain wires what is correlated with the
verified yield, not what causes it. (d) is a negative feedback on the indicators $I_t$
within the bounds written in the genome. → `operators.plasticity_step`, `operators.regulation_step`

**Slow scale, evolution.**

```math
\text{(e)}\quad G_{s+1}=\begin{cases}G_s\oplus\mu_s&\text{if }\widehat{\Delta J}(\mu_s)\ge\delta\text{ with an interval that excludes }0\\G_s&\text{otherwise}\end{cases}\qquad\mu_s\sim\Pi(\cdot\mid M_t)
```

The mutation is proposed by the laboratory itself and is fixed only if the measured gain
exceeds the threshold. The project follows the same rule, $P_{t+1}=P_t\oplus\text{patch}$
only if $V(P_t\oplus\text{patch})=1$: it is the form of "no useless code". → `operators.gate`

## 4. What the formula says

| Result | Statement | Kind | Code |
|---|---|---|---|
| Emergence | $\Sigma=S_D-\max\{S_B,S_C\}>0$ at equal budget; "towards AGI-ASI" reads $d\Sigma/ds>0$ | definition | — |
| Heterogeneity | $n_{\mathrm{eff}}=\dfrac{n}{1+(n-1)\rho}\le\dfrac1\rho$ | theorem | `effective_members` |
| Error threshold | $\epsilon\,(1-d)<\dfrac{\ln\sigma}{L}$ | theorem (Eigen) | `sustainable_parts` |
| Information limit | $I(\Theta;M_{t+1})\le I(\Theta;M_t,\Omega)+v_t$ | theorem | — |
| Growth | $\mathbb E[J_{s+1}-J_s]=p_+\pi\,\delta_+(J)-p_-\alpha\,\delta_-$, with $\delta_+\to0$ as $J\to J_{\max}(\Omega)$ | model assumption | `growth_drift` |

Dialogue between agents makes explicit what the weights $\Omega$ already contain; new
information enters only through the verification channel ($v_t$ bits). With members of
fixed weights growth saturates, before the ceiling.

## 5. The nine tests on paper

Possible outcomes: passed, conditional (holds in a region of the parameters), not passed,
undecidable without measurements. Common-cause model: with probability $\rho$ all members
have the same outcome, otherwise they are independent.

| # | Objective | Condition | Outcome | Code |
|---|---|---|---|---|
| T1 | Novel and verified ideas | yield as value of information (§2) | not passed, then corrected | — |
| T2 | Continuous autonomous loop | $e^\ast=\dfrac{\epsilon}{\epsilon+c_0+d\,g}$ | passed only with a verifier | `archive_error_share` |
| T3 | Neuroplastic brain | $0<\lambda<2$, $\mathrm{SNR}=\kappa\sqrt{(2-\lambda)/\lambda}$ | passed; it learns slowly | `plasticity_snr` |
| T4 | Genome and epigenome | spectral radius of $\mathbb 1-KS$ below 1; scalar $0<kS<2$; $E^-$ must guarantee $d\ge d_{\min}$ | conditional | `regulation_converges` |
| T5 | Directorate | $\Delta=(1-\rho)\,p_d(1-p_d)(2p_d-1)$, at most 9.6 points | conditional | `directorate_gain` |
| T6 | Testing, debugging, correction | $d\ge d_{\min}=1-\dfrac{\ln\sigma}{\epsilon L}$ | conditional | `minimum_detection` |
| T7 | Interaction between different LLMs | $\Sigma_{DC}$ and composition (below) | conditional | `review_superadditivity`, `composition` |
| T8 | Recursive self-improvement | $\dfrac{p_+\delta_+}{p_-\delta_-}>\dfrac\alpha\pi$; sample $\propto1/\delta^2$, yield $\propto p_+\pi\,\delta^3$ | positive drift, not explosive growth | `drift_threshold`, `step_cost_ratio` |
| T9 | Novel capacities | $S_{\max}=1-\rho\,(1-p)\,(1-\psi)$, $\psi$ to be measured | undecidable | `ceiling` |

**T7, review and repair.** With $k$ attempts, a review of cost $r$, detection and repair
$d_0g$, damage $h$:

```math
\Sigma_{DC}\approx(1-\rho)\Big[(1-p)^k-(1-p'')^{k/(1+r)}\Big],\qquad p''=p(1-h)+(1-p)\,d_0g
```

positive if and only if $d_0g-h\,\frac{p}{1-p}>1-(1-p)^r$: a review must repair more than
$r$ new attempts would solve at the same cost.

**T7, composition of competences.** A task needs $m$ of them, every member holds each with
probability $q$, $\gamma$ is the integration efficiency:

```math
S_1=q^m,\qquad S_C=1-(1-q^m)^n,\qquad S_D=\big[\gamma\,(1-(1-q)^n)\big]^m
```

This is where multidisciplinarity pays; below $\gamma^\ast$ the collective loses
(`integration_threshold`; Monte Carlo check in `composition.simulate`).

**Room for improvement** (`residual`):

```math
1-S_D\approx\underbrace{\rho\,(1-p)\,(1-\psi)}_{\text{common mode}}+\underbrace{(1-\rho)\,(1-p'')^{k/(1+r)}}_{\text{reducible by the organisation}}
```

The self-improvement of the organisation works on the second term only; the first moves
by changing members or raising $\psi$.

## 6. Self-evolution of the formula

The formula is a point in a space of formulas and contains the operator that moves it:

```math
\mathfrak F_{n+1}=\Phi_{\mathfrak F_n}\big(\mathfrak F_n,\;e_n\big),\qquad\mathfrak F_n=(m_n,\theta_n,\Phi_n;\Psi)
```

Three conditions: a core the loop cannot touch, a price for complexity, an inlet for
evidence. The criterion stays fixed (`evolution.criterion`):

```math
\Psi(m,\theta)=\sum_j\omega_j\,T_j(m,\theta)+\log P(D\mid m,\theta)-\beta\,|m|
```

| Level | What changes | Mechanism | Scale | Code |
|---|---|---|---|---|
| 1. Learning | parameters $\theta$ | $\theta_{n+1}=\theta_n+a_n\widehat{\nabla_\theta\Psi}$, $\sum a_n=\infty$, $\sum a_n^2<\infty$ | fast | `learning_rate` |
| 2. Evolution | structure $m$ | $q_k^{n+1}=\dfrac{\sum_j q_j^n e^{\Psi_j}Q_{jk}}{\sum_j q_j^n e^{\Psi_j}}$ | slow | `replicator_mutator` |
| 3. Meta-evolution | step size $\sigma$ | $\sigma_{n+1}=\sigma_n\exp[c\,(\mathbb 1_{\text{success}}-\tfrac15)]$ | slowest | `rechenberg` |
| Core | nothing | $\Psi$, verifier, dimensional consistency | fixed | — |

Without mutation level 2 has the form of Bayes' rule: evolving and inferring are the same
operation (Eigen's quasispecies, replicator, Boltzmann, logit choice).

**Law of self-improvement** (Price equation, exact; `evolution.price`), with $w=e^\Psi$:

```math
\Delta\bar\Psi=\frac{\mathrm{Cov}_q(w,\Psi)}{\bar w}+\frac{\mathbb E_q[w\,\Delta\Psi]}{\bar w}
```

The first term, selection, is never negative and grows with the diversity of the variants.
The second, the effect of mutations, is usually negative. Largest mutation rate:
$u<\ln\sigma/L$. With $\Psi$ fixed and a finite set of variants the loop tends to an
equilibrium; to stay open it needs new problems or data from outside.

What improves itself is the model. Cognitive capacities, if they emerge, emerge in the
system the model describes, not in the equation.

## 7. Apparatuses

Two more states: $z_t$ the environment, $s_t$ the apparatuses. The brain asks for $a_t$,
the apparatus executes $\tilde a_t$:

```math
(s_{t+1},\tilde a_t)=A(s_t,a_t),\qquad z_{t+1}=E(z_t,\tilde a_t,w_t),\qquad y_{t+1}=O(z_{t+1},s_{t+1},\varepsilon_t)
```

| Apparatus | In the formula |
|---|---|
| Sensory, motor | choice of the observation (below) |
| Proprioceptive | estimate of how far to trust one of its own components |
| Metabolic | the budget with the price $\lambda$ of cost |
| Memory | the archive $M_t$ with transfer and estimated value |

**Choice of the observation** (formula 6, `genai_lab/apparatus.py`). With $b$ the belief
over the states:

```math
V_0(b)=\max\big(0,\;(1+\kappa)\max b-\kappa\big),\qquad V(b)=\max\Big(V_0(b),\;\max_m\big\{\mathbb E_y[V(b\mid y)]-\lambda\,\mathrm{cost}(m)\big\}\Big)
```

First project: the reading is $y=g\,(B+\eta\,u)$, with $g$ the gain of the sensor, $B$ the
ambient light, $\eta$ the efficiency of the LED. The sensor alone fixes two products, $gB$
and $g\eta$: three unknowns, two equations. Exact results of the base case:

- looking one step ahead is not enough: from budget 12 on it does worse than the best
  fixed sequence; the optimal choice beats it while spending less;
- without references correct diagnoses cannot exceed 59.8 %, at any budget;
- not knowing how wrong one's own instrument is costs more than the fact that it is wrong.

The verification of formula 5 (deliver, verify, withhold) is the case with two states and
a single exact measurement. → `operators.decide`
