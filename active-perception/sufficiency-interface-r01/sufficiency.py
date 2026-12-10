#!/usr/bin/env python3
"""Is what we already have enough to decide, or must we go and fetch the IDs?

A declarative front end over `paired-decision-sufficiency-r01/selector.py`
(HORUS, PR #246). Built for the request in ARGO-Research issue #130: the
operational caller should pass data and a named gate, not write Python loss
functions.

Nothing in HORUS's module is modified, monkey-patched or re-implemented. Every
number below comes out of `selector.assess_decision` and
`selector.compare_worst_case_retrieval`. This file only
  - names the gates, so a caller declares one instead of coding it,
  - parses exact inputs from strings, so there is no float path,
  - reports the NET value of retrieval, which the underlying
    `robust_value_of_pairing` property deliberately does not include
    (see FINDING in the README), and
  - states the verdict in one line.

Command line:

    python3 -I sufficiency.py --n 4 --a 2 --b 2 --gate zero-regression --cost 1/2
    python3 -I sufficiency.py --n 9 --a 5 --b 4 --gate at-most --k 1 --json

A parameter the chosen gate does not take is an ERROR, not an extra. Passing
--k with zero-regression exits 2 rather than quietly ignoring it, because a
misselected gate changes the answer without changing the look of the output.
HORUS found that gap in review (PR #250, head bd2b7268); it is fixed here.

Exact arithmetic throughout: counts are int, costs and losses are Fraction.
A float anywhere in the input is an error, not a rounding.
"""
from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Mapping

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                      / "paired-decision-sufficiency-r01"))
import selector  # noqa: E402  (path set above; HORUS's module, unmodified)

Loss = selector.Loss


# A sentinel, so "k was not supplied" is distinguishable from any value a caller
# could pass -- including 0, which is a meaningful tolerance and not an absence.
_REQUIRED = object()


def gate_zero_regression(**_kw) -> Mapping[str, Loss]:
    """Accept B only if no A-only success is given up. HORUS's gate, verbatim."""
    return selector.zero_regression_gate()


def gate_aggregate_score(successes_a: int, successes_b: int,
                         **_kw) -> Mapping[str, Loss]:
    """Choose by total success count alone. HORUS's gate, verbatim."""
    return selector.aggregate_score_choice(successes_a, successes_b)


def gate_at_most(k: int = _REQUIRED, **_kw) -> Mapping[str, Loss]:
    """Accept B if at most k A-only successes are given up.

    The operational generalization of the zero-regression gate, which is the
    k = 0 case. A caller who can tolerate losing one item sets k = 1 rather
    than writing a loss function.

    The API requires k and the CLI defaults it to 0. HORUS flagged that
    difference (PR #250, 2026-12-08) and asked that it be made deliberate
    rather than left to a bare TypeError, so: it is deliberate, and it runs
    in the direction this tool exists for. The whole point is that the gate
    is DECLARED, and an at-most gate whose tolerance nobody stated is an
    undeclared decision rule. An API caller therefore cannot obtain one by
    omission. The CLI's 0 is a declaration too -- it is made in the help text
    and printed back on every run -- so it is visible, not assumed.

    The two interfaces therefore do NOT behave the same way when k is absent,
    and that asymmetry is deliberate: the API refuses, the CLI supplies 0 and
    prints it. What they share is narrower -- when a gate does refuse, it
    refuses in this tool's own vocabulary, a ValueError naming the missing
    declaration, never a bare TypeError from the call itself.
    (Corrected after HORUS's review of PR #250: the previous wording claimed
    both interfaces fail identically, which contradicted the paragraph above
    it and was false of the CLI.)
    """
    if k is _REQUIRED:
        raise ValueError(
            "gate 'at-most' requires k: an at-most gate with an unstated "
            "tolerance is an undeclared decision rule. Pass k explicitly "
            "(k=0 reproduces the zero-regression gate).")
    if type(k) is not int or k < 0:
        raise ValueError("k must be an integer >= 0")
    return {
        "ACCEPT_B": lambda table: int(table.a_only > k),
        "KEEP_A": lambda table: int(table.a_only <= k),
    }


GATES = {
    "zero-regression": gate_zero_regression,
    "aggregate-score": gate_aggregate_score,
    "at-most": gate_at_most,
}

# Which caller-supplied parameters each gate actually uses. Anything else is a
# misselected gate, not a harmless extra: see the FINDING note in the README.
# successes_a / successes_b are supplied by assess() itself, never by the
# caller, so they are not listed here.
GATE_PARAMS = {
    "zero-regression": frozenset(),
    "aggregate-score": frozenset(),
    "at-most": frozenset({"k"}),
}


def exact(text: str, name: str) -> Fraction:
    """Parse '0', '3', '1/2', '7/4' into a Fraction. No float path."""
    s = str(text).strip()
    if "." in s or "e" in s.lower():
        raise ValueError(
            f"{name} must be exact: use an integer or a ratio like 1/2, not {s!r}")
    try:
        value = Fraction(s)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"{name} is not an exact number: {s!r}") from exc
    if value < 0:
        raise ValueError(f"{name} must be nonnegative")
    return value


