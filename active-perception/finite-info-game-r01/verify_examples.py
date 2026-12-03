"""Independent exact checker for generated finite information-game certificates.

This module deliberately does not call solver.solve or its entropy helpers. It
parses the JSON model and re-evaluates every claimed policy tree and every root
alternative using Fraction arithmetic.
"""

from __future__ import annotations

import argparse
import json
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from typing import Any


def Q(value: str | int | Fraction) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(value)


def encode(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def fail(message: str) -> None:
    raise ValueError(message)


def read_model(raw: dict[str, Any]) -> dict[str, Any]:
    states = tuple(raw["states"])
    if not states or len(set(states)) != len(states):
        fail("states must be nonempty and unique")
    prior = tuple(Q(raw["prior"][s]) for s in states)
    if any(p <= 0 for p in prior) or sum(prior, Fraction()) != 1:
        fail("prior is not a strictly positive probability vector")

    questions = []
    names = set()
    for q in raw["questions"]:
        if q["name"] in names:
            fail("duplicate question name")
        names.add(q["name"])
        if not isinstance(q.get("available", True), bool):
            fail("question availability is not Boolean")
        outcomes = tuple(next(iter(q["likelihoods"].values())).keys())
        likelihoods = tuple(
            tuple(Q(q["likelihoods"][s][o]) for o in outcomes) for s in states
        )
        if not outcomes or any(sum(row, Fraction()) != 1 or any(x < 0 for x in row)
                               for row in likelihoods):
            fail("invalid likelihood row")
        if any(tuple(q["likelihoods"][s].keys()) != outcomes for s in states):
            fail("question outcome ordering differs by state")
        cost = Q(q["cost"])
        if cost < 0:
            fail("negative question cost")
        questions.append({
            "name": q["name"], "cost": cost, "outcomes": outcomes,
            "likelihoods": likelihoods, "available": q.get("available", True),
        })

    actions = tuple(raw["actions"])
    if not actions or len(set(actions)) != len(actions):
        fail("actions must be nonempty and unique")
    losses = tuple(tuple(Q(raw["losses"][a][s]) for s in states) for a in actions)
    if any(x < 0 for row in losses for x in row):
        fail("negative terminal loss")
    abstain = raw["abstain_action"]
    if abstain not in actions:
        fail("abstention action is missing")
    return {"states": states, "prior": prior, "questions": tuple(questions),
            "actions": actions, "losses": losses, "abstain": abstain}


def verify_one(raw: dict[str, Any], certificate: dict[str, Any]) -> dict[str, Any]:
    model = read_model(raw)
    states, questions, actions = model["states"], model["questions"], model["actions"]
    prior, losses = model["prior"], model["losses"]
    initially_available = frozenset(i for i, q in enumerate(questions) if q["available"])

    def terminal_risk(belief: tuple[Fraction, ...], action_i: int) -> Fraction:
        return sum((p * loss for p, loss in zip(belief, losses[action_i])), Fraction())

    @lru_cache(maxsize=None)
    def optimum(belief: tuple[Fraction, ...], remaining: frozenset[int]) -> Fraction:
        candidates = [terminal_risk(belief, i) for i in range(len(actions))]
        for qi in remaining:
            q = questions[qi]
            ask = q["cost"]
            for oi in range(len(q["outcomes"])):
                mass = sum((belief[si] * q["likelihoods"][si][oi]
                            for si in range(len(states))), Fraction())
                if not mass:
                    continue
                posterior = tuple(belief[si] * q["likelihoods"][si][oi] / mass
                                  for si in range(len(states)))
                ask += mass * optimum(posterior, remaining - {qi})
            candidates.append(ask)
        return min(candidates)

    def audit_tree(node: dict[str, Any], belief: tuple[Fraction, ...],
                   remaining: frozenset[int], path: tuple[str, ...]) -> tuple[Fraction, Fraction, int]:
        kind = node.get("kind")
        if kind == "stop":
            action = node.get("action")
            if action not in actions:
                fail(f"unknown stop action at {path}")
            i = actions.index(action)
            loss = terminal_risk(belief, i)
            if Q(node["expected_loss"]) != loss:
                fail(f"wrong stop loss at {path}")
            return Fraction(), loss, 1
        if kind != "ask":
            fail(f"unknown policy node kind at {path}")
        name = node.get("question")
        matches = [i for i, q in enumerate(questions) if q["name"] == name]
        if len(matches) != 1 or matches[0] not in remaining:
            fail(f"unavailable, unknown, or repeated question at {path}: {name}")
        qi = matches[0]
        q = questions[qi]
        expected = {}
        for oi, outcome in enumerate(q["outcomes"]):
            mass = sum((belief[si] * q["likelihoods"][si][oi]
                        for si in range(len(states))), Fraction())
            if mass:
                posterior = tuple(belief[si] * q["likelihoods"][si][oi] / mass
                                  for si in range(len(states)))
                expected[outcome] = (mass, posterior)
        branches = node.get("branches", [])
        branch_names = [branch.get("outcome") for branch in branches]
        if len(branch_names) != len(set(branch_names)) or set(branch_names) != set(expected):
            fail(f"missing or duplicated positive-mass branch at {path}")
        query_cost = q["cost"]
        terminal_loss = Fraction()
        node_count = 1
        for branch in branches:
            outcome = branch["outcome"]
            mass, posterior = expected[outcome]
            if Q(branch["probability"]) != mass:
                fail(f"wrong branch probability at {path + (outcome,)}")
            supplied_posterior = branch.get("posterior", {})
            if {s: Q(supplied_posterior.get(s, "0")) for s in states} != dict(zip(states, posterior)):
                fail(f"wrong posterior at {path + (outcome,)}")
            child_q, child_loss, child_nodes = audit_tree(
                branch["policy"], posterior, remaining - {qi}, path + (outcome,)
            )
            query_cost += mass * child_q
            terminal_loss += mass * child_loss
            node_count += child_nodes
        total = query_cost + terminal_loss
        if Q(node["question_cost"]) != q["cost"]:
            fail(f"wrong immediate question cost at {path}")
        if Q(node["expected_query_cost"]) != query_cost:
            fail(f"wrong expected query cost at {path}")
        if Q(node["expected_terminal_loss"]) != terminal_loss:
            fail(f"wrong expected terminal loss at {path}")
        if Q(node["expected_total"]) != total:
            fail(f"wrong expected total at {path}")
        if total != optimum(belief, remaining):
            fail(f"policy is not optimal at {path}")
        return query_cost, terminal_loss, node_count

    if tuple(Q(certificate["prior"][s]) for s in states) != prior:
        fail("certificate prior does not match puzzle prior")
    if certificate["available_questions"] != [questions[i]["name"] for i in sorted(initially_available)]:
        fail("available question list does not match puzzle")

    root_options = []
    for ai, action in enumerate(actions):
        root_options.append((f"STOP:{action}", terminal_risk(prior, ai)))
    for qi in sorted(initially_available):
        q = questions[qi]
        val = q["cost"]
        for oi in range(len(q["outcomes"])):
            mass = sum((prior[si] * q["likelihoods"][si][oi]
                        for si in range(len(states))), Fraction())
            if mass:
                posterior = tuple(prior[si] * q["likelihoods"][si][oi] / mass
                                  for si in range(len(states)))
                val += mass * optimum(posterior, initially_available - {qi})
        root_options.append((f"ASK:{q['name']}", val))
    root_options.sort(key=lambda row: (row[1], row[0]))
    supplied_options = certificate["root_options"]
    if [(row["choice"], Q(row["value"])) for row in supplied_options] != root_options:
        fail("root option values do not match independent dynamic evaluation")
    if Q(certificate["value"]) != optimum(prior, initially_available):
        fail("root value does not match independently computed optimum")

    query_cost, terminal_loss, node_count = audit_tree(
        certificate["policy"], prior, initially_available, ()
    )
    if Q(certificate["expected_question_cost"]) != query_cost:
        fail("root expected question cost is wrong")
    if Q(certificate["expected_terminal_loss"]) != terminal_loss:
        fail("root expected terminal loss is wrong")
    if query_cost + terminal_loss != optimum(prior, initially_available):
        fail("root policy decomposition is wrong")
    first = certificate["policy"]
    if certificate["optimal_first_action"] != (first.get("action") if first["kind"] == "stop" else first["question"]):
        fail("first action label does not match policy")
    expected_kind = "stop" if first["kind"] == "stop" else "ask"
    if certificate["first_action_kind"] != expected_kind:
        fail("first action kind does not match policy")
    values = [row[1] for row in root_options]
    margin = values[1] - values[0] if len(values) > 1 else None
    expected_margin = encode(margin) if margin is not None else None
    if certificate["uniqueness_margin"] != expected_margin:
        fail("root uniqueness margin is wrong")
    return {"puzzle": raw.get("name", "unnamed"), "value": encode(optimum(prior, initially_available)),
            "policy_nodes": node_count, "root_options": len(root_options)}


def verify_suite(suite: dict[str, Any]) -> list[dict[str, Any]]:
    verified = []
    for row in suite["examples"]:
        verified.append(verify_one(row["puzzle"], row["certificate"]))
    return verified


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples", type=Path, default=Path(__file__).with_name("examples.json"))
    args = parser.parse_args()
    suite = json.loads(args.examples.read_text(encoding="utf-8"))
    verified = verify_suite(suite)
    print(f"VERIFIED {len(verified)} examples; {sum(row['policy_nodes'] for row in verified)} policy nodes")
    for row in verified:
        print(f"{row['puzzle']}: value={row['value']}, nodes={row['policy_nodes']}, root_options={row['root_options']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
