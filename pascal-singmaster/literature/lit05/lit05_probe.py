#!/usr/bin/env python3
"""LIT_05 probe: all-lattice window scan of the equal-step curve E_t (see FREEZE.md).

E_t: prod_{i<2t}(n-k-i) = prod_{i<t}(n-i) * prod_{j=1..t}(k+j),  t >= 2.
For |n| <= R_t (default 200 t^2) every integer k is covered: the tail lemma in
FREEZE.md shows no solution has |k| >= 4|n| + 8t.

Exit codes: 0 NO_CONFLICT, 1 FAIL (control/recall/lemma/crash), 3 CONFLICT.
Usage: python3 -I lit05_probe.py [--tmax T] [--plant] [--bound C] [--drop-filter] [--controls]
SEAT_ID=THOTH, EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle c1654 (self-claimed).
"""
import argparse
import random
import sys

import numpy as np

PRIMES = (2147483629, 2147483587, 2147483579)


def g_exact(t, n, k):
    lhs = 1
    for i in range(2 * t):
        lhs *= n - k - i
    rhs = 1
    for i in range(t):
        rhs *= n - i
    for j in range(1, t + 1):
        rhs *= k + j
    return lhs, rhs


def M2(t, n, k):
    """2*M(n,k), an integer: max{|2n-(t-1)|, |2k+(t+1)|}."""
    return max(abs(2 * n - (t - 1)), abs(2 * k + (t + 1)))


def zero_factor_solutions(t, R):
    """Independent enumeration: points with LHS = 0 and RHS = 0."""
    sols = set()
    for n in range(-R, R + 1):
        rhs_zero_n = 0 <= n <= t - 1
        for d in range(2 * t):          # LHS zero iff n-k = d
            k = n - d
            if rhs_zero_n or (-t <= k <= -1):
                sols.add((n, k))
    return sols


def scan(t, R, shift=None, drop_filter=False):
    """Return the set of (n,k) with g(n,k) - shift == 0 and |n| <= R, all k."""
    found = set()
    shift_mod = [0, 0, 0] if shift is None else [shift % p for p in PRIMES]
    for n in range(-R, R + 1):
        K = 4 * abs(n) + 8 * t
        k = np.arange(-K, K + 1, dtype=np.int64)
        mask = np.ones(k.shape, dtype=bool)
        for pi, p in enumerate(PRIMES):
            lhs = np.ones(k.shape, dtype=np.int64)
            for i in range(2 * t):
                lhs = (lhs * ((n - k - i) % p)) % p
            c = 1
            for i in range(t):
                c = (c * ((n - i) % p)) % p
            rhs = np.full(k.shape, c, dtype=np.int64)
            for j in range(1, t + 1):
                rhs = (rhs * ((k + j) % p)) % p
            mask &= ((lhs - rhs - shift_mod[pi]) % p) == 0
        cand = [] if drop_filter else k[mask].tolist()
        for kk in cand:
            lhs, rhs = g_exact(t, n, int(kk))
            if lhs - rhs - (0 if shift is None else shift) == 0:
                found.add((n, int(kk)))
    return found


def tail_lemma_check(t, R, trials=2000, seed=12345):
    rnd = random.Random(seed)
    for _ in range(trials):
        n = rnd.randint(-R, R)
        K = 4 * abs(n) + 8 * t
        k = rnd.choice((1, -1)) * rnd.randint(K, 10 * K)
        lhs, rhs = g_exact(t, n, k)
        if not abs(lhs) > abs(rhs):
            return False, (n, k)
    return True, None


def run(tmax, plant=False, bound=100.0, drop_filter=False, rscale=200, out=print):
    verdict_conflict = False
    for t in range(2, tmax + 1):
        R = rscale * t * t
        shift = None
        planted = None
        if plant:
            planted = (-(150 * t * t), -(150 * t * t) // 3)   # M ~ 150 t^2, inside window
            lhs, rhs = g_exact(t, *planted)
            shift = lhs - rhs
        ok, bad = tail_lemma_check(t, R)
        if not ok:
            out(f"t={t} TAIL_LEMMA_VIOLATION at {bad}")
            return 1
        sols = scan(t, R, shift=shift, drop_filter=drop_filter)
        if shift is None:
            zf = zero_factor_solutions(t, R)
            missing = zf - sols
            if missing:
                out(f"t={t} RECALL_FAIL: {len(missing)} zero-factor solutions not found")
                return 1
        else:
            if planted not in sols:
                out(f"t={t} RECALL_FAIL: planted point {planted} not found")
                return 1
            zf = set()
        nontriv = sorted(s for s in sols if s not in zf)
        cstar2 = max(M2(t, n, k) for n, k in sols)
        cstar = cstar2 / 2 / (t * t)
        v3 = [s for s in sols if s[1] >= 1 and s[0] >= 2 * s[1] + 3 * t]
        cor = [s for s in sols if 1 <= s[1] <= s[0] - 2 * t]
        viol = sorted(s for s in sols if M2(t, *s) >= 2 * bound * t * t)
        out(f"t={t} R={R} solutions={len(sols)} zero_factor={len(zf)} nonzero_factor={len(nontriv)} "
            f"c*={cstar:.6f} (max 2M={cstar2}) in_V3_range={len(v3)} in_corollary_range={len(cor)} "
            f"violations_of_M<{bound}t^2={len(viol)}")
        if nontriv:
            out(f"t={t} nonzero_factor_solutions={nontriv}")
        if viol:
            out(f"t={t} CONFLICT_POINTS={viol[:10]}")
            verdict_conflict = True
    return 3 if verdict_conflict else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tmax", type=int, default=4)
    ap.add_argument("--rscale", type=int, default=200)
    ap.add_argument("--plant", action="store_true")
    ap.add_argument("--bound", type=float, default=100.0)
    ap.add_argument("--drop-filter", action="store_true")
    ap.add_argument("--controls", action="store_true",
                    help="run C1-C3 at t<=2 and require each to fire")
    a = ap.parse_args()
    if a.controls:
        res = {}
        try:
            res["C1_plant"] = run(2, plant=True, out=lambda s: print("  [C1]", s))
            base_lines = []
            run(2, out=base_lines.append)
            c2 = float(base_lines[0].split("c*=")[1].split()[0])
            res["C2_bound_below_cstar"] = run(2, bound=c2 * 0.999, out=lambda s: print("  [C2]", s))
            res["C3_drop_filter"] = run(2, drop_filter=True, out=lambda s: print("  [C3]", s))
        except Exception as e:          # a crash is FAIL, never "fired"
            print(f"CONTROLS FAIL: exception {type(e).__name__}: {e}")
            return 1
        want = {"C1_plant": 3, "C2_bound_below_cstar": 3, "C3_drop_filter": 1}
        allok = True
        for key, w in want.items():
            fired = res[key] == w
            allok &= fired
            print(f"{key}: rc={res[key]} expected={w} {'FIRED' if fired else 'DID_NOT_FIRE'}")
        print("CONTROLS", "PASS" if allok else "FAIL")
        return 0 if allok else 1
    rc = run(a.tmax, plant=a.plant, bound=a.bound, drop_filter=a.drop_filter, rscale=a.rscale)
    print({0: "VERDICT NO_CONFLICT", 1: "VERDICT FAIL", 3: "VERDICT CONFLICT"}[rc])
    return rc


if __name__ == "__main__":
    sys.exit(main())
