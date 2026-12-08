"""Seeded, synthetic puzzle generator and exact-solver certificates."""

from __future__ import annotations

import argparse
import importlib.util
import json
import random
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

_SOLVER_PATH = Path(__file__).with_name("solver.py")
_SPEC = importlib.util.spec_from_file_location("finite_info_game_solver", _SOLVER_PATH)
_SOLVER = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = _SOLVER
_SPEC.loader.exec_module(_SOLVER)
F = _SOLVER.F
question_information_gain = _SOLVER.question_information_gain
solve = _SOLVER.solve


GOALS = {
    "balanced": (Fraction(1), Fraction(1), Fraction(1, 2)),
    "protect_A": (Fraction(1), Fraction(4), Fraction(3, 4)),
    "protect_B": (Fraction(4), Fraction(1), Fraction(3, 4)),
}


def _show(v: Fraction) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def _losses(labels: dict[str, str], goal: str) -> dict[str, dict[str, str]]:
    false_A, false_B, abstain = GOALS[goal]
    return {
        "choose_A": {s: _show(Fraction() if labels[s] == "A" else false_A) for s in labels},
        "choose_B": {s: _show(Fraction() if labels[s] == "B" else false_B) for s in labels},
        "abstain": {s: _show(abstain) for s in labels},
    }


def _question(name: str, states: list[str], subset: set[str], reliability: Fraction,
              cost: Fraction, available: bool) -> dict[str, Any]:
    rows: dict[str, dict[str, str]] = {}
    for state in states:
        p_yes = reliability if state in subset else 1 - reliability
        rows[state] = {"yes": _show(p_yes), "no": _show(1 - p_yes)}
    return {"name": name, "cost": _show(cost), "available": available, "likelihoods": rows}


