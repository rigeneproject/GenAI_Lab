"""Exploratory computation M8: Industry P-Q-B and Paradigm 6.0 put to the mathematical mode.

The maintainer asked (2026-12-01, 11:50) that the laboratory, in its mathematical mode
(version 1 of `docs/Architettura matematica del GenAI Lab.txt`), analyse and develop the
industrial model "Industry P-Q-B" and "Paradigm 6.0" as described in
`docs/industrypqb_paradigm6/` (T002 framework note, the T007 publication edition, the
Manifesto v2.0). In that mode nothing is solved by agents: each claim of the documents is
turned into a condition, and the comparisons that the documents themselves call for and do
not contain are computed in a model whose every parameter is an assumption.

Five blocks. Blocks A and D are the two comparisons the documents ask for: the four-way
ablation of T002 section 3 (P-only, P+Q, P+B, P+Q+B) and the resilience test of
requirement R4 of the Manifesto (hexagonal partition against hub-and-spoke).

A. The ablation, on the worked example of T002 (a filter material). A campaign draws
   candidates from a large pool. A candidate has two hidden properties: affinity (a) and
   kinetics at the specified flow (k); it meets the target iff both hold. P gives a free
   binary signal on a (the classical surrogate). Q gives a second, independent binary
   signal on a, at a price per candidate. A physical trial costs 1 and ends on an exact
   reference assay. With B, a failing trial is flagged early (it then costs phi) unless B
   misses it; B also flags a good candidate at a false-positive rate; on a flag P may pay
   a reference assay to confirm it, or trust it. After a failure P may buy one rescue
   trial (lower flow and redesign), which succeeds with a fixed probability iff a holds:
   this is the "kinetic hypothesis" of the document. P minimises the expected cost per
   qualified material; the policy is found exactly (Dinkelbach iteration on a ratio of
   two sums over all outcomes; nothing is drawn at random).
B. Clause 5.1 (C6) as a rule on transitions: what it guarantees along a sequence.
C. Clause 5.2 (C7): the propagation over a horizon H against its limit for H to infinity.
D. Requirement R4: algebraic connectivity and largest component under removal of 30 % of
   the cells, for a hexagonal patch, a star, a two-level hub-and-spoke tree and a random
   graph of degree 6. Requirement on resonance: the order parameter of independent phases.
E. Clause 5.3 (C8): the redundancy factor against "N+2".

Expectations, written before the first run of this file:
X1.  Base case, cost per qualified material: P-only > P+B > P+Q > P+Q+B, and the full
     triad at least 40 % below P-only.
X2.  The savings are sub-additive: (P - PQB) < (P - PQ) + (P - PB).
X3.  Physical trials per qualified material with P+B are within 5 % of P-only, while its
     cost is at least 25 % lower: the primary outcome of T002 does not see B.
X4.  In P+Q+B a flag of B is confirmed by a reference assay when P and Q both say "binds"
     and is trusted otherwise; in P+B a flag is never confirmed.
X5.  B's false-positive rate four times the believed one (0.20 against 0.05), unknown to
     P: P+B loses at least half of its advantage over P-only; P+Q+B loses less than a
     quarter of its advantage over P+Q.
X6.  With the surrogate wrong 25 % of the time, Q wrong 35 % of the time is not worth
     0.02 per candidate; Q wrong 10 % of the time is worth more than 0.5.
X7.  The rescue trial is never bought in P-only and P+B, and is bought in P+Q and P+Q+B
     after a failure with both signals positive.
X8.  Algebraic connectivity: the hexagonal patch is below the star (1) at 37, 127 and 271
     cells; the random graph of degree 6 is above 1.
X9.  Random removal of 30 %: the hexagonal patch of 127 keeps at least 90 % of the
     surviving cells in one component on average; the star keeps 70 % on average.
X10. Targeted removal of 30 %: by degree, the hexagonal patch keeps a component of at
     least 60 % of the original cells; by cutting rows, at most 25 %; the star and the
     tree keep a component of one cell.
X11. Independent uniform phases: mean order parameter within 5 % of 0.886/sqrt(N) from
     N = 19 on, and above 0.3 at N = 7.
X12. A proposal that relieves the economic domain and adds 0.01 per step to the climatic
     one is accepted by rule 1 of clause 5.2 at H = 6 and rejected at H = 48; its
     collateral for H to infinity is at least twice the limit.

Requested by the maintainer on 2026-12-01. No model is called, nothing is spent, nothing
is admitted (R2, R13). Every number in the parameter tables is an assumption of the
builder. Standard library only (R21); bounded (R25).
"""

