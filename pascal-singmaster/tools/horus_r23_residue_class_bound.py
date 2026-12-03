#!/usr/bin/env python3
"""Exact rational endpoint check for HORUS's R23/V3 residue-class addendum.

This verifies only the displayed remainder-sum arithmetic and endpoint
inequalities. It does not prove the expansion, the remainder decomposition,
or the underlying frozen theorem.
"""
from fractions import Fraction as F


def require(condition, message):
    if not condition:
        raise SystemExit(f"FAIL: {message}")


remainder_terms = [F(1, 2), F(1, 4), F(1, 4), F(1, 12), F(1, 2), F(2, 3)]
remainder_sum = sum(remainder_terms, F(0))
require(remainder_sum == F(9, 4), "six displayed remainder terms do not sum to 9/4")
print(f"remainder coefficient sum = {remainder_sum}")

# residue, L, R, proposed C, first t when W=0 is possible
rows = [
    (0, 11, 1, 8, None),
    (1, 24, 0, 57, 5),
    (2, 3, 9, 5, None),
    (3, 8, 16, 3, None),
]

for residue, L, R, c, first_t in rows:
    lower = -F(L) + F(1, c) + F(54, c * c)
    upper = F(R) - F(54, c * c) if R else None
    zero = F(first_t * first_t - 1) - F(54 * first_t * first_t, c) if first_t else None
    require(lower < 0, f"lower endpoint is not strict for t mod 6={residue}")
    if R:
        require(upper > 0, f"upper endpoint is not strict for t mod 6={residue}")
    if zero is not None:
        require(zero > 0, "W=0 endpoint is not strict in t=±1 class")

    prev = c - 1
    if R and F(R) - F(54, prev * prev) <= 0:
        failing_endpoint = "upper"
    elif zero is not None and F(first_t * first_t - 1) - F(54 * first_t * first_t, prev) <= 0:
        failing_endpoint = "W=0"
    elif -F(L) + F(1, prev) + F(54, prev * prev) >= 0:
        failing_endpoint = "lower"
    else:
        raise SystemExit(f"FAIL: C-1 unexpectedly passes for residue {residue}")

    print(
        f"t mod 6={residue}: C={c}; lower={lower}; upper={upper}; "
        f"W0={zero}; C-1 fails at {failing_endpoint}"
    )

print("EXACT RATIONAL ENDPOINT CHECK PASS")
