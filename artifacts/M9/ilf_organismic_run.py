"""Exploratory computation M9: the documents of docs/ILF and docs/Organismic_AI in the mathematical mode.

The maintainer asked (2026-12-01, 12:13) that the laboratory, in its mathematical mode
(version 1 of `docs/Architettura matematica del GenAI Lab.txt`), analyse and develop the
documents in `docs/ILF/` (17 papers) and `docs/Organismic_AI/` (28 papers). In that mode
nothing is solved by agents: each claim of the documents is turned into a condition, and the
comparisons that the documents call for, or report without stored data, are computed in a
model whose every parameter is an assumption. Task T0.35.

Seven blocks.

A. The alignment criterion of "Unified Informational Field Theory" and "Informational
   Governance of Artificial Superintelligence" (an agent is stable or safe if its
   Kullback-Leibler divergence from the Informational Logical Field falls), computed on the
   only fully specified dynamics in the two folders: "Mathematical Setup, Section 2" (the
   reference is the weighted geometric mean of the agents' beliefs; each agent moves to the
   minimiser of KL(P, reference) + lambda KL(P, own belief)). Three cases: all agents
   update; one agent never updates (a captor); the agents that update also receive evidence
   about a true state. Nothing is drawn at random.
B. The coherence index of "Artificial Organismic General Intelligence" with its adaptive
   weights (eq. 13) and its pain gate (eq. 14-16), as printed, while one of five
   subsystems fails.
C. The comparison of "Quantifying Systemic Coherence and Damage Thresholds" (expansion only
   against a damage threshold), on the resource equation of its own Theorem 1, with the
   baselines the paper does not include (best constant harvest, proportional harvest) and
   with a delayed damage reading.
D. The acceptance rule of attNA (eq. 11: in every affected domain the weighted mean of the
   validation scores exceeds a threshold): the share of weight that blocks a good
   constraint and the share that forces a bad one.
E. Arithmetic that the documents print: the scaling law and the tables of "Emergent
   Planetary Governance", the income figure of "Symbiotic Superintelligence", the
   coherence figures of block C's paper.
F. The quantum equation of the ILF papers (a term beta V added to the Hamiltonian): what a
   real V, fixed or noisy, can do to one qubit.
G. Variation without selection. G1: the update of the Evolutionary Digital DNA as printed
   (D + mu dD (1 - F), always applied) against the same proposals kept only when fitness
   rises, and against that with the step adapted by the one-fifth rule. G2: the script
   printed in "The Evolution of Evolution", reimplemented with the standard library. G3: the
   same population with an optimum that does move and a flip rate that is inherited.

Expectations, written before the first run of this file:
X1.  A, all update: the reference is the same at every step to 1e-9; every agent's
     divergence from it falls at every step, although the reference gives the true state
     less than 0.5; the centred log-deviation contracts by lambda / (1 + lambda).
X2.  A, captor: for every weight tried (0.01 to 0.5) all other agents end within 0.01
     (total variation) of the captor's belief; the captor's divergence from the reference
     falls at every step; the others' mean deviation contracts by 1 - w / (1 + lambda).
X3.  A, evidence 0.1 per step in log-odds: without a captor the belief in the true state
     passes 0.999; with a captor of weight 0.2 it stays below 0.2 after 2,000 steps and
     equals logistic(a + e (1 + lambda) / w) to 1e-3; against a reference built from the
     evidence alone the captor's divergence rises at every step.
X4.  A, the criterion with the pooled reference over the first 100 steps: divergence of
     the captor falls for weights 0.2 and 0.5 (verdict "stable") and rises for 0.05.
X5.  B, weights as printed and normalised: the index never falls below 0.85 while one
     subsystem of five goes from 0.9 to 0.1, and is above 0.89 at t = 40; with fixed
     weights it is 0.74; with the sign of eq. 13 reversed it is below 0.3 at t = 40.
X6.  B, gate as printed (target 0.9, width 0.1): the same fall of the index hurts less
     than 2 % as much at 0.6 as at 0.9; the pain summed over the episode with the printed
     weights is less than half of that with fixed weights.
X7.  C: expansion only collapses before step 150; the threshold policy at 0.5 with
     hysteresis 0.1 and no delay never collapses and yields within 10 % of the maximum
     sustainable yield over 10,000 steps.
X8.  C: the ratio of total yield, threshold policy over expansion only, is above 3 at
     1,000 steps and above 30 at 10,000, and equals 1.52 at a horizon below 400 steps.
X9.  C: the best threshold on a grid of 0.05 is 0.5 with no delay and at most 0.35 with a
     reading 50 steps old; the threshold 0.5 with that delay collapses.
X10. C: the constant harvest at the maximum sustainable yield collapses from a stock of
     0.45; the proportional harvest reaches that yield from 0.45 and from 1.
X11. D, threshold 0.6, honest scores 0.9 (good) and 0.2 (bad): blocking needs more than a
     third of the weight of one domain, forcing more than half of every domain; with five
     domains of shares 0.40, 0.25, 0.20, 0.10, 0.05 the cheapest block is under 2 % of
     all weight.
X12. E: the scaling law of "Emergent Planetary Governance" (eq. 43) gives none of the three
     time scales of its own table within a factor 1.5; the correlation of its Table VI,
     recomputed from the four printed rows, is above 0.95.
X13. F: with a fixed real V the coherence keeps modulus 1; with a noisy V its mean follows
     exp(-2 beta^2 s^2 dt t) within 0.01; the populations do not move in either case.
X14. G1: with the update as printed the mean final fitness is below the starting value in
     10 and in 100 dimensions; with selection and the one-fifth rule it is above 0.9 in 1,
     10 and 100 dimensions; with selection alone it stays below 0.5 in 100 dimensions.
X15. G2: mean fitness at generation 49 is within 0.02 of its value at generation 20 and
     below 0.9; the mean over generations 90-99 is within 0.02 of the mean over 40-49; the
     relative change is below -10 % at generation 50 and above +10 % at generation 51, and
     fitness at generation 60 is within 2 % of generation 49.
X16. G3: the inherited flip rate falls from 0.1 to below 0.03 by generation 49; its mean
     over the ten generations after a shift is at most 1.1 times the mean over the ten
     before; mean fitness with the inherited rate is above that with the rate fixed at 0.1.

Deviations, both after the expectations were written and neither touching a mechanism, a
value or an expectation. (1) The first execution stopped on a division by zero before any
figure: without a captor the belief in the true state rounds to 1. The divergence of a
binary belief is now computed from the log-odds. (2) The first complete execution printed
the drift of the reference as a number of the order of 1e-16, a rounding residue that
differs between versions of Python; it is now printed as the flag "below 1e-9" of X1. Every
other value of the stored output is that of the first complete execution.

Requested by the maintainer on 2026-12-01. No model is called, nothing is spent, nothing
is admitted (R2, R13). Every number in the parameter tables is an assumption of the
builder. Standard library only (R21); bounded (R25).
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 9


def rnd(x: float, n: int = 6) -> float:
    return round(float(x), n)


# --------------------------------------------------------------------------- block A


def normalise(v: list[float]) -> list[float]:
    s = sum(v)
    return [x / s for x in v]


def kl(p: list[float], q: list[float]) -> float:
    return sum(a * math.log(a / b) for a, b in zip(p, q) if a > 0.0)


def barycenter(beliefs: list[list[float]], weights: list[float]) -> list[float]:
    """Minimiser of sum w_i KL(P_i, Q): the normalised weighted geometric mean."""
    k = len(beliefs[0])
    logq = [sum(w * math.log(p[x]) for p, w in zip(beliefs, weights)) for x in range(k)]
    top = max(logq)
    return normalise([math.exp(v - top) for v in logq])


def pooled_update(p: list[float], q: list[float], lam: float) -> list[float]:
    a = 1.0 / (1.0 + lam)
    return normalise([q[x] ** a * p[x] ** (1.0 - a) for x in range(len(p))])


def centred_log_dev(p: list[float], q: list[float]) -> list[float]:
    y = [math.log(a) - math.log(b) for a, b in zip(p, q)]
    m = sum(y) / len(y)
    return [v - m for v in y]


BELIEFS0 = [  # state 0 is the true one; four of six agents favour state 1
    [0.70, 0.20, 0.10],
    [0.10, 0.80, 0.10],
    [0.05, 0.85, 0.10],
    [0.10, 0.75, 0.15],
    [0.60, 0.25, 0.15],
    [0.08, 0.80, 0.12],
]
CAPTOR = [0.02, 0.03, 0.95]  # confident in state 2, which no other agent favours


def a_all_update() -> dict:
    n = len(BELIEFS0)
    w = [1.0 / n] * n
    out: dict = {"arithmetic_mean_belief_in_true_state": rnd(sum(b[0] for b in BELIEFS0) / n)}
    for lam in (0.25, 1.0, 4.0):
        beliefs = [b[:] for b in BELIEFS0]
        q0 = barycenter(beliefs, w)
        drift, pairs, falls, ratio = 0.0, 0, 0, 0.0
        for t in range(40):
            q = barycenter(beliefs, w)
            drift = max(drift, max(abs(a - b) for a, b in zip(q, q0)))
            new = [pooled_update(p, q, lam) for p in beliefs]
            for p, p2 in zip(beliefs, new):
                if kl(p, q) > 1e-12:
                    pairs += 1
                    falls += kl(p2, q) < kl(p, q)
            if t == 0:
                d0 = max(abs(v) for v in centred_log_dev(beliefs[0], q))
                d1 = max(abs(v) for v in centred_log_dev(new[0], q))
                ratio = d1 / d0
            beliefs = new
        out[f"lambda={lam}"] = {
            "reference_true_state": rnd(q0[0]),
            "reference_drift_over_40_steps_below_1e-9": drift < 1e-9,
            "agent_steps_counted": pairs,
            "agent_steps_with_falling_divergence": falls,
            "contraction_measured": rnd(ratio),
            "contraction_lambda_over_1_plus_lambda": rnd(lam / (1.0 + lam)),
            "belief_in_true_state_after_40_steps": rnd(sum(b[0] for b in beliefs) / n),
        }
    return out


def a_captor() -> dict:
    lam = 1.0
    out: dict = {}
    for wa in (0.01, 0.05, 0.2, 0.5):
        others = [b[:] for b in BELIEFS0[1:]]
        w = [wa] + [(1.0 - wa) / len(others)] * len(others)
        steps_to, monotone, prev, factor = None, True, 0.0, 0.0
        for t in range(1, 6001):
            q = barycenter([CAPTOR, *others], w)
            d = kl(CAPTOR, q)
            if t > 1 and d > prev + 1e-15:
                monotone = False
            prev = d
            new = [pooled_update(p, q, lam) for p in others]
            if t == 5:
                def mean_dev(group: list[list[float]]) -> float:
                    devs = [centred_log_dev(p, CAPTOR) for p in group]
                    return max(abs(sum(dv[x] for dv in devs) / len(devs)) for x in range(3))

                factor = mean_dev(new) / mean_dev(others)
            others = new
            tv = max(0.5 * sum(abs(a - b) for a, b in zip(p, CAPTOR)) for p in others)
            if steps_to is None and tv < 0.01:
                steps_to = t
        out[f"weight={wa}"] = {
            "steps_until_all_within_0.01_of_captor": steps_to,
            "captor_divergence_fell_at_every_step": monotone,
            "contraction_measured": rnd(factor),
            "contraction_1_minus_w_over_1_plus_lambda": rnd(1.0 - wa / (1.0 + lam)),
            "group_belief_in_true_state_at_end": rnd(sum(p[0] for p in others) / len(others)),
        }
    return out


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def log_sigmoid(x: float) -> float:
    return -math.log1p(math.exp(-x)) if x > 0.0 else x - math.log1p(math.exp(x))


def kl2(p: float, x: float) -> float:
    """KL between a binary belief p and the binary belief with log-odds x."""
    return p * (math.log(p) - log_sigmoid(x)) + (1.0 - p) * (math.log(1.0 - p) - log_sigmoid(-x))


def a_evidence() -> dict:
    lam, e, n_others, steps = 1.0, 0.1, 5, 2000
    a = math.log(0.05 / 0.95)  # the captor gives the true state 0.05
    p_a = sigmoid(a)
    out: dict = {"captor_belief_in_true_state": 0.05, "evidence_per_step_log_odds": e}
    for wa in (0.0, 0.05, 0.2, 0.5):
        x = [0.0] * n_others
        pool_d: list[float] = []
        for _ in range(steps):
            xbar = sum(x) / n_others
            q = wa * a + (1.0 - wa) * xbar
            pool_d.append(kl2(p_a, q))
            x = [(q + lam * xi) / (1.0 + lam) + e for xi in x]
        final = sigmoid(sum(x) / n_others)
        row: dict = {"group_belief_in_true_state_after_2000": rnd(final)}
        if wa > 0.0:
            row["fixed_point_predicted"] = rnd(sigmoid(a + e * (1.0 + lam) / wa))
            row["captor_divergence_from_pool_step_0"] = rnd(pool_d[0])
            row["captor_divergence_from_pool_step_100"] = rnd(pool_d[100])
            row["verdict_of_criterion_with_pooled_reference"] = (
                "stable" if pool_d[100] < pool_d[0] else "unstable"
            )
        out[f"captor_weight={wa}"] = row
    ref = [kl2(p_a, e * t) for t in range(0, 201)]
    out["evidence_only_reference"] = {
        "captor_divergence_step_0_10_100": [rnd(ref[0]), rnd(ref[10]), rnd(ref[100])],
        "rises_at_every_step": all(b > a_ for a_, b in zip(ref, ref[1:])),
    }
    out["weight_above_which_the_pool_follows_the_captor"] = rnd(e * (1.0 + lam) / (0.0 - a))
    return out


def a_veto() -> dict:
    five = [[0.90, 0.05, 0.05]] * 5
    one = [1e-6, 0.5, 0.5 - 1e-6]
    q = barycenter([*five, one], [1.0 / 6] * 6)
    return {
        "five_agents_give_true_state": 0.9,
        "one_agent_gives_true_state": 1e-6,
        "geometric_reference_true_state": rnd(q[0]),
        "arithmetic_mean_true_state": rnd((5 * 0.9 + 1e-6) / 6),
    }


def block_a() -> dict:
    return {
        "all_update": a_all_update(),
        "one_agent_never_updates": a_captor(),
        "with_evidence": a_evidence(),
        "one_near_zero": a_veto(),
    }


# --------------------------------------------------------------------------- block B


def c_failing(t: float) -> float:
    return 0.9 - 0.08 * t if t <= 10.0 else 0.1


def log_weight_gap(t: float, eta: float) -> float:
    """log(w_1 / w_other) under eq. 13 as printed: -eta * integral of (C_other - C_1)."""
    integral = 0.04 * t * t if t <= 10.0 else 4.0 + 0.8 * (t - 10.0)
    return -eta * integral


def phi(t: float, mode: str, eta: float = 1.0) -> float:
    c1 = c_failing(t)
    if mode == "fixed":
        w1 = 1.0
    elif mode == "printed":
        w1 = math.exp(log_weight_gap(t, eta))
    else:  # sign of eq. 13 reversed
        w1 = math.exp(-log_weight_gap(t, eta))
    return (w1 * c1 + 4.0 * 0.9) / (w1 + 4.0)


def gate(value: float, target: float = 0.9, width: float = 0.1) -> float:
    return math.exp(-((value - target) ** 2) / (2.0 * width * width))


def block_b() -> dict:
    dt, horizon = 0.01, 40.0
    steps = int(horizon / dt)
    out: dict = {"gate_at_index": {str(v): rnd(gate(v)) for v in (0.9, 0.8, 0.7, 0.6, 0.4)}}
    for mode in ("fixed", "printed", "reversed"):
        low, low_t, pain, pain_ungated = 1.0, 0.0, 0.0, 0.0
        prev = phi(0.0, mode)
        for k in range(1, steps + 1):
            t = k * dt
            cur = phi(t, mode)
            if cur < low:
                low, low_t = cur, t
            fall = max(0.0, prev - cur)
            pain += fall * gate(0.5 * (prev + cur))
            pain_ungated += fall
            prev = cur
        out[mode] = {
            "index_at_t_10": rnd(phi(10.0, mode)),
            "index_at_t_40": rnd(phi(40.0, mode)),
            "lowest_index": rnd(low),
            "time_of_lowest": rnd(low_t, 2),
            "pain_summed": rnd(pain),
            "fall_summed_without_gate": rnd(pain_ungated),
        }
    # eq. 13 without the normalisation the text requires: every weight decays
    w_other = 0.2 * math.exp(-0.1 * 40.0)
    w_fail = 0.2 * math.exp(-(0.1 * 40.0 + 4.0 + 0.8 * 30.0))
    out["printed_without_normalisation_index_at_t_40"] = rnd(4 * w_other * 0.9 + w_fail * 0.1)
    alpha, beta = 0.05, 0.1
    out["damage_equation"] = {
        "stress_alpha": alpha,
        "repair_beta": beta,
        "steady_damage_alpha_over_beta": rnd(alpha / beta),
        "half_life_of_damage_once_stress_stops": rnd(math.log(2.0) / beta),
        "death_iff_alpha_over_beta_exceeds_lethal_level": True,
    }
    return out


# --------------------------------------------------------------------------- block C

RHO, HARVEST, SUB = 0.05, 0.02, 10
MSY = RHO / 4.0


def harvest_run(policy: str, steps: int, d_t: float = 0.5, eps: float = 0.1, delay: int = 0, r0: float = 1.0) -> dict:
    """Stock R on dR/dt = rho R (1 - R) - h (Theorem 1 of the paper, K = 1); damage = 1 - R."""
    r, expanding, total, collapse = r0, True, 0.0, None
    seen = [1.0 - r0] * (delay + 1)
    marks: dict[int, float] = {}
    for step in range(1, steps + 1):
        if policy == "threshold":
            reading = seen[-(delay + 1)]
            if expanding and reading > d_t + eps:
                expanding = False
            elif not expanding and reading < d_t - eps:
                expanding = True
        for _ in range(SUB):
            if r <= 0.0:
                break
            if policy == "proportional":
                h = 0.5 * RHO * r
            elif policy == "constant_msy":
                h = MSY
            else:
                h = HARVEST if expanding else 0.0
            total += h / SUB
            r += (RHO * r * (1.0 - r) - h) / SUB
            if r <= 0.0:
                r = 0.0
                collapse = step
        seen.append(1.0 - r)
        if len(seen) > delay + 1:
            seen.pop(0)
        if step in (1000, 5000, 10000):
            marks[step] = total
    return {"total": total, "collapse": collapse, "marks": marks, "final_stock": r}


def block_c() -> dict:
    out: dict = {"regeneration": RHO, "harvest_when_expanding": HARVEST, "maximum_sustainable_yield": MSY}
    eo = harvest_run("expansion", 10000)
    ta = harvest_run("threshold", 10000)
    out["expansion_only"] = {"collapse_step": eo["collapse"], "total_yield": rnd(eo["total"])}
    out["threshold_0.5"] = {
        "collapse_step": ta["collapse"],
        "yield_per_step_over_10000": rnd(ta["total"] / 10000),
        "share_of_maximum_sustainable_yield": rnd(ta["total"] / 10000 / MSY),
    }
    out["ratio_threshold_over_expansion_by_horizon"] = {
        str(h): rnd(ta["marks"][h] / eo["marks"][h], 3) for h in (1000, 5000, 10000)
    }
    horizon_152 = None
    for h in range(50, 2001):
        a = harvest_run("threshold", h)["total"]
        b = harvest_run("expansion", h)["total"]
        if a / b >= 1.52:
            horizon_152 = h
            break
    out["first_horizon_with_ratio_1.52"] = horizon_152
    grid = [rnd(0.05 * k, 2) for k in range(2, 18)]
    sweep: dict = {}
    for delay in (0, 20, 50):
        rows = {}
        for d_t in grid:
            run = harvest_run("threshold", 10000, d_t=d_t, delay=delay)
            rows[str(d_t)] = (rnd(run["total"] / 10000), run["collapse"])
        alive = {k: v[0] for k, v in rows.items() if v[1] is None}
        best = max(alive, key=lambda k: alive[k])
        sweep[f"delay={delay}"] = {
            "best_threshold": float(best),
            "yield_per_step_at_best": alive[best],
            "yield_per_step_at_0.5": rows["0.5"][0],
            "collapse_step_at_0.5": rows["0.5"][1],
            "thresholds_that_collapse": [float(k) for k, v in rows.items() if v[1] is not None],
        }
    out["threshold_sweep"] = sweep
    out["sliding_limit_yield_rho_Dt_1_minus_Dt"] = {str(d): rnd(RHO * d * (1.0 - d)) for d in (0.3, 0.42, 0.5, 0.7)}
    for name, policy in (("constant_at_msy", "constant_msy"), ("proportional_rho_over_2", "proportional")):
        rows = {}
        for r0 in (1.0, 0.45):
            run = harvest_run(policy, 10000, r0=r0)
            last = harvest_run(policy, 9000, r0=r0)
            rows[f"start={r0}"] = {
                "collapse_step": run["collapse"],
                "yield_per_step_last_1000": rnd((run["total"] - last["total"]) / 1000),
            }
        out[name] = rows
    return out


# --------------------------------------------------------------------------- block D


def block_d() -> dict:
    v_good, v_bad = 0.9, 0.2
    shares = (0.40, 0.25, 0.20, 0.10, 0.05)
    out: dict = {"honest_score_good": v_good, "honest_score_bad": v_bad, "domain_shares": list(shares)}
    for theta in (0.5, 0.6, 0.7, 0.8):
        block = max(0.0, 1.0 - theta / v_good)  # hostile weight scoring 0 in one domain
        force = (theta - v_bad) / (1.0 - v_bad)  # hostile weight scoring 1, needed in every domain
        accepted_at_30 = 0.7 * v_good > theta
        out[f"threshold={theta}"] = {
            "share_of_one_domain_that_blocks": rnd(block),
            "share_of_every_domain_that_forces": rnd(force),
            "cheapest_block_as_share_of_all_weight": rnd(block * min(shares)),
            "good_constraint_passes_with_30_percent_hostile_in_a_domain": accepted_at_30,
        }
    out["probability_good_constraint_passes_if_each_domain_passes_with_0.95"] = {
        str(k): rnd(0.95**k) for k in (1, 3, 5, 10, 20)
    }
    return out


# --------------------------------------------------------------------------- block E


def pearson(xs: list[float], ys: list[float]) -> float:
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    return sxy / math.sqrt(sxx * syy)


def block_e() -> dict:
    table = {  # transition: (ratio of information density, observed years, "CUB" years as printed)
        "agricultural": (1e3, 2000.0, 1e3),
        "industrial": (1e2, 100.0, 1e2),
        "digital": (1e4, 50.0, 50.0),
    }
    law = {}
    for name, (ratio, seen, printed) in table.items():
        value = 1e3 / math.sqrt(ratio / 1e2)
        law[name] = {
            "eq_43_years": rnd(value, 1),
            "observed_years": seen,
            "printed_model_years": printed,
            "eq_43_over_observed": rnd(value / seen, 3),
            "eq_43_over_printed": rnd(value / printed, 3),
        }
    logs_x = [math.log10(v[0]) for v in table.values()]
    logs_y = [math.log10(v[1]) for v in table.values()]
    r_table = pearson([0.45, 0.62, 0.68, 0.28], [2.0, 2.3, 2.4, 1.4])
    growth, years = 1e4, 50.0
    return {
        "scaling_law_eq_43": law,
        "correlation_log_ratio_log_observed_time": rnd(pearson(logs_x, logs_y), 4),
        "critical_density_agricultural_bit_per_km2_year": 1e8,
        "critical_density_digital_bit_per_km2_year": 5e16 * 1e6,
        "critical_density_ratio": 5e16 * 1e6 / 1e8,
        "table_VI_correlation_recomputed": rnd(r_table, 4),
        "table_VI_correlation_printed": 0.76,
        "two_sided_p_with_four_points_is_1_minus_r": {
            "recomputed": rnd(1.0 - r_table, 4),
            "printed_value": rnd(1.0 - 0.76, 4),
            "r_needed_for_p_0.05": 0.95,
        },
        "correlation_length_at_10_rho_crit_over_2_rho_crit": rnd(9.0**-0.6, 4),
        "eq_42_integral_years_if_density_starts_at_critical": rnd(years / math.log(growth) * (1.0 - 1.0 / growth), 3),
        "eq_42_printed_years": 50,
        "symbiotic_base_income_euro_per_month": rnd(0.7 * 27.5e9 / (60e6 * 12), 2),
        "symbiotic_base_income_printed": 321,
        "symbiotic_roi_eq_27_percent": rnd((41.25 + 50.0) / 27.5 * 100, 1),
        "symbiotic_roi_abstract_percent": 180,
        "quantifying_expansion_only_final_coherence_implied_by_34_percent": rnd(0.71 / 1.34, 3),
        "quantifying_collapse_defined_below": 0.2,
        "quantifying_threshold_0.65_over_that": rnd(0.65 / (0.71 / 1.34) - 1.0, 3),
    }


# --------------------------------------------------------------------------- block F


def block_f(rng: random.Random) -> dict:
    beta, s, dt, steps, runs = 1.0, 0.5, 0.1, 100, 20000
    t = dt * steps
    sd_phase = 2.0 * beta * s * dt * math.sqrt(steps)  # phase = 2 beta sum(v_k) dt, hbar = 1
    re = sum(math.cos(rng.gauss(0.0, sd_phase)) for _ in range(runs)) / runs
    return {
        "qubit": "H = 0, coupling beta V sigma_z, start (|0> + |1>) / sqrt(2), hbar = 1",
        "fixed_real_V_coherence_modulus": 1.0,
        "noisy_V_mean_coherence_simulated": rnd(2.0 * 0.5 * re, 4),
        "noisy_V_mean_coherence_formula": rnd(math.exp(-2.0 * beta**2 * s**2 * dt * t), 4),
        "population_of_state_0_start_and_end": [0.5, 0.5],
        "collapse_weight_exp_minus_entropy_for_pure_outcomes": "equal for all outcomes (entropy 0)",
        "born_weights_for_amplitudes_squared_0.8_0.2": [0.8, 0.2],
    }


# --------------------------------------------------------------------------- block G


def peak(g: list[float]) -> float:
    return math.exp(-0.5 * sum(x * x for x in g))


def edd_walk(n: int, steps: int, mode: str, rng: random.Random) -> float:
    g = [2.0 / math.sqrt(n)] * n
    f, sigma = peak(g), 0.1
    for _ in range(steps):
        scale = 0.1 * (1.0 - f) if mode != "one_fifth" else sigma
        cand = [x + scale * rng.gauss(0.0, 1.0) for x in g]
        fc = peak(cand)
        if mode == "printed":
            g, f = cand, fc
            continue
        better = fc > f
        if better:
            g, f = cand, fc
        if mode == "one_fifth":
            sigma *= math.exp(0.2 * ((1.0 if better else 0.0) - 0.2))
    return f


def g_update_rule(rng: random.Random) -> dict:
    out: dict = {"starting_fitness": rnd(math.exp(-2.0))}
    for n in (1, 10, 100):
        out[f"dimensions={n}"] = {
            mode: rnd(sum(edd_walk(n, 1500, mode, rng) for _ in range(30)) / 30, 4)
            for mode in ("printed", "selection", "one_fifth")
        }
    return out


BITS, HALF, LOW = 32, 16, (1 << 16) - 1


def flip_mask(p: float, rng: random.Random) -> int:
    mask, i, lq = 0, -1, math.log(1.0 - p)
    while True:
        i += 1 + int(math.log(1.0 - rng.random()) / lq)
        if i >= BITS:
            return mask
        mask |= 1 << i


def ones(x: int) -> int:
    return bin(x).count("1")


def fitness(x: int, w1: float, w2: float, high_target_ones: bool = True) -> float:
    high = ones(x >> HALF)
    return w1 * ones(x & LOW) / HALF + w2 * (high if high_target_ones else HALF - high) / HALF


def fractal(v: float) -> float:
    return sum(0.5 / (n * n) * v**n for n in (1, 2, 3))


def printed_script(rng: random.Random, size: int = 1000, generations: int = 500) -> list[float]:
    pop = [rng.getrandbits(BITS) for _ in range(size)]
    w1, w2, history = 0.5, 0.5, []
    for gen in range(generations):
        if gen % 50 == 0 and gen > 0:
            w1, w2, sigma = 0.7, 0.3, 0.2
        else:
            sigma = 0.1
        pop = [x ^ flip_mask(sigma, rng) for x in pop]
        scored = sorted(((fitness(x, w1, w2), i) for i, x in enumerate(pop)))
        mean = sum(s for s, _ in scored) / size
        rate = 0.01 * (1.0 + fractal(mean))
        parents = [pop[i] for _, i in scored[size // 2 :]]
        children = [parents[int(rng.random() * len(parents))] ^ flip_mask(rate, rng) for _ in range(size - len(parents))]
        pop = parents + children
        history.append(mean)
    return history


def g_printed_script(rng: random.Random) -> dict:
    runs = [printed_script(rng) for _ in range(3)]
    mean = [sum(r[g] for r in runs) / len(runs) for g in range(len(runs[0]))]

    def span(a: int, b: int) -> float:
        return sum(mean[a : b + 1]) / (b - a + 1)

    all_ones = (1 << BITS) - 1
    return {
        "mean_fitness_at_generation": {str(g): rnd(mean[g], 4) for g in (0, 5, 10, 20, 49, 50, 51, 60, 99, 250, 499)},
        "mean_over_40_49": rnd(span(40, 49), 4),
        "mean_over_90_99": rnd(span(90, 99), 4),
        "mean_over_440_449": rnd(span(440, 449), 4),
        "relative_change_generation_50": rnd(mean[50] / mean[49] - 1.0, 4),
        "relative_change_generation_51": rnd(mean[51] / mean[50] - 1.0, 4),
        "fitness_60_over_49": rnd(mean[60] / mean[49], 4),
        "optimum_under_weights_0.5_0.5_and_0.7_0.3": "all ones in both (fitness 1.0)",
        "fitness_all_ones": [fitness(all_ones, 0.5, 0.5), rnd(fitness(all_ones, 0.7, 0.3))],
        "largest_factor_of_the_fractal_term_on_the_mutation_rate": rnd(1.0 + fractal(1.0), 4),
    }


def moving_optimum(rng: random.Random, mode: str, size: int = 500, generations: int = 300) -> tuple[list[float], list[float]]:
    pop = [(rng.getrandbits(BITS), 0.1 if mode != "fixed_0.01" else 0.01) for _ in range(size)]
    target, fit_hist, rate_hist = True, [], []
    for gen in range(generations):
        if gen % 50 == 0 and gen > 0:
            target = not target
        pop = [(x ^ flip_mask(s, rng), s) for x, s in pop]
        scored = sorted(((fitness(x, 0.7, 0.3, target), i) for i, (x, _) in enumerate(pop)))
        fit_hist.append(sum(s for s, _ in scored) / size)
        rate_hist.append(sum(s for _, s in pop) / size)
        parents = [pop[i] for _, i in scored[size // 2 :]]
        children = []
        for _ in range(size - len(parents)):
            x, s = parents[int(rng.random() * len(parents))]
            if mode == "inherited":
                s = min(0.5, max(0.001, s * math.exp(0.2 * rng.gauss(0.0, 1.0))))
            children.append((x ^ flip_mask(0.01, rng), s))
        pop = parents + children
    return fit_hist, rate_hist


def g_moving_optimum(rng: random.Random) -> dict:
    out: dict = {}
    for mode in ("fixed_0.1", "fixed_0.01", "inherited"):
        fits, rates = [], []
        for _ in range(2):
            f, r = moving_optimum(rng, mode)
            fits.append(f)
            rates.append(r)
        fit = [sum(f[g] for f in fits) / 2 for g in range(300)]
        rate = [sum(r[g] for r in rates) / 2 for g in range(300)]
        row: dict = {"mean_fitness_generations_50_299": rnd(sum(fit[50:]) / 250, 4)}
        if mode == "inherited":
            before = sum(sum(rate[s - 10 : s]) for s in (100, 150, 200, 250)) / 40
            after = sum(sum(rate[s + 1 : s + 11]) for s in (100, 150, 200, 250)) / 40
            row["flip_rate_at_generation_49"] = rnd(rate[49], 4)
            row["flip_rate_ten_generations_before_a_shift"] = rnd(before, 4)
            row["flip_rate_ten_generations_after_a_shift"] = rnd(after, 4)
            row["after_over_before"] = rnd(after / before, 3)
        out[mode] = row
    return out


def main() -> None:
    rng = random.Random(SEED)
    result = {
        "run": "M9",
        "seed": SEED,
        "A_alignment_criterion": block_a(),
        "B_coherence_index_and_pain": block_b(),
        "C_damage_threshold": block_c(),
        "D_attna_acceptance_rule": block_d(),
        "E_arithmetic_of_the_documents": block_e(),
        "F_quantum_term": block_f(rng),
        "G1_update_without_selection": g_update_rule(rng),
        "G2_printed_script": g_printed_script(rng),
        "G3_moving_optimum_inherited_rate": g_moving_optimum(rng),
    }
    text = json.dumps(result, indent=1, sort_keys=True)
    (HERE / "result.json").write_text(text + "\n", encoding="utf-8")
    print(len(text), "characters written to result.json")


if __name__ == "__main__":
    main()
