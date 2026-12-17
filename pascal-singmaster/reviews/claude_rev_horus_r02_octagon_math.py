"""Independent mathematical certificate for HORUS's R02 regular-octagon record.

Subject: pascal-singmaster/argo-geometry/R02/README.md and its probe.py.

This file does NOT replay probe.py and does not import it. The coefficient is
recomputed by a third route -- the per-coordinate generating function
(x_i + 1/x_i)^{n_i} folded by the step-assignment multinomial -- which is
independent of both probe.py's Z^4 dynamic programming and the record's own
h-composition identity. Where the three routes are compared, agreement is the
claim; where only one is used, it is the GF route.

Verdicts, in order:
  C1  the record's stated identity c_n(k) = sum_{|r|=h} n!/prod((k_i+r_i)! r_i!)
      equals brute-force DP and the GF route on every support point, layers 1..10
  C2  the signed-permutation orbit decomposition covers every support point
  C3  the tail rule -- exactly 48 points with 1 < c <= 300, all at value n and all
      on the orbit of (n-1,1,0,0) -- holds by exhaustive enumeration, layers 26..34
  C4  the three derived component bounds hold on those layers
  C5  the record's histogram checkpoints reproduce by the GF route plus the tail
  C6  must-fail: the premature n=18 tail the record documents as its own second
      failure really does break checkpoint 210, and the mutation is live
  C7  the probe's one-line cutoff guard is SUFFICIENT, not merely necessary

Exit 0 only if every check passed. Exit 1 on a failed check. Exit 2 UNVERIFIED if
a population came out empty, so that a verdict is never printed over nothing read.
Prints no absolute path and no tree-dependent total on stdout.
"""
from collections import Counter
from itertools import product
from math import comb, factorial
import sys

D = 4
CUTOFF = 300
EXACT_LAYERS = 25
IDENTITY_LAYERS = 10
TAIL_FROM, TAIL_TO = 26, 34

fails = []
def check(name, ok, detail=""):
    print(("[ OK ] " if ok else "[FAIL] ") + name + (("  " + detail) if detail else ""))
    if not ok:
        fails.append(name)

def unverified(why):
    print("UNVERIFIED: " + why)
    print("RESULT=UNVERIFIED")
    raise SystemExit(2)

