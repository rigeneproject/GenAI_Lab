"""The figures of the frozen run M5, recomputed exactly."""

from dataclasses import replace

import pytest

from genai_lab import apparatus as a


def test_base_case_at_budget_16() -> None:
    rows = a.compare(a.Parameters(), 16)
    expected = {  # value, correct, wrong, suspended, mean cost
        "best_fixed": (0.545, 0.913, 0.087, 0.000, 14.0),
        "one_step": (0.332, 0.556, 0.089, 0.356, 6.7),
        "two_steps": (0.583, 0.916, 0.074, 0.010, 13.0),
        "optimal": (0.620, 0.925, 0.074, 0.001, 11.5),
    }
    for name, (value, correct, wrong, suspended, cost) in expected.items():
        row = rows[name]
        assert row["value"] == pytest.approx(value, abs=0.0006)
        assert row["correct"] == pytest.approx(correct, abs=0.0006)
        assert row["wrong"] == pytest.approx(wrong, abs=0.0006)
        assert row["suspended"] == pytest.approx(suspended, abs=0.0006)
        assert row["cost"] == pytest.approx(cost, abs=0.06)


def test_one_step_ahead_is_not_enough() -> None:
    for budget, wins in ((8, True), (12, False), (16, False)):
        rows = a.compare(a.Parameters(), budget)
        assert (rows["one_step"]["value"] > rows["best_fixed"]["value"]) == wins
        assert rows["optimal"]["value"] >= rows["two_steps"]["value"] - 1e-12


def test_without_references_the_sensor_cannot_tell() -> None:
    p = a.Parameters()
    own = replace(p, measurements={name: p.measurements[name] for name in a.OWN})
    ceiling = a.ceiling_without_references(own)
    assert ceiling == pytest.approx(0.598, abs=0.0006)
    for budget in (8, 16, 24):
        assert a.compare(own, budget)["optimal"]["correct"] <= ceiling + 1e-9
    assert a.compare(own, 24)["optimal"]["correct"] == pytest.approx(0.574, abs=0.0006)


def test_not_knowing_the_noise_costs_more_than_the_noise() -> None:
    p = a.Parameters()
    noisier = replace(
        p,
        first_reading_error=2 * p.first_reading_error,
        measurements={
            name: replace(m, error=2 * m.error) if name in a.OWN else m
            for name, m in p.measurements.items()
        },
    )
    unaware = a.compare(p, 24, truth=noisier)["optimal"]["value"]
    aware = a.compare(noisier, 24)["optimal"]["value"]
    assert unaware == pytest.approx(0.438, abs=0.0006)
    assert aware == pytest.approx(0.561, abs=0.0006)
