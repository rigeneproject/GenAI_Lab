"""Exploratory numerical run M7: version 7 of the closed mathematical model, against M6.

In M3, M4 and M6 the result turned on one number the builder had assumed: the value of a
new record, half a solved task. Version 7, agreed with the maintainer, lets the laboratory
estimate it from the use it makes of its records:

13. The value of a record, learned. Each time a record is used the laboratory credits the
    store with what the use was worth against working live:
      exact reuse:  (solved - q) + lambda * (m * c_live - cost)
      transfer:     (j / m) * (solved - q)
    with q its estimate of solving a task of that size live (by size, as in Correction 10),
    m the disciplines of the task, j the parts taken, c_live its estimate of the cost of a
    live part, lambda the price of cost. It counts the records lost (a decayed record
    exposed by a use). The value of a new record is the credit per record lost, both
    discounted by `forgetting` at each cycle, starting from the assumed half a task with
    the weight of one record:  V = (0.5 + credit) / (1 + lost).
    By the renewal-reward theorem credit per record lost estimates the value of a record
    over its life, if the store is stationary; while it fills, records still alive have
    earned credit without being counted as lost, so the estimate starts high.

Arms: every arm of M6, unchanged (the run fails if one does not reproduce the stored result
of M6); version 5 with the value learned; version 6 with the value learned.

Expectations, written before the first run of this file:
E30. At cycle 600 the learned value is between 0.8 and 3 solved tasks, in both arms.
E31. Over 600 cycles version 6 with the value learned is above version 6, and not below
     "verify everything".
E32. Over 600 cycles version 5 with the value learned is not below "verify everything".
E33. With verification three times dearer, both arms with the value learned are above
     their counterparts with the value assumed.
E34. On tasks with four disciplines, version 6 with the value learned solves within 5
     points of "verify everything" over 600 cycles (version 6: 37.4 % against 51.1 %).

Requested by the maintainer on 2026-12-01 ("Si", at 23:59 of 2026-11-30), outside the
sequence of gates. No model is called, nothing is spent, nothing is admitted (R2, R13).
Every value in `Parameters` is an assumption of the builder. The values of version 7 were
fixed before its first run. Standard library only (R21), bounded (R25), deterministic,
floats added with math.fsum.

Version 6, as written for M6:

12. The choice of an observation: belief part by part, reviews bought as noisy readings
    looking two ahead, exact verification as a reference, then deliver, verify or withhold.

Expectations, written before the first run of this file:
E24. Over 600 cycles the net yield per cost of version 6, with search, verification and
     reviews counted, is above that of version 5 and not below that of "verify everything"
     (M4: 0.2954 and 0.3097).
E25. Over 600 cycles version 6 delivers a wrong answer in fewer than 5 % of the cycles
     (version 5: 13.5 %) and solves at most 3 points fewer tasks than version 5.
E26. Reviews are bought rarely when a verification costs one unit, fewer than 0.3 per
     assembled answer over 600 cycles, and at least twice as often when it costs three;
     there version 6 is above version 5 and above version 3 (M4: version 5 was 0.0227
     below version 3).
E27. Two reviews ahead is not below one review ahead in any scenario; the difference is
     above 0.005 only where verification is dear.
E28. At cycle 300 each fitted rate of the reviews is within 0.10 of the rate measured on
     the reviews actually bought, for the kinds of review bought at least 0.02 times per
     cycle.
E29. Reviews as readings are worth something: version 6 is not below version 6 without
     reviews in any scenario, and above it by at least 0.005 where verification is dear.

Requested by the maintainer on 2026-11-30 ("Si", at 22:40), outside the sequence of gates.
No model is called, nothing is spent, nothing is admitted (R2, R13). Every value in
`Parameters` is an assumption of the builder. The values of version 6 were fixed before its
first run. Standard library only (R21), bounded (R25), deterministic, floats added with
math.fsum.

Engineering names (R17): "routing weights" is the graph W of version 1, "request table" and
"familiarity" its two successors, "regulated parameters" the vector E, "variant flags" the
structure G, "record store" the shared folder M.

Earlier corrections, as written for M2 to M4:
 6. A delivered error has a price: U = Y - error_price * X - price * cost.
 7. The filter: one flag per trial, evidence that accumulates, no admission without a replay
    that differs.
 8. Trust in parts taken from a record, fitted on delivered answers.
 9. The request table changes only on solved tasks.
10. An answer may be withheld (M3: it removed more right answers than wrong ones).
11. Verify, deliver or withhold, with one estimate per size of task (M4).

Usage: python model_run.py [--sections check,base,long,flags,scenarios] [--out result.json]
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
SEARCHED = SEARCHED_IN_VERSION_2  # version 3 searches the same three flags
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
    # ----- Version 3 -----
    # Correction 6: the price of a delivered wrong answer, in solved tasks.
    error_price: float = 1.0
    # Correction 7: one flag per trial; the paired differences of a flag accumulate.
    evidence_max: int = 40  # paired differences kept per flag: four trials of ten replays
    gate_z_looks: float = 2.241  # one-sided 5 % shared among four looks at the same evidence
    different_min: int = 1  # replays that must differ before a change can be admitted
    # Correction 8: the laboratory's own estimates, as pseudo-counts (right, wrong).
    trust_start: tuple[float, float] = (1.0, 1.0)  # a part taken from a record is right
    live_start: tuple[float, float] = (1.0, 1.0)  # an accepted answer of live work is right
    answered_start: tuple[float, float] = (1.0, 1.0)  # a live part ends with an answer
    live_cost_start: float = 2.0  # cost of one live part, before any is observed
    forgetting: float = 0.02  # share of the evidence behind an estimate dropped at each use
    trust_optimism: float = 1.0  # standard deviations added to the trust before deciding
    # Correction 9: the request table learns from verified answers and tries the unknown.
    table_count_start: float = 2.0  # weight of the starting entry, in graded answers
    table_rate_floor: float = 0.02
    table_optimism: float = 0.2  # bonus of a member with one graded answer
    # ----- Version 4 -----
    # Correction 10: estimates for the decision to deliver, as pseudo-counts (right, wrong).
    by_size_start: tuple[float, float] = (1.0, 1.0)
    withhold_optimism: float = 1.0  # standard deviations added to the estimate "by size"
    # ----- Version 5 -----
    verify_cost: float = 1.0  # Correction 11: in units of cost, outside the budget of the task
    record_value: float = 0.5  # Correction 11: assumed value of a new record, in solved tasks
    # ----- Version 6 -----
    # Correction 12: the laboratory's estimates of its own instruments, as pseudo-counts.
    reviews_max: int = 3  # reviews that can be bought for one assembled answer
    author_start: tuple[float, float] = (1.0, 1.0)  # an accepted answer is right, by author
    flag_if_wrong_start: tuple[float, float] = (2.0, 1.0)  # a review flags a wrong part, or not
    flag_if_right_start: tuple[float, float] = (1.0, 2.0)  # a review flags a right part, or not
    # ----- Version 7 -----
    record_value_weight: float = 1.0  # Correction 13: weight of the assumed value, in records


# One assumption changed at a time. Each is a reading aid, not a tuned result.
SCENARIOS: dict[str, dict[str, object]] = {
    "weak_transfer": {"transfer_fidelity": 0.5},  # as in M1: same tasks, same draws
    "sound_transfer": {"transfer_fidelity": 0.95},
    "errors_cost_three": {"error_price": 3.0},
    "verification_dear": {"verify_cost": 3.0},
}


@dataclass(frozen=True)
class Design:
    """The version of each mechanism in an arm: 0 off, 1 as in M0, 2 as in M1, 3 or 4 below."""

    version: int  # 1: the criteria of M0; 2: the utility U; 3: U with the price of an error
    records: int  # 2: parts are always taken from a record; 3: only when it is trusted
    graph: int  # 3: version 2 without the effect of familiarity; 4: the table of version 3
    regulation: int
    search: int  # 3: one flag per trial, none without a different replay; 4: all of Correction 7
    start: tuple[int, ...] | None = None  # the flags at the start, when not those of Parameters
    withhold: int = 0  # 1, 2: Correction 10 from parts, by size; 3 to 5: Correction 11


ARMS = {
    "lab_static": Design(1, 0, 0, 0, 0),
    "lab_full": Design(1, 1, 1, 1, 1),  # the full laboratory of M0
    "v2_full": Design(2, 2, 2, 2, 2),  # the full laboratory of M1
    "v3_full": Design(3, 3, 4, 2, 4),
    "v3_no_error_price": Design(2, 3, 4, 2, 4),
    "v3_old_gate": Design(3, 3, 4, 2, 2),
    "v3_gate_single_look": Design(3, 3, 4, 2, 3),
    "v3_blind_transfer": Design(3, 2, 4, 2, 4),
    "v3_exact_reuse_only": Design(3, 1, 4, 2, 4),
    "v3_old_table": Design(3, 3, 2, 2, 4),
    "v4_parts": Design(3, 3, 4, 2, 4, None, 1),
    "v4_by_size": Design(3, 3, 4, 2, 4, None, 2),
    "v5_full": Design(3, 3, 4, 2, 4, None, 3),
    "v5_no_record_value": Design(3, 3, 4, 2, 4, None, 4),
    "v5_always_verify": Design(3, 3, 4, 2, 4, None, 5),
    "v6_full": Design(3, 3, 4, 2, 4, None, 6),
    "v6_one_step": Design(3, 3, 4, 2, 4, None, 7),
    "v6_no_reviews": Design(3, 3, 4, 2, 4, None, 8),
    "v7_choose": Design(3, 3, 4, 2, 4, None, 10),
    "v7_measure": Design(3, 3, 4, 2, 4, None, 11),
}
M6_ARMS = tuple(name for name in ARMS if not name.startswith("v7_"))
REVIEWS_AHEAD = {6: 2, 7: 1, 8: 0, 11: 2}  # Correction 12, by `Design.withhold`
LEARNED = (10, 11)  # Correction 13: the value of a record is learned
BY_SIZE = (2, 3, 4, 5, 10, 11)  # arms that keep the estimate by size of task
# Version 3 without search, from the starting protocol and from each single flip of it.
FLAG_ARMS = {
    "v3_fixed": Design(3, 3, 4, 2, 0),
    "v3_fixed_no_extra_step": Design(3, 3, 4, 2, 0, (0, 0, 1, 1)),
    "v3_fixed_targeted_review": Design(3, 3, 4, 2, 0, (1, 1, 1, 1)),
    "v3_fixed_no_owner_first": Design(3, 3, 4, 2, 0, (1, 0, 1, 0)),
}
SCENARIO_ARMS = (
    "lab_full",
    "v2_full",
    "v3_full",
    "v3_no_error_price",
    "v3_blind_transfer",
    "v3_exact_reuse_only",
    "v4_parts",
    "v4_by_size",
    "v5_full",
    "v5_no_record_value",
    "v5_always_verify",
    "v6_full",
    "v6_one_step",
    "v6_no_reviews",
    "v7_choose",
    "v7_measure",
)
M6_SCENARIO_ARMS = SCENARIO_ARMS[:-2]
BASELINES = ("best_single", "ensemble")
GRAPH_METRICS = (
    "concentration",
    "share_first_regime",
    "share_second_regime",
    "table_owner",
    "table_second_discipline",
    "table_others",
    "integration_gain",
    "table_second_first",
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
    "trust",
    "transfer_offered",
    "transfer_right",
    "admitted_without_difference",
    "admitted_compound",
    "withheld",
    "verified",
    "reviews",
    "record_value",
    "assembled",
    "assembled_right",
    "belief",
    *(
        f"{kind}_{name}"
        for kind in ("owner", "other")
        for name in ("flag_if_wrong", "flag_if_right")
    ),
    *(
        f"{kind}_{name}"
        for kind in ("owner", "other")
        for name in ("reviews_of_wrong", "flags_of_wrong", "reviews_of_right", "flags_of_right")
    ),
)
CONTRASTS = (
    ("lab_static", "best_single"),
    ("lab_static", "ensemble"),
    ("lab_full", "lab_static"),
    ("v2_full", "lab_static"),
    ("v2_full", "lab_full"),
    ("v2_full", "best_single"),
    ("v2_full", "ensemble"),
    ("v3_full", "v2_full"),
    ("v3_full", "lab_full"),
    ("v3_full", "lab_static"),
    ("v3_full", "best_single"),
    ("v3_full", "ensemble"),
    ("v3_full", "v3_no_error_price"),
    ("v3_full", "v3_old_gate"),
    ("v3_full", "v3_gate_single_look"),
    ("v3_gate_single_look", "v3_old_gate"),
    ("v3_full", "v3_blind_transfer"),
    ("v3_full", "v3_exact_reuse_only"),
    ("v3_blind_transfer", "v3_exact_reuse_only"),
    ("v3_full", "v3_old_table"),
    ("v3_fixed_no_extra_step", "v3_fixed"),
    ("v3_fixed_targeted_review", "v3_fixed"),
    ("v3_fixed_no_owner_first", "v3_fixed"),
    ("v4_parts", "v3_full"),
    ("v4_by_size", "v3_full"),
    ("v4_by_size", "v4_parts"),
    ("v4_parts", "v2_full"),
    ("v4_parts", "v3_exact_reuse_only"),
    ("v4_parts", "best_single"),
    ("v5_full", "v3_full"),
    ("v5_full", "v2_full"),
    ("v5_full", "v4_by_size"),
    ("v5_full", "v5_always_verify"),
    ("v5_full", "v5_no_record_value"),
    ("v5_full", "best_single"),
    ("v6_full", "v5_full"),
    ("v6_full", "v5_always_verify"),
    ("v6_full", "v3_full"),
    ("v6_full", "v6_one_step"),
    ("v6_full", "v6_no_reviews"),
    ("v6_no_reviews", "v5_always_verify"),
    ("v6_full", "best_single"),
    ("v7_measure", "v6_full"),
    ("v7_measure", "v5_always_verify"),
    ("v7_choose", "v5_full"),
    ("v7_choose", "v5_always_verify"),
    ("v7_measure", "v7_choose"),
    ("v7_measure", "v3_full"),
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
    # Version 3.
    answers: list[tuple[int, int, int]] = field(default_factory=list)  # discipline, member, given
    live_parts: int = 0  # required disciplines worked live, the unanswered one included
    live_cost: float = 0.0
    offered: bool = False  # a record shared a discipline with the task
    taken_right: int = 0  # parts taken from the record that were right (not seen by the laboratory)
    # Version 4.
    withheld: bool = False  # an answer was assembled and not delivered
    # Version 5.
    verified: bool = False  # the answer was verified before the decision to deliver
    # Version 6.
    assembled: bool = False  # every required discipline had an answer and Correction 12 decided
    right: bool = False  # the assembled answer was right (the laboratory sees it if it verifies)
    belief: float = 0.0  # the laboratory's chance that the answer is right, when it decided
    parts: list[tuple[str, float, list[tuple[str, bool]]]] = field(default_factory=list)
    reviews: int = 0
    review_truth: list[int] = field(default_factory=lambda: [0] * 8)  # not seen by the laboratory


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
    # Version 3. Pseudo-counts are [right, wrong].
    trust: list[float] = field(default_factory=list)  # parts taken from a record
    live: list[float] = field(default_factory=list)  # accepted answers of live work
    answered: list[float] = field(default_factory=list)  # live parts ending with an answer, or not
    live_cost: float = 0.0  # running cost of one live part
    counts: list[list[float]] = field(default_factory=list)  # graded answers behind table[k][i]
    candidate: int = 0  # position in SEARCHED of the flag to try next
    evidence: dict[int, list[float]] = field(default_factory=dict)  # per flag: paired differences
    trials: int = 0
    # Version 4. Per number of required disciplines: delivered answers [right, wrong].
    by_size: dict[int, list[float]] = field(default_factory=dict)
    # Version 7.
    record_credit: float = 0.0
    records_lost: float = 0.0
    # Version 6. Pseudo-counts by kind of author or of reviewer ("owner", "other").
    author: dict[str, list[float]] = field(default_factory=dict)  # [right, wrong]
    flag_if_wrong: dict[str, list[float]] = field(default_factory=dict)  # [flag, no flag]
    flag_if_right: dict[str, list[float]] = field(default_factory=dict)  # [flag, no flag]


@dataclass
class Logged:
    """A live cycle as the search needs it: the task, the state before it, what happened."""

    task: Task
    hold: dict[int, list[bool]]
    seed: int
    before: LabState
    solved: float
    cost: float
    escaped: float = 0.0  # an answer was delivered and was wrong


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
) -> tuple[bool, float, bool]:
    """Baseline B: the best single member spends the budget in an answer-review-retry loop.

    Returns solved, cost, and whether an answer was delivered at all.
    """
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
                return False, cost, False
            if cost + p.review_cost <= budget:
                cost += p.review_cost
                chance = p.self_detect if given == WRONG else p.self_false_alarm
                if rng.random() < chance:
                    continue
            accepted = given
            break
        if accepted is None:
            return False, cost, False
        all_correct = all_correct and accepted == CORRECT
    return all_correct, cost, True


def solve_ensemble(
    rng: random.Random,
    task: Task,
    hold: dict[int, list[bool]],
    table: list[list[float]],
    p: Parameters,
) -> tuple[bool, float, bool]:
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
        return False, cost, False
    weight = right * p.selection_odds
    return rng.random() < weight / (weight + wrong), cost, True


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
    error_price: float = 0.0,
    withhold: int = 0,
) -> Outcome:
    """One cycle of the laboratory on one task: reuse, ask, integrate, review, assemble.

    `records` and `graph` are the versions of those mechanisms (see `Design`). A replay is
    not `live`: it reads the record store and never changes it. With `explore` the chance of
    one more request never reaches 0 or 1, so that Correction 2 always has a draw to learn
    from. With `records` and `graph` at 0 or 1 and `explore` off this is the cycle of M0;
    with both at 2 it is the cycle of M1. `error_price` is read by Correction 8 only.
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
    offered = False
    if records >= 2:
        most = 0
        for stored in sorted(state.records, key=sorted):
            shared = len(stored & key)
            if stored != key and shared > most:
                most, source = shared, stored
        offered = source is not None
        size = len(task.required)
        if offered and records == 3 and transfer_gain(state, size, most, p, error_price) <= 0.0:
            source = None  # Correction 8: the record is not trusted enough for this task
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
    answers: list[tuple[int, int, int]] = []
    authors: dict[int, int] = {}
    truth: dict[int, bool] = {k: given == CORRECT for k, given in taken.items()}
    review_score = consult_score = 0.0
    all_correct = True
    live_parts = 0
    live_from = cost
    taken_right = sum(1 for given in taken.values() if given == CORRECT)
    for k in task.required:
        if k in taken:
            all_correct = all_correct and taken[k] == CORRECT
            continue
        live_parts += 1
        if graph >= 2:  # Correction 3: the request table orders the requests and the review
            order = softmax(state.table[k], p.table_temperature)
            trusted_from = sorted(state.table[k])[n // 2]
            reviewers = order
            if graph == 4:  # Correction 9: members with few graded answers get a bonus
                order = softmax(
                    [
                        entry + p.table_optimism / math.sqrt(graded)
                        for entry, graded in zip(state.table[k], state.counts[k], strict=True)
                    ],
                    p.table_temperature,
                )
        else:
            order = reviewers = share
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
            answers.append((k, member, given))
            if given == NO_ANSWER:
                asked_log.append((k, member, False))
                continue
            if member != lead:
                if graph >= 2:
                    chance = p.integration_base + p.integration_gain
                    if graph in (2, 4):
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
            if withhold not in REVIEWS_AHEAD and cost + p.review_cost <= budget:
                drawn = rng.random() < review
                review_score += float(drawn) - review
                if drawn:
                    cost += p.review_cost
                    reviewer = draw_by_share(rng, [i for i in range(n) if i != member], reviewers)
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
            authors[k] = member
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
                answers,
                live_parts,
                cost - live_from,
                offered,
                taken_right,
            )
        all_correct = all_correct and accepted == CORRECT
        truth[k] = accepted == CORRECT
    live_cost = cost - live_from
    choice = "deliver"
    if withhold in (1, 2):
        if not deliver(state, len(task.required), len(taken), live_parts, p, withhold, error_price):
            choice = "withhold"
    elif withhold in REVIEWS_AHEAD:  # Correction 12
        record = record_value(state, p, withhold in LEARNED)
        choice, bought, parts, belief, review_truth = measure(
            rng, task, hold, state, p, REVIEWS_AHEAD[withhold], error_price, authors, truth, record
        )
        cost += p.review_cost * bought
    elif withhold:
        choice = choose(state, len(task.required), p, withhold, error_price)
    verified = choice == "verify"
    if verified:
        cost += p.verify_cost
    delivered = choice == "deliver" or (verified and all_correct)
    outcome = Outcome(
        all_correct and delivered,
        delivered,
        cost,
        used,
        False,
        asked_log,
        review_score,
        consult_score,
        source,
        len(taken),
        answers,
        live_parts,
        live_cost,
        offered,
        taken_right,
        not delivered,
        verified,
    )
    if withhold in REVIEWS_AHEAD:
        outcome.assembled, outcome.right, outcome.belief = True, all_correct, belief
        outcome.parts, outcome.reviews, outcome.review_truth = parts, bought, review_truth
    return outcome