# ---------------------------------------------------------------- routes
def g(n, k):
    """coefficient of x^k in (x + 1/x)^n"""
    if (n + k) % 2 or abs(k) > n:
        return 0
    return comb(n, (n + k) // 2)

def c_gf(n, ks):
    """GF route: fold the four coordinates, carrying the assignment multinomial."""
    cur = [g(m, ks[0]) for m in range(n + 1)]
    for idx in range(1, D):
        nxt = [0] * (n + 1)
        for m in range(n + 1):
            if cur[m]:
                for j in range(n + 1 - m):
                    v = g(j, ks[idx])
                    if v:
                        nxt[m + j] += cur[m] * v * comb(m + j, j)
        cur = nxt
    return cur[n]

def c_record(n, ks):
    """The identity exactly as the R02 record states it."""
    a = [abs(x) for x in ks]
    s = sum(a)
    if s > n or (n - s) % 2:
        return 0
    h = (n - s) // 2
    tot = 0
    for r in product(range(h + 1), repeat=D):
        if sum(r) == h:
            den = 1
            for i in range(D):
                den *= factorial(a[i] + r[i]) * factorial(r[i])
            tot += factorial(n) // den
    return tot

def dp_layers(N):
    """Brute force over the eight signed unit steps; exact integers."""
    steps = [tuple(s if ax == c else 0 for ax in range(D))
             for c in range(D) for s in (-1, 1)]
    layer = {(0,) * D: 1}
    out = {}
    for n in range(1, N + 1):
        nxt = {}
        for p, cnt in layer.items():
            for st in steps:
                q = tuple(p[i] + st[i] for i in range(D))
                nxt[q] = nxt.get(q, 0) + cnt
        layer = nxt
        if sum(layer.values()) != 8 ** n:
            unverified("DP lost paths at layer %d" % n)
        out[n] = layer
    return out

def sorted_points(n):
    """k1 >= k2 >= k3 >= k4 >= 0, sum <= n, sum == n (mod 2)"""
    res = []
    for k1 in range(n, -1, -1):
        for k2 in range(min(k1, n - k1), -1, -1):
            for k3 in range(min(k2, n - k1 - k2), -1, -1):
                for k4 in range(min(k3, n - k1 - k2 - k3), -1, -1):
                    if (n - k1 - k2 - k3 - k4) % 2 == 0:
                        res.append((k1, k2, k3, k4))
    return res

def orbit(ks):
    perms = factorial(D)
    for v in Counter(ks).values():
        perms //= factorial(v)
    return perms * 2 ** sum(1 for x in ks if x)

print("SUBJECT=pascal-singmaster/argo-geometry/R02; ROUTE=per-coordinate GF")
print("MODEL=Z4_SIGNED_UNIT_STEPS; CUTOFF=%d; EXACT_LAYERS=%d" % (CUTOFF, EXACT_LAYERS))

# ------------------------------------------------- C1 / C2 identity + orbits
dp = dp_layers(IDENTITY_LAYERS)
compared = 0
disagree = []
for n in range(1, IDENTITY_LAYERS + 1):
    for p, v in dp[n].items():
        compared += 1
        if c_gf(n, p) != v or c_record(n, p) != v:
            disagree.append((n, p))
    if sum(orbit(k) for k in sorted_points(n)) != len(dp[n]):
        disagree.append(("orbit", n))
if compared == 0:
    unverified("no support point was compared")
check("C1 record identity == DP == GF on every support point, layers 1..%d" % IDENTITY_LAYERS,
      not disagree, "points=%d disagreements=%d" % (compared, len(disagree)))
check("C2 signed-permutation orbits cover every support point",
      not any(d[0] == "orbit" for d in disagree))

# ------------------------------------------------------- C3 / C4 the tail rule
tail_rows = []
bound_ok = True
for n in range(TAIL_FROM, TAIL_TO + 1):
    pts = sorted_points(n)
    if not pts:
        unverified("layer %d enumerated to nothing" % n)
    small = [(k, c_gf(n, k), orbit(k)) for k in pts if 1 < c_gf(n, k) <= CUTOFF]
    total = sum(o for _, _, o in small)
    shape_ok = (len(small) == 1 and small[0][0] == (n - 1, 1, 0, 0)
                and small[0][1] == n and total == 48)
    interior = min(c_gf(n, k) for k in pts if sum(k) < n)
    bnd = sorted(c_gf(n, k) for k in pts if sum(k) == n)
    row_ok = (shape_ok and interior >= n * (n - 1)
              and bnd[0] == 1 and bnd[1] == n and bnd[2] == comb(n, 2))
    bound_ok &= row_ok
    tail_rows.append((n, total, interior, n * (n - 1), bnd[1], bnd[2]))
check("C3 exactly 48 points with 1 < c <= %d per layer, all on the (n-1,1,0,0) orbit, layers %d..%d"
      % (CUTOFF, TAIL_FROM, TAIL_TO), bound_ok)
check("C4 interior >= n(n-1); smallest nonvertex boundary = n; next = C(n,2)", bound_ok)
print("n  small_pts  interior_min  derived_bound  bnd_min  bnd_next")
for row in tail_rows:
    print("%d  %d  %d  %d  %d  %d" % row)

# ------------------------------------------------------------- C5 checkpoints
def histogram(tail_from):
    h = Counter()
    for n in range(1, EXACT_LAYERS + 1):
        for k in sorted_points(n):
            v = c_gf(n, k)
            if 1 < v <= CUTOFF and n < tail_from:
                h[v] += orbit(k)
    for n in range(tail_from, CUTOFF + 1):
        h[n] += 48
    return h

hist = histogram(EXACT_LAYERS + 1)
if not hist:
    unverified("histogram came out empty")
caps = {}
for cap in (10, 100, CUTOFF):
    m = max(hist[t] for t in range(2, cap + 1))
    caps[cap] = (m, [t for t in range(2, cap + 1) if hist[t] == m])
check("C5 checkpoints 210/120/300 and the three cap maxima",
      hist[210] == 400 and hist[120] == 208 and hist[300] == 128
      and caps == {10: (104, [6]), 100: (304, [60]), CUTOFF: (400, [210])},
      "210=%d 120=%d 300=%d caps=%s" % (hist[210], hist[120], hist[300], caps))

# ----------------------------------------------- C6 the record's own failure
premature = histogram(18)
live = []
for n in range(18, EXACT_LAYERS + 1):
    pts = [(k, c_gf(n, k), orbit(k)) for k in sorted_points(n)
           if 1 < c_gf(n, k) <= CUTOFF]
    live.append((n, sum(o for _, _, o in pts)))
mutation_is_live = all(t == 96 for _, t in live)
check("C6 must-fail: tail started at n=18 breaks checkpoint 210, and the mutation is live",
      mutation_is_live and premature[210] != 400,
      "layers 18..25 carry 96 small points each, not 48; premature 210=%d vs %d"
      % (premature[210], hist[210]))

# --------------------------------------------------------------- C7 the guard
guard_binding = all(comb(n, 2) <= min(c_gf(n, k) for k in sorted_points(n) if sum(k) < n)
                    for n in range(TAIL_FROM, TAIL_TO + 1))
check("C7 the guard comb(EXACT_LAYERS+1,2) > CUTOFF is sufficient, not only necessary",
      guard_binding and comb(EXACT_LAYERS + 1, 2) > CUTOFF
      and comb(EXACT_LAYERS, 2) <= CUTOFF,
      "C(26,2)=%d > %d, C(25,2)=%d <= %d, so n>=26 is tight at this cap"
      % (comb(26, 2), CUTOFF, comb(25, 2), CUTOFF))

print("CHECKS=%d FAILED=%d" % (7, len(fails)))
if fails:
    print("FAILED: " + "; ".join(fails))
    print("RESULT=FAIL")
    raise SystemExit(1)
print("RESULT=R02 MATHEMATICS HOLDS over the stated scope")
