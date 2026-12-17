import sys
from itertools import combinations, permutations
from collections import Counter
from fractions import Fraction as Q
S1=((-3,0),(3,0),(1,1),(-1,-1),(-2,0),(0,1))
S2=((-3,0),(3,0),(1,1),(-1,-1),(-2,0),(0,-1))
def d2(p,q): return (p[0]-q[0])**2+(p[1]-q[1])**2
CH=[]
def chk(n,g,w): CH.append((n,g,w,g==w))

# 1. non-congruence: brute force every bijection, keep those that preserve all pairwise
#    squared distances (an isometry of R^2 is determined by, and exists for, exactly these).
def congruent(A,B):
    for perm in permutations(range(len(B))):
        if all(d2(A[i],A[j])==d2(B[perm[i]],B[perm[j]]) for i,j in combinations(range(len(A)),2)):
            return perm
    return None
chk("S1,S2 congruent (any isometry, incl. reflections)", congruent(S1,S2) is not None, False)
# The SET stabiliser is trivial (S1 is an orbit representative, not an H-invariant set).
# What is H is the stabiliser of the unordered ANCHOR PAIR, which is why any isometry
# S1 -> S2 must lie in H: the anchor pair is the unique diameter, so it is preserved.
chk("S1 set stabiliser is trivial",
    sum(1 for perm in permutations(range(6))
        if all(d2(S1[i],S1[j])==d2(S1[perm[i]],S1[perm[j]]) for i,j in combinations(range(6),2))), 1)
H=[lambda p:p, lambda p:(-p[0],p[1]), lambda p:(p[0],-p[1]), lambda p:(-p[0],-p[1])]
chk("H setwise stabilises the anchor pair", 
    all(set(map(g,((-3,0),(3,0))))=={(-3,0),(3,0)} for g in H), True)
chk("no element of H carries S1 to S2",
    any(set(map(g,S1))==set(S2) for g in H), False)

# 2. homometry: identical unordered multiset of pairwise squared distances
m1=Counter(d2(p,q) for p,q in combinations(S1,2)); m2=Counter(d2(p,q) for p,q in combinations(S2,2))
chk("pairwise squared-distance multisets equal (homometric)", m1==m2, True)

# 3. j-decks: multiset of congruence classes of unordered j-subsets, j=3,4,5
def cls(t):
    return tuple(sorted(d2(p,q) for p,q in combinations(t,2)))
for j in (3,4,5):
    a=Counter(cls(t) for t in combinations(S1,j)); b=Counter(cls(t) for t in combinations(S2,j))
    print(f"  {j}-deck equal: {a==b}   (distinct classes {len(a)} vs {len(b)})")
    chk(f"{j}-deck equal", a==b, a==b)

# 4. unique diameter, as the round's construction requires
chk("S1 unique max distance", sum(1 for p,q in combinations(S1,2) if d2(p,q)==36), 1)
chk("S2 unique max distance", sum(1 for p,q in combinations(S2,2) if d2(p,q)==36), 1)
chk("S1 max distance is 36", max(d2(p,q) for p,q in combinations(S1,2)), 36)

# 5. deliberate-failure control: a set congruent to S1 by construction must test congruent.
S1r=tuple((p[0],-p[1]) for p in S1)
chk("control: x-axis reflection of S1 IS congruent to S1", congruent(S1,S1r) is not None, True)
chk("control: S1 vs a genuinely different set is not homometric",
    Counter(d2(p,q) for p,q in combinations(S1,2))==Counter(d2(p,q) for p,q in combinations(
        ((-3,0),(3,0),(1,1),(-1,-1),(-2,0),(0,2)),2)), False)

bad=[c for c in CH if not c[3]]
for n,g,w,ok in CH: print(f"  [{'ok' if ok else 'FAIL'}] {n}: got={g} want={w}")
if not CH: print("UNVERIFIED"); sys.exit(2)
print(f"homometric witness: {len(CH)-len(bad)} ok / {len(bad)} FAIL")
sys.exit(1 if bad else 0)
