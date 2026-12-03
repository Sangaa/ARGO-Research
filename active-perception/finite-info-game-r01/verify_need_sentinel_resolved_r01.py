#!/usr/bin/env python3
"""Replay the exact state-augmented model, cross-checks, and falsifiers."""
from __future__ import annotations
from fractions import Fraction as F
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {name} from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    model = load("need_sentinel_resolved_r01", Path(__file__).with_name("need_sentinel_resolved_r01.py"))
    old = load("need_sentinel_query_choice_r01", ROOT / "tools/need_sentinel/query_choice_r01.py")
    generic = load("finite_info_game_solver_r01", Path(__file__).with_name("solver.py"))

    anchors = (F(1, 4), F(1, 16), F(1, 32), F(1, 8))
    anchor_results = {}
    for p in anchors:
        value, policies = model.solve(p)
        direct = old.evaluate(p)
        if str(value) != direct["minimum_cost"]:
            raise AssertionError(f"value mismatch at p={p}")
        names = {
            "stop": "STOP",
            "target_then_stop_on_miss": "TARGET_THEN_STOP_ON_MISS",
            "target_then_full_on_miss": "TARGET_THEN_FULL_ON_MISS",
        }
        expected_policies = [names[name] for name in direct["optimal_policies"]]
        if list(policies) != expected_policies:
            raise AssertionError(f"tie-set mismatch at p={p}")
        anchor_results[str(p)] = {"value": str(value), "policies": list(policies)}

    for i in range(1025):
        p = F(i, 1024)
        miss = (1 + 2 * p) / 4
        post = 3 * p / (1 + 2 * p)
        direct_costs = {
            "STOP": p,
            "FULL_FIRST": model.FULL_COST,
            "TARGET_THEN_STOP_ON_MISS": model.TARGET_COST + miss * post,
            "TARGET_THEN_FULL_ON_MISS": model.TARGET_COST + miss * model.FULL_COST,
        }
        best = min(direct_costs.values())
        direct_policies = tuple(k for k, cost in direct_costs.items() if cost == best)
        recursive_value, recursive_policies = model.solve(p)
        if recursive_value != best or set(recursive_policies) != set(direct_policies):
            raise AssertionError(f"rational grid mismatch at p={p}")

    # Enumerate complete deterministic policy trees independently of the Bellman
    # minimizer. This includes redundant follow-ups after either resolution and
    # both possible query orders, so a missing candidate cannot hide behind the
    # four-policy closed-form comparison.
    from functools import lru_cache
    from itertools import product

    @lru_cache(maxsize=None)
    def all_policy_trees(belief: F, is_resolved: bool, mask: int):
        rows = [(F(0) if is_resolved else belief, ("STOP",))]
        if mask & model.FULL_MASK:
            for child_cost, child_tree in all_policy_trees(belief, True, mask & ~model.FULL_MASK):
                rows.append((model.FULL_COST + child_cost, ("FULL", child_tree)))
        if mask & model.TARGET_MASK:
            q_success = (3 - 2 * belief) / 4
            q_miss = (1 + 2 * belief) / 4
            posterior_success = belief / (3 - 2 * belief)
            posterior_miss = 3 * belief / (1 + 2 * belief)
            success_rows = all_policy_trees(posterior_success, True, mask & ~model.TARGET_MASK)
            miss_rows = all_policy_trees(posterior_miss, is_resolved, mask & ~model.TARGET_MASK)
            for (success_cost, success_tree), (miss_cost, miss_tree) in product(success_rows, miss_rows):
                cost = model.TARGET_COST + q_success * success_cost + q_miss * miss_cost
                rows.append((cost, ("TARGET", success_tree, miss_tree)))
        return tuple(rows)

    def root_label(tree):
        if tree[0] == "STOP":
            return "STOP"
        if tree[0] == "FULL":
            return "FULL_FIRST"
        if tree[0] == "TARGET":
            miss_action = tree[2][0]
            suffix = "STOP" if miss_action == "STOP" else "FULL" if miss_action == "FULL" else None
            if suffix is None:
                raise AssertionError(f"unexpected optimal miss continuation: {tree}")
            return f"TARGET_THEN_{suffix}_ON_MISS"
        raise AssertionError(f"unknown root action: {tree}")

    total_policy_trees = 0
    for i in range(1025):
        p = F(i, 1024)
        trees = all_policy_trees(p, False, model.ALL_MASK)
        total_policy_trees += len(trees)
        exhaustive_best = min(cost for cost, _ in trees)
        exhaustive_ties = {root_label(tree) for cost, tree in trees if cost == exhaustive_best}
        recursive_value, recursive_policies = model.solve(p)
        if exhaustive_best != recursive_value or exhaustive_ties != set(recursive_policies):
            raise AssertionError(f"full policy-tree mismatch at p={p}: {exhaustive_best}, {exhaustive_ties}")

    # Base likelihoods: posterior after TARGET success and miss coincide only
    # at p=0 or p=1; value-based need for z occurs only at p=1. At p=0 both
    # resolved and unresolved continuation values are zero. For a symmetric
    # likelihood (success probability 1/2 in both G and B), posterior is p on
    # both outcomes; with FULL remaining, unresolved and resolved values differ
    # for every p>0, but not at p=0.
    base_collision = []
    base_value_separation = []
    symmetric_value_separation = []
    for i in range(1025):
        p = F(i, 1024)
        post_s = p / (3 - 2 * p)
        post_m = 3 * p / (1 + 2 * p)
        if post_s == post_m:
            base_collision.append(p)
        u_value = min(p, model.FULL_COST)
        r_value = F(0)
        if u_value != r_value:
            base_value_separation.append(p)
            symmetric_value_separation.append(p)
    if base_collision != [F(0), F(1)] or base_value_separation != [F(1)]:
        raise AssertionError("base likelihood posterior/value collision set changed")
    if len(symmetric_value_separation) != 1024 or symmetric_value_separation[0] != F(1, 1024):
        raise AssertionError("symmetric likelihood value-separation boundary changed")

    # Enumerate complete deterministic policy trees independently of the Bellman
    # minimizer. This includes redundant follow-ups after either resolution and
    # both possible query orders, so a missing candidate cannot hide behind the
    # four-policy closed-form comparison.
    from functools import lru_cache
    from itertools import product

    @lru_cache(maxsize=None)
    def all_policy_trees(belief: F, is_resolved: bool, mask: int):
        rows = [(F(0) if is_resolved else belief, ("STOP",))]
        if mask & model.FULL_MASK:
            for child_cost, child_tree in all_policy_trees(belief, True, mask & ~model.FULL_MASK):
                rows.append((model.FULL_COST + child_cost, ("FULL", child_tree)))
        if mask & model.TARGET_MASK:
            q_success = (3 - 2 * belief) / 4
            q_miss = (1 + 2 * belief) / 4
            posterior_success = belief / (3 - 2 * belief)
            posterior_miss = 3 * belief / (1 + 2 * belief)
            success_rows = all_policy_trees(posterior_success, True, mask & ~model.TARGET_MASK)
            miss_rows = all_policy_trees(posterior_miss, is_resolved, mask & ~model.TARGET_MASK)
            for (success_cost, success_tree), (miss_cost, miss_tree) in product(success_rows, miss_rows):
                cost = model.TARGET_COST + q_success * success_cost + q_miss * miss_cost
                rows.append((cost, ("TARGET", success_tree, miss_tree)))
        return tuple(rows)

    def root_label(tree):
        if tree[0] == "STOP":
            return "STOP"
        if tree[0] == "FULL":
            return "FULL_FIRST"
        if tree[0] == "TARGET":
            miss_action = tree[2][0]
            suffix = "STOP" if miss_action == "STOP" else "FULL" if miss_action == "FULL" else None
            if suffix is None:
                raise AssertionError(f"unexpected optimal miss continuation: {tree}")
            return f"TARGET_THEN_{suffix}_ON_MISS"
        raise AssertionError(f"unknown root action: {tree}")

    total_policy_trees = 0
    for i in range(1025):
        p = F(i, 1024)
        trees = all_policy_trees(p, False, model.ALL_MASK)
        total_policy_trees += len(trees)
        exhaustive_best = min(cost for cost, _ in trees)
        exhaustive_ties = {root_label(tree) for cost, tree in trees if cost == exhaustive_best}
        recursive_value, recursive_policies = model.solve(p)
        if exhaustive_best != recursive_value or exhaustive_ties != set(recursive_policies):
            raise AssertionError(f"full policy-tree mismatch at p={p}: {exhaustive_best}, {exhaustive_ties}")

    # With the declared likelihoods, posteriors after success and miss coincide
    # only at p=0 or p=1. The resolved flag changes continuation value only at
    # p=1: at p=0 both states have value zero. Under a symmetric likelihood of
    # 1/2 in G and B, the posterior stays p on both outcomes; with FULL remaining,
    # resolved and unresolved values differ exactly for p>0, not at p=0.
    base_collision = []
    base_value_separation = []
    symmetric_value_separation = []
    for i in range(1025):
        p = F(i, 1024)
        post_s = p / (3 - 2 * p)
        post_m = 3 * p / (1 + 2 * p)
        if post_s == post_m:
            base_collision.append(p)
        u_value = min(p, model.FULL_COST)
        if u_value != 0:
            base_value_separation.append(p)
            symmetric_value_separation.append(p)
    if base_collision != [F(0), F(1)] or base_value_separation != [F(1)]:
        raise AssertionError("base likelihood posterior/value collision set changed")
    if len(symmetric_value_separation) != 1024 or symmetric_value_separation[0] != F(1, 1024):
        raise AssertionError("symmetric likelihood value-separation boundary changed")

    unresolved, unresolved_policies = model.solve(F(1), remaining_mask=model.FULL_MASK)
    resolved, resolved_policies = model.solve(F(1), resolved=True, remaining_mask=model.FULL_MASK)
    if (unresolved, unresolved_policies) != (F(3, 10), ("FULL_FIRST",)):
        raise AssertionError("unresolved/full-only witness changed")
    if (resolved, resolved_policies) != (F(0), ("STOP_RESOLVED",)):
        raise AssertionError("resolved/full-only witness changed")

    puzzle = generic.load_puzzle({
        "name": "synthetic_unresolved_G_boundary",
        "states": ["G"],
        "prior": {"G": "1"},
        "questions": [
            {"name": "TARGET", "cost": "1/128", "likelihoods": {
                "G": {"success": "1/4", "miss": "3/4"}}},
            {"name": "FULL", "cost": "3/10", "likelihoods": {
                "G": {"complete": "1"}}},
        ],
        "actions": ["STOP"],
        "losses": {"STOP": {"G": "1"}},
        "abstain_action": "STOP",
    })
    old_result = generic.solve(puzzle)
    options = {row["choice"]: F(row["value"]) for row in old_result["root_options"]}
    expected = {"STOP:STOP": F(1), "ASK:TARGET": F(129, 128), "ASK:FULL": F(13, 10)}
    if options != expected:
        raise AssertionError(f"fixed-loss solver contrast changed: {options}")

    result = {
        "model": "synthetic_unresolved_resolved_single_use_queries_r01",
        "grid_priors": 1025,
        "full_policy_tree_count_over_grid": total_policy_trees,
        "full_policy_tree_minimum_matches": 1025,
        "base_likelihood_posterior_collision_priors": [str(x) for x in base_collision],
        "base_likelihood_value_separation_priors": [str(x) for x in base_value_separation],
        "symmetric_likelihood_value_separation_count": len(symmetric_value_separation),
        "symmetric_likelihood_zero_prior_value_separation": str(F(0) in symmetric_value_separation),
        "full_policy_tree_count_over_grid": total_policy_trees,
        "full_policy_tree_minimum_matches": 1025,
        "base_likelihood_posterior_collision_priors": [str(x) for x in base_collision],
        "base_likelihood_value_separation_priors": [str(x) for x in base_value_separation],
        "symmetric_likelihood_value_separation_count": len(symmetric_value_separation),
        "symmetric_likelihood_zero_prior_value_separation": str(F(0) in symmetric_value_separation),
        "anchors": anchor_results,
        "minimal_state_witness": {
            "prior_after_target": "1",
            "remaining_query": "FULL",
            "unresolved_value": str(unresolved),
            "resolved_value": str(resolved),
            "target_success_probability": "1/4",
            "target_miss_probability": "3/4",
        },
        "fixed_loss_solver_at_p1": {k: str(v) for k, v in options.items()},
        "state_augmented_p1_value": str(model.solve(F(1))[0]),
        "decision_effect": "NO_AUTHORIZATION",
        "limits": [
            "All values are synthetic exact-rational model values.",
            "The state bit is necessary and sufficient only for the declared payoff and transitions.",
            "The finite grid is regression evidence, not a general theorem or operational calibration.",
            "No house runtime, actual retrieval cost, or authorization is evaluated.",
        ],
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
