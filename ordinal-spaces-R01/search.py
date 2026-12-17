"""Is my model too permissive?  The paper restricts to ordinal spaces with a SEMIMETRIC
realization.  I assumed any strict order of the pairs is realizable.  Test that directly:
build an explicit realization from the found order and check the metric axioms, including
the triangle inequality (the strongest reading of 'semimetric')."""
import random, itertools
from fractions import Fraction as F

def balls(order, n):
    out = set()
    for c in range(n):
        oth = sorted((x for x in range(n) if x != c), key=lambda x: order[(min(c,x),max(c,x))])
        m = 1 << c; out.add(m)
        for x in oth:
            m |= 1 << x; out.add(m)
    return out

def pairs_of(n): return [(i,j) for i in range(n) for j in range(i+1,n)]

def anneal(n, iters, seed):
    rng = random.Random(seed); ps = pairs_of(n)
    perm = list(range(len(ps))); rng.shuffle(perm)
    order = {p: perm[i] for i,p in enumerate(ps)}
    cur = len(balls(order,n)); best = cur; bo = dict(order)
    for _ in range(iters):
        a,b = rng.randrange(len(ps)), rng.randrange(len(ps))
        if a==b: continue
        pa,pb = ps[a], ps[b]
        order[pa],order[pb] = order[pb],order[pa]
        new = len(balls(order,n))
        if new >= cur or rng.random() < 0.02:
            cur = new
            if cur > best: best, bo = cur, dict(order)
        else:
            order[pa],order[pb] = order[pb],order[pa]
    return best, bo

def realize(order, n):
    """all distances in a narrow band: d = 1 + rank*eps.  Then max < 2*min, so the
    triangle inequality is automatic.  Returns the distance matrix as exact rationals."""
    N = len(order); eps = F(1, 10*N)
    d = [[F(0)]*n for _ in range(n)]
    for (i,j), r in order.items():
        v = 1 + r*eps
        d[i][j] = d[j][i] = v
    return d

def check_axioms(d, n, order):
    prob = []
    for i in range(n):
        if d[i][i] != 0: prob.append("d(x,x)!=0")
    for i in range(n):
        for j in range(n):
            if i!=j and d[i][j] <= 0: prob.append("non-positive off-diagonal")
            if d[i][j] != d[j][i]: prob.append("not symmetric")
    # order respected
    for (a,b),(c,e) in itertools.combinations(order, 2):
        if (order[(a,b)] < order[(c,e)]) != (d[a][b] < d[c][e]):
            prob.append("order not respected"); break
    # triangle inequality
    tri = 0
    for x,y,z in itertools.permutations(range(n), 3):
        if d[x][z] > d[x][y] + d[y][z]:
            tri += 1
    if tri: prob.append(f"{tri} triangle violations")
    return prob

for n, claimed in ((6, 29), (7, 40)):
    best, bo = 0, None
    for s in range(10):
        b, o = anneal(n, 150000, 500+s)
        if b > best: best, bo = b, o
    d = realize(bo, n)
    prob = check_axioms(d, n, bo)
    print(f"n={n}:  conjecture says {claimed},  search found {best}")
    print(f"   realization checks: {'ALL AXIOMS HOLD (incl. triangle inequality)' if not prob else prob}")
    srt = sorted(bo, key=lambda p: bo[p])
    print(f"   distance order (closest first): {srt}")
    bs = sorted(balls(bo,n), key=lambda m: (bin(m).count('1'), m))
    print(f"   distinct balls: {len(bs)}")
    print(f"   as point sets: {[sorted(i for i in range(n) if m>>i & 1) for m in bs]}")
    print()