def rate(counts: list[float] | tuple[float, float]) -> float:
    return counts[0] / (counts[0] + counts[1])


def plan(
    beliefs: list[float],
    queues: list[list[str]],
    ahead: int,
    state: LabState,
    p: Parameters,
    error_price: float,
    price: float,
    record: float,
) -> tuple[float, tuple]:
    """Correction 12: the value of an assembled answer and what to do with it next.

    `beliefs` holds the chance that each part is right; `queues`, for each part, the kinds
    of the reviewers who can still read it, in the order in which they would be asked.
    Stopping is the best of deliver, verify and withhold (Correction 11) at the product of
    the beliefs. A review of the most doubtful part that can still be read is worth the
    expected value after its reading, `ahead - 1` reviews further, minus its cost.
    """
    q = math.prod(beliefs)
    gain = q * (1.0 + record)
    options = (
        (gain - error_price * (1.0 - q), ("deliver",)),
        (gain - price * p.verify_cost, ("verify",)),
        (0.0, ("withhold",)),
    )
    best, action = max(options, key=lambda option: option[0])  # on a tie, the first listed
    readable = [index for index, queue in enumerate(queues) if queue]
    if ahead > 0 and readable:
        index = min(readable, key=lambda i: beliefs[i])
        kind = queues[index][0]
        if_wrong, if_right = rate(state.flag_if_wrong[kind]), rate(state.flag_if_right[kind])
        belief = beliefs[index]
        left = queues[:index] + [queues[index][1:]] + queues[index + 1 :]
        value = -price * p.review_cost
        for flagged in (True, False):
            right_and_seen = belief * (if_right if flagged else 1.0 - if_right)
            wrong_and_seen = (1.0 - belief) * (if_wrong if flagged else 1.0 - if_wrong)
            chance = right_and_seen + wrong_and_seen
            if chance > 0.0:
                after = beliefs[:index] + [right_and_seen / chance] + beliefs[index + 1 :]
                value += (
                    chance * plan(after, left, ahead - 1, state, p, error_price, price, record)[0]
                )
        if value > best + 1e-12:
            best, action = value, ("review", index)
    return best, action


