"""The worked examples of the source document, reproduced from the formulas."""

import math

import pytest

from genai_lab import theory as t


def test_heterogeneity() -> None:
    assert t.effective_members(6, 0.5) == pytest.approx(1.7, abs=0.02)
    assert t.effective_members(10_000, 0.5) < 1 / 0.5


def test_error_threshold() -> None:
    assert t.sustainable_parts(0.05, 0.9, 2) == pytest.approx(139, abs=0.5)
    assert t.sustainable_parts(0.05, 0.5, 2) == pytest.approx(28, abs=0.5)
    for parts, d_min in ((30, 0.54), (100, 0.86), (300, 0.95)):
        assert t.minimum_detection(0.05, parts, 2) == pytest.approx(d_min, abs=0.005)


def test_loop_needs_a_verifier() -> None:
    assert t.archive_error_share(0.05, 0.05, 0.0) == pytest.approx(0.5)
    assert t.archive_error_share(0.05, 0.05, 0.49) == pytest.approx(0.08, abs=0.005)


def test_plasticity() -> None:
    assert t.plasticity_snr(0.1, 0.005) == pytest.approx(2.0, abs=0.01)
    with pytest.raises(ValueError):
        t.plasticity_snr(0.1, 2.0)


def test_regulation() -> None:
    assert t.regulation_converges(0.5, 1.0)
    assert not t.regulation_converges(2.5, 1.0)
    assert not t.regulation_converges(-0.1, 1.0)


def test_directorate() -> None:
    best = max((t.directorate_gain(p / 1000, 0.0), p / 1000) for p in range(500, 1000))
    assert best[0] == pytest.approx(0.096, abs=0.0005)
    assert best[1] == pytest.approx(0.79, abs=0.005)
    assert t.directorate_gain(0.79, 1.0) == 0.0
    assert t.directorate_gain(0.4, 0.0) < 0.0
    p = 0.7  # majority of three independent directors minus one director
    assert t.directorate_gain(p, 0.0) == pytest.approx(3 * p**2 - 2 * p**3 - p)


@pytest.mark.parametrize(
    ("p", "points"),
    [(0.2, (14.7, 9.2, 3.7)), (0.3, (4.8, 3.0, 1.2)), (0.5, (-1.0, -0.6, -0.3))],
)
def test_review_table(p: float, points: tuple[float, float, float]) -> None:
    for rho, expected in zip((0.2, 0.5, 0.8), points, strict=True):
        value = 100 * t.review_superadditivity(p, rho, k=6, r=1, d0g=0.49, h=0.1)
        assert value == pytest.approx(expected, abs=0.06)


def test_review_stops_paying_near_042() -> None:
    assert t.review_pays(0.41, 1, 0.49, 0.1)
    assert not t.review_pays(0.43, 1, 0.49, 0.1)
    for p in (0.2, 0.3, 0.41, 0.43, 0.5):  # the condition is the sign of Sigma_DC
        sign = t.review_superadditivity(p, 0.5, 6, 1, 0.49, 0.1) > 0
        assert sign == t.review_pays(p, 1, 0.49, 0.1)


def test_composition() -> None:
    values = t.composition(0.6, 4, 6)
    assert values["single"] == pytest.approx(0.130, abs=0.001)
    assert values["ensemble"] == pytest.approx(0.565, abs=0.001)
    assert values["collective"] == pytest.approx(0.984, abs=0.001)
    assert t.composition(0.6, 4, 6, gamma=0.9)["collective"] == pytest.approx(0.65, abs=0.005)
    assert t.integration_threshold(0.6, 4, 6) == pytest.approx(0.87, abs=0.005)


def test_residual_and_levers() -> None:
    base = dict(p=0.2, rho=0.5, k=6, r=1, d0g=0.49, h=0.1)
    parts = t.residual(psi=0.0, **base)
    assert parts["common_mode"] == pytest.approx(0.40)
    assert parts["reducible"] == pytest.approx(0.039, abs=0.0005)
    assert t.ceiling(0.2, 0.5, 0.0) == pytest.approx(0.60)
    reference = t.review_superadditivity(**base)
    levers = {"rho": (0.3, 3.7), "d0g": (0.64, 2.5), "r": (0.5, 2.2), "h": (0.03, 0.4)}
    for name, (new, points) in levers.items():
        gain = 100 * (t.review_superadditivity(**{**base, name: new}) - reference)
        assert gain == pytest.approx(points, abs=0.06)


def test_self_improvement() -> None:
    assert t.drift_threshold(power=0.8, alpha=0.025) == pytest.approx(1 / 32)
    assert t.growth_drift(0.1, 0.8, 1.0, 0.9, 0.025, 1.0) > 0
    assert t.growth_drift(0.01, 0.8, 1.0, 0.99, 0.025, 1.0) < 0
    step = t.step_cost_ratio(0.5)  # gains halve: four times the cost, an eighth of the yield
    assert step == {"cost": 4.0, "yield_per_budget": 0.125}


def test_criterion_pieces() -> None:
    assert t.delivery_threshold(1.0) == 0.5
    assert t.delivery_threshold(3.0) == 0.75
    assert t.utility(1.0, 0.0, 10.0, 1.0, 0.02) == pytest.approx(0.8)
    assert math.isclose(t.utility(0.0, 1.0, 0.0, 3.0, 0.02), -3.0)
