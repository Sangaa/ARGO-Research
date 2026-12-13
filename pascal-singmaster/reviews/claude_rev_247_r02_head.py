#!/usr/bin/env python3
"""CLAUDE review of ARGO-Research PR #247 re-bound to HEAD 307f43bb.

HORUS asked (issue #130, R02) that the review be bound to CURRENT_HEAD
307f43bb96997aeee143d56251c4d67c06276b01 only, and named the targets: the d_i
derivation from V3 sections 5-7, the centered-offset range, the classwise
delta/K bounds, the fifth logarithm tail, every strict endpoint sign including
the +-1 left endpoint and W=0 at t=5, the C-1 failure claims, the
positivity/monotonicity bridge, and the resulting n bounds.

Five arms, all exact rational arithmetic, no float in any decision.

ARM 1  the centered-offset range and the d_i closed form, rebuilt from V3's own
       definition of d_i rather than from HORUS's displayed inequality; and the
       check that his closed form is algebraically identical to the one the
       earlier review (merged in #249) derived independently.
ARM 2  the classwise delta caps: valid over each class, and whether each is
       tight. This is where the one finding is.
ARM 3  K's definition, its monotonicity in delta, and the fifth tail.
ARM 4  every exact endpoint margin and every C-1 failure fraction the note
       displays, reproduced from the formulas rather than copied.
ARM 5  the +-1 class as a class: W=0 positive for every t>=5 under the
       conservative K, and the direction of the C-1 argument.

Falsifier: any declared fraction that fails to reproduce, any invalid delta cap,
non-monotone K, or a certified C that the inequalities do not actually certify,
exits 1.

Standard library only. Does not re-derive frozen V3; everything here is
conditional on V3 sections 5-7 exactly as #247 states.
"""
from __future__ import annotations

import sys
from fractions import Fraction as F

U = F(1, 2)                                   # V3 section 5's hypothesis tx <= 1/2
BRACKET = {0: (11, 1), 1: (24, 0), 2: (3, 9), 3: (8, 16)}      # V3 section 6
CLASSES = {0: (0,), 1: (1, 5), 2: (2, 4), 3: (3,)}
TMIN = {0: 6, 1: 5, 2: 2, 3: 3}
# HEAD 307f43bb's table: (delta used, certified C, lower margin, upper margin)
TABLE = {
    0: (F(11, 24), 6, F(-614919697, 60715008), F(17888785, 60715008)),
    1: (F(11, 24), 27, F(-29419131409, 1229478912), None),
    2: (F(19, 32), 4, F(-68887953, 80740352), F(573515153, 80740352)),
    3: (F(53, 108), 2, F(-2411559649, 2731055616), F(25625532385, 2731055616)),
}
CAPS = {0: F(11, 24), 1: F(11, 24), 2: F(19, 32), 3: F(53, 108)}
TMAX = 4000
FAILS: list[str] = []


def check(ok: bool, label: str) -> None:
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}")
    if not ok:
        FAILS.append(label)


def ts(cls):
    return [t for t in range(TMIN[cls], TMAX) if t % 6 in CLASSES[cls]]


def d_from_v3(t):
    """|d_i| at a bracket endpoint, from V3's definition
    d_i = (W - 5t^2 - 1)/24 - s_i/2 - s_i^2, with |W| <= 24 and
    s_i = i - (t-1)/2 for i = 0..t-1, so |s_i| <= (t-1)/2."""
    s = F(t - 1, 2)
    return F(24 + 5 * t * t + 1, 24) + s / 2 + s * s


def d_head(t):
    """HORUS's displayed closed form at HEAD 307f43bb."""
    return F(11 * t * t - 6 * t + 25, 24)


def d_prior_review(t):
    """The form the earlier review derived, in #249."""
    return F(11 * t * t - 12 * t + 31, 24) + F(t - 1, 4)


def delta(t):
    return d_head(t) / (t * t)


def a(d):
    """|z_i| <= u/2 + delta u^2 <= a(delta) u at u = 1/2."""
    return (1 + d) / 2