def measure(
    rng: random.Random,
    task: Task,
    hold: dict[int, list[bool]],
    state: LabState,
    p: Parameters,
    ahead: int,
    error_price: float,
    authors: dict[int, int],
    truth: dict[int, bool],
    record: float,
) -> tuple[str, int, list[tuple[str, float, list[tuple[str, bool]]]], float, list[int]]:
    """Correction 12: buy readings of an assembled answer, then deliver, verify or withhold.

    Returns the choice, the reviews bought, for each part its kind, the final belief and
    the readings taken, the belief in the whole answer, and what the reviews really did.
    """
    price = price_of(state, p)
    kinds, beliefs, members, queues = [], [], [], []
    for k in task.required:
        author = authors.get(k)  # None: the part was taken from a record
        if author is None:
            kinds.append("taken")
            beliefs.append(rate(state.trust))
        else:
            kinds.append("owner" if author == k else "other")
            beliefs.append(rate(state.author[kinds[-1]]))
        others = sorted(
            (i for i in range(p.members) if i != author and i != k),
            key=lambda i: -state.table[k][i],
        )
        order = ([] if author == k else [k]) + others  # the declared owner reads first
        members.append(order)
        queues.append(["owner" if member == k else "other" for member in order])
    readings: list[list[tuple[str, bool]]] = [[] for _ in task.required]
    seen = [0] * 8
    bought = 0
    while True:
        open_queues = queues if bought < p.reviews_max else [[] for _ in queues]
        action = plan(beliefs, open_queues, ahead, state, p, error_price, price, record)[1]
        if action[0] != "review":
            break
        index = action[1]
        k = task.required[index]
        member, kind = members[index].pop(0), queues[index].pop(0)
        if truth[k]:
            chance = p.false_alarm_competent if hold[k][member] else p.false_alarm_other
        else:
            chance = p.detect_competent if hold[k][member] else p.detect_other
        flagged = rng.random() < chance
        bought += 1
        slot = (0 if kind == "owner" else 4) + (2 if truth[k] else 0)
        seen[slot] += 1
        seen[slot + 1] += flagged
        if_wrong, if_right = rate(state.flag_if_wrong[kind]), rate(state.flag_if_right[kind])
        right_and_seen = beliefs[index] * (if_right if flagged else 1.0 - if_right)
        wrong_and_seen = (1.0 - beliefs[index]) * (if_wrong if flagged else 1.0 - if_wrong)
        beliefs[index] = right_and_seen / (right_and_seen + wrong_and_seen)
        readings[index].append((kind, flagged))
    parts = list(zip(kinds, beliefs, readings, strict=True))
    return action[0], bought, parts, math.prod(beliefs), seen


