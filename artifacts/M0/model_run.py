"""Exploratory numerical run M0 of the closed mathematical model of the laboratory.

Source of the model: docs/Architettura matematica del GenAI Lab.txt, version 1 (state, cycle
operator (a)-(e), corrected objective of T1, adaptive levels under a fixed criterion). That
text leaves five relations open. This file fixes one closure for each of them and marks the
place with the word "Closure".

Requested by the maintainer on 2026-11-30, outside the sequence of gates. There is no task
for it in TASKS.md and no ledger line yet: both are the maintainer's to add. The run calls no
model, spends nothing and admits nothing (R2). Its tasks are synthetic and in-house, so they
are never admission evidence (R13). Every value in `Parameters` is an assumption of the
builder, not a measurement: the run shows how the architecture behaves, not how a laboratory
of real members would perform. `SCENARIOS` repeats the run with one assumption changed at a
time, to show which readings depend on it.

Standard library only (R21). Bounded (R25): a fixed number of cycles and replications.
Deterministic for a given seed. Floats are added with math.fsum, because the built-in sum
gives different last digits before and after Python 3.12.

Engineering names (R17): "routing weights" is the graph W, "regulated parameters" the vector
E, "variant flags" the structure G, "record store" the shared folder M.

Usage: python model_run.py [--sections check,base,long,scenarios] [--out result.json]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import random
import sys
import time
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

CORRECT, WRONG, NO_ANSWER = 1, 0, -1
FLAG_NAMES = ("extra_step", "targeted_review", "centred_credit", "nominal_routing")
# Closure 1 (tasks): the disciplines that occur together, before and after the shift.
REGIME_GROUPS = (((0, 1, 2), (3, 4, 5)), ((0, 3), (1, 4), (2, 5)))
SAMPLE_EVERY = 5  # the attention shares are measured every this many cycles


@dataclass(frozen=True)
class Parameters:
    # Closure 2 (members): probability that member i holds discipline k on an easy task.
    members: int = 6
    own: float = 0.80  # the declared discipline of member i is i
    secondary: float = 0.55  # an undeclared second discipline: (i + 1) mod members
    other: float = 0.20
    common_mode: float = 0.40  # rho: probability that one draw decides for all members
    slip: float = 0.10  # a member that holds the discipline still answers wrongly
    false_answer: float = 0.50  # a member that does not hold it answers anyway, wrongly
    # Closure 1 (tasks): share of tasks with 1, 2 and 4 required disciplines, per regime.
    mix: tuple[tuple[float, float, float], ...] = ((0.3, 0.4, 0.3), (0.1, 0.4, 0.5))
    ease_values: tuple[float, ...] = (1.0, 0.85, 0.70)
    ease_weights: tuple[float, ...] = (0.4, 0.4, 0.2)
    shift_cycle: int = 30  # the regime changes every this many cycles
    # Budget: the same cap for every arm, in units of one answer by one member.
    budget_per_discipline: float = 4.0
    review_cost: float = 0.5
    reuse_cost: float = 0.5
    extra_step_cost: float = 0.5  # per required discipline; a step with no effect
    # Closure 3 (graph and yield): attention shares set who is asked after the declared
    # owner, who reviews, and how well the lead integrates a contribution.
    attention_temperature: float = 0.10
    integration_base: float = 0.60
    integration_gain: float = 0.15  # per unit of attention relative to a uniform share
    integration_max: float = 0.95
    # Reviews: a reviewer that holds the discipline tells right from wrong better.
    detect_competent: float = 0.85
    false_alarm_competent: float = 0.03
    detect_other: float = 0.15
    false_alarm_other: float = 0.12
    self_detect: float = 0.30  # the single member reviewing its own answer
    self_false_alarm: float = 0.05
    selection_odds: float = 4.0  # (b): weight of a correct solution against a wrong one
    # (c) outcome-weighted update of the routing weights.
    learning_rate: float = 0.15
    decay: float = 0.05
    baseline_rate: float = 0.10
    # (d) Closure 4 (indicators): three running indicators regulate two parameters.
    review_rate_start: float = 0.5
    review_rate_bounds: tuple[float, float] = (0.1, 1.0)
    extra_consults_start: float = 2.0
    extra_consults_bounds: tuple[float, float] = (0.0, 5.0)
    indicator_rate: float = 0.2
    target_escaped: float = 0.10
    target_incomplete: float = 0.10
    target_cost_share: float = 0.70
    gain_review: float = 0.5
    gain_consults: float = 2.0
    gain_cost_review: float = 0.3
    gain_cost_consults: float = 1.0
    # (e) Closure 5 (variants): four flags; a mutant replays recent tasks against the
    # incumbent; the criterion is yield minus cost minus description length.
    start_flags: tuple[int, int, int, int] = (1, 0, 1, 1)
    search_period: int = 10
    replay_tasks: int = 10
    cost_weight: float = 0.3
    length_weight: float = 0.01
    gate_z: float = 1.645
    step_start: float = 1.0  # expected number of flags changed by a mutation
    step_bounds: tuple[float, float] = (0.5, 2.0)
    step_rate: float = 0.5  # one-fifth success rule
    # Record store: a verified solution is reused on the same set of disciplines.
    reuse_success: float = 0.90
    record_decay: float = 0.02


# One assumption changed at a time. Each is a reading aid, not a tuned result.
SCENARIOS: dict[str, dict[str, object]] = {
    "reachable_targets": {
        "target_escaped": 0.30,
        "target_incomplete": 0.20,
        "target_cost_share": 0.45,
    },
    "strong_graph": {"integration_base": 0.35, "integration_gain": 0.40},
    "strong_graph_plain_credit": {
        "integration_base": 0.35,
        "integration_gain": 0.40,
        "start_flags": (1, 0, 0, 1),
    },
    "sparse_search": {"search_period": 30},
}


@dataclass(frozen=True)
class Task:
    required: tuple[int, ...]
    ease: float


@dataclass
class Outcome:
    solved: bool
    complete: bool
    cost: float
    used: list[tuple[int, int]]
    reused: bool


@dataclass
class LabState:
    weights: list[list[float]]  # weights[i][j]: weight with which lead j reads member i
    review_rate: float
    extra_consults: float
    flags: tuple[int, ...]
    step: float
    baseline: float = 0.5
    escaped: float = 0.0
    incomplete: float = 0.0
    cost_share: float = 0.0
    records: dict[frozenset[int], bool] = field(default_factory=dict)


# Variants of the laboratory: name, record store, weight update, regulation, variant search.
VARIANTS = (
    ("lab_static", False, False, False, False),
    ("lab_records", True, False, False, False),
    ("lab_weights", True, True, False, False),
    ("lab_regulated", True, True, True, False),
    ("lab_full", True, True, True, True),
    ("full_without_records", False, True, True, True),
    ("full_without_weights", True, False, True, True),
    ("full_without_regulation", True, True, False, True),
)
BASELINES = ("best_single", "ensemble")
ATTENTION_METRICS = ("concentration", "share_first_regime", "share_second_regime")
STATE_METRICS = (
    "reused",
    "complete",
    "escaped",
    "review_rate",
    "extra_consults",
    *ATTENTION_METRICS,
    "records",
    "step",
    "search_tried",
    "search_accepted",
    *FLAG_NAMES,
)
CONTRASTS = (
    ("lab_static", "best_single"),
    ("lab_static", "ensemble"),
    ("lab_records", "lab_static"),
    ("lab_weights", "lab_records"),
    ("lab_regulated", "lab_weights"),
    ("lab_full", "lab_regulated"),
    ("lab_full", "lab_static"),
    ("lab_full", "best_single"),
    ("lab_full", "ensemble"),
    ("lab_full", "full_without_records"),
    ("lab_full", "full_without_weights"),
    ("lab_full", "full_without_regulation"),
)


def clip(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def competence_table(p: Parameters) -> list[list[float]]:
    n = p.members
    return [
        [p.own if k == i else p.secondary if k == (i + 1) % n else p.other for k in range(n)]
        for i in range(n)
    ]


def draw_task(rng: random.Random, regime: int, p: Parameters) -> Task:
    kind = rng.choices((1, 2, 4), weights=p.mix[regime])[0]
    groups = REGIME_GROUPS[regime]
    if regime == 0:
        home = rng.randrange(2)
        if kind == 1:
            required = [rng.choice(groups[home])]
        elif kind == 2:
            required = rng.sample(groups[home], 2)
        else:
            required = rng.sample(groups[home], 3) + [rng.choice(groups[1 - home])]
    elif kind == 1:
        required = [rng.randrange(p.members)]
    elif kind == 2:
        required = list(rng.choice(groups))
    else:
        required = [k for pair in rng.sample(groups, 2) for k in pair]
    rng.shuffle(required)  # the first required discipline names the lead
    ease = rng.choices(p.ease_values, weights=p.ease_weights)[0]
    return Task(tuple(required), ease)


def draw_hold(
    rng: random.Random, task: Task, table: list[list[float]], p: Parameters
) -> dict[int, list[bool]]:
    """Which member holds which required discipline on this task (common-cause model)."""
    hold: dict[int, list[bool]] = {}
    for k in task.required:
        if rng.random() < p.common_mode:
            shared = rng.random()
            hold[k] = [shared < table[i][k] * task.ease for i in range(p.members)]
        else:
            hold[k] = [rng.random() < table[i][k] * task.ease for i in range(p.members)]
    return hold


def answer(rng: random.Random, holds: bool, p: Parameters) -> int:
    if holds:
        return WRONG if rng.random() < p.slip else CORRECT
    return WRONG if rng.random() < p.false_answer else NO_ANSWER


def fit(table: list[list[float]], member: int, task: Task) -> float:
    return math.prod(table[member][k] for k in task.required)


def solve_single(
    rng: random.Random,
    task: Task,
    hold: dict[int, list[bool]],
    table: list[list[float]],
    p: Parameters,
) -> tuple[bool, float]:
    """Baseline B: the best single member spends the budget in an answer-review-retry loop."""
    member = max(range(p.members), key=lambda i: fit(table, i, task))
    budget = p.budget_per_discipline * len(task.required)
    cost = 0.0
    all_correct = True
    for k in task.required:
        accepted = None
        while cost + 1.0 <= budget:
            cost += 1.0
            given = answer(rng, hold[k][member], p)
            if given == NO_ANSWER:
                return False, cost
            if cost + p.review_cost <= budget:
                cost += p.review_cost
                chance = p.self_detect if given == WRONG else p.self_false_alarm
                if rng.random() < chance:
                    continue
            accepted = given
            break
        if accepted is None:
            return False, cost
        all_correct = all_correct and accepted == CORRECT
    return all_correct, cost


def solve_ensemble(
    rng: random.Random,
    task: Task,
    hold: dict[int, list[bool]],
    table: list[list[float]],
    p: Parameters,
) -> tuple[bool, float]:
    """Baseline C: members work alone; one solution is selected with the rule of (b)."""
    count = int(p.budget_per_discipline)
    ranked = sorted(range(p.members), key=lambda i: fit(table, i, task), reverse=True)
    cost = 0.0
    right = wrong = 0
    for member in ranked[:count]:
        given = []
        for k in task.required:
            cost += 1.0
            one = answer(rng, hold[k][member], p)
            if one == NO_ANSWER:
                break
            given.append(one)
        if len(given) == len(task.required):
            if all(one == CORRECT for one in given):
                right += 1
            else:
                wrong += 1
    if right + wrong == 0:
        return False, cost
    weight = right * p.selection_odds
    return rng.random() < weight / (weight + wrong), cost


def attention(state: LabState, lead: int, p: Parameters) -> list[float]:
    """(b) applied to reading: shares of the lead's attention, a softmax of the weights."""
    raw = [0.0 if i == lead else state.weights[i][lead] for i in range(p.members)]
    top = max(raw)
    scaled = [math.exp((value - top) / p.attention_temperature) for value in raw]
    total = math.fsum(scaled)
    return [value / total for value in scaled]


