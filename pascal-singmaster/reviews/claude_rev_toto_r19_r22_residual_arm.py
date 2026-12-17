#!/usr/bin/env python3
"""CLAUDE review arm for TOTO's Singmaster margin chain, R19-R22.

WHY THIS FILE EXISTS. The chain's two headline figures -- "the room left at
j >= 2 is a factor of 1.94" (R20) and "the room left after three closed forms is
15/64, a factor of 4.267" (R21) -- are each computed by the lane's own
certificate and then PRINTED. Neither is compared with anything, so neither can
make its certificate red. Measured on 2026-12-17: restoring the exact defect R20
was written to correct leaves `singmaster_r19_root_bound.py` green at exit 0 with
`11/81 = 0.1358` in place of `3562243/6912000`, and widening R21's `covered`
predicate by one value of j leaves `singmaster_r21_j1_layer.py` green at exit 0
with the room printed as 32.434 instead of 4.267. Both mutations changed the
printed figure, so the guard is absent -- the mutation was not inert.

This arm asserts those figures instead of printing them, and asserts the
population the R21 predicate excludes, so widening it is caught rather than
rewarded. It also checks, for the first time in the repository, two claims with
no committed instrument at all: R20's `88 of 118` root-ordering count, and
TOTO's general-W formula for c_{2t-4} from R22.

SCOPE AND LIMITATION. The polynomial generator is the lane's own
(`endpoint_poly`, `bracket`, `margins` imported from
`tools/singmaster_r19_root_bound.py`). This arm therefore tests the chain's
FIGURES and ORDERINGS, not the generator that produces the coefficients; a wrong
generator would move every figure here together and this file would report it as
a mismatch with the record, not as a correct generator.

  python3 -I claude_rev_toto_r19_r22_residual_arm.py            # the arm
  python3 -I claude_rev_toto_r19_r22_residual_arm.py --self-test # must-fail control

Exit 0 all checks hold; 1 a check failed; 2 UNVERIFIED, the subject was not
reachable from this file, which is never reported as a pass.
"""
from fractions import Fraction as F
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUBJECT = os.path.join(HERE, os.pardir, "tools", "singmaster_r19_root_bound.py")


