import math
import random

import pytest

from genai_lab import composition, evolution, operators, theory


def test_boltzmann_minimises_free_energy() -> None:
    energies, temperature = [0.2, 1.0, 0.5, 2.0], 0.7
    q = operators.boltzmann(energies, temperature)
    best = operators.free_energy(q, energies, temperature)
    rng = random.Random(1)
    for _ in range(200):
        raw = [rng.random() for _ in energies]
        other = [x / sum(raw) for x in raw]
        assert operators.free_energy(other, energies, temperature) >= best - 1e-12
    assert operators.boltzmann(energies, 0.0) == [1.0, 0.0, 0.0, 0.0]


def test_plasticity_reaches_the_stationary_weight() -> None:
    rng, lam, eta, w = random.Random(2), 0.01, 0.05, 0.0
    total, steps = 0.0, 200_000
    for step in range(steps):
        used = rng.random() < 0.5
        y = 1.0 if rng.random() < (0.7 if used else 0.3) else 0.0
        w = operators.plasticity_step(w, used, y, 0.5, lam, eta)
        if step >= steps // 2:
            total += w
    covariance = 0.5 * 0.7 - 0.5 * 0.5  # Cov(a, Y) = E[aY] - E[a] E[Y]
    expected = operators.stationary_weight(eta, lam, covariance)
    assert total / (steps // 2) == pytest.approx(expected, rel=0.05)


def test_regulation_is_projected_and_converges_inside_the_condition() -> None:
    e = [0.5]
    for _ in range(200):  # indicator I = 2 E, target 1: fixed point E = 0.3
        e = operators.regulation_step(e, [2 * e[0] + 0.4], [1.0], [0.4], [0.0], [1.0])
    assert theory.regulation_converges(0.4, 2.0)
    assert e[0] == pytest.approx(0.3)
    e = [0.5]
    for _ in range(200):  # k S = 2.4: diverges, and the projection keeps it bounded
        e = operators.regulation_step(e, [2 * e[0] + 0.4], [1.0], [1.2], [0.0], [1.0])
        assert 0.0 <= e[0] <= 1.0
    assert not theory.regulation_converges(1.2, 2.0)
    assert abs(e[0] - 0.3) > 0.1


def test_gate() -> None:
    assert operators.gate([0.2, 0.3, 0.25, 0.1, 0.4, 0.3])
    assert not operators.gate([0.0] * 10)  # no replay differs: parsimony alone admits nothing
    assert not operators.gate([0.3] * 10)  # an interval of zero width admits nothing
    assert not operators.gate([0.5, -0.4, 0.3, -0.2, 0.1, -0.3])
    assert not operators.gate([0.02, 0.03, 0.025, 0.01, 0.04, 0.03], delta=0.1)


def test_decide() -> None:
    assert operators.decide(0.95, 0.5, 1.0, 0.25) == "deliver"
    assert operators.decide(0.60, 0.5, 1.0, 0.25) == "verify"
    assert operators.decide(0.10, 0.5, 1.0, 0.25) == "withhold"


def test_replicator_mutator_and_price() -> None:
    q, psi = [0.5, 0.3, 0.2], [0.1, 0.6, 0.3]
    identity = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    posterior = evolution.replicator_mutator(q, psi, identity)
    bayes = [p * math.exp(v) for p, v in zip(q, psi, strict=True)]
    assert posterior == pytest.approx([b / sum(bayes) for b in bayes])
    mutation = [[0.9, 0.05, 0.05], [0.1, 0.8, 0.1], [0.05, 0.05, 0.9]]
    after = evolution.replicator_mutator(q, psi, mutation)
    assert sum(after) == pytest.approx(1.0)
    parts = evolution.price(q, psi, mutation)
    change = sum(a * v for a, v in zip(after, psi, strict=True)) - sum(
        p * v for p, v in zip(q, psi, strict=True)
    )
    assert parts["total"] == pytest.approx(change)  # the Price equation is exact
    assert parts["selection"] >= 0.0
    assert evolution.price(q, psi, identity)["transmission"] == pytest.approx(0.0)


def test_rechenberg_is_stationary_at_one_success_in_five() -> None:
    sigma = 1.0
    for success in (True, False, False, False, False):
        sigma = evolution.rechenberg(sigma, success)
    assert sigma == pytest.approx(1.0)
    assert evolution.rechenberg(1.0, True) > 1.0 > evolution.rechenberg(1.0, False)


def test_criterion_charges_for_complexity() -> None:
    short = evolution.criterion([0.8, 0.5], [1.0, 1.0], description_bits=100, beta=0.001)
    longer = evolution.criterion([0.8, 0.55], [1.0, 1.0], description_bits=200, beta=0.001)
    assert longer < short  # a new term enters only if it raises the tests more than it costs
    with pytest.raises(ValueError):
        evolution.criterion([1.2], [1.0], 10, 0.001)
    assert evolution.mutation_rate_limit(2.0, 100) == pytest.approx(math.log(2) / 100)
    assert evolution.learning_rate(0) == 1.0


def test_composition_kernel_reproduces_the_closed_forms() -> None:
    closed = theory.composition(0.6, 4, 6)
    measured = composition.simulate(0.6, 4, 6, trials=60_000, seed=7)
    for arm in closed:
        assert measured[arm] == pytest.approx(closed[arm], abs=0.008)
    weak = composition.simulate(0.6, 4, 6, gamma=0.8, trials=60_000, seed=7)
    assert weak["collective"] < weak["ensemble"]  # below gamma* the collective loses
