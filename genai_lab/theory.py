"""Closed-form results of the mathematical laboratory (docs/SPEC.md, sections 4 and 5).

Every function is a formula of the specification and nothing else: no agent, no model call,
no random draw. Parameters are symbols until somebody measures them; the numbers used in
the tests are the worked examples of the source document, not measurements.
"""

from __future__ import annotations

import math


def effective_members(n: int, rho: float) -> float:
    """Heterogeneity: n_eff = n / (1 + (n - 1) rho) <= 1 / rho."""
    return n / (1.0 + (n - 1) * rho)


def sustainable_parts(epsilon: float, d: float, sigma: float) -> float:
    """Error threshold (Eigen): the largest L with epsilon (1 - d) < ln(sigma) / L."""
    return math.log(sigma) / (epsilon * (1.0 - d))


def minimum_detection(epsilon: float, parts: float, sigma: float) -> float:
    """T6: d_min = 1 - ln(sigma) / (epsilon L), the share of errors verification must catch."""
    return 1.0 - math.log(sigma) / (epsilon * parts)


def archive_error_share(epsilon: float, c0: float, dg: float) -> float:
    """T2: stationary share of wrong content, e* = epsilon / (epsilon + c0 + d g)."""
    return epsilon / (epsilon + c0 + dg)


def plasticity_snr(kappa: float, lam: float) -> float:
    """T3: signal-to-noise ratio of a learned weight, kappa sqrt((2 - lam) / lam), 0 < lam < 2."""
    if not 0.0 < lam < 2.0:
        raise ValueError("rule (c) converges only for 0 < lambda < 2")
    return kappa * math.sqrt((2.0 - lam) / lam)


def regulation_converges(k: float, s: float) -> bool:
    """T4, scalar case: rule (d) converges iff |1 - k S| < 1, that is 0 < k S < 2."""
    return 0.0 < k * s < 2.0


def directorate_gain(p_d: float, rho: float) -> float:
    """T5: gain of three directors (majority) over one, (1 - rho) p (1 - p) (2 p - 1)."""
    return (1.0 - rho) * p_d * (1.0 - p_d) * (2.0 * p_d - 1.0)


def repaired_accuracy(p: float, d0g: float, h: float) -> float:
    """p'' = p (1 - h) + (1 - p) d0 g: accuracy of an attempt after review and repair."""
    return p * (1.0 - h) + (1.0 - p) * d0g


def review_superadditivity(p: float, rho: float, k: float, r: float, d0g: float, h: float) -> float:
    """T7, review and repair: Sigma_DC = (1 - rho) [(1 - p)^k - (1 - p'')^(k / (1 + r))]."""
    p2 = repaired_accuracy(p, d0g, h)
    return float((1.0 - rho) * ((1.0 - p) ** k - (1.0 - p2) ** (k / (1.0 + r))))


def review_pays(p: float, r: float, d0g: float, h: float) -> bool:
    """T7: Sigma_DC > 0 iff d0 g - h p / (1 - p) > 1 - (1 - p)^r."""
    return bool(d0g - h * p / (1.0 - p) > 1.0 - (1.0 - p) ** r)


def composition(q: float, m: int, n: int, gamma: float = 1.0) -> dict[str, float]:
    """T7, composition of competences: single member, ensemble without interaction, collective.

    S_1 = q^m, S_C = 1 - (1 - q^m)^n, S_D = [gamma (1 - (1 - q)^n)]^m.
    """
    return {
        "single": q**m,
        "ensemble": 1.0 - (1.0 - q**m) ** n,
        "collective": (gamma * (1.0 - (1.0 - q) ** n)) ** m,
    }


def integration_threshold(q: float, m: int, n: int) -> float:
    """gamma*: the integration efficiency below which the collective loses to the ensemble."""
    values = composition(q, m, n)
    return float(values["ensemble"] ** (1.0 / m) / (1.0 - (1.0 - q) ** n))


def ceiling(p: float, rho: float, psi: float) -> float:
    """T9: S_max = 1 - rho (1 - p) (1 - psi); psi > 0 is what 'novel capacities' means."""
    return 1.0 - rho * (1.0 - p) * (1.0 - psi)


def residual(
    p: float, rho: float, psi: float, k: float, r: float, d0g: float, h: float
) -> dict[str, float]:
    """1 - S_D split into the common mode and the part the organisation can reduce."""
    p2 = repaired_accuracy(p, d0g, h)
    return {
        "common_mode": rho * (1.0 - p) * (1.0 - psi),
        "reducible": (1.0 - rho) * (1.0 - p2) ** (k / (1.0 + r)),
    }


def growth_drift(
    p_plus: float, power: float, gain: float, p_minus: float, alpha: float, damage: float
) -> float:
    """T8: E[J_{s+1} - J_s] = p+ pi delta+ - p- alpha delta-."""
    return p_plus * power * gain - p_minus * alpha * damage


def drift_threshold(power: float, alpha: float) -> float:
    """T8: the drift is positive iff (p+ delta+) / (p- delta-) exceeds alpha / pi."""
    return alpha / power


def step_cost_ratio(gain_ratio: float) -> dict[str, float]:
    """T8: resolving a gain delta takes a sample ~ 1 / delta^2, so yield per budget ~ delta^3."""
    return {"cost": 1.0 / gain_ratio**2, "yield_per_budget": gain_ratio**3}


def delivery_threshold(kappa: float) -> float:
    """Formula 4: deliver only if the estimated chance of being right exceeds k / (1 + k)."""
    return kappa / (1.0 + kappa)


def utility(y: float, wrong: float, cost: float, kappa: float, lam: float) -> float:
    """Formula 3, the single criterion: U = Y - kappa X - lambda c."""
    return y - kappa * wrong - lam * cost
