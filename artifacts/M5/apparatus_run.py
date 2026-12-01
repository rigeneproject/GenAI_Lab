"""Exploratory computation M5: a first apparatus for the laboratory, alone and in closed form.

The maintainer asked for a system of apparatuses for the laboratory: first digital, later
hardware. A proposal he passed on (written for the parallel laboratory) sets a first project:
the laboratory commands a light source, reads a level below the expected one, and three
explanations compete: the source emits less, the sensor reads less, there is less ambient
light. It asks to compare, on the same hidden faults and at equal budget, a laboratory that
follows a fixed sequence of measurements with one that chooses the next measurement.

This file does that comparison exactly: every expectation below is a sum over all sequences
of readings, not a sample. Nothing is drawn at random.

Model. The reading with the source commanded at level u is y = g (B + e u) + noise, with g
the gain of the sensor, B the ambient light, e the efficiency of the source. The sensor
alone fixes two products, g B (source off) and g e (the step when the source is switched
on): three unknowns, two equations. Each of the three can be faulty (halved) or not, so
there are eight states. A measurement returns "low" or "as expected" and errs with a known
rate. Two are readings of the laboratory's own sensor, cheap and noisy; three are
references, one per unknown, dear and clean. A state is declared, at the price of an error
if it is wrong (the utility of version 3: U = Y - error_price * X - price * cost), or the
case is suspended, which is worth 0.

Correction 12 (version 6 of the model): the choice of an observation. With b the belief
over the states, V0(b) = max(0, (1 + error_price) max b - error_price) the value of
stopping, a measurement m is worth  E_y[V(b after y)] - price * cost(m), and
    V(b) = max( V0(b), max over m of that ).
"One step ahead" replaces V inside the expectation with V0; "two steps ahead" looks one
measurement further; "optimal" solves the recursion in full. Correction 11 (verify, deliver
or withhold) is the case with two states, right and wrong, and one exact measurement.

Policies compared at each budget (a hard cap on the cost of a case):
  none          declare or suspend on the first reading alone
  best_fixed    the best design that takes the same measurements whatever they return,
                found by trying all of them
  one_step, two_steps, optimal   as above

Scenarios: the base case; no references (what the sensor alone cannot tell); the own
readings twice as noisy as the laboratory believes (it decides with the believed rates).

Expectations, written before the first run of this file:
A1. From budget 4 on, one step ahead is worth at least as much as the best fixed design;
    from budget 8 on, at least 0.02 more, at a lower mean cost.
A2. One step ahead is within 0.02 of the optimal value at every budget.
A3. Without references the share of correct diagnoses never exceeds the ceiling given by
    the signatures of the states on the two own readings, at any budget; at budget 16 the
    case is suspended for at least 90 % of the mass of the ambiguous signature.
A4. With own readings twice as noisy as believed, at budget 12 one step ahead declares a
    wrong state with a believed confidence of 0.9 or more at least three times as often as
    in the base case, and its advantage over the best fixed design is smaller.
A5. The first measurement chosen is a reading of the own sensor, at every budget from 2 on.

Added after the first run, without touching the policies (the figures of that run are
unchanged): the suspended mass that falls in the ambiguous signature, needed to read A3 as
it is written; a fourth scenario, in which the own readings are twice as noisy and the
laboratory knows it, to price what the third scenario loses by not knowing.

Requested by the maintainer on 2026-11-30 (a text pasted at 21:32, with no words about a
run). Computed in the builder's workspace; not stored in the repository until he says so.
No model is called, nothing is spent, nothing is admitted (R2, R13). Every number in
`Parameters` is an assumption of the builder. Standard library only (R21); bounded (R25).

Usage: python apparatus_run.py [--out apparatus_result.json]
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import platform
import sys
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

FAULTS = ("source", "sensor", "ambient")
STATES = tuple(itertools.product((0, 1), repeat=3))  # which of the three is faulty


@dataclass(frozen=True)
class Measurement:
    cost: float
    error: float  # chance that the reading is the opposite of what the state implies
    low_if: tuple[int, ...]  # indices in FAULTS: the reading is low if any of these is faulty


@dataclass(frozen=True)
class Parameters:
    prior: tuple[float, ...] = (0.30, 0.20, 0.30)  # chance of each fault, independent
    first_reading_error: float = 0.15  # the reading that opens the case: source on, read low
    error_price: float = 1.0
    cost_price: float = 0.02  # value of one unit of measurement cost, in correct diagnoses
    confident: float = 0.9
    measurements: dict[str, Measurement] = field(
        default_factory=lambda: {
            "dark_reading": Measurement(1.0, 0.15, (1, 2)),  # source off: g B
            "step_reading": Measurement(2.0, 0.15, (0, 1)),  # on minus off: g e
            "source_monitor": Measurement(4.0, 0.03, (0,)),  # reads the emitted light: e
            "ambient_reference": Measurement(4.0, 0.03, (2,)),  # a second sensor: B
            "sensor_calibration": Measurement(6.0, 0.03, (1,)),  # a known light: g
        }
    )


OWN = ("dark_reading", "step_reading")
BUDGETS = (0, 2, 4, 6, 8, 12, 16, 24)


class Case:
    """Beliefs and exact expectations for one set of parameters.

    A node is the tuple of counts (low, as expected) per measurement. Weights are joint
    probabilities of state and readings, so sums over nodes are exact expectations.
    `truth` holds the error rates that really apply when they differ from the believed ones.
    """

    def __init__(self, p: Parameters, truth: Parameters | None = None) -> None:
        self.p = p
        self.truth = truth or p
        self.names = tuple(p.measurements)
        self.root = (0,) * (2 * len(self.names))
        self.ambiguous = [  # states that read low on both own readings
            all(any(state[i] for i in p.measurements[name].low_if) for name in OWN)
            for state in STATES
        ]
        self.cache: dict[tuple, object] = {}

    def start(self, p: Parameters) -> list[float]:
        weights = []
        for state in STATES:
            mass = math.prod(q if on else 1.0 - q for q, on in zip(p.prior, state, strict=True))
            low = any(state)
            weights.append(mass * (1.0 - p.first_reading_error if low else p.first_reading_error))
        total = math.fsum(weights)
        return [w / total for w in weights]  # the case opens on a low first reading

    def weights(self, node: tuple, p: Parameters) -> list[float]:
        key = ("w", node, id(p))
        if key not in self.cache:
            weights = self.start(p)
            for index, name in enumerate(self.names):
                m = p.measurements[name]
                lows, normals = node[2 * index], node[2 * index + 1]
                for s, state in enumerate(STATES):
                    low = any(state[i] for i in m.low_if)
                    hit = 1.0 - m.error if low else m.error
                    weights[s] *= hit**lows * (1.0 - hit) ** normals
            self.cache[key] = weights
        return self.cache[key]  # type: ignore[return-value]

    def spent(self, node: tuple) -> float:
        return math.fsum(
            self.p.measurements[name].cost * (node[2 * i] + node[2 * i + 1])
            for i, name in enumerate(self.names)
        )

    def after(self, node: tuple, name: str, low: bool) -> tuple:
        slot = 2 * self.names.index(name) + (0 if low else 1)
        return node[:slot] + (node[slot] + 1,) + node[slot + 1 :]

    def stop_value(self, weights: list[float]) -> float:
        k = self.p.error_price
        return max(0.0, (1.0 + k) * max(weights) - k * math.fsum(weights))

    def affordable(self, node: tuple, budget: float) -> list[str]:
        left = budget - self.spent(node)
        return [name for name in self.names if self.p.measurements[name].cost <= left + 1e-9]

    def ahead(self, node: tuple, budget: float, depth: int) -> tuple[float, str | None]:
        """Value of the node and the measurement to take, looking `depth` measurements ahead."""
        key = ("v", node, budget, depth)
        if key in self.cache:
            return self.cache[key]  # type: ignore[return-value]
        weights = self.weights(node, self.p)
        best, choice = self.stop_value(weights), None
        if depth > 0:
            mass = math.fsum(weights)
            for name in self.affordable(node, budget):
                value = -self.p.cost_price * self.p.measurements[name].cost * mass
                for low in (True, False):
                    value += self.ahead(self.after(node, name, low), budget, depth - 1)[0]
                if value > best + 1e-12:
                    best, choice = value, name
        self.cache[key] = (best, choice)
        return best, choice

    def outcome(self, node: tuple) -> dict[str, float]:
        """What stopping at the node yields, in true probability mass."""
        believed = self.weights(node, self.p)
        true = self.weights(node, self.truth)
        mass, top = math.fsum(true), max(believed)
        chosen = believed.index(top)
        result = dict.fromkeys(
            (
                "correct",
                "wrong",
                "wrong_and_confident",
                "suspended",
                "suspended_would_be_right",
                "suspended_and_ambiguous",
            ),
            0.0,
        )
        result["cost"] = self.spent(node) * mass
        k = self.p.error_price
        if (1.0 + k) * top - k * math.fsum(believed) > 0.0:
            result["correct"] = true[chosen]
            result["wrong"] = mass - true[chosen]
            if top / math.fsum(believed) >= self.p.confident:
                result["wrong_and_confident"] = mass - true[chosen]
        else:
            result["suspended"] = mass
            result["suspended_would_be_right"] = true[chosen]
            result["suspended_and_ambiguous"] = math.fsum(
                w for w, both in zip(true, self.ambiguous, strict=True) if both
            )
        return result

    def run(self, node: tuple, budget: float, depth: int, tag: str) -> dict[str, float]:
        """Exact expectations of the policy that looks `depth` measurements ahead."""
        key = ("r", node, budget, tag)
        if key in self.cache:
            return self.cache[key]  # type: ignore[return-value]
        choice = self.ahead(node, budget, depth)[1]
        if choice is None:
            result = self.outcome(node)
        else:
            result = dict.fromkeys(self.outcome(node), 0.0)
            for low in (True, False):
                for name, value in self.run(
                    self.after(node, choice, low), budget, depth, tag
                ).items():
                    result[name] += value
        self.cache[key] = result
        return result

    def fixed(self, design: tuple[int, ...]) -> dict[str, float]:
        """Exact expectations of taking `design[i]` times measurement i, whatever it returns."""
        result: dict[str, float] = {}
        for lows in itertools.product(*(range(n + 1) for n in design)):
            node: list[int] = []
            ways = 1
            for n, k in zip(design, lows, strict=True):
                node += [k, n - k]
                ways *= math.comb(n, k)
            for name, value in self.outcome(tuple(node)).items():
                result[name] = result.get(name, 0.0) + ways * value
        return result

    def value(self, result: dict[str, float]) -> float:
        return (
            result["correct"]
            - self.p.error_price * result["wrong"]
            - self.p.cost_price * result["cost"]
        )

    def designs(self, budget: float) -> list[tuple[int, ...]]:
        costs = [self.p.measurements[name].cost for name in self.names]
        ranges = [range(int(budget // cost) + 1) for cost in costs]
        return [
            design
            for design in itertools.product(*ranges)
            if math.fsum(n * c for n, c in zip(design, costs, strict=True)) <= budget + 1e-9
        ]


def ceiling_without_references(p: Parameters) -> dict[str, float]:
    """Correct diagnoses if the two own readings were exact and nothing else existed."""
    case = Case(p)
    start = case.start(p)
    groups: dict[tuple[bool, ...], list[float]] = {}
    for mass, state in zip(start, STATES, strict=True):
        signature = tuple(any(state[i] for i in p.measurements[name].low_if) for name in OWN)
        groups.setdefault(signature, []).append(mass)
    k = p.error_price
    correct = math.fsum(
        max(g) for g in groups.values() if (1.0 + k) * max(g) - k * math.fsum(g) > 0.0
    )
    ambiguous = groups[(True, True)]
    return {
        "correct_at_most": correct,
        "mass_of_the_ambiguous_signature": math.fsum(ambiguous),
        "largest_state_in_it": max(ambiguous) / math.fsum(ambiguous),
    }


def table(
    p: Parameters, truth: Parameters | None = None
) -> dict[str, dict[str, dict[str, object]]]:
    believed = Case(p)  # designs are chosen with the believed rates
    actual = Case(p, truth)
    rows: dict[str, dict[str, dict[str, object]]] = {}
    for budget in BUDGETS:
        row: dict[str, dict[str, object]] = {}
        best = max(believed.designs(budget), key=lambda d: believed.value(believed.fixed(d)))
        entries = {
            "none": actual.outcome(actual.root),
            "best_fixed": actual.fixed(best),
            "one_step": actual.run(actual.root, budget, 1, "1"),
            "two_steps": actual.run(actual.root, budget, 2, "2"),
            "optimal": actual.run(actual.root, budget, 99, "all"),
        }
        for name, result in entries.items():
            row[name] = {key: round(value, 4) for key, value in result.items()}
            row[name]["value"] = round(actual.value(result), 4)
        row["best_fixed"]["design"] = dict(zip(believed.names, best, strict=True))
        row["one_step"]["first_measurement"] = actual.ahead(actual.root, budget, 1)[1]
        row["optimal"]["first_measurement"] = actual.ahead(actual.root, budget, 99)[1]
        rows[str(budget)] = row
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument(
        "--out", type=Path, default=Path(__file__).with_name("apparatus_result.json")
    )
    arguments = parser.parse_args()
    p = Parameters()
    own_only = replace(p, measurements={name: p.measurements[name] for name in OWN})
    noisier = replace(
        p,
        first_reading_error=2 * p.first_reading_error,
        measurements={
            name: replace(m, error=2 * m.error) if name in OWN else m
            for name, m in p.measurements.items()
        },
    )
    result = {
        "meta": {
            "run": "M5, a first apparatus in closed form: fixed against chosen measurements",
            "status": "admits nothing (R2); a model of the builder (R13); no model called",
            "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "python": platform.python_version(),
        },
        "parameters": asdict(p),
        "states": [[f for f, on in zip(FAULTS, s, strict=True) if on] for s in STATES],
        "belief_after_the_first_reading": [round(w, 4) for w in Case(p).start(p)],
        "base": table(p),
        "no_references": {"ceiling": ceiling_without_references(own_only), **table(own_only)},
        "own_readings_twice_as_noisy_as_believed": table(p, noisier),
        "own_readings_twice_as_noisy_and_known": table(noisier),
    }
    arguments.out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    for scenario in list(result)[4:]:
        print(scenario)
        for budget, row in result[scenario].items():
            if budget == "ceiling":
                print("  ceiling", {k: round(v, 4) for k, v in row.items()})
                continue
            for name, e in row.items():
                print(
                    f"  budget {budget:>2s} {name:10s} value {e['value']:+.4f}"
                    f" correct {e['correct']:.3f} wrong {e['wrong']:.3f}"
                    f" confident-wrong {e['wrong_and_confident']:.3f}"
                    f" suspended {e['suspended']:.3f} cost {e['cost']:.2f}"
                )
    print(f"written {arguments.out.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
