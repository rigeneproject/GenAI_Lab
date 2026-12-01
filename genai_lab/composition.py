"""Monte Carlo check of the composition closure of T7: the first executable kernel.

A problem needs m competences. Each of n members holds each competence independently with
probability q. Three arms on the same draws:
  single      member 0 holds all m
  ensemble    some member holds all m (no interaction)
  collective  every competence is held by somebody and each hand-over succeeds (gamma)
"""

from __future__ import annotations

import random


def simulate(
    q: float, m: int, n: int, gamma: float = 1.0, trials: int = 100_000, seed: int = 0
) -> dict[str, float]:
    rng = random.Random(seed)
    solved = {"single": 0, "ensemble": 0, "collective": 0}
    for _ in range(trials):
        holds = [[rng.random() < q for _ in range(m)] for _ in range(n)]
        integrated = [rng.random() < gamma for _ in range(m)]
        solved["single"] += all(holds[0])
        solved["ensemble"] += any(all(member) for member in holds)
        solved["collective"] += all(
            any(member[k] for member in holds) and integrated[k] for k in range(m)
        )
    return {arm: count / trials for arm, count in solved.items()}