from __future__ import annotations

import itertools
import json
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 8
KEYS = ("cost", "succ", "trials", "time", "early", "confirms", "q_buys", "lost_good")


def rnd(x: float, n: int = 6) -> float:
    return round(float(x), n)


# --------------------------------------------------------------------------- block A

BASE = {
    "p_a": 0.30,  # prior: affinity adequate
    "p_k": 0.60,  # prior: kinetics adequate at the specified flow
    "e_p": 0.25,  # error of the classical surrogate on a
    "e_q": 0.10,  # error of the quantum estimate on a
    "c_q": 0.05,  # marginal price of one quantum estimate (a full trial costs 1)
    "rho_r": 0.80,  # success of the rescue trial when a holds
    "fn": 0.10,  # B misses a failing trial
    "fp": 0.05,  # B flags a good candidate
    "phi": 0.40,  # cost and duration of a trial stopped on a flag
    "c_ref": 0.15,  # reference assay bought to confirm a flag
    "c_b": 0.02,  # B, per trial
}

CONFIGS = {"P": (False, False), "P+Q": (True, False), "P+B": (False, True), "P+Q+B": (True, True)}


def zero() -> dict[str, float]:
    return dict.fromkeys(KEYS, 0.0)


def add(into: dict[str, float], other: dict[str, float], w: float = 1.0) -> None:
    for key in KEYS:
        into[key] += w * other[key]


def likelihood(sig: int | None, err: float, a: int) -> float:
    if sig is None:
        return 1.0
    return 1.0 - err if sig == a else err


def posterior(par: dict[str, float], s_p: int, s_q: int | None) -> float:
    l1 = likelihood(s_p, par["e_p"], 1) * likelihood(s_q, par["e_q"], 1)
    l0 = likelihood(s_p, par["e_p"], 0) * likelihood(s_q, par["e_q"], 0)
    return par["p_a"] * l1 / (par["p_a"] * l1 + (1.0 - par["p_a"]) * l0)


def rescue(w_total: float, w_a: float, par: dict[str, float], use_b: bool) -> dict[str, float]:
    """One rescue trial bought on a branch of weight w_total, of which w_a has a = 1."""
    out = zero()
    if w_total <= 0.0:
        return out
    w_s = w_a * par["rho_r"]
    w_f = w_total - w_s
    out["trials"] = w_total
    out["succ"] = w_s
    if use_b:
        t_f = (1.0 - par["fn"]) * par["phi"] + par["fn"]
        out["cost"] = w_s * (1.0 + par["fp"] * par["c_ref"]) + w_f * t_f + w_total * par["c_b"]
        out["time"] = w_s + w_f * t_f
        out["early"] = w_f * (1.0 - par["fn"])
        out["confirms"] = w_s * par["fp"]
    else:
        out["cost"] = w_total
        out["time"] = w_total
    return out


def trial(pi: float, sub: tuple[str, bool, bool], par: dict[str, float], use_b: bool) -> dict[str, float]:
    """One physical trial of a candidate with P(a = 1) = pi under the sub-policy
    (on a flag: 'trust' or 'confirm'; rescue after a known failure; rescue after a
    trusted flag)."""
    on_flag, resc_known, resc_trusted = sub
    good = pi * par["p_k"]
    a_only = pi * (1.0 - par["p_k"])
    fail = 1.0 - good
    out = zero()
    out["trials"] = 1.0
    if not use_b:
        out["cost"] = 1.0
        out["time"] = 1.0
        out["succ"] = good
        if resc_known:
            add(out, rescue(fail, a_only, par, use_b))
        return out
    fp, fn, phi, c_ref = par["fp"], par["fn"], par["phi"], par["c_ref"]
    out["cost"] = par["c_b"]
    known_w = known_a = trusted_w = trusted_a = 0.0
    # good candidate, no flag
    w = good * (1.0 - fp)
    out["cost"] += w
    out["time"] += w
    out["succ"] += w
    # good candidate, flagged
    w = good * fp
    if on_flag == "confirm":
        out["cost"] += w * (1.0 + c_ref)
        out["time"] += w
        out["succ"] += w
        out["confirms"] += w
    else:
        out["cost"] += w * phi
        out["time"] += w * phi
        out["early"] += w
        out["lost_good"] += w
        trusted_w += w
        trusted_a += w
    # failing candidate, flagged
    w = fail * (1.0 - fn)
    w_a = a_only * (1.0 - fn)
    out["time"] += w * phi
    out["early"] += w
    if on_flag == "confirm":
        out["cost"] += w * (phi + c_ref)
        out["confirms"] += w
        known_w += w
        known_a += w_a
    else:
        out["cost"] += w * phi
        trusted_w += w
        trusted_a += w_a
    # failing candidate, missed by B: the reference assay at the end exposes it
    w = fail * fn
    out["cost"] += w
    out["time"] += w
    known_w += w
    known_a += a_only * fn
    if resc_known:
        add(out, rescue(known_w, known_a, par, use_b))
    if resc_trusted:
        add(out, rescue(trusted_w, trusted_a, par, use_b))
    return out


