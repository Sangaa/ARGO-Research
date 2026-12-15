#!/usr/bin/env python3
"""Exact finite query-choice witness for Need/Sentinel; synthetic only."""

from fractions import Fraction as F
import json


TARGET_COST = F(1, 128)
FULL_COST = F(3, 10)
TARGET_SUCCESS_G = F(1, 4)
TARGET_SUCCESS_B = F(3, 4)


def evaluate(prior_good: F) -> dict[str, object]:
    """Enumerate stop/full/targeted-then-stop/full policies exactly.

    G denotes a history whose complete, correctly bound event bundle would
    yield advisory READY; B denotes one that would yield advisory HOLD. Query
    success probabilities and losses are synthetic and are not frequency or
    safety estimates. Each query is available once. A complete bundle is still
    passed to the deterministic gate; this chooser has no authorization effect.
    """
    if not F(0) <= prior_good <= F(1):
        raise ValueError("prior_good must be a probability")

    miss_g = 1 - TARGET_SUCCESS_G
    miss_b = 1 - TARGET_SUCCESS_B
    miss_probability = prior_good * miss_g + (1 - prior_good) * miss_b
    posterior_good_after_miss = (
        prior_good * miss_g / miss_probability if miss_probability else prior_good
    )

    # Loss 1 is only the missed advisory READY on an unresolved G history;
    # unresolved B and correctly resolved complete histories have loss 0.
    costs = {
        "stop": prior_good,
        "full_first": FULL_COST,
        "target_then_stop_on_miss": TARGET_COST + prior_good * miss_g,
        "target_then_full_on_miss": TARGET_COST + miss_probability * FULL_COST,
    }
    minimum = min(costs.values())
    winners = [name for name, cost in costs.items() if cost == minimum]

    return {
        "prior_good": str(prior_good),
        "target_cost": str(TARGET_COST),
        "full_cost": str(FULL_COST),
        "target_success_probability": {
            "G": str(TARGET_SUCCESS_G),
            "B": str(TARGET_SUCCESS_B),
        },
        "miss_probability": str(miss_probability),
        "posterior_good_after_miss": str(posterior_good_after_miss),
        "policy_costs": {name: str(cost) for name, cost in costs.items()},
        "optimal_policy": winners[0] if len(winners) == 1 else "tie",
        "optimal_policies": winners,
        "minimum_cost": str(minimum),
        "decision_effect": "NO_AUTHORIZATION",
    }


def evaluate_all() -> dict[str, dict[str, object]]:
    """Return two interior cases and both exact global decision boundaries."""
    return {
        "1/4": evaluate(F(1, 4)),
        "1/16": evaluate(F(1, 16)),
        "1/32": evaluate(F(1, 32)),
        "1/8": evaluate(F(1, 8)),
    }


def main() -> int:
    results = evaluate_all()
    expected = {
        "1/4": ("1/2", "target_then_full_on_miss", "77/640"),
        "1/16": ("1/6", "target_then_stop_on_miss", "7/128"),
    }
    for prior, (posterior, policy, cost) in expected.items():
        row = results[prior]
        if (row["posterior_good_after_miss"], row["optimal_policy"],
                row["policy_costs"][policy]) != (posterior, policy, cost):
            return 1
    if results["1/32"]["optimal_policies"] != ["stop", "target_then_stop_on_miss"]:
        return 1
    if results["1/32"]["minimum_cost"] != "1/32":
        return 1
    if results["1/8"]["optimal_policies"] != [
        "target_then_stop_on_miss", "target_then_full_on_miss"
    ]:
        return 1
    if results["1/8"]["minimum_cost"] != "13/128":
        return 1
    if any("full_first" in row["optimal_policies"] for row in results.values()):
        return 1
    print(json.dumps({"model": "synthetic_state_dependent_query_r01",
                      "cases": results,
                      "limits": [
                          "Synthetic likelihoods and losses are not operational estimates.",
                          "The four policies exhaust only the stated single-use query set.",
                          "Exact ties are reported as all optimal policies rather than rejected.",
                          "The deterministic history gate remains the final status check.",
                          "The chooser does not establish actual checkpoint freshness or authorize action.",
                      ]}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