def update_instruments(state: LabState, outcome: Outcome, p: Parameters) -> None:
    """Correction 12: what a verified or delivered answer teaches about authors and reviews.

    If the answer was right, every part was right. If it was wrong, each part is charged
    with the probability that it was wrong given the beliefs held at the decision and given
    that at least one part was (as in Correction 8). A review that flagged then counts, with
    that weight, as a flag on a wrong part, and with the rest as a flag on a right one.
    """
    if not outcome.assembled or not (outcome.complete or outcome.verified):
        return
    keep = 1.0 - p.forgetting

    def add(counts: list[float], start: tuple[float, float], first: float, second: float) -> None:
        counts[0] = start[0] + keep * (counts[0] - start[0]) + first
        counts[1] = start[1] + keep * (counts[1] - start[1]) + second

    some_wrong = max(1.0 - math.prod(belief for _, belief, _ in outcome.parts), 1e-12)
    for kind, belief, readings in outcome.parts:
        wrong = 0.0 if outcome.right else (1.0 - belief) / some_wrong
        if kind != "taken":
            add(state.author[kind], p.author_start, 1.0 - wrong, wrong)
        for reviewer, flagged in readings:
            add(
                state.flag_if_wrong[reviewer],
                p.flag_if_wrong_start,
                wrong * flagged,
                wrong * (not flagged),
            )
            add(
                state.flag_if_right[reviewer],
                p.flag_if_right_start,
                (1.0 - wrong) * flagged,
                (1.0 - wrong) * (not flagged),
            )


def record_value(state: LabState, p: Parameters, learned: bool) -> float:
    """Correction 13: the value of a new record, assumed or learned from the store's use."""
    if not learned:
        return p.record_value
    weight = p.record_value_weight
    return (p.record_value * weight + state.record_credit) / (weight + state.records_lost)


def credit_store(state: LabState, outcome: Outcome, size: int, lost: int, p: Parameters) -> None:
    """Correction 13: what one live cycle teaches about the value of the record store."""
    keep = 1.0 - p.forgetting
    state.record_credit *= keep
    state.records_lost = state.records_lost * keep + lost
    right, wrong = state.by_size.get(size, p.by_size_start)
    q = right / (right + wrong)
    if outcome.reused:
        saved = size * state.live_cost - outcome.cost
        state.record_credit += float(outcome.solved) - q + price_of(state, p) * saved
    elif (
        outcome.source is not None
        and outcome.transferred
        and (outcome.complete or outcome.verified)
    ):
        state.record_credit += outcome.transferred / size * (float(outcome.solved) - q)


def choose(state: LabState, size: int, p: Parameters, withhold: int, error_price: float) -> str:
    """Correction 11: deliver, verify or withhold an assembled answer, by expected U."""
    if withhold == 5:
        return "verify"
    right, wrong = state.by_size.get(size, p.by_size_start)
    q = right / (right + wrong)
    record = record_value(state, p, withhold in LEARNED) if withhold in (3, 10) else 0.0
    gain = q * (1.0 + record)
    options = {
        "deliver": gain - error_price * (1.0 - q),
        "verify": gain - price_of(state, p) * p.verify_cost,
        "withhold": 0.0,
    }
    return max(options, key=lambda name: options[name])  # on a tie, the first listed


def deliver(
    state: LabState,
    size: int,
    taken: int,
    worked: int,
    p: Parameters,
    withhold: int,
    error_price: float,
) -> bool:
    """Correction 10: deliver when the estimated chance of a right answer pays for the risk."""
    threshold = error_price / (1.0 + error_price)
    if withhold == 1:
        r = upper(state.trust, p.withhold_optimism)
        e = upper(state.live, p.withhold_optimism)
        return r**taken * e**worked > threshold
    return upper(state.by_size.get(size, p.by_size_start), p.withhold_optimism) > threshold


def upper(counts: list[float] | tuple[float, float], optimism: float) -> float:
    """The mean of a Beta estimate plus `optimism` standard deviations, at most 1."""
    right, wrong = counts
    total = right + wrong
    spread = math.sqrt(right * wrong / (total * total * (total + 1.0)))
    return min(1.0, right / total + optimism * spread)