def sub_policies(use_b: bool) -> list[tuple[str, bool, bool]]:
    if not use_b:
        return [("trust", False, False), ("trust", True, False)]
    return [(f, rk, rt) for f in ("trust", "confirm") for rk in (False, True) for rt in (False, True)]


def p_signal(par: dict[str, float], s_p: int) -> float:
    return par["p_a"] * likelihood(s_p, par["e_p"], 1) + (1 - par["p_a"]) * likelihood(s_p, par["e_p"], 0)


def p_q_given_p(par: dict[str, float], s_p: int, s_q: int) -> float:
    pi = posterior(par, s_p, None)
    return pi * likelihood(s_q, par["e_q"], 1) + (1 - pi) * likelihood(s_q, par["e_q"], 0)


def evaluate(policy: dict, par: dict[str, float], use_b: bool) -> dict[str, float]:
    """Expected figures per candidate drawn, for a fixed policy, under the parameters par."""
    out = zero()
    for s_p in (0, 1):
        w_p = p_signal(par, s_p)
        act = policy["entry"][s_p]
        if act == "trial":
            add(out, trial(posterior(par, s_p, None), policy["sub"][(s_p, None)], par, use_b), w_p)
        elif act == "q":
            out["cost"] += w_p * par["c_q"]
            out["q_buys"] += w_p
            for s_q in (0, 1):
                if policy["after_q"][(s_p, s_q)] == "trial":
                    w = w_p * p_q_given_p(par, s_p, s_q)
                    add(out, trial(posterior(par, s_p, s_q), policy["sub"][(s_p, s_q)], par, use_b), w)
    return out


def best_response(c: float, par: dict[str, float], use_q: bool, use_b: bool) -> dict:
    """The policy that minimises cost - c * success per candidate, c the cost to go."""
    policy: dict = {"entry": {}, "after_q": {}, "sub": {}}
    value: dict = {}
    for s_p in (0, 1):
        for s_q in (None, 0, 1):
            pi = posterior(par, s_p, s_q)
            best = None
            for sub in sub_policies(use_b):
                st = trial(pi, sub, par, use_b)
                v = st["cost"] - c * st["succ"]
                if best is None or v < best[0] - 1e-12:
                    best = (v, sub)
            assert best is not None
            value[(s_p, s_q)] = best[0]
            policy["sub"][(s_p, s_q)] = best[1]
    for s_p in (0, 1):
        options = [(0.0, "skip"), (value[(s_p, None)], "trial")]
        if use_q:
            v_q = par["c_q"]
            for s_q in (0, 1):
                v = value[(s_p, s_q)]
                policy["after_q"][(s_p, s_q)] = "trial" if v < -1e-12 else "skip"
                v_q += p_q_given_p(par, s_p, s_q) * min(0.0, v)
            options.append((v_q, "q"))
        policy["entry"][s_p] = min(options, key=lambda o: o[0])[1]
    return policy


