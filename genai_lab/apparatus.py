"""A first apparatus in closed form: which observation is worth its cost (docs/SPEC.md, section 7).

Ported from the frozen run M5 of the repository GenAI Lab_Fable (artifacts/M5/apparatus_run.py)
and checked against its stored figures in tests/test_apparatus.py.

Model. The reading with the source commanded at level u is y = g (B + e u) + noise: g the
gain of the sensor, B the ambient light, e the efficiency of the source. The sensor alone
fixes two products, g B and g e: three unknowns, two equations. Each of the three can be
faulty or not: eight states. A measurement returns "low" or "as expected" and errs at a known
rate. With b the belief over the states,

    V0(b) = max(0, (1 + kappa) max b - kappa)                     declare or suspend
    V(b)  = max(V0(b), max_m { E_y[V(b | y)] - lambda cost(m) })  choose an observation

Every expectation is an exact sum over all sequences of readings; nothing is drawn at random.
Every number in `Parameters` is an assumption.
"""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field

Node = tuple[int, ...]

FAULTS = ("source", "sensor", "ambient")
STATES = tuple(itertools.product((0, 1), repeat=3))
OWN = ("dark_reading", "step_reading")


@dataclass(frozen=True)
class Measurement:
    cost: float
    error: float  # chance that the reading is the opposite of what the state implies
    low_if: tuple[int, ...]  # indices in FAULTS: the reading is low if any of these is faulty


def default_measurements() -> dict[str, Measurement]:
    return {
        "dark_reading": Measurement(1.0, 0.15, (1, 2)),  # source off: g B
        "step_reading": Measurement(2.0, 0.15, (0, 1)),  # on minus off: g e
        "source_monitor": Measurement(4.0, 0.03, (0,)),  # reads the emitted light: e
        "ambient_reference": Measurement(4.0, 0.03, (2,)),  # a second sensor: B
        "sensor_calibration": Measurement(6.0, 0.03, (1,)),  # a known light: g
    }


@dataclass(frozen=True)
class Parameters:
    prior: tuple[float, ...] = (0.30, 0.20, 0.30)  # chance of each fault, independent
    first_reading_error: float = 0.15  # the reading that opens the case: read low
    error_price: float = 1.0  # kappa
    cost_price: float = 0.02  # lambda
    measurements: dict[str, Measurement] = field(default_factory=default_measurements)


def stop_value(belief: list[float], kappa: float) -> float:
    """V0 on unnormalised weights: max(0, (1 + kappa) max b - kappa sum b)."""
    return max(0.0, (1.0 + kappa) * max(belief) - kappa * math.fsum(belief))


