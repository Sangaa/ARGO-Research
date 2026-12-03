"""Independent exact checker for generated finite information-game certificates.

This module deliberately does not call solver.solve or its entropy helpers. It
parses the JSON model and re-evaluates every claimed policy tree and every root
alternative using Fraction arithmetic.
"""

from __future__ import annotations

import argparse
import math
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
    if not isinstance(raw, dict):
        fail("puzzle must be an object")
    states = tuple(raw["states"])
    if not states or len(set(states)) != len(states):
        fail("states must be nonempty and unique")
    prior_map = raw.get("prior")
    if not isinstance(prior_map, dict) or set(prior_map) != set(states):
        fail("prior must define exactly the declared states")
    prior = tuple(Q(prior_map[s]) for s in states)
    if any(p <= 0 for p in prior) or sum(prior, Fraction()) != 1:
        fail("prior is not a strictly positive probability vector")

    questions = []
    names = set()
    if not isinstance(raw["questions"], list):
        fail("questions must be a list")
    for q in raw["questions"]:
        if not isinstance(q, dict):
            fail("each question must be an object")
        if q["name"] in names:
            fail("duplicate question name")
        names.add(q["name"])
        if not isinstance(q.get("available", True), bool):
            fail("question availability is not Boolean")
        likelihood_map = q.get("likelihoods")
        if not isinstance(likelihood_map, dict) or set(likelihood_map) != set(states):
            fail("likelihoods must define exactly the declared states")
        if any(not isinstance(likelihood_map[s], dict) for s in states):
            fail("each likelihood row must be an object")
        outcomes = tuple(likelihood_map[states[0]].keys())
        if not outcomes:
            fail("each question must have at least one outcome")
        if any(tuple(likelihood_map[s].keys()) != outcomes for s in states):
            fail("question outcome ordering differs by state")
        likelihoods = tuple(
            tuple(Q(likelihood_map[s][o]) for o in outcomes) for s in states
        )
        if not outcomes or any(sum(row, Fraction()) != 1 or any(x < 0 for x in row)
                               for row in likelihoods):
            fail("invalid likelihood row")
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
    loss_map = raw.get("losses")
    if not isinstance(loss_map, dict) or set(loss_map) != set(actions):
        fail("losses must define exactly the declared actions")
    if any(not isinstance(loss_map[a], dict) or set(loss_map[a]) != set(states) for a in actions):
        fail("each loss row must define exactly the declared states")
    losses = tuple(tuple(Q(loss_map[a][s]) for s in states) for a in actions)
    if any(x < 0 for row in losses for x in row):
        fail("negative terminal loss")
    abstain = raw["abstain_action"]
    if abstain not in actions:
        fail("abstention action is missing")
    return {"states": states, "prior": prior, "questions": tuple(questions),
            "actions": actions, "losses": losses, "abstain": abstain}


def shannon_bits(belief) -> float:
    """Entropy in bits, computed here so the check does not reuse solver.py."""
    total = 0.0
    for p in belief:
        f = float(p)
        if f > 0.0:
            total -= f * math.log2(f)
    return total