def iterate(par: dict[str, float], use_q: bool, use_b: bool, never_confirm: bool = False) -> tuple[dict, float]:
    """Dinkelbach iteration from above: the cost to go falls to the optimal ratio. At the
    optimum the best response is indifferent to skipping everything, so the last policy
    that lowered the ratio is the one kept."""
    c = 50.0
    kept: dict = {}
    for _ in range(200):
        policy = best_response(c, par, use_q, use_b)
        if never_confirm:
            for key, sub in policy["sub"].items():
                policy["sub"][key] = ("trust", sub[1], sub[2])
        st = evaluate(policy, par, use_b)
        if st["succ"] <= 0.0 or st["cost"] / st["succ"] >= c - 1e-13:
            break
        kept, c = policy, st["cost"] / st["succ"]
    return kept, c


def solve(par: dict[str, float], use_q: bool, use_b: bool) -> tuple[dict, float]:
    return iterate(par, use_q, use_b)


def describe(policy: dict, use_q: bool) -> dict:
    out: dict = {}
    for s_p in (0, 1):
        act = policy["entry"][s_p]
        key = f"P={'binds' if s_p else 'does not bind'}"
        if act == "skip":
            out[key] = "skip"
        elif act == "trial":
            out[key] = {"trial": list(policy["sub"][(s_p, None)])}
        else:
            out[key] = {"buy Q": {}}
            for s_q in (0, 1):
                k2 = f"Q={'binds' if s_q else 'does not bind'}"
                if policy["after_q"][(s_p, s_q)] == "trial":
                    out[key]["buy Q"][k2] = {"trial": list(policy["sub"][(s_p, s_q)])}
                else:
                    out[key]["buy Q"][k2] = "skip"
    return out


def per_success(st: dict[str, float]) -> dict[str, float]:
    s = st["succ"]
    return {
        "cost": rnd(st["cost"] / s),
        "physical_trials": rnd(st["trials"] / s),
        "trial_time": rnd(st["time"] / s),
        "trials_stopped_early": rnd(st["early"] / s),
        "reference_confirmations": rnd(st["confirms"] / s),
        "quantum_estimates": rnd(st["q_buys"] / s),
        "good_candidates_stopped_on_a_false_flag": rnd(st["lost_good"] / s),
        "candidates_drawn": rnd(1.0 / s),
    }


def ablation(par: dict[str, float]) -> dict:
    out: dict = {}
    for name, (use_q, use_b) in CONFIGS.items():
        policy, _ = solve(par, use_q, use_b)
        out[name] = per_success(evaluate(policy, par, use_b))
        out[name]["policy"] = describe(policy, use_q)
    c = {k: out[k]["cost"] for k in CONFIGS}
    out["savings"] = {
        "P+Q": rnd(c["P"] - c["P+Q"]),
        "P+B": rnd(c["P"] - c["P+B"]),
        "P+Q+B": rnd(c["P"] - c["P+Q+B"]),
        "interaction": rnd((c["P"] - c["P+Q+B"]) - (c["P"] - c["P+Q"]) - (c["P"] - c["P+B"])),
        "triad_against_best_partial": rnd(min(c["P"], c["P+Q"], c["P+B"]) - c["P+Q+B"]),
    }
    return out


def believed_against_true(believed: dict[str, float], true: dict[str, float]) -> dict:
    out: dict = {}
    for name, (use_q, use_b) in CONFIGS.items():
        pol_b, _ = solve(believed, use_q, use_b)
        pol_t, _ = solve(true, use_q, use_b)
        out[name] = {
            "as_believed": per_success(evaluate(pol_b, believed, use_b))["cost"],
            "unknown": per_success(evaluate(pol_b, true, use_b))["cost"],
            "known": per_success(evaluate(pol_t, true, use_b))["cost"],
            "good_stopped_unknown": per_success(evaluate(pol_b, true, use_b))[
                "good_candidates_stopped_on_a_false_flag"
            ],
            "policy_known": describe(pol_t, use_q),
        }
    return out


def break_even_price(par: dict[str, float], use_b: bool) -> float:
    """Largest marginal price at which buying Q still lowers the cost per success."""
    _, c_without = solve(par, False, use_b)
    lo, hi = 0.0, 5.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        _, c_with = solve({**par, "c_q": mid}, True, use_b)
        if c_with < c_without - 1e-10:
            lo = mid
        else:
            hi = mid
    return lo


def naive_b(par: dict[str, float]) -> dict:
    """B trusted on every flag: the workflow without the reference loop on flags."""
    out = {}
    for name in ("P+B", "P+Q+B"):
        use_q, use_b = CONFIGS[name]
        policy, _ = iterate(par, use_q, use_b, never_confirm=True)
        out[name] = per_success(evaluate(policy, par, use_b))["cost"]
    return out