class Case:
    """Exact expectations for one set of parameters.

    A node is the tuple of counts (low, as expected) per measurement. Weights are joint
    probabilities of state and readings. `truth` holds the error rates that really apply when
    they differ from the ones the laboratory believes and decides with.
    """

    def __init__(self, p: Parameters, truth: Parameters | None = None) -> None:
        self.p = p
        self.truth = truth or p
        self.names = tuple(p.measurements)
        self.root = (0,) * (2 * len(self.names))
        self._cache: dict[tuple[object, ...], object] = {}

    def start(self, p: Parameters) -> list[float]:
        weights = []
        for state in STATES:
            mass = math.prod(q if on else 1.0 - q for q, on in zip(p.prior, state, strict=True))
            hit = 1.0 - p.first_reading_error if any(state) else p.first_reading_error
            weights.append(mass * hit)
        total = math.fsum(weights)
        return [w / total for w in weights]

    def weights(self, node: Node, p: Parameters) -> list[float]:
        key = ("w", node, id(p))
        if key not in self._cache:
            weights = self.start(p)
            for index, name in enumerate(self.names):
                m = p.measurements[name]
                lows, normals = node[2 * index], node[2 * index + 1]
                for s, state in enumerate(STATES):
                    hit = 1.0 - m.error if any(state[i] for i in m.low_if) else m.error
                    weights[s] *= hit**lows * (1.0 - hit) ** normals
            self._cache[key] = weights
        return self._cache[key]  # type: ignore[return-value]

    def spent(self, node: Node) -> float:
        return math.fsum(
            self.p.measurements[name].cost * (node[2 * i] + node[2 * i + 1])
            for i, name in enumerate(self.names)
        )

    def after(self, node: Node, name: str, low: bool) -> Node:
        slot = 2 * self.names.index(name) + (0 if low else 1)
        return node[:slot] + (node[slot] + 1,) + node[slot + 1 :]

    def ahead(self, node: Node, budget: float, depth: int) -> tuple[float, str | None]:
        """Value of the node and the measurement to take, looking `depth` measurements ahead."""
        key = ("v", node, budget, depth)
        if key in self._cache:
            return self._cache[key]  # type: ignore[return-value]
        weights = self.weights(node, self.p)
        best, choice = stop_value(weights, self.p.error_price), None
        if depth > 0:
            mass, left = math.fsum(weights), budget - self.spent(node)
            for name in self.names:
                cost = self.p.measurements[name].cost
                if cost > left + 1e-9:
                    continue
                value = -self.p.cost_price * cost * mass
                for low in (True, False):
                    value += self.ahead(self.after(node, name, low), budget, depth - 1)[0]
                if value > best + 1e-12:
                    best, choice = value, name
        self._cache[key] = (best, choice)
        return best, choice

    def outcome(self, node: Node) -> dict[str, float]:
        """What stopping at the node yields, in true probability mass."""
        believed, true = self.weights(node, self.p), self.weights(node, self.truth)
        mass, chosen = math.fsum(true), believed.index(max(believed))
        result = {"correct": 0.0, "wrong": 0.0, "suspended": 0.0, "cost": self.spent(node) * mass}
        if stop_value(believed, self.p.error_price) > 0.0:
            result["correct"], result["wrong"] = true[chosen], mass - true[chosen]
        else:
            result["suspended"] = mass
        return result

    def run(self, budget: float, depth: int, node: Node | None = None) -> dict[str, float]:
        """Exact expectations of the policy that looks `depth` measurements ahead."""
        node = self.root if node is None else node
        key = ("r", node, budget, depth)
        if key in self._cache:
            return self._cache[key]  # type: ignore[return-value]
        choice = self.ahead(node, budget, depth)[1]
        if choice is None:
            result = self.outcome(node)
        else:
            result = dict.fromkeys(self.outcome(node), 0.0)
            for low in (True, False):
                for name, value in self.run(budget, depth, self.after(node, choice, low)).items():
                    result[name] += value
        self._cache[key] = result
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
        """U = correct - kappa wrong - lambda cost."""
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


OPTIMAL = 99  # a depth no budget of the tables can reach


def compare(
    p: Parameters, budget: float, truth: Parameters | None = None
) -> dict[str, dict[str, float]]:
    """Best fixed design against chosen measurements, at equal budget.

    Designs and choices are made with the believed rates `p`; expectations use `truth`.
    """
    believed, actual = Case(p), Case(p, truth)
    best = max(believed.designs(budget), key=lambda d: believed.value(believed.fixed(d)))
    rows = {
        "best_fixed": actual.fixed(best),
        "one_step": actual.run(budget, 1),
        "two_steps": actual.run(budget, 2),
        "optimal": actual.run(budget, OPTIMAL),
    }
    return {name: {**row, "value": actual.value(row)} for name, row in rows.items()}


def ceiling_without_references(p: Parameters) -> float:
    """Correct diagnoses if the two own readings were exact and nothing else existed."""
    start = Case(p).start(p)
    groups: dict[tuple[bool, ...], list[float]] = {}
    for mass, state in zip(start, STATES, strict=True):
        signature = tuple(any(state[i] for i in p.measurements[name].low_if) for name in OWN)
        groups.setdefault(signature, []).append(mass)
    return math.fsum(max(g) for g in groups.values() if stop_value(g, p.error_price) > 0.0)
