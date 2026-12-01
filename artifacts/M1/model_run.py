"""Exploratory numerical run M1: version 2 of the closed mathematical model, against M0.

Version 2 changes five things in the model of M0 (artifacts/M0/model_run.py), one for each
finding of that run. Each is marked below with the word "Correction".

1. One criterion. The utility of a cycle is U = Y - price * cost. The price is the running
   yield per unit of cost of the laboratory itself, so that raising the mean of U raises the
   yield per cost J (Dinkelbach's transform of a ratio). Regulation and variant search both
   read U. Nothing reads a fixed target or a second criterion.
2. Regulation by the gradient of U. Each random choice that a regulated parameter governs
   (review or not, one more request or not) is correlated with the advantage of the cycle:
   U minus its running mean on tasks of the same size. There are no set-points to saturate
   against.
3. A graph that decides something. The weights of (c) give way to two tables, both updated
   from local outcomes. One records who gives a usable answer for which discipline: it
   orders the requests and chooses the reviewer. The other records who has worked with whom
   (familiarity): it raises the chance that a contribution is integrated.
4. A search that pays for less. Only the mutant replays, from the recorded state and seed
   of each recent live cycle, so that its difference from what really happened is paired
   exactly. After a rejected trial the wait before the next one doubles. Only flags of the
   protocol are searched: a learning rule cannot be judged on ten replayed tasks.
5. A record store with an equation. A verified solution is reused whole on the same set of
   disciplines, as in M0, and in part on a task that shares some of them (transfer).

Arms: the two baselines, the static laboratory and the full laboratory of M0, unchanged (the
run checks that they reproduce the stored result of M0 value for value); version 2 in full;
version 2 with one mechanism at a time put back as it was in M0; version 2 without the
effect of familiarity, which is the one gain that correction 3 assumes and does not learn.

Expectations, written before the first run of this file:
E1. With the cost of the search counted, the yield per cost of version 2 is well above that
    of M0, because the search costs several times less.
E2. The regulated parameters no longer saturate. At 60 cycles the new regulation makes no
    measurable difference to the solved share; its yield per cost is above that of the old
    regulation, which spent budget chasing targets.
E3. Within 60 cycles the first table rates the members with the undeclared second discipline
    above the other non-owners. Its effect on the solved share is positive and small.
E4. With transfer, the fall of the solved share after the shift at cycle 31 is smaller than
    in M0.
E5. The solved share of version 2 may be below that of M0, because cost now has a price.

Requested by the maintainer on 2026-11-30, outside the sequence of gates. The run calls no
model, spends nothing and admits nothing (R2). Its tasks are synthetic and in-house, so they
are never admission evidence (R13). Every value in `Parameters` is an assumption of the
builder, not a measurement: the run shows how the architecture behaves, not how a laboratory
of real members would perform. The values of version 2 were fixed before its first run.
`SCENARIOS` repeats the run with one assumption changed at a time.

Standard library only (R21). Bounded (R25): a fixed number of cycles and replications.
Deterministic for a given seed. Floats are added with math.fsum, because the built-in sum
gives different last digits before and after Python 3.12.

Engineering names (R17): "routing weights" is the graph W of version 1, "request table" and
"familiarity" its two successors, "regulated parameters" the vector E, "variant flags" the
structure G, "record store" the shared folder M.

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
from collections import deque
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

CORRECT, WRONG, NO_ANSWER = 1, 0, -1
FLAG_NAMES = ("extra_step", "targeted_review", "centred_credit", "nominal_routing")
SEARCHED_IN_VERSION_2 = (0, 1, 3)  # Correction 4: flags of the protocol only
# Closure 1 (tasks): the disciplines that occur together, before and after the shift.
REGIME_GROUPS = (((0, 1, 2), (3, 4, 5)), ((0, 3), (1, 4), (2, 5)))
SAMPLE_EVERY = 5  # the graph is measured every this many cycles


@dataclass(frozen=True)
class Parameters:
    # ----- As in M0 -----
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
    # Closure 3 of M0 (graph and yield): attention shares set who is asked after the
    # declared owner, who reviews, and how well the lead integrates a contribution.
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
    # (c) of M0: outcome-weighted update of the routing weights.
    learning_rate: float = 0.15
    decay: float = 0.05
    baseline_rate: float = 0.10
    # (d) of M0: three running indicators regulate two parameters towards set-points.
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
    # (e): four flags; a mutant replays recent tasks against the incumbent.
    start_flags: tuple[int, int, int, int] = (1, 0, 1, 1)
    search_period: int = 10
    replay_tasks: int = 10
    cost_weight: float = 0.3  # criterion of M0 only
    length_weight: float = 0.01
    gate_z: float = 1.645
    step_start: float = 1.0  # expected number of flags changed by a mutation
    step_bounds: tuple[float, float] = (0.5, 2.0)
    step_rate: float = 0.5  # one-fifth success rule
    # Record store: a verified solution is reused on the same set of disciplines.
    reuse_success: float = 0.90
    record_decay: float = 0.02
    # ----- Version 2 -----
    # Correction 1: the price of one unit of cost, in solved tasks.
    price_start: float = 0.08
    price_cost_start: float = 5.0
    price_rate: float = 0.05
    price_fixed: float = -1.0  # a value >= 0 fixes the price; 0 counts solved tasks only
    advantage_rate: float = 0.10
    # Correction 2: steps of the regulated parameters along the estimated gradient of U.
    gradient_gain_review: float = 0.04
    gradient_gain_consults: float = 0.10
    review_rate_bounds_gradient: tuple[float, float] = (0.05, 0.95)
    consult_chance_bounds: tuple[float, float] = (0.05, 0.95)
    # Correction 3: the request table and familiarity.
    table_owner: float = 0.5  # the declared discipline is only the starting value
    table_other: float = 0.2
    table_rate: float = 0.15
    table_temperature: float = 0.10
    familiarity_gain: float = 0.20  # assumed: practice raises the chance of integration
    familiarity_half: float = 2.0
    # Correction 4: the longest wait between two trials of the search.
    wait_max: int = 160
    # Correction 5: reuse of part of a verified solution on an overlapping task.
    transfer_cost: float = 0.25  # per discipline taken from the record
    transfer_fidelity: float = 0.80  # assumed: chance that the part fits the new task


# One assumption changed at a time. Each is a reading aid, not a tuned result.
SCENARIOS: dict[str, dict[str, object]] = {
    "only_solved_counts": {"price_fixed": 0.0},
    "weak_transfer": {"transfer_fidelity": 0.5},
}


@dataclass(frozen=True)
class Design:
    """The version of each mechanism in an arm: 0 off, 1 as in M0, 2 as in version 2."""

    version: int  # 1: the criteria of M0; 2: Correction 1, the utility U everywhere
    records: int
    graph: int  # 3: version 2 without the effect of familiarity
    regulation: int
    search: int


ARMS = {
    "lab_static": Design(1, 0, 0, 0, 0),
    "lab_full": Design(1, 1, 1, 1, 1),  # the full laboratory of M0
    "v2_full": Design(2, 2, 2, 2, 2),
    "v2_old_records": Design(2, 1, 2, 2, 2),
    "v2_old_graph": Design(2, 2, 1, 2, 2),
    "v2_old_regulation": Design(2, 2, 2, 1, 2),
    "v2_old_search": Design(2, 2, 2, 2, 1),
    "v2_no_familiarity": Design(2, 2, 3, 2, 2),
}
BASELINES = ("best_single", "ensemble")
GRAPH_METRICS = (
    "concentration",
    "share_first_regime",
    "share_second_regime",
    "table_owner",
    "table_second_discipline",
    "table_others",
    "integration_gain",
)
STATE_METRICS = (
    "reused",
    "transferred",
    "complete",
    "escaped",
    "review_rate",
    "extra_consults",
    "price",
    *GRAPH_METRICS,
    "records",
    "step",
    "search_tried",
    "search_accepted",
    *FLAG_NAMES,
)
CONTRASTS = (
    ("lab_static", "best_single"),
    ("lab_static", "ensemble"),
    ("lab_full", "lab_static"),
    ("v2_full", "lab_static"),
    ("v2_full", "lab_full"),
    ("v2_full", "best_single"),
    ("v2_full", "ensemble"),
    ("v2_full", "v2_old_records"),
    ("v2_full", "v2_old_graph"),
    ("v2_full", "v2_old_regulation"),
    ("v2_full", "v2_old_search"),
    ("v2_full", "v2_no_familiarity"),
)


@dataclass(frozen=True)
class Task:
    required: tuple[int, ...]
    ease: float


@dataclass
class Outcome:
    solved: bool
    complete: bool
    cost: float
    used: list[tuple[int, int]]  # (member, lead): contributions the lead integrated
    reused: bool
    asked: list[tuple[int, int, bool]] = field(default_factory=list)  # discipline, member, kept
    review_score: float = 0.0  # sum over review draws of (drawn - chance)
    consult_score: float = 0.0  # sum over extra-request draws of (drawn - chance)
    source: frozenset[int] | None = None  # the record that parts were taken from
    transferred: int = 0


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
    # Version 2.
    table: list[list[float]] = field(default_factory=list)  # table[k][i]: member i on k
    familiarity: list[list[float]] = field(default_factory=list)  # [member][lead]
    price_yield: float = 0.0
    price_cost: float = 1.0
    advantage_base: dict[int, float] = field(default_factory=dict)
    wait: int = 0
    next_trial: int = 0


@dataclass
class Logged:
    """A live cycle as the search needs it: the task, the state before it, what happened."""

    task: Task
    hold: dict[int, list[bool]]
    seed: int
    before: LabState
    solved: float
    cost: float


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


def softmax(values: list[float], temperature: float) -> list[float]:
    top = max(values)
    scaled = [math.exp((value - top) / temperature) for value in values]
    total = math.fsum(scaled)
    return [value / total for value in scaled]


def attention(state: LabState, lead: int, p: Parameters) -> list[float]:
    """(b) applied to reading: shares of the lead's attention, a softmax of the weights."""
    raw = [0.0 if i == lead else state.weights[i][lead] for i in range(p.members)]
    return softmax(raw, p.attention_temperature)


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
    records: int,
    graph: int,
    live: bool,
    explore: bool,
) -> Outcome:
    """One cycle of the laboratory on one task: reuse, ask, integrate, review, assemble.

    `records` and `graph` are the versions of those mechanisms (see `Design`). A replay is
    not `live`: it reads the record store and never changes it. With `explore` the chance of
    one more request never reaches 0 or 1, so that Correction 2 always has a draw to learn
    from. With `records` and `graph` at 0 or 1 and `explore` off this is the cycle of M0.
    """
    n = p.members
    budget = p.budget_per_discipline * len(task.required)
    cost = 0.0
    key = frozenset(task.required)
    if records and key in state.records:
        cost += p.reuse_cost
        if not state.records[key]:
            if live:
                del state.records[key]  # the verifier exposes a decayed record
        elif rng.random() < p.reuse_success:
            return Outcome(True, True, cost, [], True)
    extra_step, targeted, _centred, nominal = flags
    if extra_step:
        cost += p.extra_step_cost * len(task.required)
    # Correction 5: parts of the verified solution that shares most disciplines with the task.
    taken: dict[int, int] = {}
    source = None
    if records == 2:
        most = 0
        for stored in sorted(state.records, key=sorted):
            shared = len(stored & key)
            if stored != key and shared > most:
                most, source = shared, stored
        if source is not None:
            intact = state.records[source]
            for k in task.required:
                if k in source:
                    cost += p.transfer_cost
                    fits = intact and rng.random() < p.transfer_fidelity
                    taken[k] = CORRECT if fits else WRONG
    lead = task.required[0]  # the member whose declared discipline comes first
    share = attention(state, lead, p)
    median = sorted(share[i] for i in range(n) if i != lead)[(n - 1) // 2]
    used: list[tuple[int, int]] = []
    asked_log: list[tuple[int, int, bool]] = []
    review_score = consult_score = 0.0
    all_correct = True
    for k in task.required:
        if k in taken:
            all_correct = all_correct and taken[k] == CORRECT
            continue
        if graph >= 2:  # Correction 3: the request table orders the requests and the review
            order = softmax(state.table[k], p.table_temperature)
            trusted_from = sorted(state.table[k])[n // 2]
        else:
            order = share
        whole = int(state.extra_consults)
        chance = state.extra_consults - whole
        if explore:
            chance = clip(chance, *p.consult_chance_bounds)
        one_more = rng.random() < chance
        consult_score += float(one_more) - chance
        limit = 1 + whole + one_more
        pool = list(range(n))
        accepted = None
        for asked in range(limit):
            if cost + 1.0 > budget or not pool:
                break
            # The declared owner of discipline k first, then by the shares.
            member = k if nominal and asked == 0 else draw_by_share(rng, pool, order)
            pool.remove(member)
            cost += 1.0
            given = answer(rng, hold[k][member], p)
            if given == NO_ANSWER:
                asked_log.append((k, member, False))
                continue
            if member != lead:
                if graph >= 2:
                    chance = p.integration_base + p.integration_gain
                    if graph == 2:
                        known = state.familiarity[member][lead]
                        chance += p.familiarity_gain * known / (known + p.familiarity_half)
                else:
                    relative = share[member] * n
                    chance = min(
                        p.integration_max, p.integration_base + p.integration_gain * relative
                    )
                if rng.random() >= chance:
                    asked_log.append((k, member, False))
                    continue  # the lead fails to integrate this contribution
            if targeted and member != lead:
                if graph >= 2:
                    trusted = state.table[k][member] >= trusted_from
                else:
                    trusted = share[member] >= median
                review = 0.0 if trusted else min(1.0, 2.0 * state.review_rate)
            else:
                review = state.review_rate
            if cost + p.review_cost <= budget:
                drawn = rng.random() < review
                review_score += float(drawn) - review
                if drawn:
                    cost += p.review_cost
                    reviewer = draw_by_share(rng, [i for i in range(n) if i != member], order)
                    if given == WRONG:
                        chance = p.detect_competent if hold[k][reviewer] else p.detect_other
                    elif hold[k][reviewer]:
                        chance = p.false_alarm_competent
                    else:
                        chance = p.false_alarm_other
                    if rng.random() < chance:
                        asked_log.append((k, member, False))
                        continue  # rejected by the review
            accepted = given
            asked_log.append((k, member, True))
            if member != lead:
                used.append((member, lead))
            break
        if accepted is None:
            return Outcome(
                False,
                False,
                cost,
                used,
                False,
                asked_log,
                review_score,
                consult_score,
                source,
                len(taken),
            )
        all_correct = all_correct and accepted == CORRECT
    return Outcome(
        all_correct,
        True,
        cost,
        used,
        False,
        asked_log,
        review_score,
        consult_score,
        source,
        len(taken),
    )


def update_weights(state: LabState, outcome: Outcome, p: Parameters) -> None:
    """(c) of M0: w <- (1 - decay) w + rate * used * (Y - baseline)."""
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
    """(d) of M0: E <- projection of E + K (I - target) on the bounds."""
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
    graph: int,
) -> tuple[bool, float]:
    """(e) of M0: a mutant of the flags replays the recent tasks against the incumbent.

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
            outcome = solve_lab(
                random.Random(seed), task, hold, state, p, flags, 0, graph, False, False
            )
            overhead += outcome.cost
            scores.append(float(outcome.solved) - p.cost_weight * outcome.cost / budget)
        differences.append(scores[1] - scores[0])
    return gate(state, mutant, differences, p), overhead


def gate(state: LabState, mutant: tuple[int, ...], differences: list[float], p: Parameters) -> bool:
    """Accept the mutant if the lower bound of its mean advantage is above zero."""
    count = len(differences)
    raw_mean = math.fsum(differences) / count
    spread = math.sqrt(math.fsum((d - raw_mean) ** 2 for d in differences) / (count - 1))
    mean = raw_mean - p.length_weight * (sum(mutant) - sum(state.flags))
    accepted = mean - p.gate_z * spread / math.sqrt(count) > 0.0
    if accepted:
        state.flags = mutant
    state.step = clip(state.step * math.exp(p.step_rate * (float(accepted) - 0.2)), *p.step_bounds)
    return accepted


def price_of(state: LabState, p: Parameters) -> float:
    """Correction 1: the price of a unit of cost is the laboratory's own yield per cost."""
    return p.price_fixed if p.price_fixed >= 0.0 else state.price_yield / state.price_cost


def learn(state: LabState, outcome: Outcome, size: int, p: Parameters, design: Design) -> None:
    """Corrections 1 to 3 after a live cycle of version 2."""
    solved = float(outcome.solved)
    utility = solved - price_of(state, p) * outcome.cost
    state.price_yield += p.price_rate * (solved - state.price_yield)
    state.price_cost += p.price_rate * (outcome.cost - state.price_cost)
    if not outcome.reused:
        # The advantage: U against its running mean on tasks of the same size.
        advantage = utility - state.advantage_base.setdefault(size, utility)
        state.advantage_base[size] += p.advantage_rate * advantage
        if design.regulation == 2:  # Correction 2
            state.review_rate = clip(
                state.review_rate + p.gradient_gain_review * advantage * outcome.review_score,
                *p.review_rate_bounds_gradient,
            )
            state.extra_consults = clip(
                state.extra_consults + p.gradient_gain_consults * advantage * outcome.consult_score,
                *p.extra_consults_bounds,
            )
    if design.graph >= 2:  # Correction 3
        for k, member, kept in outcome.asked:
            signal = solved if kept else 0.0
            state.table[k][member] += p.table_rate * (signal - state.table[k][member])
        keep = 1.0 - p.decay
        for row in state.familiarity:
            for j in range(len(row)):
                row[j] *= keep
        for member, lead in outcome.used:
            state.familiarity[member][lead] += 1.0


def search_version_2(
    rng: random.Random, state: LabState, log: deque[Logged], p: Parameters, design: Design
) -> tuple[bool, float]:
    """Correction 4: the trial of a mutant of the protocol flags, scored with U.

    With `design.search == 2` only the mutant replays, each recent live cycle from its
    recorded state and seed, against what really happened. With 1 the procedure is that of
    M0: incumbent and mutant both replay from the current state, the record store off.
    """
    chance = min(1.0, state.step / len(SEARCHED_IN_VERSION_2))
    mutant = state.flags
    while mutant == state.flags:
        mutant = tuple(
            flag ^ (index in SEARCHED_IN_VERSION_2 and rng.random() < chance)
            for index, flag in enumerate(state.flags)
        )
    price = price_of(state, p)
    explore = design.regulation == 2
    differences = []
    overhead = 0.0
    for entry in log:
        if design.search == 2:
            replayed = solve_lab(
                random.Random(entry.seed),
                entry.task,
                entry.hold,
                entry.before,
                p,
                mutant,
                design.records,
                design.graph,
                False,
                explore,
            )
            overhead += replayed.cost
            happened = entry.solved - price * entry.cost
            differences.append(float(replayed.solved) - price * replayed.cost - happened)
        else:
            seed = rng.getrandbits(48)
            scores = []
            for flags in (state.flags, mutant):
                outcome = solve_lab(
                    random.Random(seed),
                    entry.task,
                    entry.hold,
                    state,
                    p,
                    flags,
                    0,
                    design.graph,
                    False,
                    explore,
                )
                overhead += outcome.cost
                scores.append(float(outcome.solved) - price * outcome.cost)
            differences.append(scores[1] - scores[0])
    return gate(state, mutant, differences, p), overhead


def copy_state(state: LabState) -> LabState:
    return replace(
        state,
        weights=[row[:] for row in state.weights],
        table=[row[:] for row in state.table],
        familiarity=[row[:] for row in state.familiarity],
        records=dict(state.records),
        advantage_base=dict(state.advantage_base),
    )


def graph_row(state: LabState, p: Parameters) -> dict[str, float]:
    n = p.members
    concentration = first = second = 0.0
    for lead in range(n):
        share = attention(state, lead, p)
        concentration += max(share[i] for i in range(n) if i != lead)
        first += math.fsum(share[i] for i in range(n) if i != lead and i // 3 == lead // 3)
        second += share[(lead + 3) % n]
    owner = second_discipline = others = gain = 0.0
    for k in range(n):
        owner += state.table[k][k]
        second_discipline += state.table[k][(k - 1) % n]  # member k - 1 also holds k
        others += math.fsum(state.table[k][i] for i in range(n) if i not in (k, (k - 1) % n))
        gain += math.fsum(
            p.familiarity_gain * known / (known + p.familiarity_half)
            for i, known in enumerate(state.familiarity[k])
            if i != k
        )
    return {
        "concentration": concentration / n,
        "share_first_regime": first / n,
        "share_second_regime": second / n,
        "table_owner": owner / n,
        "table_second_discipline": second_discipline / n,
        "table_others": others / n / (n - 2),
        "integration_gain": gain / n / (n - 1),
    }


def new_state(p: Parameters) -> LabState:
    n = p.members
    return LabState(
        weights=[[0.0] * n for _ in range(n)],
        review_rate=p.review_rate_start,
        extra_consults=p.extra_consults_start,
        flags=p.start_flags,
        step=p.step_start,
        escaped=p.target_escaped,
        incomplete=p.target_incomplete,
        cost_share=p.target_cost_share,
        table=[[p.table_owner if i == k else p.table_other for i in range(n)] for k in range(n)],
        familiarity=[[0.0] * n for _ in range(n)],
        price_yield=p.price_start * p.price_cost_start,
        price_cost=p.price_cost_start,
        wait=p.search_period,
        next_trial=p.search_period,
    )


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
    for name, design in ARMS.items():
        if names is not None and name not in names:
            continue
        rng = random.Random(seed + "/" + name)
        state = new_state(p)
        rows: dict[str, list[float]] = {
            metric: [] for metric in ("solved", "cost", "overhead", *STATE_METRICS)
        }
        seen = graph_row(state, p)
        log: deque[Logged] = deque(maxlen=p.replay_tasks)
        explore = design.regulation == 2
        for t, (task, hold) in enumerate(tasks):
            if design.records:
                for key in sorted(state.records, key=sorted):
                    if state.records[key] and rng.random() < p.record_decay:
                        state.records[key] = False
            if design.version == 1:
                outcome = solve_lab(
                    rng,
                    task,
                    hold,
                    state,
                    p,
                    state.flags,
                    design.records,
                    design.graph,
                    True,
                    False,
                )
            else:  # the cycle has its own seed and is logged, so that it can be replayed
                cycle_seed = rng.getrandbits(48)
                before = copy_state(state) if design.search == 2 else state
                outcome = solve_lab(
                    random.Random(cycle_seed),
                    task,
                    hold,
                    state,
                    p,
                    state.flags,
                    design.records,
                    design.graph,
                    True,
                    explore,
                )
                log.append(
                    Logged(task, hold, cycle_seed, before, float(outcome.solved), outcome.cost)
                )
            if design.records and outcome.solved and not outcome.reused:
                state.records[frozenset(task.required)] = True
            if (
                outcome.source is not None
                and not outcome.solved
                and not state.records.get(outcome.source, True)
            ):
                del state.records[outcome.source]  # a failure exposes the decayed source
            if design.version == 2:
                learn(state, outcome, len(task.required), p, design)
            if design.graph == 1:
                update_weights(state, outcome, p)
            if design.regulation == 1:
                regulate(state, outcome, budgets[t], p)
            if design.graph and (t + 1) % SAMPLE_EVERY == 0:
                seen = graph_row(state, p)
            tried = accepted = False
            overhead = 0.0
            if design.search and t + 1 < cycles:
                if design.search == 2:
                    if t + 1 == state.next_trial:
                        tried = True
                        accepted, overhead = search_version_2(rng, state, log, p, design)
                        state.wait = p.search_period if accepted else 2 * state.wait
                        state.wait = min(state.wait, p.wait_max)
                        state.next_trial = t + 1 + state.wait
                elif (t + 1) % p.search_period == 0:
                    tried = True
                    if design.version == 1:
                        recent = tasks[t + 1 - p.replay_tasks : t + 1]
                        accepted, overhead = search_step(rng, state, recent, p, design.graph)
                    else:
                        accepted, overhead = search_version_2(rng, state, log, p, design)
            row = dict(seen)
            row.update({flag: float(on) for flag, on in zip(FLAG_NAMES, state.flags, strict=True)})
            row.update(
                solved=float(outcome.solved),
                cost=outcome.cost,
                overhead=overhead,
                reused=float(outcome.reused),
                transferred=float(outcome.transferred),
                complete=float(outcome.complete),
                escaped=float(outcome.complete and not outcome.solved),
                review_rate=state.review_rate,
                extra_consults=state.extra_consults,
                price=price_of(state, p) if design.version == 2 else 0.0,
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


def compare_with_m0(base: dict, stored: dict) -> dict[str, object]:
    """The arms of M0 in this file against the stored result of M0, value for value."""
    old = stored["run_60_cycles"]
    pairs = []
    for label, rows in old["contrasts"].items():
        pairs += [
            (entry, base["contrasts"][label][name])
            for name, entry in rows.items()
            if name in base["contrasts"][label]
        ]
    for arm in ("best_single", "ensemble", "lab_static", "lab_full"):
        sizes = "solved_by_required_disciplines"
        pairs.append((old[sizes][arm], base[sizes][arm]))
        pairs += [
            (rows[arm], base["windows"][label][arm]) for label, rows in old["windows"].items()
        ]
        for metric, values in old["trajectories"][arm].items():
            now = base["trajectories"][arm][metric]
            pairs.append((dict(enumerate(values)), dict(enumerate(now))))
    compared = sum(len(was) for was, _ in pairs)
    different = sum(now.get(key) != value for was, now in pairs for key, value in was.items())
    return {
        "m0_script_sha256": stored["meta"]["script_sha256"],
        "replications": [old["replications"], base["replications"]],
        "values_compared": compared,
        "values_different": different,
        "identical": different == 0 and old["replications"] == base["replications"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("result.json"))
    parser.add_argument("--sections", default="check,base,long,scenarios")
    parser.add_argument("--replications", type=int, default=1000)
    parser.add_argument("--long-cycles", type=int, default=600)
    parser.add_argument("--long-replications", type=int, default=100)
    parser.add_argument("--scenario-cycles", type=int, default=300)
    parser.add_argument("--scenario-replications", type=int, default=100)
    parser.add_argument("--seed", default="M0")  # the tasks and draws of M0
    parser.add_argument("--commit", default="not given")
    parser.add_argument(
        "--m0", type=Path, default=Path(__file__).resolve().parent.parent / "M0" / "result.json"
    )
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
        "run": "M1, version 2 of the closed mathematical model against M0",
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
            base = run_block(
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
            result["run_60_cycles"] = base
            if arguments.m0.exists():
                stored_m0 = json.loads(arguments.m0.read_text(encoding="utf-8"))
                result["same_as_m0"] = compare_with_m0(base, stored_m0)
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
    same = result.get("same_as_m0")
    if isinstance(check, dict):
        print(f"closed-form check passed: {check['passed']}")
    if isinstance(same, dict):
        print(f"arms of M0 identical to the stored result of M0: {same['identical']}")
    base = result.get("run_60_cycles")
    if isinstance(base, dict):
        for arm, entry in base["windows"]["cycles_1_60"].items():
            print(
                f"  {arm:20s} solved {entry['solved']:.3f}"
                f"  spent {entry['budget_share_spent']:.3f}"
                f"  yield/cost {entry['yield_per_cost']:.4f}"
                f"  with search {entry['yield_per_cost_with_search']:.4f}"
            )
    print(f"written {arguments.out.name}")
    passed = not isinstance(check, dict) or check["passed"]
    passed = passed and (not isinstance(same, dict) or same["identical"])
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
