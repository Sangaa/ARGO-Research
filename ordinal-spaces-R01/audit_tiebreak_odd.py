"""Claim 5 of WASL's tie-breaking note: the odd-parity duplicate is a second one.

Its words: "in the odd case n>=5, the collision of the two farthest-map values
produces the same ball X minus the farthest vertex at both centres, and that is not
the two-element ball duplicate because the sizes differ."

This matters because the odd formula is n^2-n-1, one lower than the even n^2-n: the
bound needs TWO forced duplicates for odd n, and they must be distinct from each
other or only one of them counts.

Tested on random all-distinct orders, which is the regime the lemma above licenses:
  (a) the farthest map has at least one collision for odd n
  (b) for a colliding pair, X \\ {v} is a ball at BOTH centres -- a forced duplicate
  (c) the mutual-nearest pair gives a 2-element ball at both its centres -- the other
  (d) the two duplicates are distinct sets, since n-1 != 2 exactly when n != 3
and n=3 is checked separately, where they coincide -- which is why M(3)=6 is special.
"""
from fractions import Fraction as F
from itertools import combinations
import random

def space(order, n):
    d = {}
    for r, (i, j) in enumerate(order):
        v = F(1000 + r, 1000); d[(i, j)] = v; d[(j, i)] = v
    for i in range(n): d[(i, i)] = F(0)
    return d

def nearest(d, n, c):  return min((x for x in range(n) if x != c), key=lambda x: d[(c, x)])
def farthest(d, n, c): return max((x for x in range(n) if x != c), key=lambda x: d[(c, x)])

def ball_at(d, n, c, S):
    """is S a ball at centre c?"""
    Sp = sorted({d[(c, x)] for x in range(n)})
    for k in range(1, len(Sp) + 1):
        A = set(Sp[:k])
        if frozenset(x for x in range(n) if d[(c, x)] in A) == frozenset(S): return True
    return False

random.seed(20261212)
print("n | trials | farthest-map collisions | X\\{v} a ball at both | nearest pair ball at both | the two duplicates distinct")
bad = []
for n in (3, 5, 7, 9, 11):
    pairs = list(combinations(range(n), 2))
    T = 400
    coll = both = npair = distinct = same = 0
    for _ in range(T):
        order = pairs[:]; random.shuffle(order)
        d = space(order, n)
        fmap = {c: farthest(d, n, c) for c in range(n)}
        inv = {}
        for c, v in fmap.items(): inv.setdefault(v, []).append(c)
        hits = [(v, cs) for v, cs in inv.items() if len(cs) >= 2]
        if hits: coll += 1
        else: continue
        v, cs = hits[0]
        S1 = frozenset(x for x in range(n) if x != v)
        if all(ball_at(d, n, c, S1) for c in cs[:2]): both += 1
        # mutual nearest pair
        nm = {c: nearest(d, n, c) for c in range(n)}
        mp = [(c, nm[c]) for c in range(n) if nm[nm[c]] == c]
        if mp:
            c1, c2 = mp[0]
            S2 = frozenset({c1, c2})
            if ball_at(d, n, c1, S2) and ball_at(d, n, c2, S2):
                npair += 1
                if S1 != S2: distinct += 1
                else: same += 1
    note = "sizes coincide (n-1 == 2)" if n == 3 else "sizes differ"
    print(f"{n:2d} | {T:6d} | {coll:23d} | {both:20d} | {npair:25d} | {distinct:5d}  ({note})")
    if n >= 5:
        if coll != T: bad.append(("no collision", n, coll))
        if both != coll: bad.append(("X minus v not a ball at both", n, both, coll))
        if npair != coll: bad.append(("empty nearest-pair population", n, npair, coll))
        if distinct != npair: bad.append(("duplicates not distinct", n, distinct, npair))
    else:
        if same == 0 and npair: bad.append(("n=3 expected coincidence", n, same, npair))

print(f"\ndeviations: {bad if bad else 'none'}")
print("\nFor odd n >= 5 the two forced duplicates are distinct, so the odd bound loses")
print("one more ball than the even one. At n=3 they are the SAME set, X\\{v} having size 2,")
print("which is exactly why M(3)=6 is not n^2-n-1=5 and sits outside the parity formula.")
print(f"RESULT={'PASS' if not bad else 'FAIL'}")
raise SystemExit(0 if not bad else 1)
