"""INDEPENDENT recomputation of the n=6 example. Shares no code with the search.
Follows Keller-Petrov Definitions 1.2 and 3.1 literally:
  - (X, L, delta): delta symmetric, delta(x,y)=0 iff x=y
  - Sp(c) = { delta(c,x) : x in X }
  - a cut (A,B) of Sp(c) with A nonempty: A a down-set, B the rest
  - ball at c for that cut = { x : delta(c,x) in A }
Counts distinct balls as SETS.
"""
from fractions import Fraction as F
from itertools import combinations, permutations

# the order found, closest first
ORDER6 = [(0,5),(2,5),(0,1),(4,5),(1,4),(2,4),(2,3),
          (0,2),(0,3),(3,4),(1,5),(0,4),(1,3),(3,5),(1,2)]
n = 6

# build the distance matrix explicitly: narrow band so the triangle inequality is free
d = {}
for r,(i,j) in enumerate(ORDER6):
    v = F(100 + r, 100)          # 1.00, 1.01, ... 1.14
    d[(i,j)] = v; d[(j,i)] = v
for i in range(n): d[(i,i)] = F(0)

print("1. the distance matrix")
for i in range(n):
    print("   ", [str(d[(i,j)]) for j in range(n)])

print("\n2. axioms, checked directly")
sym  = all(d[(i,j)] == d[(j,i)] for i in range(n) for j in range(n))
zero = all((d[(i,j)] == 0) == (i == j) for i in range(n) for j in range(n))
pos  = all(d[(i,j)] > 0 for i in range(n) for j in range(n) if i != j)
tri  = all(d[(x,z)] <= d[(x,y)] + d[(y,z)] for x,y,z in permutations(range(n),3))
distinct = len({d[(i,j)] for i,j in combinations(range(n),2)}) == n*(n-1)//2
print(f"   symmetric: {sym}")
print(f"   delta(x,y)=0 iff x=y: {zero}")
print(f"   positive off-diagonal: {pos}")
print(f"   triangle inequality on all {n*(n-1)*(n-2)} ordered triples: {tri}")
print(f"   all {n*(n-1)//2} pairwise distances distinct: {distinct}")

print("\n3. balls, built from Definition 3.1")
allballs = {}
for c in range(n):
    Sp = sorted({d[(c,x)] for x in range(n)})      # includes 0
    print(f"   centre {c}: |Sp(c)| = {len(Sp)}")
    for cutpos in range(1, len(Sp)+1):             # A nonempty down-set
        A = set(Sp[:cutpos])
        ball = frozenset(x for x in range(n) if d[(c,x)] in A)
        allballs.setdefault(ball, []).append((c, cutpos))

print(f"\n4. RESULT: {len(allballs)} distinct balls")
for b in sorted(allballs, key=lambda s: (len(s), sorted(s))):
    print(f"   {sorted(b)}   from centres {[c for c,_ in allballs[b]]}")

print(f"\nKeller-Petrov Conjecture 6.1 says the maximum for n=6 is 29.")
print(f"This explicit ordinal space has {len(allballs)}.")
print("REFUTES_AT_N6" if len(allballs) > 29 else "consistent with the conjecture")

# The exit code must agree with the line above it. Flagged on 2026-12-17 by this
# repository's own check_probes_can_fail against this lane: four scripts here
# printed their verdict and exited 0 whatever it said, so a reader or a job that
# looked only at the exit code learned nothing, and a broken construction would
# have read as green. Same defect class this lane's own audits were written for.
raise SystemExit(0 if len(allballs) > 29 else 1)