def block_a() -> dict:
    out: dict = {"parameters": BASE, "base": ablation(BASE)}
    out["base"]["never_confirm_a_flag"] = naive_b(BASE)
    out["b_false_positives_0.20_believed_0.05"] = believed_against_true(BASE, {**BASE, "fp": 0.20})
    out["q_break_even_price"] = {
        f"e_q={e}": {
            "without_B": rnd(break_even_price({**BASE, "e_q": e}, False)),
            "with_B": rnd(break_even_price({**BASE, "e_q": e}, True)),
            "bits_per_estimate": rnd(1 + e * math.log2(e) + (1 - e) * math.log2(1 - e)),
        }
        for e in (0.05, 0.10, 0.20, 0.30, 0.35, 0.40)
    }
    out["good_surrogate_e_p_0.10"] = ablation({**BASE, "e_p": 0.10})
    out["no_early_stop_phi_1.0"] = ablation({**BASE, "phi": 1.0})
    out["early_stop_phi_0.2"] = ablation({**BASE, "phi": 0.2})
    out["rich_pool_p_a_0.60"] = ablation({**BASE, "p_a": 0.60})
    out["q_as_noisy_as_p_e_q_0.25"] = ablation({**BASE, "e_q": 0.25})
    return out


# --------------------------------------------------------------------------- block B

PILLARS = {"Earth": (0, 1, 2, 3), "Civ": (4, 5, 6, 7), "Infra": (8, 9, 10, 11)}
C6 = {"tau_axis": 0.40, "tau_mean": 0.50, "delta_sacrifice": 0.05}


def c6_rejects(pre: list[float], post: list[float], lim: dict[str, float]) -> str | None:
    """Clause 5.1 as written: the reason for rejection, or None."""
    for name, idx in PILLARS.items():
        if min(post[i] for i in idx) < lim["tau_axis"] - 1e-12:
            return f"BLOCKED_PILLAR_FLOOR axis ({name})"
        if sum(post[i] for i in idx) / 4.0 < lim["tau_mean"] - 1e-12:
            return f"BLOCKED_PILLAR_FLOOR mean ({name})"
        if min(post[i] - pre[i] for i in idx) < -lim["delta_sacrifice"] - 1e-12:
            return f"BLOCKED_CROSS_PILLAR_SACRIFICE ({name})"
    return None


def block_b() -> dict:
    out: dict = {"limits_assumed": C6}
    # 1. a sequence of transitions, each within the sacrifice limit
    state = [0.80] * 12
    steps = 0
    while True:
        nxt = list(state)
        nxt[0] = round(state[0] - C6["delta_sacrifice"], 10)  # ecology pays
        nxt[4] = min(1.0, round(state[4] + 0.02, 10))  # wellbeing gains
        if c6_rejects(state, nxt, C6) is not None:
            break
        state, steps = nxt, steps + 1
    out["sequence_of_small_sacrifices"] = {
        "accepted_transitions": steps,
        "ecology_from": 0.80,
        "ecology_to": rnd(state[0]),
        "total_sacrifice_over_limit": rnd((0.80 - state[0]) / C6["delta_sacrifice"]),
        "first_rejection": c6_rejects(state, [state[0] - 0.05] + state[1:], C6),
    }
    # 2. a state that starts below a floor
    pre = [0.80] * 12
    pre[1] = 0.30  # regeneration below the floor
    post = list(pre)
    post[1] = 0.34  # a recovery step within what one period can deliver
    out["recovery_from_below_the_floor"] = {
        "regeneration_from": 0.30,
        "regeneration_to": 0.34,
        "all_other_axes": "unchanged",
        "verdict": c6_rejects(pre, post, C6),
        "verdict_of_doing_nothing": c6_rejects(pre, pre, C6),
    }
    # 3. when does the mean floor bind
    low = [0.80] * 12
    low[8:12] = [0.40, 0.40, 0.40, 0.40]
    out["mean_floor"] = {
        "pillar_at_axis_floor_on_all_four": c6_rejects([0.8] * 12, low, {**C6, "delta_sacrifice": 1.0}),
        "same_with_tau_mean_equal_tau_axis": c6_rejects(
            [0.8] * 12, low, {**C6, "tau_mean": 0.40, "delta_sacrifice": 1.0}
        ),
    }
    return out


