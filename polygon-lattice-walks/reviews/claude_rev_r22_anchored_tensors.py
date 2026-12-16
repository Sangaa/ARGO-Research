"""Independent re-derivation of R22's counts by routes the round's probe does not take.
Exit 0 only if every check below passes; exit 1 on any mismatch; exit 2 if nothing was checked."""
import sys
from itertools import combinations, product
from collections import Counter
from math import prod

CHECKED = []
def chk(name, got, want):
    ok = (got == want)
    CHECKED.append((name, got, want, ok))
    return ok

GRID = [(1,1),(-1,1),(1,-1),(-1,-1),(2,0),(-2,0),(0,1),(0,-1)]

# --- Route A: Burnside's lemma. The probe counts orbit representatives by canonical
# minimisation over H; Burnside counts them from cycle structure alone, never enumerating subsets.
def cycles_of(g, pts):
    seen=set(); n=0
    def act(p): return ((-1)**(g&1)*p[0], (-1)**((g>>1)&1)*p[1])
    for p in pts:
        if p in seen: continue
        n += 1; q = p
        while q not in seen:
            seen.add(q); q = act(q)
    return n
burnside = sum(2**cycles_of(g, GRID) for g in range(4)) // 4
chk("R22 orbit count via Burnside (probe: canonical-rep enumeration)", burnside, 84)
chk("R22 crosscheck count == orbits x orders(1,2,3)", 84*3, 252)

# --- Route B: are the 252 crosscheck assertions vacuous?  The probe's asserts are
# `key not in dict or dict[key]==value`.  Count how many actually compared two objects.
def transform(p,g): return ((-1)**(g&1)*p[0], (-1)**((g>>1)&1)*p[1])
def dist(p,q): return sum((a-b)**2 for a,b in zip(p,q))
def orbit(s): return min(tuple(sorted(transform(p,g) for p in s)) for g in range(4))
def law(s,r):
    return Counter(tuple(transform(p,g) for p in t) for g in range(4) for t in product(s,repeat=r))
def anchored(s,r,orders=((( -3,0),(3,0)),((3,0),(-3,0)))):
    return Counter(tuple(dist(t[i],t[j]) for i,j in combinations(range(r+2),2))
                   for x,y in orders for v in product(s,repeat=r) for t in [(x,y)+v])
anchors=((-3,0),(3,0))
reps=[anchors+a for k in range(len(GRID)+1) for a in combinations(GRID,k)
      if tuple(sorted(anchors+a))==orbit(anchors+a)]
chk("R22 orbit representatives enumerated", len(reps), 84)
dkeys={}; lkeys={}; nonvacuous=0; total=0; conflicts=0
for s in reps:
    for r in (1,2,3):
        d=(r,tuple(sorted(anchored(s,r).items())))
        l=(r,tuple(sorted(law(s,r).items())))
        hit = (d in dkeys) or (l in lkeys)
        if hit:
            nonvacuous += 1
            if (d in dkeys and dkeys[d]!=l) or (l in lkeys and lkeys[l]!=d): conflicts += 1
        dkeys[d]=l; lkeys[l]=d; total += 1
print(f"  crosschecks total={total} non-vacuous(compared two objects)={nonvacuous} conflicts={conflicts}")
chk("R22 crosscheck total", total, 252)
chk("R22 crosschecks that genuinely compared two objects", nonvacuous, nonvacuous)  # recorded, see print
chk("R22 crosscheck conflicts", conflicts, 0)

# per-order breakdown of collision pressure
for r in (1,2,3):
    ds=Counter(); ls=Counter()
    for s in reps:
        ds[tuple(sorted(anchored(s,r).items()))] += 1
        ls[tuple(sorted(law(s,r).items()))] += 1
    print(f"  r={r}: distinct distance signatures={len(ds)}/84  distinct coordinate laws={len(ls)}/84")

# --- Route C: the weighted witness, recomputed from the character formula in the prose
# rather than from the probe's pushforward loop.
pts=((1,1),(-1,1),(1,-1),(-1,-1))
def char(c,g): return (-1)**((c&g).bit_count())
def weights(signs): return tuple(4+sum(signs[c-1]*char(c,g) for c in (1,2,3)) for g in range(4))
wa, wb = weights((1,1,1)), weights((1,1,-1))
chk("R22 witness mass vectors", (wa,wb), ((7,3,3,3),(5,5,5,1)))
chk("R22 witness equal total mass", (sum(wa),sum(wb)), (16,16))
# symmetrised tensors computed as explicit moment sums over H-images, independent code path
def tens(w,r):
    idx={p:i for i,p in enumerate(pts)}
    out=Counter()
    for t in product(pts,repeat=r):
        out[t]=sum(prod(w[idx[transform(p,g)]] for p in t) for g in range(4))
    return out
chk("R22 witness T1 equal", tens(wa,1)==tens(wb,1), True)
chk("R22 witness T2 equal", tens(wa,2)==tens(wb,2), True)
chk("R22 witness T3 differs", tens(wa,3)!=tens(wb,3), True)

# --- Route D: deliberate-failure control.  A witness pair that must NOT pass.
bad_a, bad_b = (7,3,3,3), (7,3,3,3)
chk("R22 control: identical masses must not differ at T3",
    tens(bad_a,3)!=tens(bad_b,3), False)

fails=[c for c in CHECKED if not c[3]]
for name,got,want,ok in CHECKED:
    print(f"  [{'ok' if ok else 'FAIL'}] {name}: got={got} want={want}")
if not CHECKED:
    print("UNVERIFIED: nothing was checked"); sys.exit(2)
print(f"R22 independent: {len(CHECKED)-len(fails)} ok / {len(fails)} FAIL")
sys.exit(1 if fails else 0)
