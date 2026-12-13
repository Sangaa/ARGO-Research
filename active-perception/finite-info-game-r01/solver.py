"""Exact finite Bayesian information-acquisition game solver.

Research-only reference implementation. Uses rational arithmetic and makes
no claims about large instances, real-world calibration, or product suitability.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from typing import Any


def F(value: str | int | Fraction) -> Fraction:
    """Parse a rational written as an integer or 'numerator/denominator'."""
    if isinstance(value, Fraction):
        return value
    return Fraction(value)


def show(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


@dataclass(frozen=True)
class Question:
    name: str
    cost: Fraction
    outcomes: tuple[str, ...]
    # likelihoods[state_index][outcome_index] = P(outcome | state)
    likelihoods: tuple[tuple[Fraction, ...], ...]
    available: bool


@dataclass(frozen=True)
class Puzzle:
    name: str
    states: tuple[str, ...]
    prior: tuple[Fraction, ...]
    questions: tuple[Question, ...]
    actions: tuple[str, ...]
    # losses[action_index][state_index]
    losses: tuple[tuple[Fraction, ...], ...]
    abstain_action: str


def load_puzzle(data: dict[str, Any]) -> Puzzle:
    """Validate and convert a JSON-compatible puzzle object."""
    states = tuple(data["states"])
    if not states or len(set(states)) != len(states):
        raise ValueError("states must be a nonempty list of unique names")
    prior_map = data["prior"]
    prior = tuple(F(prior_map[s]) for s in states)
    if any(p <= 0 for p in prior) or sum(prior, Fraction()) != 1:
        raise ValueError("prior probabilities must be positive and sum exactly to 1")

    questions: list[Question] = []
    qnames: set[str] = set()
    for raw in data["questions"]:
        name = raw["name"]
        if name in qnames:
            raise ValueError(f"duplicate question: {name}")
        qnames.add(name)
        cost = F(raw["cost"])
        if cost < 0:
            raise ValueError(f"negative cost for question: {name}")
        rows = raw["likelihoods"]
        if set(rows) != set(states):
            raise ValueError(f"question {name} must define likelihoods for every state")
        outcomes = tuple(next(iter(rows.values())).keys())
        if not outcomes or any(tuple(rows[s].keys()) != outcomes for s in states):
            raise ValueError(f"question {name} must use the same ordered outcomes for every state")
        matrix = tuple(tuple(F(rows[s][o]) for o in outcomes) for s in states)
        if any(x < 0 for row in matrix for x in row):
            raise ValueError(f"negative likelihood in question: {name}")
        if any(sum(row, Fraction()) != 1 for row in matrix):
            raise ValueError(f"likelihoods for each state must sum exactly to 1: {name}")
        available = raw.get("available", True)
        if not isinstance(available, bool):
            raise ValueError(f"availability must be a boolean for question: {name}")
        questions.append(Question(name, cost, outcomes, matrix, available))

    actions = tuple(data["actions"])
    if not actions or len(set(actions)) != len(actions):
        raise ValueError("actions must be a nonempty list of unique names")
    if data["abstain_action"] not in actions:
        raise ValueError("abstain_action must name one of the terminal actions")
    loss_map = data["losses"]
    if set(loss_map) != set(actions):
        raise ValueError("losses must define every action and no other actions")
    losses = tuple(tuple(F(loss_map[a][s]) for s in states) for a in actions)
    if any(x < 0 for row in losses for x in row):
        raise ValueError("terminal losses must be nonnegative")

    return Puzzle(
        str(data.get("name", "unnamed")), states, prior, tuple(questions), actions,
        losses, str(data["abstain_action"])
    )


def _expected_loss(puzzle: Puzzle, belief: tuple[Fraction, ...], action_i: int) -> Fraction:
    return sum((p * loss for p, loss in zip(belief, puzzle.losses[action_i])), Fraction())


def _first_action(policy: dict[str, Any]) -> str:
    return policy["action"] if policy["kind"] == "stop" else policy["question"]


def solve(puzzle: Puzzle, belief: tuple[Fraction, ...] | None = None,
          remaining_mask: int | None = None) -> dict[str, Any]:
    """Return an exact optimal adaptive policy and root comparison certificate.

    The objective is expected sum of question costs plus one terminal action
    loss. Each available question may be asked at most once. The user may stop
    at any belief and choose an action, including abstention.
    """
    if belief is None:
        belief = puzzle.prior
    if len(belief) != len(puzzle.states):
        raise ValueError("belief length must match the puzzle state count")
    if sum(belief, Fraction()) != 1 or any(p < 0 for p in belief):
        raise ValueError("belief must be a probability vector")
    available_mask = sum((1 << i) for i, q in enumerate(puzzle.questions) if q.available)
    if remaining_mask is None:
        remaining_mask = available_mask
    elif (not isinstance(remaining_mask, int) or isinstance(remaining_mask, bool)
          or remaining_mask < 0 or remaining_mask & ~available_mask):
        raise ValueError("remaining_mask must contain only available question bits")

    @lru_cache(maxsize=None)
    def value(belief_key: tuple[Fraction, ...], mask: int) -> tuple[Fraction, Fraction, Fraction, dict[str, Any]]:
        # Return total, expected question cost, expected terminal loss, policy.
        terminal = [(_expected_loss(puzzle, belief_key, i), i) for i in range(len(puzzle.actions))]
        terminal.sort(key=lambda pair: (pair[0], pair[1]))
        stop_loss, stop_i = terminal[0]
        candidates: list[tuple[Fraction, int, Fraction, dict[str, Any]]] = [
            (stop_loss, -1, Fraction(), {
                "kind": "stop", "action": puzzle.actions[stop_i],
                "expected_loss": show(stop_loss),
            })
        ]

        for qi, question in enumerate(puzzle.questions):
            if not (mask & (1 << qi)):
                continue
            next_mask = mask & ~(1 << qi)
            expected_cost = question.cost
            expected_terminal = Fraction()
            branches: list[dict[str, Any]] = []
            for oi, outcome in enumerate(question.outcomes):
                p_out = sum((belief_key[si] * question.likelihoods[si][oi]
                             for si in range(len(puzzle.states))), Fraction())
                if p_out == 0:
                    continue
                posterior = tuple(
                    belief_key[si] * question.likelihoods[si][oi] / p_out
                    for si in range(len(puzzle.states))
                )
                child_total, child_cost, child_loss, child_policy = value(posterior, next_mask)
                expected_cost += p_out * child_cost
                expected_terminal += p_out * child_loss
                branches.append({
                    "outcome": outcome, "probability": show(p_out),
                    "posterior": {s: show(p) for s, p in zip(puzzle.states, posterior)},
                    "child_value": show(child_total), "policy": child_policy,
                })
            total = expected_cost + expected_terminal
            policy = {
                "kind": "ask", "question": question.name,
                "question_cost": show(question.cost),
                "expected_query_cost": show(expected_cost),
                "expected_terminal_loss": show(expected_terminal),
                "expected_total": show(total), "branches": branches,
            }
            candidates.append((total, qi, expected_cost, policy))

        # Stops win exact ties; otherwise question order is the declared order.
        candidates.sort(key=lambda row: (row[0], row[1]))
        best_total, _, best_cost, best_policy = candidates[0]
        if best_policy["kind"] == "stop":
            best_loss = best_total
            best_cost = Fraction()
        else:
            best_loss = best_total - best_cost
        return best_total, best_cost, best_loss, best_policy

    total, query_cost, terminal_loss, policy = value(belief, remaining_mask)

    # Root option values expose the exact comparison behind the first action.
    root_options: list[dict[str, str]] = []
    for ai, action in enumerate(puzzle.actions):
        root_options.append({"choice": f"STOP:{action}", "value": show(_expected_loss(puzzle, belief, ai))})
    for qi, question in enumerate(puzzle.questions):
        if not (remaining_mask & (1 << qi)):
            continue
        expected_future = Fraction()
        for oi in range(len(question.outcomes)):
            p_out = sum((belief[si] * question.likelihoods[si][oi]
                         for si in range(len(puzzle.states))), Fraction())
            if p_out == 0:
                continue
            posterior = tuple(
                belief[si] * question.likelihoods[si][oi] / p_out
                for si in range(len(puzzle.states))
            )
            child_total, _, _, _ = value(posterior, remaining_mask & ~(1 << qi))
            expected_future += p_out * child_total
        # Recompute using child values: each branch value already includes its
        # future query and terminal costs; the current question cost is paid now.
        root_options.append({"choice": f"ASK:{question.name}", "value": show(question.cost + expected_future)})
    root_options.sort(key=lambda row: (F(row["value"]), row["choice"]))
    best_value = F(root_options[0]["value"])
    margin = F(root_options[1]["value"]) - best_value if len(root_options) > 1 else None

    return {
        "puzzle": puzzle.name,
        "objective": "expected_question_cost_plus_terminal_loss",
        "value": show(total),
        "expected_question_cost": show(query_cost),
        "expected_terminal_loss": show(terminal_loss),
        "optimal_first_action": _first_action(policy),
        "first_action_kind": policy["kind"],
        "root_options": root_options,
        "uniqueness_margin": show(margin) if margin is not None else None,
        "policy": policy,
        "states": list(puzzle.states),
        "prior": {s: show(p) for s, p in zip(puzzle.states, belief)},
        "available_questions": [q.name for i, q in enumerate(puzzle.questions) if remaining_mask & (1 << i)],
    }


def entropy_bits(distribution: tuple[Fraction, ...]) -> float:
    """Shannon entropy helper for comparing a deliberately myopic baseline."""
    import math
    return -sum(float(p) * math.log2(float(p)) for p in distribution if p > 0)


def question_information_gain(puzzle: Puzzle, belief: tuple[Fraction, ...], question_i: int) -> float:
    """Expected entropy reduction for one available question (baseline only)."""
    question = puzzle.questions[question_i]
    prior_h = entropy_bits(belief)
    expected_h = 0.0
    for oi in range(len(question.outcomes)):
        p_out = sum((belief[si] * question.likelihoods[si][oi]
                     for si in range(len(puzzle.states))), Fraction())
        if p_out == 0:
            continue
        posterior = tuple(
            belief[si] * question.likelihoods[si][oi] / p_out
            for si in range(len(puzzle.states))
        )
        expected_h += float(p_out) * entropy_bits(posterior)
    return prior_h - expected_h


def to_fraction_tree(value: Any) -> Any:
    """Recursively convert Fraction objects to printable strings."""
    if isinstance(value, Fraction):
        return show(value)
    if isinstance(value, dict):
        return {k: to_fraction_tree(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_fraction_tree(v) for v in value]
    return value