def transfer_gain(
    state: LabState, size: int, shared: int, p: Parameters, error_price: float
) -> float:
    """Correction 8: the expected gain in U from taking `shared` parts of a task from a record.

    The laboratory reasons with four estimates of its own: the trust r in a taken part, the
    chance g that a live part ends with an accepted answer, the chance e that such an answer
    is right, the cost c of a live part. It treats parts as alike and independent (they are
    not: the ease of a task is common to its parts, and a decayed record spoils all of its
    parts together). With m parts of which j are taken, the task is solved with probability
    r^j (e g)^(m-j) and an answer is delivered with probability g^(m-j); live parts are
    worked in turn and the work stops at the first one left unanswered.
    """
    right, wrong = state.trust
    total = right + wrong
    spread = math.sqrt(right * wrong / (total * total * (total + 1.0)))
    r = min(1.0, right / total + p.trust_optimism * spread)
    e = state.live[0] / (state.live[0] + state.live[1])
    g = state.answered[0] / (state.answered[0] + state.answered[1])
    rest = size - shared
    solved_more = (e * g) ** rest * (r**shared - (e * g) ** shared)
    delivered_more = g**rest * (1.0 - g**shared)
    live_parts_saved = delivered_more / (1.0 - g)
    saved = state.live_cost * live_parts_saved - p.transfer_cost * shared
    return (
        (1.0 + error_price) * solved_more
        - error_price * delivered_more
        + price_of(state, p) * saved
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
    if p.price_fixed >= 0.0:
        return p.price_fixed
    return max(0.0, state.price_yield / state.price_cost)  # a net yield can be negative


def learn(state: LabState, outcome: Outcome, size: int, p: Parameters, design: Design) -> None:
    """After a live cycle of version 2 or 3: Corrections 1 to 3, 6, 8 and 9."""
    solved = float(outcome.solved)
    error_price = p.error_price if design.version == 3 else 0.0  # Correction 6
    gained = solved - error_price * float(outcome.complete and not outcome.solved)
    utility = gained - price_of(state, p) * outcome.cost
    state.price_yield += p.price_rate * (gained - state.price_yield)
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
        if design.records == 3:  # Correction 8
            update_trust(state, outcome, p)
    if design.withhold in REVIEWS_AHEAD:  # Correction 12
        update_instruments(state, outcome, p)
    if design.withhold in BY_SIZE and (outcome.complete or outcome.verified):  # Corrections 10, 11
        counts = state.by_size.setdefault(size, list(p.by_size_start))
        keep = 1.0 - p.forgetting
        for side in (0, 1):
            counts[side] = p.by_size_start[side] + keep * (counts[side] - p.by_size_start[side])
        counts[0 if outcome.solved else 1] += 1.0
    if design.graph == 4:  # Correction 9: only a solved task has answers to grade against
        if outcome.solved:
            for k, member, given in outcome.answers:
                state.counts[k][member] += 1.0
                rate = max(1.0 / state.counts[k][member], p.table_rate_floor)
                state.table[k][member] += rate * (float(given == CORRECT) - state.table[k][member])
    elif design.graph >= 2:  # Correction 3
        for k, member, kept in outcome.asked:
            signal = solved if kept else 0.0
            state.table[k][member] += p.table_rate * (signal - state.table[k][member])
    if design.graph >= 2:
        keep = 1.0 - p.decay
        for row in state.familiarity:
            for j in range(len(row)):
                row[j] *= keep
        for member, lead in outcome.used:
            state.familiarity[member][lead] += 1.0


def update_trust(state: LabState, outcome: Outcome, p: Parameters) -> None:
    """Correction 8: what one cycle teaches about taken parts and about live work.

    Nobody tells the laboratory which part of a wrong answer was wrong. Every part of a
    solved task was right. Each part of a delivered wrong answer is charged with the
    probability that it was wrong, given the current estimates and given that at least one
    part was (the expectation step of a mixture fit). An answer that was not delivered
    teaches nothing about its parts. Before new evidence is added, a share `forgetting` of
    the old evidence is dropped, so that the estimates can follow a store that changes.
    """
    keep = 1.0 - p.forgetting

    def fade(counts: list[float], start: tuple[float, float]) -> None:
        for side in (0, 1):
            counts[side] = start[side] + keep * (counts[side] - start[side])

    if outcome.live_parts:
        assembled = outcome.complete or outcome.withheld
        with_answer = outcome.live_parts - (0 if assembled else 1)
        fade(state.answered, p.answered_start)
        state.answered[0] += with_answer
        state.answered[1] += outcome.live_parts - with_answer
        state.live_cost += p.price_rate * (outcome.live_cost / outcome.live_parts - state.live_cost)
    if not (outcome.complete or outcome.verified):
        return
    taken, worked = outcome.transferred, outcome.live_parts
    r = state.trust[0] / (state.trust[0] + state.trust[1])
    e = state.live[0] / (state.live[0] + state.live[1])
    if outcome.solved:
        taken_wrong = worked_wrong = 0.0
    else:
        some_wrong = 1.0 - r**taken * e**worked
        taken_wrong = (1.0 - r) / some_wrong
        worked_wrong = (1.0 - e) / some_wrong
    if taken:
        fade(state.trust, p.trust_start)
        state.trust[0] += taken * (1.0 - taken_wrong)
        state.trust[1] += taken * taken_wrong
    if worked:
        fade(state.live, p.live_start)
        state.live[0] += worked * (1.0 - worked_wrong)
        state.live[1] += worked * worked_wrong


def search_version_2(
    rng: random.Random, state: LabState, log: deque[Logged], p: Parameters, design: Design
) -> tuple[bool, float, int, int]:
    """Correction 4: the trial of a mutant of the protocol flags, scored with U.

    With `design.search == 2` only the mutant replays, each recent live cycle from its
    recorded state and seed, against what really happened. With 1 the procedure is that of
    M0: incumbent and mutant both replay from the current state, the record store off.
    Returns admitted, cost of the replays, replays that differ, flags changed. The score is
    that of the arm: with version 3 it carries the price of an error.
    """
    chance = min(1.0, state.step / len(SEARCHED_IN_VERSION_2))
    mutant = state.flags
    while mutant == state.flags:
        mutant = tuple(
            flag ^ (index in SEARCHED_IN_VERSION_2 and rng.random() < chance)
            for index, flag in enumerate(state.flags)
        )
    price = price_of(state, p)
    error_price = p.error_price if design.version == 3 else 0.0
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
                error_price,
                design.withhold,
            )
            overhead += replayed.cost
            happened = entry.solved - error_price * entry.escaped - price * entry.cost
            differences.append(
                score(replayed.solved, replayed.complete, replayed.cost, price, error_price)
                - happened
            )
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
    different = sum(1 for difference in differences if difference != 0.0)
    changed = sum(1 for old, new in zip(state.flags, mutant, strict=True) if old != new)
    return gate(state, mutant, differences, p), overhead, different, changed


def score(solved: bool, complete: bool, cost: float, price: float, error_price: float) -> float:
    """U of one cycle (Correction 6)."""
    return float(solved) - error_price * float(complete and not solved) - price * cost


def admits(differences: list[float], multiplier: float, bonus: float, p: Parameters) -> bool:
    """Correction 7: the whole interval above zero, and at least one replay that differs."""
    count = len(differences)
    different = sum(1 for difference in differences if difference != 0.0)
    mean = math.fsum(differences) / count
    spread = math.sqrt(math.fsum((d - mean) ** 2 for d in differences) / (count - 1))
    lower = mean + bonus - multiplier * spread / math.sqrt(count)
    return different >= p.different_min and lower > 0.0


def search_version_3(
    state: LabState, log: deque[Logged], p: Parameters, design: Design
) -> tuple[bool, float, int]:
    """Correction 7: the trial of one flag. Returns admitted, cost, replays that differ.

    Only the mutant replays, from the recorded state and seed of each recent live cycle, as
    in Correction 4. With `design.search == 4` the differences join those of the earlier
    trials of the same flag under the protocol still in force, and there is no bonus for a
    shorter protocol. With 3 the trial reads its own ten replays with the interval of M1.
    """
    index = SEARCHED[state.candidate]
    state.candidate = (state.candidate + 1) % len(SEARCHED)
    mutant = tuple(flag ^ (position == index) for position, flag in enumerate(state.flags))
    price = price_of(state, p)
    error_price = p.error_price if design.version == 3 else 0.0
    explore = design.regulation == 2
    fresh = []
    overhead = 0.0
    for entry in log:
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
            error_price,
            design.withhold,
        )
        overhead += replayed.cost
        happened = entry.solved - error_price * entry.escaped - price * entry.cost
        fresh.append(
            score(replayed.solved, replayed.complete, replayed.cost, price, error_price) - happened
        )
    different = sum(1 for difference in fresh if difference != 0.0)
    if design.search == 4:
        kept = state.evidence.setdefault(index, [])
        kept.extend(fresh)
        del kept[: -p.evidence_max]
        admitted = admits(kept, p.gate_z_looks, 0.0, p)
    else:
        bonus = -p.length_weight * (sum(mutant) - sum(state.flags))
        admitted = admits(fresh, p.gate_z, bonus, p)
    if admitted:
        state.flags = mutant
        state.evidence = {}  # it was measured against a protocol no longer in force
    return admitted, overhead, different