def draw_by_share(rng: random.Random, pool: list[int], share: list[float]) -> int:
    point = rng.random() * math.fsum(share[i] for i in pool)
    for i in pool:
        point -= share[i]
        if point <= 0.0:
            return i
    return pool[-1]


def solve_lab(
    rng: random.Random,
    task: Task,
    hold: dict[int, list[bool]],
    state: LabState,
    p: Parameters,
    flags: tuple[int, ...],
    use_records: bool,
) -> Outcome:
    """One cycle of the laboratory on one task: reuse, ask, integrate, review, assemble."""
    n = p.members
    budget = p.budget_per_discipline * len(task.required)
    cost = 0.0
    key = frozenset(task.required)
    if use_records and key in state.records:
        cost += p.reuse_cost
        if not state.records[key]:
            del state.records[key]  # the verifier exposes a decayed record
        elif rng.random() < p.reuse_success:
            return Outcome(True, True, cost, [], True)
    extra_step, targeted, _centred, nominal = flags
    if extra_step:
        cost += p.extra_step_cost * len(task.required)
    lead = task.required[0]  # the member whose declared discipline comes first
    share = attention(state, lead, p)
    median = sorted(share[i] for i in range(n) if i != lead)[(n - 1) // 2]
    used: list[tuple[int, int]] = []
    all_correct = True
    for k in task.required:
        whole = int(state.extra_consults)
        limit = 1 + whole + (rng.random() < state.extra_consults - whole)
        pool = list(range(n))
        accepted = None
        for asked in range(limit):
            if cost + 1.0 > budget:
                break
            # The declared owner of discipline k first, then by the attention shares.
            member = k if nominal and asked == 0 else draw_by_share(rng, pool, share)
            pool.remove(member)
            cost += 1.0
            given = answer(rng, hold[k][member], p)
            if given == NO_ANSWER:
                continue
            if member != lead:
                relative = share[member] * n
                chance = min(p.integration_max, p.integration_base + p.integration_gain * relative)
                if rng.random() >= chance:
                    continue  # the lead fails to integrate this contribution
            if targeted and member != lead:
                review = min(1.0, 2.0 * state.review_rate) if share[member] < median else 0.0
            else:
                review = state.review_rate
            if cost + p.review_cost <= budget and rng.random() < review:
                cost += p.review_cost
                reviewer = draw_by_share(rng, [i for i in range(n) if i != member], share)
                if given == WRONG:
                    chance = p.detect_competent if hold[k][reviewer] else p.detect_other
                elif hold[k][reviewer]:
                    chance = p.false_alarm_competent
                else:
                    chance = p.false_alarm_other
                if rng.random() < chance:
                    continue  # rejected by the review
            accepted = given
            if member != lead:
                used.append((member, lead))
            break
        if accepted is None:
            return Outcome(False, False, cost, used, False)
        all_correct = all_correct and accepted == CORRECT
    return Outcome(all_correct, True, cost, used, False)


def update_weights(state: LabState, outcome: Outcome, p: Parameters) -> None:
    """(c): w <- (1 - decay) w + rate * used * (Y - baseline); without the flag, Y alone."""
    solved = float(outcome.solved)
    signal = solved - state.baseline if state.flags[2] else solved
    keep = 1.0 - p.decay
    for row in state.weights:
        for j in range(len(row)):
            row[j] *= keep
    for i, j in outcome.used:
        state.weights[i][j] += p.learning_rate * signal
    state.baseline += p.baseline_rate * (solved - state.baseline)


def regulate(state: LabState, outcome: Outcome, budget: float, p: Parameters) -> None:
    """(d): E <- projection of E + K (I - target) on the bounds."""
    rate = p.indicator_rate
    state.escaped += rate * (float(outcome.complete and not outcome.solved) - state.escaped)
    state.incomplete += rate * (float(not outcome.complete) - state.incomplete)
    state.cost_share += rate * (outcome.cost / budget - state.cost_share)
    over = state.cost_share - p.target_cost_share
    state.review_rate = clip(
        state.review_rate
        + p.gain_review * (state.escaped - p.target_escaped)
        - p.gain_cost_review * over,
        *p.review_rate_bounds,
    )
    state.extra_consults = clip(
        state.extra_consults
        + p.gain_consults * (state.incomplete - p.target_incomplete)
        - p.gain_cost_consults * over,
        *p.extra_consults_bounds,
    )


def search_step(
    rng: random.Random,
    state: LabState,
    recent: list[tuple[Task, dict[int, list[bool]]]],
    p: Parameters,
) -> tuple[bool, float]:
    """(e): a mutant of the flags replays the recent tasks against the incumbent.

    Both replay with the current weights and parameters frozen and the record store off.
    The mutant replaces the incumbent only if the lower bound of the mean paired difference
    of the criterion is above zero. The step size follows the one-fifth success rule.
    """
    chance = min(1.0, state.step / len(state.flags))
    mutant = state.flags
    while mutant == state.flags:
        mutant = tuple(flag ^ (rng.random() < chance) for flag in state.flags)
    differences = []
    overhead = 0.0
    for task, hold in recent:
        budget = p.budget_per_discipline * len(task.required)
        seed = rng.getrandbits(48)
        scores = []
        for flags in (state.flags, mutant):
            outcome = solve_lab(random.Random(seed), task, hold, state, p, flags, False)
            overhead += outcome.cost
            scores.append(float(outcome.solved) - p.cost_weight * outcome.cost / budget)
        differences.append(scores[1] - scores[0])
    count = len(differences)
    raw_mean = math.fsum(differences) / count
    spread = math.sqrt(math.fsum((d - raw_mean) ** 2 for d in differences) / (count - 1))
    mean = raw_mean - p.length_weight * (sum(mutant) - sum(state.flags))
    accepted = mean - p.gate_z * spread / math.sqrt(count) > 0.0
    if accepted:
        state.flags = mutant
    state.step = clip(state.step * math.exp(p.step_rate * (float(accepted) - 0.2)), *p.step_bounds)
    return accepted, overhead


def attention_row(state: LabState, p: Parameters) -> dict[str, float]:
    n = p.members
    concentration = first = second = 0.0
    for lead in range(n):
        share = attention(state, lead, p)
        concentration += max(share[i] for i in range(n) if i != lead)
        first += math.fsum(share[i] for i in range(n) if i != lead and i // 3 == lead // 3)
        second += share[(lead + 3) % n]
    return {
        "concentration": concentration / n,
        "share_first_regime": first / n,
        "share_second_regime": second / n,
    }


def run_replication(
    seed: str,
    cycles: int,
    p: Parameters,
    table: list[list[float]],
    names: tuple[str, ...] | None = None,
) -> tuple[dict[str, dict[str, list[float]]], list[int]]:
    """All arms on the same tasks and the same draws of who holds what."""
    environment = random.Random(seed + "/tasks")
    tasks = []
    for t in range(cycles):
        task = draw_task(environment, (t // p.shift_cycle) % 2, p)
        tasks.append((task, draw_hold(environment, task, table, p)))
    budgets = [p.budget_per_discipline * len(task.required) for task, _ in tasks]
    series: dict[str, dict[str, list[float]]] = {}
    for name, solver in (("best_single", solve_single), ("ensemble", solve_ensemble)):
        rng = random.Random(seed + "/" + name)
        results = [solver(rng, task, hold, table, p) for task, hold in tasks]
        series[name] = {
            "solved": [float(solved) for solved, _ in results],
            "cost": [cost for _, cost in results],
            "budget": budgets,
            "overhead": [0.0] * cycles,
        }
    for name, records, weights, regulation, search in VARIANTS:
        if names is not None and name not in names:
            continue
        rng = random.Random(seed + "/" + name)
        state = LabState(
            weights=[[0.0] * p.members for _ in range(p.members)],
            review_rate=p.review_rate_start,
            extra_consults=p.extra_consults_start,
            flags=p.start_flags,
            step=p.step_start,
            escaped=p.target_escaped,
            incomplete=p.target_incomplete,
            cost_share=p.target_cost_share,
        )
        rows: dict[str, list[float]] = {
            metric: [] for metric in ("solved", "cost", "overhead", *STATE_METRICS)
        }
        seen = attention_row(state, p)
        for t, (task, hold) in enumerate(tasks):
            if records:
                for key in sorted(state.records, key=sorted):
                    if state.records[key] and rng.random() < p.record_decay:
                        state.records[key] = False
            outcome = solve_lab(rng, task, hold, state, p, state.flags, records)
            if records and outcome.solved and not outcome.reused:
                state.records[frozenset(task.required)] = True
            if weights:
                update_weights(state, outcome, p)
                if (t + 1) % SAMPLE_EVERY == 0:
                    seen = attention_row(state, p)
            if regulation:
                regulate(state, outcome, budgets[t], p)
            tried = accepted = False
            overhead = 0.0
            if search and (t + 1) % p.search_period == 0 and t + 1 < cycles:
                tried = True
                accepted, overhead = search_step(
                    rng, state, tasks[t + 1 - p.replay_tasks : t + 1], p
                )
            row = dict(seen)
            row.update({flag: float(on) for flag, on in zip(FLAG_NAMES, state.flags, strict=True)})
            row.update(
                solved=float(outcome.solved),
                cost=outcome.cost,
                overhead=overhead,
                reused=float(outcome.reused),
                complete=float(outcome.complete),
                escaped=float(outcome.complete and not outcome.solved),
                review_rate=state.review_rate,
                extra_consults=state.extra_consults,
                records=float(len(state.records)),
                step=state.step,
                search_tried=float(tried),
                search_accepted=float(accepted),
            )
            for metric, values in rows.items():
                values.append(row[metric])
        rows["budget"] = budgets
        series[name] = rows
    return series, [len(task.required) for task, _ in tasks]


def mean_and_error(values: list[float]) -> tuple[float, float]:
    count = len(values)
    mean = math.fsum(values) / count
    if count < 2:
        return mean, 0.0
    variance = math.fsum((value - mean) ** 2 for value in values) / (count - 1)
    return mean, math.sqrt(variance / count)


class Summary:
    """Running means over replications: per block of cycles, per window, paired contrasts."""

    def __init__(self, cycles: int, windows: dict[str, tuple[int, int]], block: int) -> None:
        self.cycles = cycles
        self.windows = windows
        self.block = block
        self.count = 0
        self.sums: dict[str, dict[str, list[float]]] = {}
        self.by_size: dict[str, dict[int, list[float]]] = {}
        self.per_run: dict[str, dict[str, dict[str, list[float]]]] = {w: {} for w in windows}

    def add(self, run: dict[str, dict[str, list[float]]], sizes: list[int]) -> None:
        self.count += 1
        for arm, data in run.items():
            sums = self.sums.setdefault(arm, {})
            for metric, values in data.items():
                if metric == "budget":
                    continue
                total = sums.setdefault(metric, [0.0] * self.cycles)
                for t, value in enumerate(values):
                    total[t] += value
            tally = self.by_size.setdefault(arm, {})
            for size, solved in zip(sizes, data["solved"], strict=True):
                cell = tally.setdefault(size, [0.0, 0.0])
                cell[0] += solved
                cell[1] += 1.0
            for label, (start, stop) in self.windows.items():
                done = sum(data["solved"][start:stop])
                cost = sum(data["cost"][start:stop])
                overhead = sum(data["overhead"][start:stop])
                store = self.per_run[label].setdefault(
                    arm,
                    {
                        "solved": [],
                        "budget_share_spent": [],
                        "yield_per_cost": [],
                        "yield_per_cost_with_search": [],
                        "search_cost_per_live_cost": [],
                    },
                )
                store["solved"].append(done / (stop - start))
                store["budget_share_spent"].append(cost / sum(data["budget"][start:stop]))
                store["yield_per_cost"].append(done / cost)
                store["yield_per_cost_with_search"].append(done / (cost + overhead))
                store["search_cost_per_live_cost"].append(overhead / cost)

    def result(self) -> dict[str, object]:
        block = self.block
        trajectories = {
            arm: {
                metric: [
                    round(math.fsum(total[start : start + block]) / block / self.count, 4)
                    for start in range(0, self.cycles, block)
                ]
                for metric, total in metrics.items()
            }
            for arm, metrics in self.sums.items()
        }
        windows: dict[str, dict[str, dict[str, float]]] = {}
        contrasts: dict[str, dict[str, dict[str, float]]] = {}
        for label, arms in self.per_run.items():
            windows[label] = {}
            for arm, store in arms.items():
                entry = {}
                for metric, values in store.items():
                    mean, error = mean_and_error(values)
                    entry[metric] = round(mean, 4)
                    entry[metric + "_se"] = round(error, 4)
                windows[label][arm] = entry
            contrasts[label] = {}
            for first, second in CONTRASTS:
                if first not in arms or second not in arms:
                    continue
                entry = {}
                for metric in arms[first]:
                    paired = [
                        x - y
                        for x, y in zip(arms[first][metric], arms[second][metric], strict=True)
                    ]
                    mean, error = mean_and_error(paired)
                    entry[metric] = round(mean, 4)
                    entry[metric + "_se"] = round(error, 4)
                contrasts[label][first + " - " + second] = entry
        by_size = {
            arm: {str(size): round(cell[0] / cell[1], 4) for size, cell in sorted(tally.items())}
            for arm, tally in self.by_size.items()
        }
        return {
            "replications": self.count,
            "cycles": self.cycles,
            "cycles_per_block": block,
            "trajectories": trajectories,
            "windows": windows,
            "contrasts": contrasts,
            "solved_by_required_disciplines": by_size,
        }


def run_block(
    seed: str,
    cycles: int,
    replications: int,
    p: Parameters,
    windows: dict[str, tuple[int, int]],
    block: int,
) -> dict[str, object]:
    table = competence_table(p)
    summary = Summary(cycles, windows, block)
    for index in range(replications):
        summary.add(*run_replication(f"{seed}/{index}", cycles, p, table))
    return summary.result()


def closed_form_check(replications: int) -> dict[str, object]:
    """A symmetric case with known answers (T7, composition of disciplines).

    Six members hold each discipline with probability q, independently; tasks need four
    disciplines; no wrong answers, perfect integration, enough budget to ask everyone.
    Expected: single q^4, ensemble 1 - (1 - q^4)^6, laboratory (1 - (1 - q)^6)^4.
    """
    q = 0.6
    p = Parameters(
        own=q,
        secondary=q,
        other=q,
        common_mode=0.0,
        slip=0.0,
        false_answer=0.0,
        mix=((0.0, 0.0, 1.0), (0.0, 0.0, 1.0)),
        ease_values=(1.0,),
        ease_weights=(1.0,),
        budget_per_discipline=6.0,
        integration_base=1.0,
        integration_gain=0.0,
        integration_max=1.0,
        review_rate_start=0.0,
        extra_consults_start=5.0,
        start_flags=(0, 0, 1, 1),
    )
    table = competence_table(p)
    totals = {"best_single": 0.0, "ensemble": 0.0, "lab_static": 0.0}
    cycles = 20
    for index in range(replications):
        run, _ = run_replication(f"check/{index}", cycles, p, table, ("lab_static",))
        for arm in totals:
            totals[arm] += sum(run[arm]["solved"])
    tasks = replications * cycles
    expected = {
        "best_single": q**4,
        "ensemble": 1 - (1 - q**4) ** 6,
        "lab_static": (1 - (1 - q) ** 6) ** 4,
    }
    report: dict[str, object] = {"tasks": tasks}
    passed = True
    for arm, value in expected.items():
        observed = totals[arm] / tasks
        error = math.sqrt(value * (1 - value) / tasks)
        within = abs(observed - value) <= 4 * error
        passed = passed and within
        report[arm] = {
            "expected": round(value, 4),
            "observed": round(observed, 4),
            "standard_error": round(error, 4),
            "within_four_errors": within,
        }
    report["passed"] = passed
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("result.json"))
    parser.add_argument("--sections", default="check,base,long,scenarios")
    parser.add_argument("--replications", type=int, default=1000)
    parser.add_argument("--long-cycles", type=int, default=600)
    parser.add_argument("--long-replications", type=int, default=100)
    parser.add_argument("--scenario-cycles", type=int, default=300)
    parser.add_argument("--scenario-replications", type=int, default=100)
    parser.add_argument("--seed", default="M0")
    parser.add_argument("--commit", default="not given")
    arguments = parser.parse_args()
    sections = arguments.sections.split(",")
    digest = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    p = Parameters()
    result: dict[str, object] = {}
    seconds: dict[str, float] = {}
    if arguments.out.exists():
        stored = json.loads(arguments.out.read_text(encoding="utf-8"))
        if stored.get("meta", {}).get("script_sha256") == digest:
            result = stored  # sections computed earlier by this same file are kept
            seconds = dict(stored["meta"].get("seconds", {}))
    result["meta"] = {
        "run": "M0, exploratory numerical run of the closed mathematical model",
        "status": "admits nothing (R2); synthetic in-house tasks (R13); no model called",
        "script_sha256": digest,
        "commit": arguments.commit,
        "seed": arguments.seed,
        "python": platform.python_version(),
        "seconds": seconds,
    }
    result["parameters"] = asdict(p)
    for section in sections:
        started = time.time()
        if section == "check":
            result["closed_form_check"] = closed_form_check(1000)
        elif section == "base":
            result["run_60_cycles"] = run_block(
                arguments.seed + "/60",
                60,
                arguments.replications,
                p,
                {
                    "cycles_1_30": (0, 30),
                    "cycles_31_40": (30, 40),
                    "cycles_31_60": (30, 60),
                    "cycles_1_60": (0, 60),
                },
                5,
            )
        elif section == "long":
            last = arguments.long_cycles
            result["run_long"] = run_block(
                arguments.seed + "/long",
                last,
                arguments.long_replications,
                p,
                {"first_60": (0, 60), "last_300": (last - 300, last), "all": (0, last)},
                50,
            )
        elif section == "scenarios":
            last = arguments.scenario_cycles
            result["scenarios"] = {
                name: {
                    "changed": changes,
                    **run_block(
                        f"{arguments.seed}/scenario/{name}",
                        last,
                        arguments.scenario_replications,
                        replace(p, **changes),
                        {"first_60": (0, 60), "all": (0, last)},
                        50,
                    ),
                }
                for name, changes in SCENARIOS.items()
            }
        else:
            parser.error(f"unknown section: {section}")
        seconds[section] = round(time.time() - started, 1)
        print(f"section {section}: {seconds[section]} s")
    arguments.out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    check = result.get("closed_form_check")
    if isinstance(check, dict):
        print(f"closed-form check passed: {check['passed']}")
    base = result.get("run_60_cycles")
    if isinstance(base, dict):
        for arm, entry in base["windows"]["cycles_1_60"].items():
            print(
                f"  {arm:24s} solved {entry['solved']:.3f}"
                f"  spent {entry['budget_share_spent']:.3f}"
                f"  yield/cost {entry['yield_per_cost']:.4f}"
                f"  with search {entry['yield_per_cost_with_search']:.4f}"
            )
    print(f"written {arguments.out.name}")
    return 0 if not isinstance(check, dict) or check["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
