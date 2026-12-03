#!/usr/bin/env python3
"""Exact-rational arithmetic certificate for HORUS's R23/V3 addendum.

Checks K(delta), the displayed endpoint bounds, and preceding-integer failures.
It does not prove the analytic delta bounds, V3's expansion/remainder lemmas,
or the monotonicity/positivity lemma.
"""
from fractions import Fraction as F


def require(condition, message):
    if not condition:
        raise SystemExit(f"FAIL: {message}")


def K(delta):
    a = (1 + delta) / 2
    return (
        delta**2 / 2
        + delta / 4
        + delta**2 / 4
        + delta**3 / 12
        + a**4 / (4 * (1 - a / 2))
        + F(2, 3)
    )


k0 = K(F(11, 24))
k2 = K(F(19, 32))
k3 = K(F(53, 108))
k5 = K(F(9, 20))
require(k0 == F(42826223, 40476672), "K(11/24) changed")
require(k2 == F(153148015, 121110528), "K(19/32) changed")
require(k3 == F(18071357471, 16386333696), "K(53/108) changed")
require(k5 == F(2278231, 2176000), "K(9/20) changed")
print(f"K(11/24)={k0}; K(19/32)={k2}; K(53/108)={k3}; K(9/20)={k5}")

rows = [
    (0, F(11, 24), 11, 1, 6,
     F(-614919697, 60715008), F(17888785, 60715008)),
    (2, F(19, 32), 3, 9, 4,
     F(-68887953, 80740352), F(573515153, 80740352)),
    (3, F(53, 108), 8, 16, 2,
     F(-2411559649, 2731055616), F(25625532385, 2731055616)),
]
for residue, delta, L, R, c, expected_lower, expected_upper in rows:
    k = K(delta)
    lower = -F(L) + F(1, c) + 24 * k / c**2
    upper = F(R) - 24 * k / c**2
    require(lower == expected_lower and lower < 0,
            f"lower endpoint mismatch for residue {residue}")
    require(upper == expected_upper and upper > 0,
            f"upper endpoint mismatch for residue {residue}")
    prev = c - 1
    prev_lower = -F(L) + F(1, prev) + 24 * k / prev**2
    prev_upper = F(R) - 24 * k / prev**2
    failed_at = []
    if prev_upper <= 0:
        failed_at.append("upper")
    if prev_lower >= 0:
        failed_at.append("lower")
    require(failed_at, f"C-1 unexpectedly passes for {residue}")
    print(f"t mod 6={residue}: C={c}; lower={lower}; upper={upper}; "
          f"C-1 fails at {'+'.join(failed_at)}")

# The ±1 class has W=0 only for t>=5. Uniform K(11/24) proves C=27
# for all t>=5; the sharper exact t=5 delta checks the binding endpoint.
require(-F(24) + F(1, 27) + 24 * k0 / 27**2 ==
        F(-29419131409, 1229478912),
        "C=27 lower endpoint for residue ±1 changed")
uniform_zero27 = F(24) - 24 * k0 * 25 / 27
zero27 = F(24) - 24 * k5 * 25 / 27
zero26 = F(24) - 24 * k5 * 25 / 26
require(uniform_zero27 == F(22214569, 45536256) and uniform_zero27 > 0,
        "uniform W=0 positivity at C=27 failed")
require(zero27 == F(71849, 97920) and zero27 > 0,
        "sharp W=0 margin at C=27,t=5 changed")
require(zero26 == F(-45573, 282880) and zero26 <= 0,
        "C=26 should fail the W=0 strict-sign test at t=5")
require(F(1) - 24 * k0 / 25 == F(-663023, 42163200),
        "C=5 upper failure for residue 0 changed")
require(-F(3) + F(1, 3) + 24 * k2 / 9 ==
        F(32037487, 45416448),
        "C=3 lower failure for residue ±2 changed")
require(-F(8) + F(1, 1) + 24 * k3 ==
        F(13292010143, 682763904),
        "C=1 lower failure for residue 3 changed")
require(F(16) - 24 * k3 == F(-7147135007, 682763904),
        "C=1 upper failure for residue 3 changed")
print(f"t mod 6=±1: uniform W0(C=27)={uniform_zero27}; "
      f"sharp W0(t=5,C=27)={zero27}; C=26 gives {zero26}")
print("EXACT RATIONAL ENDPOINT CHECK PASS")