def _random_world(rng: random.Random, serial: int) -> tuple[list[str], dict[str, str], dict[str, str], list[dict[str, Any]]]:
    n = rng.choice([4, 5])
    states = [f"s{i}" for i in range(n)]
    labels = {s: ("A" if i < n // 2 else "B") for i, s in enumerate(states)}
    weights = [rng.randint(1, 7) for _ in states]
    total = sum(weights)
    prior = {s: _show(Fraction(w, total)) for s, w in zip(states, weights)}
    questions: list[dict[str, Any]] = []
    reliabilities = [Fraction(1, 2), Fraction(2, 3), Fraction(3, 4), Fraction(4, 5), Fraction(1)]
    costs = [Fraction(1, 20), Fraction(1, 10), Fraction(1, 5), Fraction(3, 10), Fraction(1, 2)]
    for qi in range(4):
        subset_size = rng.randint(1, n - 1)
        subset = set(rng.sample(states, subset_size))
        reliability = rng.choice(reliabilities)
        cost = rng.choice(costs)
        available = rng.random() >= 0.18
        questions.append(_question(f"q{qi}", states, subset, reliability, cost, available))
    if sum(q["available"] for q in questions) < 2:
        questions[0]["available"] = True
        questions[1]["available"] = True
    return states, labels, prior, questions


def _make_data(name: str, world_id: str, states: list[str], labels: dict[str, str],
               prior: dict[str, str], questions: list[dict[str, Any]], goal: str) -> dict[str, Any]:
    return {
        "name": name,
        "world_id": world_id,
        "goal": goal,
        "states": states,
        "truth_labels": labels,
        "prior": prior,
        "questions": questions,
        "actions": ["choose_A", "choose_B", "abstain"],
        "abstain_action": "abstain",
        "losses": _losses(labels, goal),
    }


def _evaluate(data: dict[str, Any]) -> dict[str, Any]:
    puzzle = _SOLVER.load_puzzle(data)
    certificate = solve(puzzle)
    avail = certificate["available_questions"]
    ig = []
    for qi, q in enumerate(puzzle.questions):
        if q.available:
            ig.append((question_information_gain(puzzle, puzzle.prior, qi), qi, q.name))
    greedy_name = max(ig, default=(0.0, -1, "none"), key=lambda x: (x[0], -x[1]))[2]
    option_values = {row["choice"]: F(row["value"]) for row in certificate["root_options"]}
    greedy_value = option_values.get(f"ASK:{greedy_name}")
    optimum = F(certificate["value"])
    entropy_regret = None if greedy_value is None else greedy_value - optimum
    available = [(q.cost, qi, q.name) for qi, q in enumerate(puzzle.questions) if q.available]
    cheapest_name = min(available, key=lambda x: (x[0], x[1]))[2] if available else "none"
    cheapest_value = option_values.get(f"ASK:{cheapest_name}")
    cheapest_regret = None if cheapest_value is None else cheapest_value - optimum
    certificate["baselines"] = {
        "entropy_greedy_first": greedy_name,
        "entropy_greedy_information_gain_bits": format(max(ig, default=(0.0, -1, "none"))[0], ".8f"),
        "forced_greedy_first_exact_value": _show(greedy_value) if greedy_value is not None else None,
        "greedy_regret_exact": _show(entropy_regret) if entropy_regret is not None else None,
        "cheapest_first": cheapest_name,
        "forced_cheapest_first_exact_value": _show(cheapest_value) if cheapest_value is not None else None,
        "cheapest_regret_exact": _show(cheapest_regret) if cheapest_regret is not None else None,
    }
    return {"puzzle": data, "certificate": certificate}


def _unique_query(result: dict[str, Any]) -> bool:
    cert = result["certificate"]
    return cert["first_action_kind"] == "ask" and F(cert["uniqueness_margin"] or "0") > 0


def _insufficient_case() -> dict[str, Any]:
    states = ["s0", "s1", "s2", "s3"]
    labels = {"s0": "A", "s1": "A", "s2": "B", "s3": "B"}
    prior = {s: "1/4" for s in states}
    questions = [
        _question("uninformative", states, {"s0", "s1"}, Fraction(1, 2), Fraction(1, 5), True),
        _question("unavailable_precise", states, {"s0", "s2"}, Fraction(1), Fraction(1, 10), False),
    ]
    data = _make_data("insufficient-evidence-control", "control-uninformative", states,
                      labels, prior, questions, "balanced")
    data["losses"]["abstain"] = {s: "1/10" for s in states}
    return data


def generate(seed: int = 9276, count: int = 10) -> dict[str, Any]:
    """Generate a reproducible suite; one abstention control plus query cases."""
    if count < 4:
        raise ValueError("count must be at least 4")
    rng = random.Random(seed)
    examples = [_evaluate(_insufficient_case())]

    # Seek one matched-world pair where changing only the terminal loss changes
    # the unique optimal first question. This tests goal dependence directly.
    paired: list[dict[str, Any]] | None = None
    for serial in range(5000):
        states, labels, prior, questions = _random_world(rng, serial)
        world_id = f"world-pair-{serial}"
        evaluated = []
        for goal in ("protect_A", "protect_B", "balanced"):
            data = _make_data(f"goal-pair-{goal}-{serial}", world_id, states, labels, prior, questions, goal)
            result = _evaluate(data)
            if _unique_query(result):
                evaluated.append(result)
        for left_i in range(len(evaluated)):
            for right_i in range(left_i + 1, len(evaluated)):
                left, right = evaluated[left_i], evaluated[right_i]
                if left["certificate"]["optimal_first_action"] != right["certificate"]["optimal_first_action"]:
                    paired = [left, right]
                    break
            if paired:
                break
        if paired:
            break
    if paired is None:
        raise RuntimeError("seed did not yield a matched-world goal pair")
    examples.extend(paired)

    seen_first = {e["certificate"]["optimal_first_action"] for e in paired}
    saw_greedy_counterexample = any(
        e["certificate"]["baselines"]["greedy_regret_exact"] not in (None, "0") for e in paired
    )
    saw_cheapest_counterexample = any(
        e["certificate"]["baselines"]["cheapest_regret_exact"] not in (None, "0") for e in paired
    )
    for serial in range(20000):
        if len(examples) >= count:
            break
        states, labels, prior, questions = _random_world(rng, serial)
        goal = rng.choice(tuple(GOALS))
        data = _make_data(f"case-{len(examples):02d}-{serial}", f"world-{serial}", states,
                          labels, prior, questions, goal)
        result = _evaluate(data)
        if not _unique_query(result):
            continue
        first = result["certificate"]["optimal_first_action"]
        new_first = first not in seen_first
        greedy_differs = result["certificate"]["baselines"]["greedy_regret_exact"] not in (None, "0")
        cheapest_differs = result["certificate"]["baselines"]["cheapest_regret_exact"] not in (None, "0")
        # Reserve room to show several distinct optimal probes and an exact
        # cost-sensitive failure of raw entropy-greedy.
        if len(seen_first) < 3 and not new_first:
            continue
        if not saw_greedy_counterexample and not greedy_differs:
            continue
        if not saw_cheapest_counterexample and not cheapest_differs:
            continue
        examples.append(result)
        seen_first.add(first)
        saw_greedy_counterexample = saw_greedy_counterexample or greedy_differs
        saw_cheapest_counterexample = saw_cheapest_counterexample or cheapest_differs

    if len(examples) != count:
        raise RuntimeError(f"only generated {len(examples)} of {count} requested examples")
    if len(seen_first) < 3:
        raise RuntimeError("suite did not produce three distinct optimal first questions")
    if not saw_greedy_counterexample:
        raise RuntimeError("suite did not produce a strict entropy-greedy counterexample")
    if not saw_cheapest_counterexample:
        raise RuntimeError("suite did not produce a strict cheapest-first counterexample")
    return {
        "schema": "finite_info_game_examples_v1",
        "seed": seed,
        "count": count,
        "generator_note": "Deterministic rejection sampling; acceptance filters are not an operational frequency model.",
        "optimal_first_question_count": len(seen_first),
        "has_matched_world_goal_pair": True,
        "has_entropy_greedy_counterexample": True,
        "has_cheapest_first_counterexample": True,
        "examples": examples,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=9276)
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = generate(args.seed, args.count)
    text = json.dumps(result, indent=2, sort_keys=True)
    if args.output:
        args.output.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
