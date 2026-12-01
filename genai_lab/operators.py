"""The terms of the cycle operator T (docs/SPEC.md, section 3), as pure functions.

Fast scale: selection (b). Middle scale: plasticity (c) and regulation (d). Slow scale: the
admission gate (e). Composing them into a full run is the porting work listed in ROADMAP.md.
"""

from __future__ import annotations

import math
from collections.abc import Sequence


def boltzmann(energies: Sequence[float], temperature: float) -> list[float]:
    """(b) q(x) = exp(-E(x) / T) / Z, the minimiser of <E>_q - T H[q]. T -> 0 is the last filter."""
    if temperature <= 0.0:
        lowest = min(energies)
        ties = [1.0 if e == lowest else 0.0 for e in energies]
        return [t / sum(ties) for t in ties]
    lowest = min(energies)
    weights = [math.exp(-(e - lowest) / temperature) for e in energies]
    total = math.fsum(weights)
    return [w / total for w in weights]


def free_energy(q: Sequence[float], energies: Sequence[float], temperature: float) -> float:
    """<E>_q - T H[q]."""
    mean = math.fsum(p * e for p, e in zip(q, energies, strict=True))
    entropy = -math.fsum(p * math.log(p) for p in q if p > 0.0)
    return mean - temperature * entropy


def plasticity_step(w: float, used: float, y: float, y_bar: float, lam: float, eta: float) -> float:
    """(c) w' = (1 - lambda) w + eta a (Y - Y_bar): three-factor Hebbian rule."""
    return (1.0 - lam) * w + eta * used * (y - y_bar)


def stationary_weight(eta: float, lam: float, covariance: float) -> float:
    """(c) at the stationary state: w* = (eta / lambda) Cov(a, Y). Correlation, not cause."""
    return eta / lam * covariance


def regulation_step(
    e: Sequence[float],
    indicators: Sequence[float],
    targets: Sequence[float],
    gain: Sequence[float],
    lower: Sequence[float],
    upper: Sequence[float],
) -> list[float]:
    """(d) E' = Pi_[E-, E+](E + K (I* - I)), with a diagonal K. The genome writes the bounds."""
    return [
        min(hi, max(lo, x + k * (target - i)))
        for x, i, target, k, lo, hi in zip(e, indicators, targets, gain, lower, upper, strict=True)
    ]


def gradient_regulation_step(
    e: float, advantage: float, score: float, gain: float, lower: float, upper: float
) -> float:
    """Formula 2: E' = Pi(E + g A z), A the advantage over problems of the same size, z the
    random choices made minus their probability. No fixed targets."""
    return min(upper, max(lower, e + gain * advantage * score))


def gate(differences: Sequence[float], delta: float = 0.0, z: float = 1.96) -> bool:
    """(e) Admit a mutation iff the measured gain is at least delta and its interval excludes 0.

    `differences` are paired differences (variant minus incumbent) on the same cases. An
    interval of zero width admits nothing (formula 3: at least one replay must differ), and
    there is no reward for brevity.
    """
    n = len(differences)
    if n < 2 or all(d == 0.0 for d in differences):
        return False
    mean = math.fsum(differences) / n
    variance = math.fsum((d - mean) ** 2 for d in differences) / (n - 1)
    if variance == 0.0:
        return False
    return mean >= delta and mean - z * math.sqrt(variance / n) > 0.0


def decide(p_right: float, archive_value: float, kappa: float, verify_price: float) -> str:
    """Formula 5 in reduced form: deliver, verify first, or withhold, by expected value.

    deliver:  p (1 + v) - kappa (1 - p)
    verify:   p (1 + v) - lambda c_v   (a wrong answer found this way is not paid as an error)
    withhold: 0
    with v the value of the verified piece that enters the archive and `verify_price` the
    product lambda c_v. The full rule, with its estimates, is the frozen run M4.
    """
    values = {
        "deliver": p_right * (1.0 + archive_value) - kappa * (1.0 - p_right),
        "verify": p_right * (1.0 + archive_value) - verify_price,
        "withhold": 0.0,
    }
    return max(values, key=lambda name: values[name])
