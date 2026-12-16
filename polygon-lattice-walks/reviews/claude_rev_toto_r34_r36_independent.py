#!/usr/bin/env python3
"""CLAUDE independent certificate for TOTO R34, R35 and R36 (polygon-lattice-walks).

Re-derives each round's headline by a route the round's own probe does not use, and
checks the figures the records state but their probes never assert.

Subject resolution: the three round directories are resolved relative to this file's
GRANDPARENT (reviews/ -> polygon-lattice-walks/ -> R34|R35|R36), with an optional
explicit override as argv[1]. A subject that is missing, unreadable or unparseable is
UNVERIFIED (exit 2), never a pass: a verdict needs something to have been read.

Exit 0 all checks passed / 1 at least one [FAIL] / 2 UNVERIFIED (nothing was read).
"""
import sys, os
from pathlib import Path
from fractions import Fraction as F
from itertools import product, combinations
from math import comb

FAILS = []
OKS = []

def check(name, cond, detail=""):
    (OKS if cond else FAILS).append(name)
    print(("[ok]   " if cond else "[FAIL] ") + name + (("  | " + detail) if detail else ""))
    return cond

def unverified(msg):
    print("UNVERIFIED: " + msg)
    sys.exit(2)

# ---------------------------------------------------------------- subjects
def resolve_root(argv):
    if len(argv) > 1:
        return Path(argv[1]).resolve()
    return Path(__file__).resolve().parent.parent

def load_subjects(root):
    need = {}
    for r in ("R34", "R35", "R36"):
        d = root / r
        py, log = d / "probe.py", d / "probe.log"
        if not py.is_file() or not log.is_file():
            unverified(f"{r}: expected {py} and {log} under root {root}; "
                       "pass the lane directory as argv[1]")
        try:
            need[r] = (py.read_text(encoding="utf-8"), log.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, OSError) as e:
            unverified(f"{r}: subject unreadable ({e.__class__.__name__}: {e})")
        if not need[r][0].strip():
            unverified(f"{r}: probe.py is empty; an empty subject cannot be reviewed")
    return need

# ---------------------------------------------------------------- R34
def r34_optimal_by_threshold(p, s, f, c, L):
    """Independent route: per-branch posterior threshold, not policy enumeration."""
    total = 0
    for pe, pn in ((p * s, (1 - p) * f), (p * (1 - s), (1 - p) * (1 - f))):
        mass = pe + pn                      # P(this signal branch)
        prepare_cost = c * mass
        wait_cost = L * pe
        total += min(prepare_cost, wait_cost)
    return total

def r34_posteriors(p, s, f):
    """Branch posteriors, as an injectable route so the arms can perturb them."""
    pos_den = p * s + (1 - p) * f
    neg_den = p * (1 - s) + (1 - p) * (1 - f)
    return (p * s / pos_den if pos_den else None,
            p * (1 - s) / neg_den if neg_den else None,
            pos_den)


def r34(subj):
    # C1: independent grid (denominator 7, disjoint from the round's /10 grid)
    g = [F(i, 7) for i in range(8)]
    n = 0
    worst = None
    for p, s, f, c in product(g, repeat=4):
        L = F(1)
        e = (p * s, p * (1 - s)); nn = ((1 - p) * f, (1 - p) * (1 - f))
        enum = min(sum(c * (e[i] + nn[i]) if a[i] else L * e[i] for i in range(2))
                   for a in product((0, 1), repeat=2))
        thr = r34_optimal_by_threshold(p, s, f, c, L)
        if enum != thr:
            worst = (p, s, f, c, enum, thr); break
        if not (thr <= min(c, p * L)):
            worst = ("bound", p, s, f, c, thr); break
        n += 1
    check("R34/C1 threshold route == policy enumeration, and <= no-signal bound, "
          f"over {n} independent cases (denominator 7)", worst is None, str(worst or ""))

    # C2: the figures the record states in prose but the probe never asserts
    p, s, f, c, L = F(1, 5), F(4, 5), F(1, 5), F(2), F(10)
    post_pos, post_neg, prep_prob = r34_posteriors(p, s, f)
    check("R34/C2 negative posterior == 1/17 (stated in record, unasserted in probe)",
          post_neg == F(1, 17), f"got {post_neg}")
    check("R34/C2 preparation probability == 8/25 (stated, unasserted)",
          prep_prob == F(8, 25), f"got {prep_prob}")
    check("R34/C2 positive posterior == 1/2 and conditional miss == 1/5",
          post_pos == F(1, 2) and (1 - s) == F(1, 5), f"{post_pos}, {1-s}")
    check("R34/C2 example optimum == 26/25 by the threshold route",
          r34_optimal_by_threshold(p, s, f, c, L) == F(26, 25),
          str(r34_optimal_by_threshold(p, s, f, c, L)))

    # C3: five copies, by explicit likelihood ratio rather than the probe's expression
    lr_one = (s / f)
    odds = (p / (1 - p)) * lr_one
    check("R34/C3 one copy posterior 1/2 via odds form", odds / (1 + odds) == F(1, 2))
    odds5 = (p / (1 - p)) * lr_one ** 5
    check("R34/C3 five-copy false-independence posterior == 256/257 via odds form",
          odds5 / (1 + odds5) == F(256, 257), str(odds5 / (1 + odds5)))

    # C4: robust arm -- the probe guards it with 0<p<1 and 0<s<1; p<1 is not needed
    e = (F(1) * F(4, 5), F(1) * F(1, 5))   # p == 1, s == 4/5
    robust = [a for a in product((0, 1), repeat=2) if all(a[i] or not e[i] for i in range(2))]
    check("R34/C4 robust set is still exactly {(1,1)} at p == 1, where the probe's "
          "own guard declines to test it", robust == [(1, 1)], str(robust))

