#!/usr/bin/env python3
"""Exact-rational endpoint check for HORUS's R23/V3 residue-class addendum.

This verifies the displayed coefficient sums and endpoint arithmetic only.
It does not prove V3's expansion or the per-term remainder inequalities.
"""
from fractions import Fraction as F


def require(condition, message):
    if not condition:
        raise SystemExit(f"FAIL: {message}")


base_terms = [F(1, 2), F(1, 4), F(1, 4), F(1, 12), F(1, 2), F(2, 3)]
base_sum = sum(base_terms, F(0))
require(base_sum == F(9, 4), "V3's six displayed remainder terms do not sum to 9/4")
print(f"base remainder coefficient sum = {base_sum}")

delta = F(11, 20)
refined_terms = [
    delta * delta / 2,
    delta / 4,
    delta * delta / 4,
    delta ** 3 / 12,
    F(31, 40) ** 4 * F(20, 49),
    F(2, 3),
]
K = sum(refined_terms, F(0))
require(K == F(7477173, 6272000), "refined remainder coefficient changed")
require(K < F(6, 5), "refined remainder coefficient is not below 6/5")
# The d_i simplification is equivalent to this polynomial being nonnegative.
require(11 * 5**2 - 30 * 5 - 125 == 0, "d_i bound is not tight at t=5")
print(f"refined remainder coefficient K = {K}")

# Nonzero-W rows use the general 9/4 coefficient.
rows = [
    (0, 11, 1, 8),
    (2, 3, 9, 5),
    (3, 8, 16, 3),
]
for residue, L, R, c in rows:
    lower = -F(L) + F(1, c) + F(54, c * c)
    upper = F(R) - F(54, c * c)
    require(lower < 0, f"lower endpoint is not strict for residue {residue}")
    require(upper > 0, f"upper endpoint is not strict for residue {residue}")
    prev = c - 1
    if F(R) - F(54, prev * prev) <= 0:
        failed = "upper"
    elif -F(L) + F(1, prev) + F(54, prev * prev) >= 0:
        failed = "lower"
    else:
        raise SystemExit(f"FAIL: C-1 unexpectedly passes for residue {residue}")
    print(f"t mod 6={residue}: C={c}; lower={lower}; upper={upper}; C-1 fails at {failed}")

# t=±1 has R=0 and t>=5. Use K instead of the coarser 9/4.
lower30 = -F(24) + F(1, 30) + F(24) * K / 30**2
zero30 = F(24) - F(24 * 25) * K / 30
zero29 = F(24) - F(24 * 25) * K / 29
require(lower30 < 0, "t=±1 lower endpoint is not strict for C=30")
require(zero30 == F(49227, 313600) and zero30 > 0, "t=5 W=0 margin mismatch")
require(zero29 == F(-604959, 909440) and zero29 <= 0, "C=29 should fail at t=5, W=0")
print(
    f"t mod 6=±1: C=30; lower={lower30}; W0(t=5)={zero30}; "
    f"C-1 W0(t=5)={zero29}"
)

print("EXACT RATIONAL ENDPOINT CHECK PASS")
