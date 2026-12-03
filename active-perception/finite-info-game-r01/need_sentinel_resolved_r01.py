"""Exact unresolved/resolved extension for synthetic Need/Sentinel."""
from __future__ import annotations
from fractions import Fraction
from functools import lru_cache

TARGET_COST = Fraction(1, 128)
FULL_COST = Fraction(3, 10)
TARGET_MASK = 1
FULL_MASK = 2
ALL_MASK = TARGET_MASK | FULL_MASK


def solve(prior_good: Fraction | int | str, *, resolved: bool = False,
          remaining_mask: int = ALL_MASK) -> tuple[Fraction, tuple[str, ...]]:
    """Return exact value and every optimal root policy for this toy model.

    While unresolved, STOP has loss 1 only in G, hence expected loss p.
    TARGET success and FULL resolve at zero missed-advisory loss; TARGET miss
    stays unresolved with its exact Bayesian posterior.
    """
    p = Fraction(prior_good)
    if not Fraction(0) <= p <= Fraction(1):
        raise ValueError("prior_good must be in [0, 1]")
    if type(remaining_mask) is not int or remaining_mask < 0 or remaining_mask & ~ALL_MASK:
        raise ValueError("remaining_mask must use only TARGET/FULL bits")
    if type(resolved) is not bool:
        raise ValueError("resolved must be a boolean")

    @lru_cache(maxsize=None)
    def value(belief_good: Fraction, is_resolved: bool, mask: int) -> tuple[Fraction, tuple[str, ...]]:
        if is_resolved:
            return Fraction(0), ("STOP_RESOLVED",)
        candidates: list[tuple[Fraction, str]] = [(belief_good, "STOP")]
        if mask & FULL_MASK:
            candidates.append((FULL_COST, "FULL_FIRST"))
        if mask & TARGET_MASK:
            p_miss = (1 + 2 * belief_good) / 4
            posterior_miss = 3 * belief_good / (1 + 2 * belief_good)
            child, child_policies = value(posterior_miss, False, mask & ~TARGET_MASK)
            for child_policy in child_policies:
                policy = {
                    "STOP": "TARGET_THEN_STOP_ON_MISS",
                    "FULL_FIRST": "TARGET_THEN_FULL_ON_MISS",
                }.get(child_policy)
                if policy is None:
                    raise AssertionError(f"unexpected child policy: {child_policy}")
                candidates.append((TARGET_COST + p_miss * child, policy))
        optimum = min(cost for cost, _ in candidates)
        return optimum, tuple(policy for cost, policy in candidates if cost == optimum)

    return value(p, resolved, remaining_mask)