def copy_state(state: LabState) -> LabState:
    return replace(
        state,
        weights=[row[:] for row in state.weights],
        table=[row[:] for row in state.table],
        familiarity=[row[:] for row in state.familiarity],
        records=dict(state.records),
        advantage_base=dict(state.advantage_base),
        trust=state.trust[:],
        live=state.live[:],
        answered=state.answered[:],
        counts=[row[:] for row in state.counts],
        by_size={size: counts[:] for size, counts in state.by_size.items()},
        author={kind: counts[:] for kind, counts in state.author.items()},
        flag_if_wrong={kind: counts[:] for kind, counts in state.flag_if_wrong.items()},
        flag_if_right={kind: counts[:] for kind, counts in state.flag_if_right.items()},
        evidence={},  # a recorded state is replayed, never searched
    )


def graph_row(state: LabState, p: Parameters) -> dict[str, float]:
    n = p.members
    concentration = first = second = 0.0
    for lead in range(n):
        share = attention(state, lead, p)
        concentration += max(share[i] for i in range(n) if i != lead)
        first += math.fsum(share[i] for i in range(n) if i != lead and i // 3 == lead // 3)
        second += share[(lead + 3) % n]
    owner = second_discipline = others = gain = second_first = 0.0
    for k in range(n):
        owner += state.table[k][k]
        second_discipline += state.table[k][(k - 1) % n]  # member k - 1 also holds k
        best = max(state.table[k][i] for i in range(n) if i != k)
        leaders = [i for i in range(n) if i != k and state.table[k][i] == best]
        second_first += float(leaders == [(k - 1) % n])  # alone on top of the non-owners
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
        "table_second_first": second_first / n,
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
        trust=list(p.trust_start),
        live=list(p.live_start),
        answered=list(p.answered_start),
        live_cost=p.live_cost_start,
        counts=[[p.table_count_start] * n for _ in range(n)],
        author={kind: list(p.author_start) for kind in ("owner", "other")},
        flag_if_wrong={kind: list(p.flag_if_wrong_start) for kind in ("owner", "other")},
        flag_if_right={kind: list(p.flag_if_right_start) for kind in ("owner", "other")},
    )


def run_replication(
    seed: str,
    cycles: int,
    p: Parameters,
    table: list[list[float]],
    names: tuple[str, ...] | None = None,
    arms: dict[str, Design] | None = None,
    audit: list[int] | None = None,
) -> tuple[dict[str, dict[str, list[float]]], list[int]]:
    """All arms on the same tasks and the same draws of who holds what.

    With `audit`, every logged cycle is replayed at once with the protocol that produced it:
    audit[0] counts the replays, audit[1] those that do not reproduce what happened.
    """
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
            "solved": [float(solved) for solved, _, _ in results],
            "cost": [cost for _, cost, _ in results],
            "budget": budgets,
            "overhead": [0.0] * cycles,
            "escaped": [float(complete and not solved) for solved, _, complete in results],
        }
    for name, design in (ARMS if arms is None else arms).items():
        if names is not None and name not in names:
            continue
        rng = random.Random(seed + "/" + name)
        state = new_state(p)
        if design.start is not None:
            state.flags = design.start
        if design.search >= 3:
            state.candidate = rng.randrange(len(SEARCHED))
        error_price = p.error_price if design.version == 3 else 0.0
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
            stored_before = set(state.records)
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
                before = copy_state(state) if design.search >= 2 or audit is not None else state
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
                    error_price,
                    design.withhold,
                )
                log.append(
                    Logged(
                        task,
                        hold,
                        cycle_seed,
                        before,
                        float(outcome.solved),
                        outcome.cost,
                        float(outcome.complete and not outcome.solved),
                    )
                )
                if audit is not None:
                    again = solve_lab(
                        random.Random(cycle_seed),
                        task,
                        hold,
                        before,
                        p,
                        state.flags,
                        design.records,
                        design.graph,
                        False,
                        explore,
                        error_price,
                        design.withhold,
                    )
                    audit[0] += 1
                    audit[1] += (again.solved, again.complete, again.cost) != (
                        outcome.solved,
                        outcome.complete,
                        outcome.cost,
                    )
            if design.records and outcome.solved and not outcome.reused:
                state.records[frozenset(task.required)] = True
            if (
                outcome.source is not None
                and (outcome.verified or not outcome.withheld)  # a withheld one is not verified
                and not outcome.solved
                and not state.records.get(outcome.source, True)
            ):
                del state.records[outcome.source]  # a failure exposes the decayed source
            if design.withhold in LEARNED:  # Correction 13
                lost = len(stored_before - set(state.records))
                credit_store(state, outcome, len(task.required), lost, p)
            if design.version >= 2:
                learn(state, outcome, len(task.required), p, design)
            if design.graph == 1:
                update_weights(state, outcome, p)
            if design.regulation == 1:
                regulate(state, outcome, budgets[t], p)
            if design.graph and (t + 1) % SAMPLE_EVERY == 0:
                seen = graph_row(state, p)
            tried = accepted = blind = compound = False
            overhead = 0.0
            if design.search and t + 1 < cycles:
                if design.search >= 2:
                    if t + 1 == state.next_trial:
                        tried = True
                        if design.search == 2:
                            accepted, overhead, different, changed = search_version_2(
                                rng, state, log, p, design
                            )
                            state.wait = p.search_period if accepted else 2 * state.wait
                        else:  # Correction 7: no doubling until each flag has had a trial
                            accepted, overhead, different = search_version_3(state, log, p, design)
                            changed = 1
                            state.trials += 1
                            if accepted or state.trials < len(SEARCHED):
                                state.wait = p.search_period
                            else:
                                state.wait = 2 * state.wait
                        blind = accepted and different == 0
                        compound = accepted and changed > 1
                        state.wait = min(state.wait, p.wait_max)
                        state.next_trial = t + 1 + state.wait
                elif (t + 1) % p.search_period == 0:
                    tried = True
                    if design.version == 1:
                        recent = tasks[t + 1 - p.replay_tasks : t + 1]
                        accepted, overhead = search_step(rng, state, recent, p, design.graph)
                    else:
                        accepted, overhead, _, _ = search_version_2(rng, state, log, p, design)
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
                price=price_of(state, p) if design.version >= 2 else 0.0,
                records=float(len(state.records)),
                step=state.step,
                search_tried=float(tried),
                search_accepted=float(accepted),
                trust=state.trust[0] / (state.trust[0] + state.trust[1]),
                transfer_offered=float(outcome.offered),
                transfer_right=float(outcome.taken_right),
                admitted_without_difference=float(blind),
                admitted_compound=float(compound),
                withheld=float(outcome.withheld),
                verified=float(outcome.verified),
                reviews=float(outcome.reviews),
                record_value=record_value(state, p, design.withhold in LEARNED),
                assembled=float(outcome.assembled),
                assembled_right=float(outcome.right),
                belief=outcome.belief,
                owner_flag_if_wrong=rate(state.flag_if_wrong["owner"]),
                owner_flag_if_right=rate(state.flag_if_right["owner"]),
                other_flag_if_wrong=rate(state.flag_if_wrong["other"]),
                other_flag_if_right=rate(state.flag_if_right["other"]),
                **dict(
                    zip(
                        (
                            f"{kind}_{name}"
                            for kind in ("owner", "other")
                            for name in (
                                "reviews_of_wrong",
                                "flags_of_wrong",
                                "reviews_of_right",
                                "flags_of_right",
                            )
                        ),
                        map(float, outcome.review_truth),
                        strict=True,
                    )
                ),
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

    def __init__(
        self, cycles: int, windows: dict[str, tuple[int, int]], block: int, error_price: float = 1.0
    ) -> None:
        self.cycles = cycles
        self.windows = windows
        self.block = block
        self.error_price = error_price  # in the net yield that is reported for every arm
        self.count = 0
        self.sums: dict[str, dict[str, list[float]]] = {}
        self.by_size: dict[str, dict[int, list[float]]] = {}
        self.net_by_size: dict[str, dict[int, list[float]]] = {}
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
            net_tally = self.net_by_size.setdefault(arm, {})
            for size, solved, escaped, cost in zip(
                sizes, data["solved"], data["escaped"], data["cost"], strict=True
            ):
                cell = net_tally.setdefault(size, [0.0, 0.0, 0.0, 0.0])
                cell[0] += solved
                cell[1] += escaped
                cell[2] += cost
                cell[3] += 1.0
            for label, (start, stop) in self.windows.items():
                done = sum(data["solved"][start:stop])
                cost = sum(data["cost"][start:stop])
                overhead = sum(data["overhead"][start:stop])
                wrong = sum(data["escaped"][start:stop])
                net = done - self.error_price * wrong
                store = self.per_run[label].setdefault(
                    arm,
                    {
                        "solved": [],
                        "budget_share_spent": [],
                        "yield_per_cost": [],
                        "yield_per_cost_with_search": [],
                        "search_cost_per_live_cost": [],
                        "delivered_wrong": [],
                        "net_yield_per_cost": [],
                        "net_yield_per_cost_with_search": [],
                    },
                )
                store["solved"].append(done / (stop - start))
                store["budget_share_spent"].append(cost / sum(data["budget"][start:stop]))
                store["yield_per_cost"].append(done / cost)
                store["yield_per_cost_with_search"].append(done / (cost + overhead))
                store["search_cost_per_live_cost"].append(overhead / cost)
                store["delivered_wrong"].append(wrong / (stop - start))
                store["net_yield_per_cost"].append(net / cost)
                store["net_yield_per_cost_with_search"].append(net / (cost + overhead))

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
        net_by_size = {
            arm: {
                str(size): {
                    "solved": round(cell[0] / cell[3], 4),
                    "delivered_wrong": round(cell[1] / cell[3], 4),
                    "net_yield": round((cell[0] - self.error_price * cell[1]) / cell[3], 4),
                    "net_yield_per_cost": round(
                        (cell[0] - self.error_price * cell[1]) / cell[2], 4
                    ),
                }
                for size, cell in sorted(tally.items())
            }
            for arm, tally in self.net_by_size.items()
        }
        return {
            "replications": self.count,
            "cycles": self.cycles,
            "cycles_per_block": block,
            "error_price_in_net_yield": self.error_price,
            "trajectories": trajectories,
            "windows": windows,
            "contrasts": contrasts,
            "solved_by_required_disciplines": by_size,
            "by_required_disciplines": net_by_size,
        }