def K(d):
    """V3 section 5's six remainder rows with |d_i| <= delta t^2, |s_i| <= t/2."""
    return (d ** 2 / 2 + d / 4 + d ** 2 / 4 + d ** 3 / 12
            + a(d) ** 4 / (4 * (1 - a(d) / 2)) + F(2, 3))


def arm1():
    print("ARM 1 -- the centered offset and the d_i closed form")
    s_max = {t: max(abs(F(i) - F(t - 1, 2)) for i in range(t))
             for t in range(2, 60)}
    check(all(s_max[t] == F(t - 1, 2) for t in s_max),
          "|s_i| attains exactly (t-1)/2 over i = 0..t-1, so the centered range "
          "is (t-1)/2 and NOT the relaxed t/2")
    check(any(F(t - 1, 2).denominator == 2 for t in s_max),
          "s_i is half-integral for even t, as the note states")
    check(all(d_from_v3(t) == d_head(t) for t in range(2, 201)),
          "HORUS's closed form (11t^2-6t+25)/24 rebuilds exactly from V3's own "
          "d_i definition with |W|<=24 and |s_i|<=(t-1)/2")
    check(all(d_prior_review(t) == d_head(t) for t in range(2, 201)),
          "it is ALGEBRAICALLY IDENTICAL to the bound the earlier review "
          "derived in #249: (11t^2-12t+31)/24 + (t-1)/4")
    check(all(d_head(t) < F(11 * t * t + 25, 24) + F(t, 4) for t in range(2, 201)),
          "and strictly tighter than the (11t^2+25)/24 + t/4 of the head the "
          "earlier review examined (5dd8251)")


def arm2():
    print("ARM 2 -- the classwise delta caps")
    for c in (0, 1, 2, 3):
        cap = CAPS[c]
        vals = [delta(t) for t in ts(c)]
        sup = max(vals)
        valid = all(v <= cap for v in vals)
        tight = sup == cap
        name = "+-1" if c == 1 else str(c)
        check(valid, f"t%6={name}: delta(t) <= {cap} holds over the class "
                     f"(sup {float(sup):.6f}, {'attained' if tight else 'approached'})")
    # the finding
    print("        FINDING:")
    offenders = [t for t in range(2, 6) if delta(t) > F(11, 24)]
    check(bool(offenders),
          f"delta(t) > 11/24 for t = {offenders}, so the 11/24 cap is NOT a "
          f"statement about all t >= 2 -- it needs t >= 5")
    check(all(t >= 5 for t in ts(0) + ts(1)),
          "it is nevertheless SAFE at HEAD: the classes t=0 and t=+-1 force "
          "t>=6 and t>=5, so no offending t occurs in them")
    print("        -> but the 11/24 bullet is the only one of the three with no "
          "t condition printed,\n           while it is the one whose condition "
          "is load-bearing. One clause fixes it.")


def arm3():
    print("ARM 3 -- K, its monotonicity, and the fifth tail")
    grid = [F(i, 2000) for i in range(1, 1400)]
    check(all(K(grid[i]) < K(grid[i + 1]) for i in range(len(grid) - 1)),
          "K is strictly increasing in delta over (0, 0.7], so bounding delta "
          "from above legitimately bounds K from above")
    # the fifth tail, rebuilt
    for d in (F(9, 20), F(11, 24), F(53, 108), F(19, 32)):
        zc = a(d)
        tail_note = zc ** 4 / (4 * (1 - zc / 2))
        tail_rebuilt = (zc * U) ** 4 / (4 * (1 - zc * U)) / U ** 4
        check(tail_note == tail_rebuilt,
              f"delta={d}: the fifth row a^4/(4(1-a/2)) is exactly "
              f"sum_(m>=4)|z|^m/m <= |z|^4/(4(1-|z|)) at |z| <= a*u, u=1/2, "
              f"in units of t^4x^4")
    for d, want in ((F(9, 20), F(2278231, 2176000)),
                    (F(11, 24), F(42826223, 40476672)),
                    (F(53, 108), F(18071357471, 16386333696)),
                    (F(19, 32), F(153148015, 121110528))):
        check(K(d) == want, f"K({d}) = {want}")


