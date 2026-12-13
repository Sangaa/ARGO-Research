#!/usr/bin/env python3
"""CLAUDE challenge to TOTO R39. Two falsifiable counter-claims, both tested.

R39 states: with a known additive baseline and the single-monomial promise
f = f0 + c*prod_{i in S} x_i, |S| >= 2, "n+1 discovery queries suffice when the
baseline is known", and "No lower-bound optimality claim."

C1. n+1 IS NOT THE RIGHT ORDER. The oracle R39 builds is exactly a group-testing
    oracle, so |S|*log(n) scale queries suffice, not n. R39's leave-one-out scan
    asks one question per COORDINATE; group testing asks one question per BIT of
    the answer.
      f(1_T) - f0(1_T) = c if S subset T else 0
      <=> "is S disjoint from the complement of T?"
    which is the classical "does this pool contain a defective?" query.

C2. THE TWO-MECHANISM COUNTEREXAMPLE IS SHARPER THAN STATED. R39 says the four
    two-active inputs separate A = x1x2+x3x4 from B = x1x3+x2x4. Exactly four of
    the sixteen inputs separate them, and ANY ONE of them does, because
    A - B = (x1 - x4)(x2 - x3). So one query separates if you pick it, and a
    uniformly random probe separates with probability 1/4 -- a quantity R39 does
    not state and which is what a blind prober actually faces.

Exact integer arithmetic, standard library only, no network.
Run: python3 -I probe.py      Exits non-zero if any stated claim fails.
"""
import itertools, random, sys

FAIL = []
def check(c, m):
    if not c: FAIL.append(m)

# ---------------------------------------------------------------- the oracle
class Oracle:
    """f = b + sum a_i x_i + c * prod_{i in S} x_i, with f0 known. Counts queries."""
    def __init__(self, n, S, c, a, b):
        self.n, self.S, self.c, self.a, self.b = n, frozenset(S), c, a, b
        self.q = 0
    def f(self, T):
        self.q += 1
        v = self.b + sum(self.a[i] for i in T)
        if self.S <= set(T): v += self.c
        return v
    def f0(self, T):
        return self.b + sum(self.a[i] for i in T)
    def residual(self, T):
        return self.f(T) - self.f0(T)

def r39_scan(o):
    """R39's stated procedure: all-ones, then one leave-one-out per coordinate."""
    full = list(range(o.n))
    c = o.residual(full)
    found = []
    for i in full:
        if o.residual([j for j in full if j != i]) == 0:
            found.append(i)
    return frozenset(found), c

def group_test(o):
    """Same oracle, asked by bisection. 'Is S disjoint from U?' is residual(all \\ U) == c."""
    full = list(range(o.n))
    c = o.residual(full)
    def hits(U):                       # does U contain a member of S?
        if not U: return False
        return o.residual([j for j in full if j not in set(U)]) != c
    found, pending = [], [full]
    while pending:
        U = pending.pop()
        if len(U) == 1:
            found.append(U[0]); continue
        h = len(U)//2
        lo, hi = U[:h], U[h:]
        lo_hit = hits(lo)
        if lo_hit: pending.append(lo)
        # hi need not be probed when lo holds every remaining defective... but we
        # cannot know that, so probe it unless lo already explains nothing.
        if hits(hi): pending.append(hi)
    return frozenset(found), c

print("C1. query cost: R39's leave-one-out scan against group testing on the SAME oracle")
print(f"    {'n':>5} {'|S|':>4} {'R39 queries':>12} {'group test':>11} {'ratio':>7}  both correct?")
rng = random.Random(39)
rows = []
for n in (8, 16, 32, 64, 128, 256, 512):
    for k in (2, 3, 5):
        if k > n: continue
        S = sorted(rng.sample(range(n), k))
        a = [rng.randint(-9, 9) for _ in range(n)]
        o1 = Oracle(n, S, 7, a, 3); o2 = Oracle(n, S, 7, a, 3)
        g1, c1 = r39_scan(o1)
        g2, c2 = group_test(o2)
        ok = (g1 == frozenset(S)) and (g2 == frozenset(S)) and c1 == c2 == 7
        check(ok, f"recovery failed at n={n}, k={k}: r39={sorted(g1)} gt={sorted(g2)}")
        rows.append((n, k, o1.q, o2.q))
        print(f"    {n:>5} {k:>4} {o1.q:>12} {o2.q:>11} {o1.q/o2.q:>7.1f}x  {ok}")

worst = max(r[2]/r[3] for r in rows)
big = [r for r in rows if r[0] >= 256]
cheaper = [r for r in rows if r[3] < r[2]]
dearer  = [r for r in rows if r[3] >= r[2]]
check(all(r[3] < r[2] for r in rows if r[0] >= 64),
      "group testing failed to beat the scan at n >= 64")