def run_block(
    seed: str,
    cycles: int,
    replications: int,
    p: Parameters,
    windows: dict[str, tuple[int, int]],
    block: int,
    names: tuple[str, ...] | None = None,
    arms: dict[str, Design] | None = None,
) -> dict[str, object]:
    table = competence_table(p)
    summary = Summary(cycles, windows, block, p.error_price)
    for index in range(replications):
        summary.add(*run_replication(f"{seed}/{index}", cycles, p, table, names, arms))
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


def rule_checks() -> dict[str, object]:
    """Cases of the new rules that can be worked out by hand, or that have a known answer."""
    p = Parameters()
    report: dict[str, object] = {}
    # Correction 7. Ten identical replays admit nothing, with or without the bonus of M1.
    nothing = [0.0] * 10
    three = [0.2] * 3 + [0.0] * 7  # mean 0.06, standard error 0.0306: ratio 1.96
    four = [0.2] * 4 + [0.0] * 6  # mean 0.08, standard error 0.0327: ratio 2.45
    report["filter"] = {
        "ten_identical_replays_with_bonus_of_m1": admits(nothing, p.gate_z, p.length_weight, p),
        "ten_identical_replays": admits(nothing, p.gate_z_looks, 0.0, p),
        "three_of_ten_differ_single_look": admits(three, p.gate_z, 0.0, p),
        "three_of_ten_differ_four_looks": admits(three, p.gate_z_looks, 0.0, p),
        "four_of_ten_differ_four_looks": admits(four, p.gate_z_looks, 0.0, p),
    }
    filter_passed = report["filter"] == {
        "ten_identical_replays_with_bonus_of_m1": False,
        "ten_identical_replays": False,
        "three_of_ten_differ_single_look": True,
        "three_of_ten_differ_four_looks": False,
        "four_of_ten_differ_four_looks": True,
    }
    # Correction 8. The fit recovers known chances from delivered answers alone.
    truth = {"taken_right": 0.60, "live_right": 0.75}
    rng = random.Random("check/trust")
    state = new_state(replace(p, forgetting=0.0))
    for _ in range(20000):
        taken = rng.choice((0, 1, 1, 2))
        worked = rng.choice((0, 1, 2)) if taken else rng.choice((1, 2))
        right = all(rng.random() < truth["taken_right"] for _ in range(taken))
        right = right and all(rng.random() < truth["live_right"] for _ in range(worked))
        outcome = Outcome(right, True, 0.0, [], False, transferred=taken, live_parts=worked)
        update_trust(state, outcome, replace(p, forgetting=0.0))
    fitted = {
        "taken_right": round(state.trust[0] / math.fsum(state.trust), 4),
        "live_right": round(state.live[0] / math.fsum(state.live), 4),
    }
    trust_passed = all(abs(fitted[name] - value) <= 0.02 for name, value in truth.items())
    report["trust_fit"] = {"truth": truth, "fitted": fitted, "delivered_answers": 20000}
    # Correction 8. Worked case: 2 parts, 1 offered; r 0.9 or 0.3; e 0.8, g 0.9, c 2, price 0.1.
    #   solved more   = 0.72 * (r - 0.72);  delivered more = 0.9 * 0.1 = 0.09
    #   saved         = 2 * 0.09 / 0.1 - 0.25 = 1.55
    #   gain          = 2 * 0.72 * (r - 0.72) - 0.09 + 0.155
    state = new_state(replace(p, trust_optimism=0.0))
    state.live, state.answered, state.live_cost = [8.0, 2.0], [9.0, 1.0], 2.0
    state.price_yield, state.price_cost = 0.1, 1.0
    gains = {}
    for name, counts in (("trust_0.9", [9.0, 1.0]), ("trust_0.3", [3.0, 7.0])):
        state.trust = counts
        gains[name] = round(transfer_gain(state, 2, 1, replace(p, trust_optimism=0.0), 1.0), 6)
    expected = {"trust_0.9": 0.3242, "trust_0.3": -0.5398}
    gain_passed = all(abs(gains[name] - value) < 1e-9 for name, value in expected.items())
    report["transfer_gain"] = {"computed": gains, "by_hand": expected}
    # Correction 9. One graded right answer on a starting entry of 0.2 with weight 2: 0.4667.
    state = new_state(p)
    design = Design(3, 0, 4, 0, 0)
    outcome = Outcome(True, True, 1.0, [], False, answers=[(0, 3, CORRECT)], live_parts=1)
    learn(state, outcome, 1, p, design)
    entry = round(state.table[0][3], 4)
    unsolved = Outcome(False, True, 1.0, [], False, answers=[(0, 4, WRONG)], live_parts=1)
    learn(state, unsolved, 1, p, design)
    unchanged = state.table[0][4] == p.table_other and state.counts[0][4] == p.table_count_start
    table_passed = entry == 0.4667 and unchanged
    report["table"] = {
        "entry_after_one_right_answer": entry,
        "unsolved_task_changes_nothing": unchanged,
    }
    report["passed"] = filter_passed and trust_passed and gain_passed and table_passed
    return report


def replay_check(replications: int) -> dict[str, object]:
    """Every live cycle of the arms that are searched, replayed from its record at once."""
    p = Parameters()
    table = competence_table(p)
    audit = [0, 0]
    names = tuple(name for name, design in ARMS.items() if design.version >= 2)
    for index in range(replications):
        run_replication(f"check/replay/{index}", 60, p, table, names, None, audit)
    return {
        "arms": list(names),
        "replays": audit[0],
        "different": audit[1],
        "passed": audit[1] == 0,
    }


