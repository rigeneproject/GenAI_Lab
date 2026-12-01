# The seven formulas

Summary of the runs recorded under [`artifacts/`](../../artifacts/)
(`artifacts/M0` … `artifacts/M8`: scripts, `result.json`, READMEs, SHA-256 checksums). The
numbers are those of the source document; the parameters are assumptions, so the
comparisons are what counts. Runs of 60 cycles × 1,000 replicas, plus a control run of 600
cycles, on the same problems. Net yield is (solved − wrong delivered) / cost, search
included.

## Closures needed for the formula to run

| Closure | What it fixes |
|---|---|
| Problem generator | required competences, difficulty, value |
| Member profile | $C_{ik}$, the probability that member $i$ holds competence $k$, and $\rho$ |
| Link between graph and yield | how the $w_{ij}$ enter the integration efficiency $\gamma$ |
| Indicators and costs | which $I_t$ regulate which parameters of $E$; cost of every function |
| Grammar of mutations | admitted variants of structure; weight of every test in $\Psi$ |

## The formulas

| Formula | Run | What it adds | Outcome |
|---|---|---|---|
| 1 | M0 | the formula of `SPEC.md` §1–3 with the five closures | the laboratory beats the baselines only on problems with several disciplines; four criteria in conflict; regulation saturates; the weights have no effect; search costs twice the work; the archive is the largest lever and has no equation |
| 2 | M1 | single criterion $U=Y-\lambda c$; gradient regulation $E_{t+1}=\Pi(E_t+g\,A_t\,z_t)$; graph with two tables; search with recorded replay; archive with transfer | net yield far above M0; the gain in solved problems depends on the reuse assumption $\varphi$; the gate removes a useful rule for parsimony alone |
| 3 | M2 | price of error $U=Y-\kappa X-\lambda c$; one switch per trial and no admission without a differing replay; estimate $\hat r$ of the trust in reused pieces | not better than 2 (+0.003 ± 0.009); the archive works like an insurance |
| 4 | M3 | withhold if the estimated probability is below $\kappa/(1+\kappa)$ | negative: fewer deliveries, less verification, less archive; the estimate starves itself |
| 5 | M4 | choose between delivering, verifying, withholding | positive: same solved, wrong delivered from 26.7 % to 13.5 %; "always verify" remains better |
| 6 | M5, M6 | choice of the observation: the apparatus in closed form (M5), then inside the laboratory (M6) | positive in the isolated apparatus only when looking several steps ahead; inside the laboratory the noisy reviews are never bought |
| 7 | M7 | value of an archive piece estimated from its use | positive: the best version over 600 cycles; the margin over "always verify" cannot be told from zero; the estimate is inflated |

M8 applies the mathematical mode to an external case (the industrial model P–Q–B and
Paradigm 6.0).

## 600 cycles

| Arm | Solved | Wrong delivered | Net yield per cost |
|---|---|---|---|
| Best single member | 19.9 % | 21.7 % | −0.007 |
| Ensemble without exchange | 23.2 % | 55.9 % | −0.044 |
| Formula 1 | 54.1 % | 38.7 % | 0.010 |
| Formula 2 | 67.6 % | 27.8 % | 0.241 |
| Formula 3 | 67.5 % | 26.7 % | 0.244 |
| Formula 4, by disciplines | 37.8 % | 13.3 % | 0.104 |
| Formula 5 | 67.7 % | 13.5 % | 0.295 |
| Always verify | 67.6 % | 0 % | 0.310 |
| Formula 6 | 61.6 % | 4.6 % | 0.289 |
| Formula 7 | 67.2 % | 6.2 % | 0.317 |

## What holds from one formula to the next

- In the model an answer teaches only if it is verified: every rule that reduces
  verifications also reduces the archive, which is the largest lever.
- The value of what verification teaches is the term most often missing (T1, formula 4,
  formula 6) and the one that decides the result when it is added (formulas 5 and 7).
- The simple rule "always verify" is the term of comparison to beat.
- The brain system has no measurable effect yet in any run.