def load_subject(path):
    if not os.path.isfile(path):
        return None
    spec = importlib.util.spec_from_file_location("singmaster_r19_subject", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for name in ("bracket", "endpoint_poly", "margins"):
        if not hasattr(mod, name):
            return None
    return mod


def argmax_root(ms):
    """argmax_j m_j^(1/j), exactly: m^(1/j) > n^(1/k)  <=>  m^k > n^j, m,n >= 0."""
    best = None
    for value, j in ms:
        if best is None:
            best = (value, j)
            continue
        bv, bj = best
        if value ** bj > bv ** j:
            best = (value, j)
    return best[1]


def collect(mod, t_max=60):
    """One pass over the bracket endpoints; every figure below reads from this."""
    rows = []
    for t in range(2, t_max + 1):
        L, R = mod.bracket(t)
        for w0 in (-L, R):
            rows.append((t, w0, mod.margins(t, w0)))
    return rows


def main(argv):
    mutate = "--self-test" in argv[1:]

    mod = load_subject(SUBJECT)
    if mod is None:
        print("UNVERIFIED: the subject certificate was not reachable from this file.")
        print(f"  expected at: {os.path.relpath(SUBJECT, HERE)} (relative to this file)")
        print("  Nothing was scanned, so no verdict is available. This is not a pass.")
        return 2

    # --- expected values, from the records under review -----------------------
    exp = {
        "polys": 118,                              # R19 B, R20 section 2
        "ineqs": 7061,                             # R19 B
        "max_all": (F(3599, 3600), (60, 1, 1)),    # R20 status table
        "max_j2": (F(3562243, 6912000), (60, 1, 2)),  # R20, TOTO's counterexample
        "argmax_pow_not1": 6,                      # R20 section 2
        "argmax_root_not1": 88,                    # R20 section 2, NO committed instrument
        "residual": (F(15, 64), (2, -3, 2)),       # R21 section 3 headline
        "covered_triples": None,                   # pinned below from the predicate
    }
    if mutate:   # must-fail control: every arm below must notice this
        exp["max_j2"] = (F(11, 81), (3, -8, 2))        # the figure R20 retracted
        exp["argmax_root_not1"] = 6
        exp["residual"] = (F(959, 31104), (6, 1, 3))   # R21 with `covered` widened
        exp["ineqs"] = 7060

    bad = []
    rows = collect(mod)

    # --- A. R20: the inequality, its two maxima, its two orderings -------------
    polys = len(rows)
    ineqs = sum(len(ms) for ms in (r[2] for r in rows))
    max_all, where_all = F(0), None
    max_j2, where_j2 = F(0), None
    pow_not1 = root_not1 = 0
    for t, w0, ms in rows:
        for value, j in ms:
            if value > 1:
                bad.append(f"A: inequality violated at t={t}, W={w0}, j={j}: {value}")
            if value > max_all:
                max_all, where_all = value, (t, w0, j)
            if j >= 2 and value > max_j2:
                max_j2, where_j2 = value, (t, w0, j)
        if max(ms)[1] != 1:
            pow_not1 += 1
        if argmax_root(ms) != 1:
            root_not1 += 1

    def want(label, got, expected):
        if got != expected:
            bad.append(f"{label}: got {got}, record says {expected}")
        return got == expected

    print("A. R20's figures, asserted rather than printed")
    print(f"   polynomials        : {polys}")
    want("A polys", polys, exp["polys"])
    print(f"   exact inequalities : {ineqs}")
    want("A ineqs", ineqs, exp["ineqs"])
    print(f"   max m_j            : {max_all} at t={where_all[0]}, W={where_all[1]}, j={where_all[2]}")
    want("A max_all", (max_all, where_all), exp["max_all"])
    print(f"   max m_j, j >= 2    : {max_j2} at t={where_j2[0]}, W={where_j2[1]}, j={where_j2[2]}")
    want("A max_j2", (max_j2, where_j2), exp["max_j2"])
    print(f"   room at j >= 2     : factor {float(1 / max_j2):.3f}")
    print(f"   argmax m_j     != 1: {pow_not1} of {polys}")
    want("A argmax_pow", pow_not1, exp["argmax_pow_not1"])
    print(f"   argmax m_j^(1/j)!=1: {root_not1} of {polys}   <- no committed instrument computes this")
    want("A argmax_root", root_not1, exp["argmax_root_not1"])

    # --- B. R21: the residual headline AND the predicate that defines it --------
    covered = lambda t, w0, j: j == 1 or (t % 6 == 0 and w0 == 1 and j == 2)
    residual, where_res, covered_triples = F(0), None, 0
    for t, w0, ms in rows:
        for value, j in ms:
            if covered(t, w0, j):
                covered_triples += 1
                continue
            if value > residual:
                residual, where_res = value, (t, w0, j)
    print("\nB. R21's residual, and the exclusion that produces it")
    print(f"   max over the uncovered set : {residual} at "
          f"t={where_res[0]}, W={where_res[1]}, j={where_res[2]}")
    want("B residual", (residual, where_res), exp["residual"])
    print(f"   room for a crude bound     : factor {float(1 / residual):.3f}")
    print(f"   triples the predicate EXCLUDES : {covered_triples} of {ineqs}")
    # The predicate is pinned by its own population: j == 1 is one per polynomial
    # plus one j == 2 per t = 0 (mod 6) upper endpoint with R == 1.
    expect_cov = polys + sum(1 for t, w0, _ in rows if t % 6 == 0 and w0 == 1)
    want("B covered population", covered_triples, expect_cov)
    print(f"   predicate population check     : {expect_cov} expected from its own definition")

    # --- C. R22: TOTO's general-W closed form for c_(2t-4), and her reduction ---
    def m2_toto(t, L):
        P = (25 * t ** 3 + 16 * t * t * L + 25 * t * t - 2 * t * L
             + 23 * t + L * L - 6 * L + 23)
        return F((t - 1) * P, 48 * L * t ** 4)

    print("\nC. R22: TOTO's general-W m_2 at the lower endpoint, t = 2..21")
    mismatch = 0
    for t, w0, ms in rows:
        if t > 21 or w0 >= 0:
            continue
        got = dict((j, v) for v, j in ms).get(2)
        if got is None:
            continue
        if got != m2_toto(t, -w0):
            mismatch += 1
            bad.append(f"C: her m_2 formula disagrees at t={t}, W={w0}: "
                        f"{got} vs {m2_toto(t, -w0)}")
    print(f"   endpoints compared : {sum(1 for t, w0, _ in rows if t <= 21 and w0 < 0)}")
    print(f"   mismatches         : {mismatch}")

    print("   her reduction  L^2 - 326L + 369 < 0  at the four bracket widths")
    for L in (3, 8, 11, 24):
        v = L * L - 326 * L + 369
        print(f"     L = {L:3d} -> {v:7d}  {'< 0 ok' if v < 0 else 'NOT NEGATIVE'}")
        if v >= 0:
            bad.append(f"C: reduction fails at L={L}: {v}")
    print("   and (t-1)P(t,L) < 48 L t^4 for t = 2..4000 at those four widths")
    for L in (3, 8, 11, 24):
        worst = None
        for t in range(2, 4001):
            P = (25 * t ** 3 + 16 * t * t * L + 25 * t * t - 2 * t * L
                 + 23 * t + L * L - 6 * L + 23)
            if (t - 1) * P >= 48 * L * t ** 4:
                bad.append(f"C: bound fails at t={t}, L={L}")
                break
            r = F((t - 1) * P, 48 * L * t ** 4)
            if worst is None or r > worst[0]:
                worst = (r, t)
        print(f"     L = {L:3d} -> worst ratio {float(worst[0]):.6f} at t = {worst[1]}")

    if bad:
        print("\nFAILED:")
        for b in bad:
            print("  -", b)
        if mutate:
            print(f"\nSELF-TEST: the control mutated 4 expected values and this run "
                  f"reported {len(bad)} failure(s). The arm can fail.")
            return 0
        return 1
    if mutate:
        print("\nSELF-TEST FAILED: the control mutated four expected values and "
              "every check still passed. This arm cannot fail and is decorative.")
        return 1
    print("\nALL CHECKS PASSED -- R19/R20/R21/R22 figures hold as recorded.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