def null_probes(replications: int) -> dict[str, object]:
    """Two runs in which there is nothing to gain: the model must say so.

    1. No member holds any discipline: no arm may solve anything.
    2. Every member holds every discipline equally, integration never fails, familiarity
       adds nothing: whom the table sends a request to cannot matter, so version 3 with
       its table and with the table of M1 must differ by noise only.
    """
    table_arms = ("v3_full", "v3_old_table")
    dead = replace(Parameters(), own=0.0, secondary=0.0, other=0.0)
    solved = 0.0
    for index in range(replications):
        run, _ = run_replication(f"check/dead/{index}", 60, dead, competence_table(dead))
        solved += math.fsum(math.fsum(data["solved"]) for data in run.values())
    flat = replace(
        Parameters(),
        own=0.5,
        secondary=0.5,
        other=0.5,
        integration_base=1.0,
        integration_gain=0.0,
        familiarity_gain=0.0,
    )
    differences = []
    for index in range(4 * replications):
        run, _ = run_replication(
            f"check/flat/{index}", 60, flat, competence_table(flat), table_arms
        )
        first, second = (math.fsum(run[arm]["solved"]) / 60 for arm in table_arms)
        differences.append(first - second)
    mean, error = mean_and_error(differences)
    return {
        "no_competence": {"replications": replications, "solved_by_all_arms": solved},
        "nothing_to_learn": {
            "replications": 4 * replications,
            "contrast": " - ".join(table_arms),
            "solved_difference": round(mean, 4),
            "standard_error": round(error, 4),
        },
        "passed": solved == 0.0 and abs(mean) <= 3 * error,
    }


def compare_with_stored(
    new: dict, old: dict, arms: tuple[str, ...], script_sha256: str
) -> dict[str, object]:
    """Arms kept from an earlier run against its stored result, value for value."""
    arms = tuple(arm for arm in arms if arm in old["trajectories"] and arm in new["trajectories"])
    pairs = []
    for label, rows in old["contrasts"].items():
        pairs += [
            (entry, new["contrasts"][label][name])
            for name, entry in rows.items()
            if name in new["contrasts"][label]
        ]
    for arm in arms:
        sizes = "solved_by_required_disciplines"
        pairs.append((old[sizes][arm], new[sizes][arm]))
        pairs += [(rows[arm], new["windows"][label][arm]) for label, rows in old["windows"].items()]
        for metric, values in old["trajectories"][arm].items():
            now = new["trajectories"][arm][metric]
            pairs.append((dict(enumerate(values)), dict(enumerate(now))))
    compared = sum(len(was) for was, _ in pairs)
    different = sum(now.get(key) != value for was, now in pairs for key, value in was.items())
    return {
        "stored_script_sha256": script_sha256,
        "arms": list(arms),
        "replications": [old["replications"], new["replications"]],
        "values_compared": compared,
        "values_different": different,
        "identical": different == 0 and old["replications"] == new["replications"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("result.json"))
    parser.add_argument("--sections", default="check,base,long,flags,scenarios")
    parser.add_argument("--replications", type=int, default=1000)
    parser.add_argument("--long-cycles", type=int, default=600)
    parser.add_argument("--long-replications", type=int, default=100)
    parser.add_argument("--flag-cycles", type=int, default=300)
    parser.add_argument("--flag-replications", type=int, default=200)
    parser.add_argument("--scenario-cycles", type=int, default=300)
    parser.add_argument("--scenario-replications", type=int, default=100)
    parser.add_argument("--seed", default="M0")  # the tasks and draws of M0 and M1
    parser.add_argument("--commit", default="not given")
    runs = Path(__file__).resolve().parent.parent
    parser.add_argument("--m6", type=Path, default=runs / "M6" / "result.json")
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
        "run": "M7, version 7 of the closed mathematical model against M6",
        "status": "admits nothing (R2); synthetic in-house tasks (R13); no model called",
        "script_sha256": digest,
        "commit": arguments.commit,
        "seed": arguments.seed,
        "python": platform.python_version(),
        "seconds": seconds,
    }
    result["parameters"] = asdict(p)
    earlier = {
        name: json.loads(path.read_text(encoding="utf-8"))
        for name, path in (("m6", arguments.m6),)
        if path.exists()
    }
    same = result.setdefault("same_as_stored", {})
    assert isinstance(same, dict)

    def compare(label: str, new: dict, run: str, old: dict, arms: tuple[str, ...]) -> None:
        same[label] = compare_with_stored(new, old, arms, earlier[run]["meta"]["script_sha256"])

    for section in sections:
        started = time.time()
        if section == "check":
            result["closed_form_check"] = closed_form_check(1000)
            result["rule_checks"] = rule_checks()
            result["replay_check"] = replay_check(20)
            result["null_probes"] = null_probes(50)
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
            if "m6" in earlier:
                compare("m6_run_60_cycles", base, "m6", earlier["m6"]["run_60_cycles"], M6_ARMS)
        elif section == "long":
            last = arguments.long_cycles
            long = run_block(
                arguments.seed + "/long",
                last,
                arguments.long_replications,
                p,
                {"first_60": (0, 60), "last_300": (last - 300, last), "all": (0, last)},
                50,
            )
            result["run_long"] = long
            if "m6" in earlier:
                compare("m6_run_long", long, "m6", earlier["m6"]["run_long"], M6_ARMS)
        elif section == "flags":
            last = arguments.flag_cycles
            flags = run_block(
                arguments.seed + "/flags",
                last,
                arguments.flag_replications,
                p,
                {"first_60": (0, 60), "all": (0, last)},
                50,
                None,
                FLAG_ARMS,
            )
            result["flags"] = flags
            if "m6" in earlier:
                arms = (*BASELINES, *FLAG_ARMS)
                compare("m6_flags", flags, "m6", earlier["m6"]["flags"], arms)
        elif section == "scenarios" or section.startswith("scenario:"):
            last = arguments.scenario_cycles
            wanted = SCENARIOS if section == "scenarios" else {section[9:]: SCENARIOS[section[9:]]}
            scenarios = result.setdefault("scenarios", {})
            assert isinstance(scenarios, dict)
            for name, changes in wanted.items():
                block = run_block(
                    f"{arguments.seed}/scenario/{name}",
                    last,
                    arguments.scenario_replications,
                    replace(p, **changes),
                    {"first_60": (0, 60), "all": (0, last)},
                    50,
                    SCENARIO_ARMS,
                )
                scenarios[name] = {"changed": changes, **block}
                old = earlier.get("m6", {}).get("scenarios", {}).get(name)
                if old is not None:
                    compare("m6_scenario_" + name, block, "m6", old, M6_SCENARIO_ARMS)
        else:
            parser.error(f"unknown section: {section}")
        seconds[section] = round(time.time() - started, 1)
        print(f"section {section}: {seconds[section]} s")
    arguments.out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    passed = True
    for name in ("closed_form_check", "rule_checks", "replay_check", "null_probes"):
        check = result.get(name)
        if isinstance(check, dict):
            print(f"{name} passed: {check['passed']}")
            passed = passed and bool(check["passed"])
    for label, entry in same.items():
        print(f"same as stored, {label}: {entry['identical']} ({entry['values_compared']} values)")
        passed = passed and bool(entry["identical"])
    base = result.get("run_60_cycles")
    if isinstance(base, dict):
        for arm, entry in base["windows"]["cycles_1_60"].items():
            print(
                f"  {arm:20s} solved {entry['solved']:.3f}"
                f"  wrong {entry['delivered_wrong']:.3f}"
                f"  net yield/cost {entry['net_yield_per_cost']:.4f}"
                f"  with search {entry['net_yield_per_cost_with_search']:.4f}"
            )
    print(f"written {arguments.out.name}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
