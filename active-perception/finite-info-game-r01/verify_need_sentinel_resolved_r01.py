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