# --------------------------------------------------------------------------- block C

DOMAINS = ("climatic_ecological", "economic", "social", "sanitary", "cyber_infrastructural")
GAMMA = (0.05, 0.30, 0.25, 0.35, 0.50)
W = (
    (0.0, 0.010, 0.005, 0.005, 0.005),
    (0.05, 0.0, 0.04, 0.04, 0.05),
    (0.04, 0.08, 0.0, 0.05, 0.02),
    (0.04, 0.03, 0.04, 0.0, 0.015),
    (0.005, 0.03, 0.02, 0.01, 0.0),
)
S0 = (0.5, 0.6, 0.5, 0.3, 0.2)
PROPOSAL = (0.01, -0.25, 0.0, 0.0, 0.0)
DELTA_COLLATERAL = 0.05


def step(s: list[float], u: tuple[float, ...]) -> list[float]:
    return [
        min(1.0, max(0.0, (1 - GAMMA[q]) * s[q] + sum(W[q][p] * s[p] for p in range(5)) + u[q]))
        for q in range(5)
    ]


def spectral_radius() -> float:
    v = [1.0] * 5
    lam = 0.0
    for _ in range(5000):
        nv = [(1 - GAMMA[q]) * v[q] + sum(W[q][p] * v[p] for p in range(5)) for q in range(5)]
        lam = max(nv)
        v = [x / lam for x in nv]
    return lam


def block_c() -> dict:
    rho = spectral_radius()
    horizon = 400
    base = [list(S0)]
    prop = [list(S0)]
    for _ in range(horizon):
        base.append(step(base[-1], (0.0,) * 5))
        prop.append(step(prop[-1], PROPOSAL))
    worst = []
    running = [-1.0] * 5
    for t in range(1, horizon + 1):
        running = [max(running[q], prop[t][q] - base[t][q]) for q in range(5)]
        worst.append(list(running))
    out: dict = {
        "assumed": {"gamma": GAMMA, "W": W, "s0": S0, "u": PROPOSAL, "delta_collateral": DELTA_COLLATERAL},
        "spectral_radius": rnd(rho),
        "steps_for_95_percent_of_the_slowest_mode": rnd(math.log(0.05) / math.log(rho), 2),
        "by_horizon": {},
    }
    first_reject = None
    for h in (1, 3, 6, 12, 24, 48, 96, 400):
        m = worst[h - 1][0]
        out["by_horizon"][str(h)] = {
            "max_collateral_climatic": rnd(m),
            "rule_1": "BLOCKED_RISK_TRANSFER" if m > DELTA_COLLATERAL else "accepted",
        }
    for h in range(1, horizon + 1):
        if worst[h - 1][0] > DELTA_COLLATERAL:
            first_reject = h
            break
    out["first_horizon_that_rejects"] = first_reject
    out["collateral_at_400_over_limit"] = rnd(worst[-1][0] / DELTA_COLLATERAL)
    out["one_step_bound_u_over_gamma"] = rnd(PROPOSAL[0] / GAMMA[0])
    out["economic_relief_at_6"] = rnd(prop[6][1] - base[6][1])
    return out


# --------------------------------------------------------------------------- block D


def hex_patch(radius: int) -> tuple[list[list[int]], list[tuple[int, int]]]:
    cells = [
        (q, r)
        for q in range(-radius, radius + 1)
        for r in range(-radius, radius + 1)
        if max(abs(q), abs(r), abs(q + r)) <= radius
    ]
    index = {c: i for i, c in enumerate(cells)}
    adj: list[list[int]] = [[] for _ in cells]
    for (q, r), i in index.items():
        for dq, dr in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)):
            j = index.get((q + dq, r + dr))
            if j is not None:
                adj[i].append(j)
    return adj, cells


def star(n: int) -> list[list[int]]:
    return [list(range(1, n))] + [[0] for _ in range(n - 1)]


def two_level(n: int, hubs: int = 6) -> list[list[int]]:
    adj: list[list[int]] = [[] for _ in range(n)]
    for h in range(1, hubs + 1):
        adj[0].append(h)
        adj[h].append(0)
    for leaf in range(hubs + 1, n):
        h = 1 + (leaf - hubs - 1) % hubs
        adj[h].append(leaf)
        adj[leaf].append(h)
    return adj


