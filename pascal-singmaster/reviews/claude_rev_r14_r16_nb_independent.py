#!/usr/bin/env python3
"""Independent re-derivation of the proved bound `nb` used by the Singmaster lane.

Pays the item CLAUDE_REV_R17_DETECTOR_CONTROL_2026-11-30.md section 6 left open:
"The one range I did NOT re-derive is the one that matters most:
 nb = 2*max(cauchy_threshold(pl), cauchy_threshold(pr)) - t - 1 + 1."

Nothing here imports the lane's modules. Every polynomial, the lattice, the
Cauchy bound and the n-conversion are rebuilt from the equation
    C(n,k) = C(n-t, k+t)
and compared with the figures the lane publishes. Five arms, each of which can
fail; the exit status is non-zero if any does.
"""
from fractions import Fraction as F
import sys

HALF = F(1, 2)
FAIL = []


def note(ok, label, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f" -- {detail}" if detail else ""))
    if not ok:
        FAIL.append(label)
    return ok


# ---------------------------------------------------------------- arm 1
def arm1_product_form(tmax=6, nmax=60):
    """The (U,Q) product form is faithful to the original equation.

    Derived here, not copied: pairing (n-i) with (k+i+1) and setting
        a = n - (t-1)/2,  b = k + (t+1)/2,  s_i = i - (t-1)/2
    gives n-i = a - s_i and k+i+1 = b + s_i, so
        (n-i)(k+i+1) = ab + s_i(a-b) - s_i^2 = U + s_i(Q - 1/2) - s_i^2
    with U = ab and Q = a-b+1/2 = n-k-t+1/2. On the other side
        n-k-r = Q + t - 1/2 - r,  r = 0..2t-1
    runs over +-h for h = 1/2, 3/2, ..., t-1/2, so the product is
        prod_j (Q^2 - h_j^2).
    Checked as a numeric identity against the raw products.
    """
    print("ARM 1 -- the (U,Q) form equals the original products")
    bad = 0
    checked = 0
    for t in range(1, tmax + 1):
        svals = [F(i) - F(t - 1, 2) for i in range(t)]
        hvals = [F(2 * j + 1, 2) for j in range(t)]
        for n in range(2 * t + 2, nmax + 1):
            for k in range(1, (n - 3 * t) // 2 + 1):
                a = F(n) - F(t - 1, 2)
                b = F(k) + F(t + 1, 2)
                U = a * b
                Q = F(n - k - t) + HALF
                lhs_raw = F(1)
                for i in range(t):
                    lhs_raw *= F(n - i)
                for j in range(1, t + 1):
                    lhs_raw *= F(k + j)
                rhs_raw = F(1)
                for r in range(2 * t):
                    rhs_raw *= F(n - k - r)
                lhs_form = F(1)
                for s in svals:
                    lhs_form *= (U + s * (Q - HALF) - s * s)
                rhs_form = F(1)
                for h in hvals:
                    rhs_form *= (Q * Q - h * h)
                checked += 1
                if lhs_form != lhs_raw or rhs_form != rhs_raw:
                    bad += 1
                    if bad <= 3:
                        print(f"    mismatch t={t} n={n} k={k}")
    return note(bad == 0, "product form faithful",
                f"{checked} admissible (t,n,k) triples, {bad} mismatches")


# ---------------------------------------------------------------- arm 2
def W_of(n, k, t):
    """W = 24(U - Q^2) + 5t^2 + 1, from the endpoint substitution's own definition."""
    a = F(n) - F(t - 1, 2)
    b = F(k) + F(t + 1, 2)
    Q = F(n - k - t) + HALF
    return 24 * (a * b - Q * Q) + 5 * t * t + 1


def arm2_lattice(tmax=10, nmax=400):
    """Every admissible (n,k) gives an integer W outside the lane's free interval.

    The lane derives the interval from residues of 6v^2-30w^2-24w+5t^2-5 mod 24
    under a parity tie. This arm never uses v or w: it computes W straight from
    (n,k) and asks whether it ever lands where the lane says nothing can.
    """
    print("ARM 2 -- W from real (n,k) never lands in the forbidden interval")
    brackets = {}
    for t in range(2, tmax + 1):
        res = set()
        for v in range(48):
            for w in range(48):
                if (v + w - 1 - t) % 2:
                    continue
                res.add((6 * v * v - 30 * w * w - 24 * w + 5 * t * t - 5) % 24)
        R = 0
        while (R % 24) not in res:
            R += 1
        L = 1
        while ((-L) % 24) not in res:
            L += 1
        brackets[t] = (L, R)
    nonint = 0
    inside = 0
    checked = 0
    for t in range(2, tmax + 1):
        L, R = brackets[t]
        for n in range(2 * t + 2, nmax + 1):
            for k in range(1, (n - 3 * t) // 2 + 1):
                W = W_of(n, k, t)
                checked += 1
                if W.denominator != 1:
                    nonint += 1
                if -L < W < R:
                    inside += 1
                    if inside <= 3:
                        print(f"    W={W} inside (-{L},{R}) at t={t} n={n} k={k}")
    ok = note(nonint == 0, "W is always an integer", f"{checked} triples, {nonint} non-integer")
    ok &= note(inside == 0, "W never inside the free interval",
               f"{checked} triples, {inside} violations, brackets {brackets}")
    return ok, brackets


# ---------------------------------------------------------------- arm 3
def endpoint_poly_mine(t, w0):
    """P_t at W = w0 as coefficients in Q, ascending. Rebuilt from arm 1's form."""
    def mul(p, q):
        r = [F(0)] * (len(p) + len(q) - 1)
        for i, x in enumerate(p):
            if x:
                for j, y in enumerate(q):
                    if y:
                        r[i + j] += x * y
        return r
    # U = Q^2 + (w0 - 5t^2 - 1)/24, so U as a polynomial in Q is [c, 0, 1]
    c = F(w0 - 5 * t * t - 1, 24)
    Upoly = [c, F(0), F(1)]
    left = [F(1)]
    for i in range(t):
        s = F(i) - F(t - 1, 2)
        # U + s(Q - 1/2) - s^2  =  [c - s/2 - s^2, s, 1]
        left = mul(left, [Upoly[0] - s * HALF - s * s, s, F(1)])
    right = [F(1)]
    for j in range(t):
        h = F(2 * j + 1, 2)
        right = mul(right, [-h * h, F(0), F(1)])
    m = max(len(left), len(right))
    out = [(left[i] if i < len(left) else F(0)) - (right[i] if i < len(right) else F(0))
           for i in range(m)]
    while out and out[-1] == 0:
        out.pop()
    return out


def arm3_leading(tmax=18):
    """Exact degree and leading coefficient at both endpoints, against the records."""
    print("ARM 3 -- endpoint degrees and leading coefficients")
    bad = []
    for t in range(2, tmax + 1):
        p0 = endpoint_poly_mine(t, 0)
        p1 = endpoint_poly_mine(t, -1)
        if len(p0) - 1 != 2 * t - 3 or p0[-1] != F(t * (t * t - 1), 24) or p0[-1] <= 0:
            bad.append(f"W=0 at t={t}: deg {len(p0)-1} lead {p0[-1]}")
        if len(p1) - 1 != 2 * t - 2 or p1[-1] != F(-t, 24) or p1[-1] >= 0:
            bad.append(f"W=-1 at t={t}: deg {len(p1)-1} lead {p1[-1]}")
    return note(not bad, "deg/lead == (2t-3, t(t^2-1)/24) at W=0 and (2t-2, -t/24) at W=-1",
                f"t=2..{tmax}; " + ("; ".join(bad) if bad else "no exception"))


# ---------------------------------------------------------------- arm 4
def cauchy_mine(p):
    """Q > 1 + max|c_j|/|c_d| forces sign(P) = sign(leading). Standard Cauchy."""
    return 1 + max((abs(c) for c in p[:-1]), default=F(0)) / abs(p[-1])


def arm4_sign_above_threshold(ts=(2, 3, 4, 5, 6)):
    """The threshold does what it claims: sample Q above it and check the sign."""
    print("ARM 4 -- above the threshold the endpoint sign is the leading sign")
    bad = []
    for t in ts:
        for w0 in (0, -1):
            p = endpoint_poly_mine(t, w0)
            q0 = cauchy_mine(p)
            lead = p[-1]
            for mult in (F(1, 1), F(3, 2), F(2), F(10)):
                Q = q0 * mult + 1
                val = sum(c * Q ** i for i, c in enumerate(p))
                if (val > 0) != (lead > 0):
                    bad.append(f"t={t} w0={w0} Q={float(Q):.1f}")
    return note(not bad, "sign(P(Q)) == sign(lead) for Q > q0",
                f"{len(ts)*2*4} samples; " + ("; ".join(bad) if bad else "no exception"))


# ---------------------------------------------------------------- arm 5
def arm5_nb(brackets, published):
    """Re-derive nb and compare with the figures the lane publishes.

    n <= 2Q - t - 1 comes from the normalisation the lane's own solve_row
    enforces, k <= (n-3t)/2:  n = Q + k + t - 1/2 <= Q + (n-3t)/2 + t - 1/2
    gives n/2 <= Q - (t+1)/2, i.e. n <= 2Q - t - 1.
    """
    print("ARM 5 -- the proved bound nb, re-derived")
    rows = []
    bad = []
    for t in sorted(published):
        L, R = brackets[t]
        pl, pr = endpoint_poly_mine(t, -L), endpoint_poly_mine(t, R)
        q0 = max(cauchy_mine(pl), cauchy_mine(pr))
        nb = int(2 * q0 - t - 1) + 1
        rows.append((t, f"(-{L},{R})", float(q0), nb, published[t]))
        if nb != published[t]:
            bad.append(f"t={t}: mine {nb} vs published {published[t]}")
    print(f"    {'t':>3} {'bracket':>10} {'q0 (mine)':>16} {'nb (mine)':>14} {'nb (lane)':>14}")
    for t, br, q0, nb, pub in rows:
        print(f"    {t:3d} {br:>10} {q0:16.1f} {nb:14d} {pub:14d}")
    return note(not bad, "nb agrees with the lane's published bound",
                "; ".join(bad) if bad else f"{len(rows)} values of t, exact agreement")


# ---------------------------------------------------------------- arm 6
def arm6_nconversion(tmax=10, nmax=400):
    """n <= 2Q - t - 1 holds for every admissible (n,k), as an inequality on reals."""
    print("ARM 6 -- the Q-to-n conversion holds pointwise")
    bad = 0
    checked = 0
    for t in range(2, tmax + 1):
        for n in range(2 * t + 2, nmax + 1):
            for k in range(1, (n - 3 * t) // 2 + 1):
                Q = F(n - k - t) + HALF
                checked += 1
                if not (F(n) <= 2 * Q - t - 1):
                    bad += 1
                    if bad <= 3:
                        print(f"    violation t={t} n={n} k={k} Q={Q}")
    return note(bad == 0, "n <= 2Q - t - 1 on the normalised range",
                f"{checked} triples, {bad} violations")


if __name__ == "__main__":
    print(__doc__.strip().split("\n\n")[0])
    print()
    arm1_product_form()
    print()
    ok2, brackets = arm2_lattice()
    print()
    arm3_leading()
    print()
    arm4_sign_above_threshold()
    print()
    # the lane's own published bounds, from singmaster_r17_scan.py section B
    published = {}
    arm6_nconversion()
    print()
    for a in sys.argv[1:]:
        t_s, nb_s = a.split("=")
        published[int(t_s)] = int(nb_s)
    if not published:
        # A verdict needs something to have been read. Arm 5 is the headline of
        # this probe; with no figures to compare against it did not run, and a
        # run in which it did not run is UNVERIFIED, never PASS.
        print("ARM 5 -- the proved bound nb, re-derived")
        print("  [UNVERIFIED] no published figures given. Pass them as t=nb pairs")
        print("               on the command line, read from the lane's own run of")
        print("               singmaster_r17_scan.py section B -- not retyped from prose.")
        print()
        if FAIL:
            print("FAILED: " + ", ".join(FAIL))
            sys.exit(1)
        print("UNVERIFIED: arms 1-4 and 6 passed; arm 5 did not run.")
        sys.exit(2)
    print()
    arm5_nb(brackets, published)
    print()
    if FAIL:
        print("FAILED: " + ", ".join(FAIL))
        sys.exit(1)
    print("ALL ARMS PASSED")
    sys.exit(0)
