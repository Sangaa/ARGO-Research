"""Independent re-derivation of ARGO-Research#264's ordinal-ball claim.

From the README's PROSE only:
  Sp(c) = other points ordered by distance from c, closest first;
  a BALL centred at c is an initial segment {c} + (first k of Sp(c)), k=0..n-1;
  the number of balls of X is the number of DISTINCT such sets.
Shares no code with search.py / verify_n6_counterexample.py.  python3 -I.
"""
from fractions import Fraction
from itertools import permutations, combinations
import sys

FAIL = []
def check(name, got, want):
    ok = (got == want)
    print(("[ OK ] " if ok else "[FAIL] ") + name + f"  got={got!r} expected={want!r}", flush=True)
    if not ok: FAIL.append(name)
    return ok

# ---- fast core: a pair order -> set of ball bitmasks -------------------------
def balls_masks(n, rank):
    """rank[(i,j)] with i<j = position in the closest-first order."""
    out = set()
    for c in range(n):
        others = sorted((x for x in range(n) if x != c),
                        key=lambda x: rank[(min(c,x), max(c,x))])
        m = 1 << c
        out.add(m)
        for x in others:
            m |= 1 << x
            out.add(m)
    return out

def rank_from_order(order):
    return {(min(p), max(p)): r for r, p in enumerate(order)}

# ---------------------------------------------------------------- 1. the witness
WITNESS = [(0,5),(2,5),(0,1),(4,5),(1,4),(2,4),(2,3),(0,2),
           (0,3),(3,4),(1,5),(0,4),(1,3),(3,5),(1,2)]

check("W1 witness order lists all 15 pairs of a 6-set exactly once",
      sorted((min(p),max(p)) for p in WITNESS) == sorted(combinations(range(6),2)), True)

# axioms on the README's own realization d = 1 + r/100 (exact rationals)
dw = {(min(p),max(p)): Fraction(1)+Fraction(r,100) for r,p in enumerate(WITNESS)}
vals = list(dw.values())
check("W2a all 15 distances distinct and positive",
      len(set(vals)) == 15 and all(v > 0 for v in vals), True)
viol = sum(1 for x,y,z in permutations(range(6),3)
           if dw[(min(x,y),max(x,y))] > dw[(min(x,z),max(x,z))] + dw[(min(z,y),max(z,y))])
check("W2b triangle inequality holds on all 120 ordered triples (violations)", viol, 0)

rw = rank_from_order(WITNESS)
bw = balls_masks(6, rw)
check("W3 witness ball count is 30, where Conjecture 6.1 asserts the maximum is 29",
      len(bw), 30)
check("W4 ball-instances before dedup = n*n = 36, so coincidences = 6", 36 - len(bw), 6)

whole = (1 << 6) - 1
check("W5 the whole space is a ball (reached from every centre, -5)", whole in bw, True)
def nearest(n, rank, c):
    return min((x for x in range(n) if x != c), key=lambda x: rank[(min(c,x),max(c,x))])
mn = [frozenset((c, nearest(6, rw, c))) for c in range(6)]
mnp = sorted([sorted(p) for p in {p for p in mn if mn.count(p) == 2}])
check("W6 exactly one mutually-nearest pair, and it is {0,5}", mnp, [[0,5]])
check("W7 coincidences accounted for: 5 (whole space) + 1 (that pair) = 6", 5 + len(mnp), 6)

# ------------------------------------------------- 2. exhaustive controls n=2..5
CONJ = {2:3, 3:6, 4:12, 5:19}
TRIV = {n: n*n-(n-1) for n in (2,3,4,5,6)}
check("C0 trivial upper bound n^2-(n-1) reproduces the record's column",
      [TRIV[n] for n in (2,3,4,5,6)], [3,7,13,21,31])

exh = {}
for n in (2,3,4,5):
    pairs = list(combinations(range(n),2))
    best = 0; cnt = 0
    for order in permutations(pairs):
        cnt += 1
        k = len(balls_masks(n, rank_from_order(order)))
        if k > best: best = k
    exh[n] = best
    print(f"       n={n}: {cnt} orders enumerated exhaustively, max balls = {best}", flush=True)
for n in (2,3,4,5):
    check(f"C{n} exhaustive max at n={n} equals the conjecture's A263511 value", exh[n], CONJ[n])

# ------------------------------------------- 3. must-fail arms (C108/C111/C121)
def balls_no_singleton(n, rank):
    out = set()
    for c in range(n):
        others = sorted((x for x in range(n) if x != c),
                        key=lambda x: rank[(min(c,x),max(c,x))])
        m = 1 << c
        for x in others:
            m |= 1 << x
            out.add(m)
    return out
agree = sum(1 for order in permutations(list(combinations(range(3),2)))
            if len(balls_no_singleton(3, rank_from_order(order))) == CONJ[3])
check("M1 must-fail: a model dropping the singleton {c} agrees with A263511 at n=3 in 0 orders",
      agree, 0)

lowered = [i for i in range(14)
           if len(balls_masks(6, rank_from_order(
               WITNESS[:i] + [WITNESS[i+1], WITNESS[i]] + WITNESS[i+2:]))) < 30]
check("M2 must-fail: at least one adjacent swap of the witness drops it below 30",
      len(lowered) > 0, True)
print(f"       (adjacent swaps that lower the count: {len(lowered)} of 14 -> {lowered})", flush=True)

fabr = WITNESS[:-1] + [(0,5)]
check("M3 must-fail control: a duplicated pair fails the cover test W1 uses",
      sorted((min(p),max(p)) for p in fabr) == sorted(combinations(range(6),2)), False)

# ---------------------------------- 4. is 30 reachable at all, independently found?
# random search of my own, sharing no seed or code with search.py
import random
random.seed(20261211)
pairs6 = list(combinations(range(6),2))
hits = 0; tries = 200000; first = None
for t in range(tries):
    o = pairs6[:]; random.shuffle(o)
    if len(balls_masks(6, rank_from_order(o))) == 30:
        hits += 1
        if first is None: first = o[:]
check("S1 an independent random search also reaches 30 at n=6", hits > 0, True)
print(f"       30-ball orders found: {hits} of {tries} random orders ({100.0*hits/tries:.2f}%)", flush=True)
mx = 0
for t in range(tries):
    o = pairs6[:]; random.shuffle(o)
    mx = max(mx, len(balls_masks(6, rank_from_order(o))))
check("S2 and no random order exceeded 30 (consistent with 31 being unreachable)", mx, 30)

print(flush=True)
if FAIL:
    print("FAILED CHECKS:", FAIL); sys.exit(1)
print("ALL CHECKS OK")