def three_cycles(n: int, rng: random.Random) -> list[list[int]]:
    """A graph of degree 6: the union of three random Hamiltonian cycles without a
    repeated edge."""
    while True:
        edges: set[tuple[int, int]] = set()
        ok = True
        for _ in range(3):
            order = list(range(n))
            rng.shuffle(order)
            for i in range(n):
                a, b = order[i], order[(i + 1) % n]
                e = (min(a, b), max(a, b))
                if e in edges:
                    ok = False
                edges.add(e)
        if ok:
            adj: list[list[int]] = [[] for _ in range(n)]
            for a, b in sorted(edges):
                adj[a].append(b)
                adj[b].append(a)
            return adj


def lambda2(adj: list[list[int]], rng: random.Random) -> tuple[float, float]:
    """Second smallest eigenvalue of the Laplacian by power iteration on c I - L inside
    the complement of the constant vector; returns it with the residual norm."""
    n = len(adj)
    c = 2.0 * max(len(a) for a in adj)
    v = [rng.random() - 0.5 for _ in range(n)]
    lam = prev = 0.0
    for it in range(60000):
        mean = sum(v) / n
        v = [x - mean for x in v]
        norm = math.sqrt(sum(x * x for x in v))
        v = [x / norm for x in v]
        lv = [len(adj[i]) * v[i] - sum(v[j] for j in adj[i]) for i in range(n)]
        lam = sum(v[i] * lv[i] for i in range(n))
        if it % 200 == 199:
            if abs(lam - prev) < 1e-13:
                break
            prev = lam
        v = [c * v[i] - lv[i] for i in range(n)]
    lv = [len(adj[i]) * v[i] - sum(v[j] for j in adj[i]) for i in range(n)]
    res = math.sqrt(sum((lv[i] - lam * v[i]) ** 2 for i in range(n)))
    return lam, res


def largest_component(adj: list[list[int]], alive: list[bool]) -> int:
    seen = [False] * len(adj)
    best = 0
    for s in range(len(adj)):
        if not alive[s] or seen[s]:
            continue
        seen[s] = True
        stack = [s]
        size = 0
        while stack:
            i = stack.pop()
            size += 1
            for j in adj[i]:
                if alive[j] and not seen[j]:
                    seen[j] = True
                    stack.append(j)
        best = max(best, size)
    return best


def random_removal(adj: list[list[int]], k: int, reps: int, rng: random.Random) -> tuple[float, float]:
    n = len(adj)
    total = total_sq = 0.0
    for _ in range(reps):
        alive = [True] * n
        for i in rng.sample(range(n), k):
            alive[i] = False
        g = largest_component(adj, alive) / (n - k)
        total += g
        total_sq += g * g
    mean = total / reps
    se = math.sqrt(max(0.0, total_sq / reps - mean * mean) / reps)
    return mean, se


def degree_attack(adj: list[list[int]], k: int) -> int:
    n = len(adj)
    alive = [True] * n
    deg = [len(a) for a in adj]
    for _ in range(k):
        target = max((i for i in range(n) if alive[i]), key=lambda i: (deg[i], -i))
        alive[target] = False
        for j in adj[target]:
            deg[j] -= 1
    return largest_component(adj, alive)


def row_cut(adj: list[list[int]], cells: list[tuple[int, int]], k: int) -> tuple[int, int]:
    rows: dict[int, list[int]] = {}
    for i, (_, r) in enumerate(cells):
        rows.setdefault(r, []).append(i)
    keys = sorted(rows)
    best = (len(adj), 0)
    for mask in itertools.product((False, True), repeat=len(keys)):
        removed = [i for key, m in zip(keys, mask) if m for i in rows[key]]
        if len(removed) > k:
            continue
        alive = [True] * len(adj)
        for i in removed:
            alive[i] = False
        cand = (largest_component(adj, alive), len(removed))
        if cand < best:
            best = cand
    return best