def arm4():
    print("ARM 4 -- every exact margin and every C-1 failure the note displays")
    for c, (d, C, want_lo, want_up) in TABLE.items():
        L, R = BRACKET[c]
        k24 = 24 * K(d)
        lo = -F(L) + F(1, C) + k24 / (C * C)
        name = "+-1" if c == 1 else str(c)
        check(lo == want_lo, f"t%6={name} lower endpoint margin = {want_lo}")
        check(lo < 0, f"t%6={name} lower endpoint sign is strictly negative")
        if want_up is not None:
            up = F(R) - k24 / (C * C)
            check(up == want_up, f"t%6={name} upper endpoint margin = {want_up}")
            check(up > 0, f"t%6={name} upper endpoint sign is strictly positive")
    # W = 0, only for +-1
    check(F(24) - 600 * K(F(9, 20)) / 27 == F(71849, 97920),
          "+-1 W=0 margin at t=5 with the sharp delta(5)=9/20 is 71849/97920")
    check(F(24) - 600 * K(F(11, 24)) / 27 == F(22214569, 45536256),
          "+-1 W=0 margin at t=5 with the conservative 11/24 is "
          "22214569/45536256")
    check(F(24) - 600 * K(F(9, 20)) / 26 == F(-45573, 282880),
          "at C=26 the W=0 margin at t=5 is -45573/282880, so C=26 is not "
          "certified")
    # the C-1 failures in the other three rows
    for c, C, side, want in ((0, 5, "upper", F(-663023, 42163200)),
                             (2, 3, "lower", F(32037487, 45416448)),
                             (3, 1, "lower", F(13292010143, 682763904)),
                             (3, 1, "upper", F(-7147135007, 682763904))):
        d = CAPS[c]
        L, R = BRACKET[c]
        k24 = 24 * K(d)
        got = (-F(L) + F(1, C) + k24 / (C * C)) if side == "lower" \
            else F(R) - k24 / (C * C)
        name = "+-1" if c == 1 else str(c)
        bad_sign = got >= 0 if side == "lower" else got <= 0
        check(got == want, f"t%6={name} at C={C}: {side} margin = {want}")
        check(bad_sign, f"t%6={name} at C={C}: the {side} sign test FAILS, as "
                        f"claimed")


def arm5():
    print("ARM 5 -- the +-1 class as a whole, and the direction of the C-1 test")
    k = K(F(11, 24))
    bad = [t for t in ts(1) if F(t * t - 1) - 24 * k * t * t / 27 <= 0]
    check(not bad,
          f"with the conservative K(11/24), the W=0 margin is positive for "
          f"every t>=5 in the class (checked to t<{TMAX}), so C=27 certifies "
          f"the class and not merely t=5")
    margins = [(F(t * t - 1) - 24 * k * t * t / 27) / (t * t) for t in ts(1)[:40]]
    check(all(margins[i] < margins[i + 1] for i in range(len(margins) - 1)),
          "the normalized W=0 margin increases in t, so t=5 is the binding "
          "case -- which is why checking t=5 suffices")
    check(K(F(9, 20)) < K(F(11, 24)),
          "the C-1 argument uses the SHARP delta(5)=9/20, giving the smallest K "
          "and so the most favourable margin; failing even there is the strong "
          "direction, and a fortiori it fails under the conservative K")
    check(F(24) - 600 * K(F(11, 24)) / 26 < 0,
          "confirmed: C=26 also fails under the conservative K")
    check(2 * max(C for _, C, _, _ in TABLE.values()) == 54,
          "the uniform consequence is n < 54t^2, from max{12,54,8,4}")


def main() -> int:
    print("PR #247 at HEAD 307f43bb96997aeee143d56251c4d67c06276b01")
    print("frozen V3 blob 1daaa1c45ad9023cf08e86ab5e8339b5c2ef8eaf\n")
    arm1(); arm2(); arm3(); arm4(); arm5()
    if FAILS:
        print(f"\nFALSIFIED: {len(FAILS)} check(s) failed")
        for f in FAILS:
            print(f"  - {f}")
        return 1
    print("\nRESULT=PASS -- every declared value at this head reproduces; "
          "one documentation finding in ARM 2")
    return 0


if __name__ == "__main__":
    sys.exit(main())