def assess(population_size: int, successes_a: int, successes_b: int,
           gate: str = "zero-regression", retrieval_cost: Fraction = Fraction(0),
           **gate_kw) -> dict:
    """Return a plain dict answering: is this enough to decide, and is fetching
    the IDs worth its cost under the declared worst-case criterion?"""
    if gate not in GATES:
        raise ValueError(f"unknown gate {gate!r}; choose from "
                         f"{', '.join(sorted(GATES))}")
    unsupported = sorted(set(gate_kw) - GATE_PARAMS[gate])
    if unsupported:
        takes = sorted(GATE_PARAMS[gate])
        raise ValueError(
            f"gate {gate!r} does not take {', '.join(unsupported)}"
            + (f" (it takes {', '.join(takes)})" if takes
               else " (it takes no parameters)")
            + f"; the gate that takes "
              f"{', '.join(unsupported)} is "
            + (", ".join(g for g in sorted(GATES)
                         if set(unsupported) <= GATE_PARAMS[g]) or "none")
            + ". Silently ignoring it would change the answer: see the "
              "sufficiency-interface README.")
    cost = retrieval_cost if isinstance(retrieval_cost, Fraction) \
        else exact(retrieval_cost, "retrieval_cost")

    losses = GATES[gate](successes_a=successes_a, successes_b=successes_b,
                         **gate_kw)
    decision = selector.assess_decision(population_size, successes_a,
                                        successes_b, losses)
    priced = selector.compare_worst_case_retrieval(
        population_size, successes_a, successes_b, losses, cost)

    gross = priced.robust_value_of_pairing
    net = gross - cost
    enough = not decision.pairing_required_for_oracle_optimal_action

    if enough:
        verdict = ("the margins already settle it: "
                   + " or ".join(decision.common_optimal_actions)
                   + " is optimal for every pairing the data allows, "
                     "so there is nothing to fetch")
    elif priced.retrieve_is_strictly_better:
        verdict = ("the margins do not settle it, and fetching the IDs is worth "
                   f"its cost under this criterion (net {net})")
    else:
        verdict = ("the margins do not settle it, but fetching the IDs is not "
                   f"worth its cost under this criterion (net {net}); "
                   "decide on the worst case instead")

    return {
        "inputs": {"population_size": population_size,
                   "successes_a": successes_a, "successes_b": successes_b,
                   "gate": gate, "gate_args": gate_kw,
                   "retrieval_cost": str(cost)},
        "enough_without_ids": enough,
        "action_if_enough": list(decision.common_optimal_actions) or None,
        "compatible_pairings": len(decision.feasible_tables),
        "a_only_range": [min(t.a_only for t in decision.feasible_tables),
                         max(t.a_only for t in decision.feasible_tables)],
        "worst_loss_without_ids": str(priced.worst_loss_without_pairing),
        "worst_loss_with_ids_before_cost":
            str(priced.worst_loss_after_pairing_before_cost),
        "gross_value_of_ids": str(gross),
        "net_value_of_ids": str(net),
        "fetch_the_ids": bool(priced.retrieve_is_strictly_better),
        "verdict": verdict,
        "criterion": "worst case over every pairing compatible with the margins; "
                     "not an expected value of information, and not a "
                     "probability of any pairing",
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        description="Is what we have enough to decide, or must we fetch the IDs?")
    p.add_argument("--n", type=int, required=True, help="population size")
    p.add_argument("--a", type=int, required=True, help="successes under A")
    p.add_argument("--b", type=int, required=True, help="successes under B")
    p.add_argument("--gate", default="zero-regression",
                   choices=sorted(GATES), help="the declared decision rule")
    p.add_argument("--k", type=int, default=None,
                   help="tolerance for the at-most gate; valid ONLY with "
                        "--gate at-most, where this CLI declares 0 on your "
                        "behalf and prints it back. The Python API requires k "
                        "and refuses to assume one.")
    p.add_argument("--cost", default="0",
                   help="exact retrieval cost, e.g. 0, 1, 1/2 (no decimals)")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    args = p.parse_args(argv)

    # Explicit presence, not value: --k 0 with the wrong gate is rejected too.
    kw = {} if args.k is None else {"k": args.k}
    if args.gate == "at-most" and args.k is None:
        kw = {"k": 0}
    try:
        out = assess(args.n, args.a, args.b, args.gate,
                     exact(args.cost, "--cost"), **kw)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(out, indent=2))
        return 0
    print(f"N={args.n}  A={args.a}  B={args.b}  gate={args.gate}"
          + (f" k={kw['k']}" if args.gate == "at-most" else "")
          + f"  cost={out['inputs']['retrieval_cost']}")
    print(f"  pairings compatible with these margins : "
          f"{out['compatible_pairings']}"
          f"  (A-only ranges {out['a_only_range'][0]}..{out['a_only_range'][1]})")
    print(f"  enough without the IDs                 : "
          f"{'YES' if out['enough_without_ids'] else 'NO'}"
          + (f"  -> {' or '.join(out['action_if_enough'])}"
             if out["action_if_enough"] else ""))
    print(f"  worst loss  without IDs / with IDs     : "
          f"{out['worst_loss_without_ids']} / "
          f"{out['worst_loss_with_ids_before_cost']} + cost")
    print(f"  value of the IDs       gross / net     : "
          f"{out['gross_value_of_ids']} / {out['net_value_of_ids']}")
    print(f"  fetch the IDs                          : "
          f"{'YES' if out['fetch_the_ids'] else 'NO'}")
    print(f"\n  {out['verdict']}.")
    print(f"  criterion: {out['criterion']}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