def block_d() -> dict:
    rng = random.Random(SEED)
    out: dict = {"lambda2": {}, "removal_of_30_percent_n_127": {}, "order_parameter_of_independent_phases": {}}
    for radius in (3, 6, 9):
        adj, _ = hex_patch(radius)
        n = len(adj)
        lam_h, res_h = lambda2(adj, rng)
        lam_t, res_t = lambda2(two_level(n), rng)
        lam_r, res_r = lambda2(three_cycles(n, rng), rng)
        lam_s, res_s = lambda2(star(n), rng) if n == 37 else (1.0, 0.0)
        out["lambda2"][str(n)] = {
            "hexagonal_patch": rnd(lam_h),
            "star": rnd(lam_s),
            "two_level_hub_and_spoke": rnd(lam_t),
            "random_degree_6": rnd(lam_r),
            "largest_residual": rnd(max(res_h, res_t, res_r, res_s), 9),
        }
    adj, cells = hex_patch(6)
    n = len(adj)
    k = round(0.3 * n)
    graphs = {
        "hexagonal_patch": adj,
        "star": star(n),
        "two_level_hub_and_spoke": two_level(n),
        "random_degree_6": three_cycles(n, rng),
    }
    for name, g in graphs.items():
        mean, se = random_removal(g, k, 2000, rng)
        out["removal_of_30_percent_n_127"][name] = {
            "edges": sum(len(a) for a in g) // 2,
            "random_share_of_survivors_in_largest_component": rnd(mean, 4),
            "standard_error": rnd(se, 4),
            "by_degree_largest_component_share_of_original": rnd(degree_attack(g, k) / n, 4),
        }
    size, used = row_cut(adj, cells, k)
    out["removal_of_30_percent_n_127"]["hexagonal_patch"]["by_row_cut_largest_component_share_of_original"] = rnd(
        size / n, 4
    )
    out["removal_of_30_percent_n_127"]["hexagonal_patch"]["row_cut_cells_removed"] = used
    for size_cut in (1, 2, 3):
        best = (n, 0)
        rows: dict[int, list[int]] = {}
        for i, (_, r) in enumerate(cells):
            rows.setdefault(r, []).append(i)
        for combo in itertools.combinations(sorted(rows), size_cut):
            alive = [True] * n
            removed = 0
            for key in combo:
                for i in rows[key]:
                    alive[i] = False
                    removed += 1
            best = min(best, (largest_component(adj, alive), removed))
        out["removal_of_30_percent_n_127"]["hexagonal_patch"][f"best_cut_of_{size_cut}_rows"] = {
            "cells_removed_share": rnd(best[1] / n, 4),
            "largest_component_share_of_original": rnd(best[0] / n, 4),
        }
    for n_osc in (7, 9, 19, 37, 127):
        reps = 4000
        total = 0.0
        for _ in range(reps):
            x = y = 0.0
            for _ in range(n_osc):
                th = rng.uniform(0.0, 2.0 * math.pi)
                x += math.cos(th)
                y += math.sin(th)
            total += math.hypot(x, y) / n_osc
        out["order_parameter_of_independent_phases"][str(n_osc)] = {
            "mean_R": rnd(total / reps, 4),
            "sqrt_pi_over_2_sqrt_n": rnd(math.sqrt(math.pi) / (2 * math.sqrt(n_osc)), 4),
        }
    out["band_as_coupling_over_critical"] = {
        "R_0.3": rnd(1 / (1 - 0.3**2), 4),
        "R_0.7": rnd(1 / (1 - 0.7**2), 4),
    }
    out["single_failure_absorbed_up_to_utilisation"] = rnd(6 / 7, 4)
    return out


# --------------------------------------------------------------------------- block E


def block_e() -> dict:
    return {
        "factor_needed_for_N+2_with_m_equal_units": {str(m): rnd(m / (m - 2), 4) for m in (3, 4, 5, 6, 8, 10, 12, 20)},
        "units_from_which_1.25_covers_N+2": 10,
        "pooling_weights_sum_for_calibration_n_6": {
            f"rho={r}": rnd(6 / (1 + 5 * r), 4) for r in (0.0, 0.2, 0.5, 0.8, 1.0)
        },
    }


def main() -> None:
    result = {
        "run": "M8",
        "seed": SEED,
        "A_ablation": block_a(),
        "B_clause_5_1": block_b(),
        "C_clause_5_2": block_c(),
        "D_requirement_R4_and_resonance": block_d(),
        "E_clause_5_3_and_pooling": block_e(),
    }
    text = json.dumps(result, indent=1, sort_keys=True)
    (HERE / "result.json").write_text(text + "\n", encoding="utf-8")
    print(len(text), "characters written to result.json")


if __name__ == "__main__":
    main()