# ---------------------------------------------------------------- R35
def r35(subj):
    # C5: the identity the record writes as an equation and the probe never checks.
    bad = []
    pairs = 0
    for N in range(1, 40):
        for d in range(1, N + 1):
            for m in range(0, N + 1):
                left = F(comb(N - d, m), comb(N, m))          # record's first form
                right = F(comb(N - m, d), comb(N, d)) if N - m >= d else F(0)
                if left != right:
                    bad.append((N, d, m, left, right))
                pairs += 1
    check(f"R35/C5 C(N-d,m)/C(N,m) == C(N-m,d)/C(N,d) over {pairs} triples -- the two "
          "forms the record equates, of which the probe implements only the second",
          not bad, f"{len(bad)} mismatches, first {bad[0] if bad else None}")

    # C6: budget table re-derived from the LEFT form only
    table = {1: 950, 5: 450, 10: 258, 20: 138, 50: 57, 100: 29}
    alpha = F(1, 20)
    off = []
    for d, claimed in table.items():
        miss = lambda m: F(comb(1000 - d, m), comb(1000, m))
        m = next(k for k in range(1001) if miss(k) <= alpha)
        if m != claimed or not (miss(m) <= alpha < miss(m - 1)):
            off.append((d, claimed, m))
    check("R35/C6 all six N=1000 budgets re-derived from C(N-d,m)/C(N,m) with "
          "minimality, independent of the probe's form", not off, str(off))

    # C7: two-way exchangeability on a range the probe does not cover (N=9,10)
    mism = 0; seen = 0
    for N in (9, 10):
        U = set(range(N))
        for d in (1, 2, N - 1):
            bad_sets = [set(x) for x in combinations(U, d)]
            for m in (0, 1, 2, N // 2, N):
                audits = [set(x) for x in combinations(U, m)]
                p = F(comb(N - m, d), comb(N, d)) if N - m >= d else F(0)
                for S in audits:
                    if F(sum(not (S & B) for B in bad_sets), len(bad_sets)) != p:
                        mism += 1
                    seen += 1
    check(f"R35/C7 fixed-audit average == closed form on N=9,10 ({seen} subsets), "
          "outside the probe's N<=8 sweep", mism == 0, f"{mism} mismatches")

# ---------------------------------------------------------------- R36
def r36_gaps(T, m):
    return tuple((i + 1) * T // m - i * T // m for i in range(m))

def r36_delay_closed(g, s):
    """The round's own closed form, transcribed for comparison."""
    m = len(g); T = sum(g); r = 1 - s
    first = F(sum(x * (x - 1) for x in g), 2)
    extra = sum(r ** j * sum(g[i] * g[(i + j) % m] for i in range(m))
                for j in range(1, m + 1)) / (1 - r ** m)
    return (first + extra) / T

def r36_delay_linear(g, s):
    """Independent route 1: exact Gaussian elimination on the cyclic renewal system
    E_i = r*(g_{i+1} + E_{i+1}), then average w + E_i over onset phases.
    No geometric-series identity is used anywhere in this function."""
    m = len(g); T = sum(g); r = F(1) - s
    # Build A E = b with A[i][i]=1, A[i][(i+1)%m]=-r, b[i]=r*g[(i+1)%m]
    A = [[F(0)] * m for _ in range(m)]
    b = [F(0)] * m
    for i in range(m):
        A[i][i] += F(1)
        A[i][(i + 1) % m] -= r
        b[i] = r * g[(i + 1) % m]
    # exact Gaussian elimination with partial pivoting on nonzero
    for col in range(m):
        piv = next((rr for rr in range(col, m) if A[rr][col] != 0), None)
        if piv is None:
            raise ZeroDivisionError("singular renewal system")
        A[col], A[piv] = A[piv], A[col]; b[col], b[piv] = b[piv], b[col]
        inv = F(1) / A[col][col]
        A[col] = [x * inv for x in A[col]]; b[col] = b[col] * inv
        for rr in range(m):
            if rr != col and A[rr][col] != 0:
                fac = A[rr][col]
                A[rr] = [x - fac * y for x, y in zip(A[rr], A[col])]
                b[rr] = b[rr] - fac * b[col]
    E = b
    # average over onset phases: gap g_i contributes waits 0..g_i-1 before audit i
    total = F(0)
    for i in range(m):
        for w in range(g[i]):
            total += F(w) + E[i]
    return total / T

def r36_delay_bracket(g, s, J=400):
    """Independent route 2: truncated direct sum with an exact remainder bracket."""
    m = len(g); T = sum(g); r = F(1) - s
    lo = F(0); hi = F(0)
    for i in range(m):
        head = sum(r ** j * g[(i + j) % m] for j in range(1, J + 1))
        tail_max = (r ** (J + 1)) * max(g) / (1 - r) if r != 0 else F(0)
        for w in range(g[i]):
            lo += F(w) + head
            hi += F(w) + head + tail_max
    return lo / T, hi / T

def r36(subj):
    # C8: the headline check -- is the round's closed form the actual mean delay?
    diffs = []; cases = 0
    for T in range(1, 13):
        for m in range(1, T + 1):
            g = r36_gaps(T, m)
            for s in (F(1), F(3, 4), F(1, 2), F(1, 5), F(1, 3)):
                a = r36_delay_closed(g, s)
                bq = r36_delay_linear(g, s)
                if a != bq:
                    diffs.append((T, m, s, a, bq))
                cases += 1
    check(f"R36/C8 closed form == exact cyclic renewal system solved by Gaussian "
          f"elimination, {cases} (T,m,s) cases -- the round's probe never checks its "
          "delay formula against the process it models", not diffs,
          f"{len(diffs)} mismatches, first {diffs[0] if diffs else None}")

    # C8b: third route, truncation bracket, on the record's own headline example
    out = []
    for s in (F(1), F(3, 4), F(1, 2), F(1, 5)):
        for g in ((6,) * 5, (1, 1, 1, 1, 26)):
            lo, hi = r36_delay_bracket(g, s)
            val = r36_delay_closed(g, s)
            if not (lo <= val <= hi):
                out.append((s, g, lo, val, hi))
    check("R36/C8b closed form lies inside an exact truncated-sum bracket for the "
          "T=30,m=5 balanced and clustered schedules", not out, str(out))

    # C9: the record's published table, by the independent linear route
    want = {(F(1), 0): F(5, 2), (F(1), 1): F(65, 6),
            (F(3, 4), 0): F(9, 2), (F(3, 4), 1): F(7819, 682),
            (F(1, 2), 0): F(17, 2), (F(1, 2), 1): F(827, 62),
            (F(1, 5), 0): F(53, 2), (F(1, 5), 1): F(119003, 4202)}
    bad = []
    for (s, which), v in want.items():
        g = (6,) * 5 if which == 0 else (1, 1, 1, 1, 26)
        if r36_delay_linear(g, s) != v:
            bad.append((s, which, v, r36_delay_linear(g, s)))
    check("R36/C9 all eight published T=30 figures reproduce on the renewal route",
          not bad, str(bad))

    # C10: lower bound and its stated equality condition, on T=13..16 (outside the sweep)
    bad = []; seen = 0
    for T in range(13, 17):
        for m in range(1, T + 1):
            g = r36_gaps(T, m)
            for s in (F(1), F(1, 2), F(1, 5)):
                opt = r36_delay_linear(g, s)
                bound = F(T, m) * (2 - s) / (2 * s) - F(1, 2)
                if not (opt >= bound) or ((opt == bound) != (T % m == 0)):
                    bad.append((T, m, s, opt, bound))
                seen += 1
    check(f"R36/C10 D >= (T/m)(2-s)/(2s) - 1/2 with equality exactly when m | T, "
          f"{seen} cases on T=13..16 beyond the round's T<=12 sweep", not bad, str(bad))

    # C11: optimality of the mechanical schedule on T=13,14 (beyond the sweep)
    bad = []; cmps = 0
    for T in (13, 14):
        for m in range(1, T + 1):
            g = r36_gaps(T, m); 
            for s in (F(1), F(1, 2)):
                opt = r36_delay_closed(g, s)
                for cuts in combinations(range(1, T), m - 1):
                    h = tuple(b - a for a, b in zip((0, *cuts), (*cuts, T)))
                    if r36_delay_closed(h, s) < opt:
                        bad.append((T, m, s, h))
                    cmps += 1
    check(f"R36/C11 mechanical schedule still minimal over all {cmps} compositions at "
          "T=13,14", not bad, str(bad[:3]))

# ---------------------------------------------------------------- main
def main():
    root = resolve_root(sys.argv)
    print(f"subject root: {root}")
    subj = load_subjects(root)
    print(f"subjects read: {', '.join(sorted(subj))} "
          f"({sum(len(v[0]) for v in subj.values())} bytes of probe source)\n")
    r34(subj); print(); r35(subj); print(); r36(subj)
    print(f"\n{len(OKS)} ok / {len(FAILS)} FAIL")
    if FAILS:
        print("FAILED: " + "; ".join(FAILS))
        sys.exit(1)
    sys.exit(0)

if __name__ == "__main__":
    main()
