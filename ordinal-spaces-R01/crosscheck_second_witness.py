"""Verify the blind agent's two configurations with MY checker, not its own.
Definitions re-implemented here from Keller-Petrov 1.2/3.1, no shared code."""
from fractions import Fraction as F
from itertools import permutations, combinations

def count_balls(order_list, n):
    rank = {}
    for r,(i,j) in enumerate(order_list):
        rank[(min(i,j),max(i,j))] = r+1
    assert len(rank) == n*(n-1)//2, f"expected {n*(n-1)//2} pairs, got {len(rank)}"
    d = {}
    for (i,j),r in rank.items():
        v = F(20*n + r, 20*n)          # narrow band -> metric
        d[(i,j)] = d[(j,i)] = v
    for i in range(n): d[(i,i)] = F(0)
    balls = {}
    for c in range(n):
        Sp = sorted({d[(c,x)] for x in range(n)})
        for cut in range(1, len(Sp)+1):
            A = set(Sp[:cut])
            b = frozenset(x for x in range(n) if d[(c,x)] in A)
            balls.setdefault(b, []).append(c)
    return d, balls

def axioms(d, n):
    out = []
    if not all(d[(i,j)] == d[(j,i)] for i in range(n) for j in range(n)): out.append("asymmetric")
    if not all((d[(i,j)] == 0) == (i == j) for i in range(n) for j in range(n)): out.append("zero off diagonal")
    if not all(d[(i,j)] > 0 for i in range(n) for j in range(n) if i != j): out.append("non-positive")
    if len({d[(i,j)] for i,j in combinations(range(n),2)}) != n*(n-1)//2: out.append("ties")
    bad = sum(1 for x,y,z in permutations(range(n),3) if d[(x,z)] > d[(x,y)] + d[(y,z)])
    if bad: out.append(f"{bad} triangle violations")
    return out

AG6 = [(0,1),(0,2),(0,3),(0,4),(1,5),(1,3),(2,5),(1,2),(2,4),(3,4),(3,5),(2,3),(4,5),(0,5),(1,4)]
AG7 = [(0,6),(0,5),(3,5),(0,1),(3,6),(4,6),(1,4),(2,6),(0,2),(2,5),(2,4),(1,2),(5,6),(1,5),(3,4),(1,3),(0,4),(0,3),(4,5),(2,3),(1,6)]

recount_ok = True
axioms_ok = True
for n, order, claimed in ((6, AG6, 30), (7, AG7, 41)):
    d, balls = count_balls(order, n)
    prob = axioms(d, n)
    print(f"n={n}: the blind agent claims {claimed} balls")
    print(f"   my recount: {len(balls)}   -> {'MATCH' if len(balls)==claimed else 'MISMATCH'}")
    print(f"   axioms incl. triangle inequality: {'all hold' if not prob else prob}")
    recount_ok = recount_ok and len(balls) == claimed
    axioms_ok = axioms_ok and not prob
    dup = {b:cs for b,cs in balls.items() if len(cs) > 1}
    print(f"   coincidences: " + "; ".join(f"{sorted(b)} from centres {cs}" for b,cs in dup.items()))
    print()

print("=== the agent's closed form, checked against the conjecture's own values ===")
def M(n): return 3 if n==2 else (6 if n==3 else (n*n-n if n%2==0 else n*n-n-1))
conj = {2:3,3:6,4:12,5:19,6:29,7:40,8:54}
print(f"{'n':>2} {'A263511 (conjecture)':>22} {'proved formula':>16} {'agree?':>8}")
for n in range(2,9):
    print(f"{n:>2} {conj[n]:>22} {M(n):>16} {'yes' if conj[n]==M(n) else 'NO':>8}")

# Exit on what this script CHECKS: that each recount matches the agent's claim
# and the axioms hold. The table above disagreeing with the conjecture from n=6
# is the finding this lane exists for, so it is deliberately not a failure here.
raise SystemExit(0 if recount_ok and axioms_ok else 1)