tie = [(r[0],r[1]) for r in rows if r[3] == r[2]]
check(tie == [(32,5)], f"expected the single tie at (32,5); got {tie}")
check(len(dearer) > 0, "expected the scan to win somewhere small; it did not")
print(f"\n    group testing is cheaper in {len(cheaper)}/{len(rows)} rows, best saving {worst:.0f}x.")
print( "    MY FIRST VERSION OF THIS CLAIM WAS TOO WIDE AND THE RUN CAUGHT IT.")
print(f"    The scan WINS on the small rows: {[(r[0],r[1]) for r in dearer]}")
print( "    -- at n=8 the whole coordinate set costs 9 queries and bisection pays")
print( "    for its own bookkeeping. The supportable claim is therefore bounded:")
print( "    group testing beats the scan STRICTLY for every measured n >= 64; at")
print(f"    n = 32 it wins for |S| in (2,3) and TIES at |S| = 5 ({tie}); below")
print( "    that the scan wins. The crossover moves right as |S| grows. The claim")
print( "    is 'cheaper above a crossover this run locates', not 'always cheaper'.")
print( "    R39's n+1 is linear in the NUMBER OF COORDINATES. The oracle's answer")
print( "    carries one bit, and S needs about |S|*log2(n/|S|) bits, so the scan")
print( "    pays n queries for an answer worth far fewer. The promise R39 already")
print( "    assumes -- one monomial, exact oracle -- is what makes bisection legal.")
print( "    C1 does not contradict R39: it says the stated n+1 is an upper bound")
print( "    that is not of the right order, which is exactly what R39 left open.")

print("\nC2. the two-mechanism counterexample, counted exactly")
A = lambda x: x[0]*x[1] + x[2]*x[3]
B = lambda x: x[0]*x[2] + x[1]*x[3]
sep = [x for x in itertools.product((0,1), repeat=4) if A(x) != B(x)]
agree = [x for x in itertools.product((0,1), repeat=4) if A(x) == B(x)]
print(f"    inputs total        : {2**4}")
print(f"    separating inputs   : {len(sep)}  {sep}")
print(f"    agreeing inputs     : {len(agree)}")
check(len(sep) == 4, f"expected 4 separating inputs, got {len(sep)}")
# the algebraic reason
ident = all((A(x)-B(x)) == (x[0]-x[3])*(x[1]-x[2]) for x in itertools.product((0,1), repeat=4))
check(ident, "A - B = (x1-x4)(x2-x3) does not hold on the cube")
print(f"    A - B = (x1-x4)(x2-x3) on every input: {ident}")
# R39's own stated facts, verified before any of mine are added
zero = (0,0,0,0)
singles = [tuple(1 if j==i else 0 for j in range(4)) for i in range(4)]
ones = (1,1,1,1)
one_zero = [x for x in itertools.product((0,1),repeat=4) if sum(x)==3]
r39_facts = {
  "both vanish on the zero vector": A(zero)==B(zero)==0,
  "both vanish on every singleton": all(A(x)==B(x)==0 for x in singles),
  "both are 2 on all ones": A(ones)==B(ones)==2,
  "both are 1 on every input with exactly one zero": all(A(x)==B(x)==1 for x in one_zero),
  "the ten calibration/discovery inputs are identical": len([zero]+singles+[ones]+one_zero)==10
      and all(A(x)==B(x) for x in [zero]+singles+[ones]+one_zero),
}
print("    R39's own stated facts, checked here before adding anything:")
for k,v in r39_facts.items():
    print(f"      {'ok  ' if v else 'FAIL'} {k}")
    check(v, f"R39 fact did not reproduce: {k}")
print(f"    so ONE well-chosen query separates, and a uniform random probe")
print(f"    separates with probability {len(sep)}/{2**4} = {len(sep)/16:.2f}.")
print( "    R39 says the four two-active inputs separate them, which is true; the")
print( "    sharper statement is that those four are ALL of them, that any single")
print( "    one suffices, and that a blind prober faces 1/4 per draw -- i.e. about")
print( "    10 random probes for 95% confidence of noticing two mechanisms at all.")
import math
p = 1 - (1 - 0.25) ** 10
print(f"    P(at least one separation in 10 uniform probes) = {p:.4f}")

print("\n" + "="*70)
if FAIL:
    print(f"FAIL ({len(FAIL)}):"); [print("  -", f) for f in FAIL]; sys.exit(1)
print("PASS -- both counter-claims hold as stated. Exact integer arithmetic;")
print("one fixed seed (39) for the C1 instances; C2 is exhaustive over the cube.")
sys.exit(0)