def verify_one(raw: dict[str, Any], certificate: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(certificate, dict):
        fail("certificate must be an object")
    model = read_model(raw)
    states, questions, actions = model["states"], model["questions"], model["actions"]
    prior, losses = model["prior"], model["losses"]
    initially_available = frozenset(i for i, q in enumerate(questions) if q["available"])
    puzzle_name = str(raw.get("name", "unnamed"))

    if certificate.get("puzzle") != puzzle_name:
        fail("certificate puzzle name does not match the model")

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
        if not isinstance(node, dict):
            fail(f"policy node must be an object at {path}")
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
        if not isinstance(branches, list) or any(not isinstance(branch, dict) for branch in branches):
            fail(f"branches must be a list of objects at {path}")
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
            if not isinstance(supplied_posterior, dict) or set(supplied_posterior) != set(states):
                fail(f"posterior state keys do not match the model at {path + (outcome,)}")
            if {s: Q(supplied_posterior.get(s, "0")) for s in states} != dict(zip(states, posterior)):
                fail(f"wrong posterior at {path + (outcome,)}")
            child_q, child_loss, child_nodes = audit_tree(
                branch["policy"], posterior, remaining - {qi}, path + (outcome,)
            )
            if Q(branch.get("child_value")) != child_q + child_loss:
                fail(f"wrong child value at {path + (outcome,)}")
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

    if certificate.get("objective") != "expected_question_cost_plus_terminal_loss":
        fail("objective label does not match the evaluated model")
    if certificate.get("states") != list(states):
        fail("certificate state list does not match the puzzle")
    certificate_prior = certificate.get("prior")
    if not isinstance(certificate_prior, dict) or set(certificate_prior) != set(states):
        fail("certificate prior keys do not match the puzzle states")
    if tuple(Q(certificate_prior[s]) for s in states) != prior:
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
    # ---- baselines -------------------------------------------------------
    # The certificate's baselines block carries the pilot's one substantive
    # claim -- that raw entropy-greedy is beaten, and by exactly how much.
    # Until now nothing re-derived it: byte-for-byte regeneration proves the
    # file matches the generator, which is not the same as the numbers being
    # right. These checks use this verifier's own already-independent
    # root_options and its own entropy, never the generator or solver.
    # solver.solve() emits no baselines block; the generator adds it. Verify it
    # when it is there, and say so in the result either way, so a caller can
    # tell "checked and correct" from "nothing to check".
    baselines = certificate.get("baselines")
    if baselines is not None and not isinstance(baselines, dict):
        fail("baselines must be an object when present")
    option_values = dict(root_options)
    optimum_value = optimum(prior, initially_available)

    tie_broken = False
    gains = []
    for qi in sorted(initially_available):
        q = questions[qi]
        expected_h = 0.0
        for oi in range(len(q["outcomes"])):
            mass = sum((prior[si] * q["likelihoods"][si][oi]
                        for si in range(len(states))), Fraction())
            if not mass:
                continue
            posterior = tuple(prior[si] * q["likelihoods"][si][oi] / mass
                              for si in range(len(states)))
            expected_h += float(mass) * shannon_bits(posterior)
        gains.append((shannon_bits(prior) - expected_h, qi, q["name"]))

    if gains and baselines:
        # Declared tie-break is highest gain then lowest index. Entropy is
        # computed in binary floating point, so a near-tie would make the
        # baseline an artifact of rounding rather than of the model: refuse to
        # certify it instead of silently reproducing whichever side won.
        ranked = sorted(gains, key=lambda row: (-row[0], row[1]))
        gap = ranked[0][0] - ranked[1][0] if len(ranked) > 1 else None
        # An exact tie is legitimate and is settled by the declared rule
        # (highest gain, then lowest index); case-08-27 is one. A gap that is
        # merely tiny is not: the baseline would then be an artifact of binary
        # rounding, so refuse to certify it rather than reproduce whichever
        # side happened to win.
        if gap is not None and 0.0 < gap < 1e-9:
            fail("entropy-greedy baseline rests on a float-rounding margin")
        tie_broken = gap == 0.0
        greedy_name = ranked[0][2]
        if baselines.get("entropy_greedy_first") != greedy_name:
            fail("entropy-greedy first question does not match independent gains")
        if baselines.get("entropy_greedy_information_gain_bits") != format(ranked[0][0], ".8f"):
            fail("reported entropy gain does not match independent computation")
        greedy_value = option_values.get(f"ASK:{greedy_name}")
        if Q(baselines["forced_greedy_first_exact_value"]) != greedy_value:
            fail("forced entropy-greedy value does not match independent evaluation")
        if Q(baselines["greedy_regret_exact"]) != greedy_value - optimum_value:
            fail("entropy-greedy regret does not match independent evaluation")

        cheapest_name = min(((questions[qi]["cost"], qi, questions[qi]["name"])
                             for qi in initially_available))[2]
        if baselines.get("cheapest_first") != cheapest_name:
            fail("cheapest-first question does not match independent costs")
        cheapest_value = option_values.get(f"ASK:{cheapest_name}")
        if Q(baselines["forced_cheapest_first_exact_value"]) != cheapest_value:
            fail("forced cheapest-first value does not match independent evaluation")
        if Q(baselines["cheapest_regret_exact"]) != cheapest_value - optimum_value:
            fail("cheapest-first regret does not match independent evaluation")

    return {"puzzle": puzzle_name, "value": encode(optimum(prior, initially_available)),
            "policy_nodes": node_count, "root_options": len(root_options),
            "greedy_tie_broken": bool(gains and baselines) and tie_broken,
            "baselines_checked": baselines is not None}


def verify_suite(suite: dict[str, Any]) -> list[dict[str, Any]]:
    if not isinstance(suite, dict) or suite.get("schema") != "finite_info_game_examples_v1":
        fail("unsupported example suite schema")
    rows = suite.get("examples")
    if not isinstance(rows, list) or not rows:
        fail("example suite must contain at least one example")
    if suite.get("count") != len(rows):
        fail("suite count does not match example rows")
    verified = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("puzzle"), dict):
            fail("each example must contain a puzzle object")
        verified.append(verify_one(row["puzzle"], row["certificate"]))
    return verified


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples", type=Path, default=Path(__file__).with_name("examples.json"))
    args = parser.parse_args()
    try:
        suite = json.loads(args.examples.read_text(encoding="utf-8"))
        verified = verify_suite(suite)
    except (ArithmeticError, AttributeError, IndexError, KeyError, StopIteration, TypeError, ValueError) as error:
        print(f"INVALID: {error}")
        return 2
    print(f"VERIFIED {len(verified)} examples; {sum(row['policy_nodes'] for row in verified)} policy nodes")
    for row in verified:
        tie = " [entropy tie broken by declared order]" if row.get("greedy_tie_broken") else ""
        if not row.get("baselines_checked"):
            tie += " [no baselines block]"
        print(f"{row['puzzle']}: value={row['value']}, nodes={row['policy_nodes']}, root_options={row['root_options']}{tie}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
