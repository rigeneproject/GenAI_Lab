"""Self-evolution of the formula (docs/SPEC.md, section 6): three adaptive levels on separate
time scales around a criterion Psi that the loop cannot touch.
"""

from __future__ import annotations

import math
from collections.abc import Sequence


def criterion(
    test_scores: Sequence[float],
    test_weights: Sequence[float],
    description_bits: float,
    beta: float,
    log_likelihood: float = 0.0,
) -> float:
    """Psi(m, theta) = sum_j omega_j T_j + log P(D | m, theta) - beta |m|. Fixed core."""
    if any(not 0.0 <= t <= 1.0 for t in test_scores):
        raise ValueError("each T_j is a degree of satisfaction in [0, 1]")
    return (
        math.fsum(w * t for w, t in zip(test_weights, test_scores, strict=True))
        + log_likelihood
        - beta * description_bits
    )


def learning_rate(n: int, a0: float = 1.0, power: float = 1.0) -> float:
    """Level 1: steps a_n with sum a_n = inf and sum a_n^2 < inf (1/2 < power <= 1)."""
    if not 0.5 < power <= 1.0:
        raise ValueError("Robbins-Monro steps need 1/2 < power <= 1")
    return float(a0 / (n + 1) ** power)


def replicator_mutator(
    q: Sequence[float], psi: Sequence[float], mutation: Sequence[Sequence[float]]
) -> list[float]:
    """Level 2: q'_k = sum_j q_j e^{Psi_j} Q_jk / sum_j q_j e^{Psi_j}.

    With Q the identity this is Bayes' rule. Eigen's quasispecies, the replicator, the
    Boltzmann distribution and the logit choice are this same equation.
    """
    fitness = [math.exp(v) for v in psi]
    mean = math.fsum(p * w for p, w in zip(q, fitness, strict=True))
    return [
        math.fsum(q[j] * fitness[j] * mutation[j][k] for j in range(len(q))) / mean
        for k in range(len(q))
    ]


def price(
    q: Sequence[float], psi: Sequence[float], mutation: Sequence[Sequence[float]]
) -> dict[str, float]:
    """Price equation, exact: change of mean Psi = selection + transmission.

    selection    = Cov_q(w, Psi) / w_bar          (never negative, since w = e^Psi)
    transmission = E_q[w dPsi] / w_bar            (the effect of mutations, usually negative)
    """
    fitness = [math.exp(v) for v in psi]
    w_bar = math.fsum(p * w for p, w in zip(q, fitness, strict=True))
    psi_bar = math.fsum(p * v for p, v in zip(q, psi, strict=True))
    selection = (
        math.fsum(p * w * (v - psi_bar) for p, w, v in zip(q, fitness, psi, strict=True)) / w_bar
    )
    drift = [
        math.fsum(mutation[j][k] * psi[k] for k in range(len(q))) - psi[j] for j in range(len(q))
    ]
    transmission = math.fsum(p * w * d for p, w, d in zip(q, fitness, drift, strict=True)) / w_bar
    return {"selection": selection, "transmission": transmission, "total": selection + transmission}


def rechenberg(sigma: float, success: bool, c: float = 0.2) -> float:
    """Level 3, the one-fifth rule: sigma' = sigma exp[c (1_success - 1/5)]."""
    return sigma * math.exp(c * ((1.0 if success else 0.0) - 0.2))


def mutation_rate_limit(sigma: float, parts: float) -> float:
    """Largest mutation rate per part the selection can carry: u < ln(sigma) / L."""
    return math.log(sigma) / parts
