#!/usr/bin/env python3
"""Exact finite witness for decision sufficiency from binary margins."""
from __future__ import annotations

import json
import importlib.util
from pathlib import Path
import sys


_SELECTOR_PATH = Path(__file__).with_name("selector.py")
_SPEC = importlib.util.spec_from_file_location("paired_decision_selector", _SELECTOR_PATH)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError("cannot load selector.py")
selector = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = selector
_SPEC.loader.exec_module(selector)


def feasible_tables(n: int, a_successes: int, b_successes: int):
    """Yield (neither, A_only, B_only, both) for every compatible coupling."""
    lo = max(0, a_successes + b_successes - n)
    hi = min(a_successes, b_successes)
    for both in range(lo, hi + 1):
        a_only = a_successes - both
        b_only = b_successes - both
        neither = n - both - a_only - b_only
        yield (neither, a_only, b_only, both)


def a_only_bounds(n: int, a_successes: int, b_successes: int) -> tuple[int, int]:
    """Sharp range for A-only successes, the regressions when replacing A by B."""
    return (
        max(0, a_successes - b_successes),
        min(a_successes, n - b_successes),
    )


def no_regression_status(n: int, a_successes: int, b_successes: int) -> str:
    lower, upper = a_only_bounds(n, a_successes, b_successes)
    if upper == 0:
        return "MARGINS_PROVE_NO_REGRESSION"
    if lower > 0:
        return "MARGINS_PROVE_REGRESSION"
    return "PAIRING_REQUIRED_TO_DECIDE_ZERO_REGRESSION_GATE"


def main() -> int:
    # Same four task IDs, with two successes under each method.
    tables = list(feasible_tables(4, 2, 2))
    rows = []
    for neither, a_only, b_only, both in tables:
        rows.append({
            "neither": neither,
            "A_only_regression_for_B": a_only,
            "B_only_gain_over_A": b_only,
            "both": both,
            "net_success_difference_B_minus_A": b_only - a_only,
            "any_A_only_regression_for_B": a_only > 0,
            "action_under_no_regression_rule": "ACCEPT_B" if a_only == 0 else "KEEP_A",
        })

    assert len(rows) == 3
    assert {r["net_success_difference_B_minus_A"] for r in rows} == {0}
    assert {r["A_only_regression_for_B"] > 0 for r in rows} == {False, True}
    assert no_regression_status(4, 2, 2) == "PAIRING_REQUIRED_TO_DECIDE_ZERO_REGRESSION_GATE"
    zero_gate = selector.assess_decision(4, 2, 2, selector.zero_regression_gate())
    aggregate_choice = selector.assess_decision(
        4, 2, 2, selector.aggregate_score_choice(2, 2)
    )
    assert zero_gate.pairing_required_for_oracle_optimal_action
    assert not aggregate_choice.pairing_required_for_oracle_optimal_action
    assert set(aggregate_choice.common_optimal_actions) == {"CHOOSE_A", "CHOOSE_B"}

    checked_margins = 0
    for size in range(1, 13):
        for successes_a in range(size + 1):
            for successes_b in range(size + 1):
                tables_for_margin = list(feasible_tables(size, successes_a, successes_b))
                observed = [table[1] for table in tables_for_margin]
                assert (min(observed), max(observed)) == a_only_bounds(size, successes_a, successes_b)
                assert tuple(selector.feasible_tables(size, successes_a, successes_b)) == tuple(
                    selector.JointTable(*table) for table in tables_for_margin
                )
                checked_margins += 1
    print(json.dumps({
        "status": "PASS",
        "model": {"population_size": 4, "successes_A": 2, "successes_B": 2},
        "feasible_couplings": rows,
        "A_only_regression_bounds": list(a_only_bounds(4, 2, 2)),
        "zero_regression_gate_status": no_regression_status(4, 2, 2),
        "zero_regression_optima_by_coupling": [list(x) for x in zero_gate.optimal_actions_by_table],
        "aggregate_score_common_optima": list(aggregate_choice.common_optimal_actions),
        "small_domain_exact_bound_checks": checked_margins,
        "conclusion": {
            "aggregate_net_score_is_margin_identified": True,
            "zero_regression_gate_is_not_margin_identified_in_witness": True,
            "paired_ids_change_the_decision_for_this_declared_rule": True,
        },
    }, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
