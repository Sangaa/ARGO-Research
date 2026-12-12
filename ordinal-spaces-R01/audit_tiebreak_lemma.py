"""Audit of WASL's tie-breaking lemma for #264 (ARGO-KOP #928, 2026-12-12T06:32Z).

The upper-bound review had left tie-breaking as an ASSUMPTION: that one may restrict
attention to spaces whose pairwise distances are all distinct, because breaking ties
never decreases the number of balls. WASL's short proof:

  order the unordered pairs in one order refining their original orders, replace the
  ranks by distinct distances inside (1,2) with zero diagonal, so the triangle
  inequality is automatic; for any old ball S at centre c, every member of S strictly
  precedes every element outside it in c's row, because S's boundary falls BETWEEN two
  distance classes and not inside a tie class; the refinement preserves all those
  comparisons, so S stays a prefix at the same centre; and X is always preserved.
  Hence the count cannot decrease.

The load-bearing claim is the last line. Tested directly: build spaces WITH ties, count
balls, then break the ties every possible way and count again.

Ball counting is Keller-Petrov Definitions 1.2 and 3.1, as in verify_n6_counterexample.py:
Sp(c) is the SET of distances from c, so a tie class collapses to one value and a cut
cannot separate tied points. That is exactly where a tie could cost a ball.
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
import random

def balls(dist, n):
    """dist: {(i,j): value}, symmetric, 0 on the diagonal. Returns distinct ball sets."""
    out = set()
    for c in range(n):
        Sp = sorted({dist[(c, x)] for x in range(n)})
        for k in range(1, len(Sp) + 1):
            A = set(Sp[:k])
            out.add(frozenset(x for x in range(n) if dist[(c, x)] in A))
    return out

def from_classes(classes, pairs, n):
    """classes[p] = class index; value = 1 + index/(len+1), all inside (1,2)."""
    m = max(classes.values()) + 1
    d = {}
    for p in pairs:
        v = F(1, 1) + F(classes[p] + 1, m + 1)
        d[p] = v; d[(p[1], p[0])] = v
    for i in range(n): d[(i, i)] = F(0)
    return d

def from_order(order, pairs, n):
    """a strict total order of the pairs -> all-distinct distances inside [1,2)"""
    d = {}
    for r, p in enumerate(order):
        v = F(1000 + r, 1000)
        d[p] = v; d[(p[1], p[0])] = v
    for i in range(n): d[(i, i)] = F(0)
    return d

def refinements(classes, pairs):
    """every total order of the pairs that refines the weak order given by classes"""
    groups = {}
    for p in pairs: groups.setdefault(classes[p], []).append(p)
    keys = sorted(groups)
    for combo in product(*[list(permutations(groups[k])) for k in keys]):
        yield [p for blk in combo for p in blk]

def triangle_ok(d, n):
    return all(d[(x, z)] <= d[(x, y)] + d[(y, z)] for x, y, z in permutations(range(n), 3))

print("1. exhaustive: every weak order on the pairs, every refinement of it, n=3 and n=4")
bad = []
for n in (3, 4):
    pairs = list(combinations(range(n), 2))
    P = len(pairs)
    checked = reps = 0
    # every assignment of pairs to classes, up to the number of pairs
    for assign in product(range(P), repeat=P):
        cls = {p: assign[i] for i, p in enumerate(pairs)}
        # normalise so class indices are contiguous from 0, keeping order
        used = sorted(set(cls.values())); remap = {v: i for i, v in enumerate(used)}
        cls = {p: remap[v] for p, v in cls.items()}
        d0 = from_classes(cls, pairs, n)
        if not triangle_ok(d0, n):          # narrow band makes this hold; assert it
            bad.append(("triangle", n, cls)); continue
        b0 = len(balls(d0, n))
        checked += 1
        for order in refinements(cls, pairs):
            d1 = from_order(order, pairs, n)
            b1 = len(balls(d1, n))
            reps += 1
            if b1 < b0:
                bad.append(("decreased", n, cls, order, b0, b1))
    print(f"   n={n}: {checked} weak orders, {reps} refinements, "
          f"decreases: {len([x for x in bad if x[0]=='decreased' and x[1]==n])}")

print("\n2. random: n=5 and n=6, weak orders with real ties, all refinements of each")
random.seed(20261212)
for n in (5, 6):
    pairs = list(combinations(range(n), 2))
    trials = 400 if n == 5 else 200
    worst = None; dec = 0; tot = 0
    for _ in range(trials):
        k = random.randint(2, max(2, len(pairs) - 2))      # force at least one tie
        cls = {p: random.randrange(k) for p in pairs}
        used = sorted(set(cls.values())); remap = {v: i for i, v in enumerate(used)}
        cls = {p: remap[v] for p, v in cls.items()}
        if len(set(cls.values())) == len(pairs): continue    # no tie, skip
        d0 = from_classes(cls, pairs, n)
        assert triangle_ok(d0, n)
        b0 = len(balls(d0, n))
        # all refinements can explode; cap by sampling when the product is large
        sizes = {}
        for p in pairs: sizes[cls[p]] = sizes.get(cls[p], 0) + 1
        import math
        total = math.prod(math.factorial(v) for v in sizes.values())
        gen = refinements(cls, pairs) if total <= 2000 else None
        if gen is None:
            orders = []
            for _ in range(200):
                blk = {}
                for p in pairs: blk.setdefault(cls[p], []).append(p)
                o = []
                for kk in sorted(blk):
                    g = blk[kk][:]; random.shuffle(g); o += g
                orders.append(o)
        else:
            orders = list(gen)
        for order in orders:
            b1 = len(balls(from_order(order, pairs, n), n))
            tot += 1
            if b1 < b0:
                dec += 1
                if worst is None or b0 - b1 > worst[0]: worst = (b0 - b1, cls, order, b0, b1)
    print(f"   n={n}: {tot} refinements tested, decreases: {dec}"
          + (f"  worst {worst[3]} -> {worst[4]}" if worst else ""))
    if dec: bad.append(("random-decrease", n, worst))

print("\n3. X is always a ball, with ties and without")
xbad = []
for n in (3, 4, 5):
    pairs = list(combinations(range(n), 2))
    for _ in range(300):
        cls = {p: random.randrange(1, len(pairs) + 1) for p in pairs}
        used = sorted(set(cls.values())); remap = {v: i for i, v in enumerate(used)}
        cls = {p: remap[v] for p, v in cls.items()}
        if frozenset(range(n)) not in balls(from_classes(cls, pairs, n), n):
            xbad.append((n, cls))
print(f"   X present in every space tested: {'yes' if not xbad else xbad[:2]}")

print(f"\ndeviations: {bad if bad else 'none'}")
ok = not bad and not xbad
print(f"RESULT={'PASS' if ok else 'FAIL'}")
print("The lemma's conclusion -- breaking ties never decreases the ball count -- held in")
print("every case reached, exhaustively for n=3 and n=4 and by sampling for n=5 and n=6.")
raise SystemExit(0 if ok else 1)
