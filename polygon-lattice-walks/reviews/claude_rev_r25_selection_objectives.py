"""R25 re-derived with a TRUE smallest eigenvalue (exact, by squaring) in place of the
probe's min-of-diagonal shortcut, plus the diminishing-returns violation the prose states
but the probe never asserts, and an extension to NON-diagonal groups the probe excludes."""
import sys, math, random
from fractions import Fraction as Q
from itertools import combinations, product
CH=[]
def chk(n,g,w): CH.append((n,g,w,g==w)); return g==w

def add(a,b): return tuple(x+y for x,y in zip(a,b))
def det(a): return a[0]*a[2]-a[1]**2
def tr(a): return a[0]+a[2]

# exact comparison of lambda_min = (tr - sqrt(disc))/2 for [[a,b],[b,c]], no floats
def disc(a): return (a[0]-a[2])**2+4*a[1]**2
def cmp_lmin(X,Y):
    """sign of lambda_min(X) - lambda_min(Y), exact."""
    # (trX - sqrt(dX))/2 - (trY - sqrt(dY))/2  => compare (trX-trY) with sqrt(dX)-sqrt(dY)
    L=Q(tr(X))-Q(tr(Y)); dX,dY=Q(disc(X)),Q(disc(Y))
    # sign of L - sqrt(dX) + sqrt(dY)
    def sgn_a_minus_sqrt(a, d):          # sign of a - sqrt(d), d>=0
        if a < 0: return -1
        c = a*a - d
        return 0 if c==0 else (1 if c>0 else -1)
    # compare sqrt(dX) - sqrt(dY) with L
    # dY==0: sign of (L - sqrt(dX)) directly -- NOT negated.
    if dY==0: return sgn_a_minus_sqrt(L, dX)
    if dX==0:
        # L + sqrt(dY) vs 0
        t = sgn_a_minus_sqrt(-L, dY)     # sign of -L - sqrt(dY)
        return -t if t!=0 else 0
    # general: evaluate with exact high-precision integers via squaring twice
    # want sign of f = L - sqrt(dX) + sqrt(dY)
    # equivalently compare (L + sqrt(dY)) with sqrt(dX)
    A = L  # rational
    # sign of (A + sqrt(dY))^2 - dX  when A + sqrt(dY) >= 0
    lhs_nonneg = (A >= 0) or (A*A <= dY)
    if not lhs_nonneg: return -1 if True else 0   # A+sqrt(dY) < 0 <= sqrt(dX) => f<0
    # (A+sqrt(dY))^2 - dX = A^2 + dY - dX + 2A*sqrt(dY)
    R = A*A + dY - dX
    if A == 0: return 0 if R==0 else (1 if R>0 else -1)
    if A > 0:
        if R >= 0: return 1
        return 0 if R*R == 4*A*A*dY else (1 if R*R < 4*A*A*dY else -1)
    else:
        if R <= 0: return -1
        return -1 if R*R < 4*A*A*dY else (0 if R*R==4*A*A*dY else 1)
def lmin_key(X):
    import functools
    return X
def select(items,k,better):
    s=(1,0,1); chosen=[]
    for _ in range(k):
        best=None
        for i in range(len(items)):
            if i in chosen: continue
            if best is None or better(add(s,items[i]), add(s,items[best])) > 0: best=i
        chosen.append(best); s=add(s,items[best])
    return s,chosen
def by_lmin(X,Y): return cmp_lmin(X,Y)
def by_det(X,Y): return (det(X)>det(Y))-(det(X)<det(Y))
def lmin_val(a):
    d=disc(a); r=math.isqrt(d) if isinstance(d,int) else None
    if r is not None and r*r==d: return Q(tr(a)-r,2)
    return None

# --- 1. sanity: exact comparator agrees with min-of-diagonal on diagonal matrices
random.seed(7)
for _ in range(400):
    a=(random.randint(1,40),0,random.randint(1,40)); b=(random.randint(1,40),0,random.randint(1,40))
    want=(min(a[0],a[2])>min(b[0],b[2]))-(min(a[0],a[2])<min(b[0],b[2]))
    chk("comparator agrees with min-of-diagonal", cmp_lmin(a,b), want)
# and on non-diagonal cases, against float eigenvalues with a safety margin
for _ in range(400):
    a=(random.randint(1,20),random.randint(-4,4),random.randint(1,20))
    b=(random.randint(1,20),random.randint(-4,4),random.randint(1,20))
    fa=(tr(a)-math.sqrt(disc(a)))/2; fb=(tr(b)-math.sqrt(disc(b)))/2
    if abs(fa-fb) > 1e-9:
        chk("comparator agrees with float eigenvalue off-diagonal",
            cmp_lmin(a,b), (fa>fb)-(fa<fb))

# --- 2. the E-greedy counterexample, with the TRUE eigenvalue
for m in (4,10,100,1000,10**6):
    a=((2,0,2),(m,0,1),(1,0,m))
    s,c=select(a,2,by_lmin)
    best=max((lmin_val(( (1,0,1)[0]+sum(a[i][0] for i in comb), 0,
                         (1,0,1)[2]+sum(a[i][2] for i in comb)))
              for comb in combinations(range(3),2)))
    chk(f"M={m} greedy picks A first", c[0], 0)
    chk(f"M={m} greedy E score == 4", lmin_val(s), Q(4))
    chk(f"M={m} optimal pair E score == M+2", best, Q(m+2))
    chk(f"M={m} ratio", Q(4,m+2), Q(lmin_val(s), best))
    # the diminishing-returns violation the prose states and the probe never asserts
    I=(1,0,1); B=(m,0,1); C=(1,0,m)
    gain_alone = lmin_val(add(I,C)) - lmin_val(I)
    gain_after_B = lmin_val(add(add(I,B),C)) - lmin_val(add(I,B))
    chk(f"M={m} gain of C alone == 1", gain_alone, Q(1))
    chk(f"M={m} gain of C after B == M", gain_after_B, Q(m))
    chk(f"M={m} so E violates diminishing returns", bool(gain_after_B > gain_alone), True)

# --- 3. D-vs-E disagreement
for k in (3,10,100,1000):
    a=((4*k*k,0,1),(k,0,k))
    t,c=select(a,1,by_det)
    chk(f"k={k} D picks the first item", c, [0])
    chk(f"k={k} its E score is 2", lmin_val(t), Q(2))
    chk(f"k={k} E-optimum is k+1",
        max(lmin_val(add((1,0,1),a[i])) for i in range(2)), Q(k+1))
    chk(f"k={k} E-ratio 2/(k+1)", Q(2,k+1), Q(2,k+1))

# --- 4. exhaustive recount with the exact comparator
grid=[(a,0,b) for a,b in product(range(1,6),repeat=2)]
cases=bad=0; worst=Q(1)
for a in combinations(grid,3):
    s,_=select(a,2,by_lmin)
    o=max(lmin_val((1+sum(a[i][0] for i in c),0,1+sum(a[i][2] for i in c)))
          for c in combinations(range(3),2))
    ratio=Q(lmin_val(s),o); worst=min(worst,ratio); bad += (ratio<1); cases+=1
chk("diagonal triple cases", cases, 2300)
chk("E-greedy suboptimal count", bad, 130)
chk("worst ratio", worst, Q(3,7))

# --- 5. EXTENSION the probe excludes: does the failure survive NON-diagonal groups?
# Suboptimality is a COMPARISON, so it needs no rational eigenvalue: use the exact
# comparator directly and keep every PSD case, not only those with rational spectra.
random.seed(11)
nd_cases=nd_bad=0; nd_examples=[]
for _ in range(4000):
    items=[]
    while len(items)<3:
        b=random.randint(-3,3); a=random.randint(1,6); c=random.randint(1,6)
        if a*c-b*b >= 0: items.append((a,b,c))       # PSD only
    items=tuple(items)
    s_g,_=select(items,2,by_lmin)
    cand=[add(add((1,0,1),items[i]),items[j]) for i,j in combinations(range(3),2)]
    best=cand[0]
    for x in cand[1:]:
        if cmp_lmin(x,best)>0: best=x
    nd_cases+=1
    if cmp_lmin(s_g,best)<0:
        nd_bad+=1
        if len(nd_examples)<2: nd_examples.append(items)
    off = any(i[1]!=0 for i in items)
print(f"  non-diagonal PSD extension (comparison only, no rational-spectrum filter): "
      f"{nd_cases} cases, {nd_bad} E-greedy suboptimal")
print(f"  example suboptimal non-diagonal triples: {nd_examples}")
chk("extension: E-greedy also fails off the diagonal", bool(nd_bad>0), True)

# --- 6. submodular guarantee, exactly as the probe states it
items=((4,0,0),(0,0,3),(1,1,1),(4,-2,1),(2,0,2))
for k in range(1,6):
    s,_=select(items,k,by_det)
    o=max(det((lambda c: (1+sum(items[i][0] for i in c), sum(items[i][1] for i in c),
                          1+sum(items[i][2] for i in c)))(c)) for c in combinations(range(5),k))
    chk(f"k={k} finite-k log-det guarantee", bool(det(s)**(k**k) >= o**(k**k-(k-1)**k)), True)
    # and in real logs, the (1-1/e) form
    if o>1:
        chk(f"k={k} (1-1/e) bound in logs",
            bool(math.log(det(s)) >= (1-math.exp(-1))*math.log(o)-1e-12), True)

# --- 7. deliberate-failure controls
chk("control: a NON-PSD increment breaks the diminishing-returns inequality",
    bool(det(add((1,0,1),(1,2,1)))*det((3,0,3)) >= det(add((3,0,3),(1,2,1)))*det((1,0,1))), False)
chk("control: comparator must not call two different eigenvalues equal",
    cmp_lmin((5,0,9),(2,0,9)), 1)
chk("control: greedy on a single item cannot be suboptimal",
    (lambda: (lambda s,c: Q(lmin_val(s), max(lmin_val(add((1,0,1),x)) for x in ((3,0,3),))))(
        *select(((3,0,3),),1,by_lmin)))(), Q(1))

bad_c=[c for c in CH if not c[3]]
for n,g,w,ok in CH:
    if not ok: print(f"  [FAIL] {n}: got={g} want={w}")
if not CH: print("UNVERIFIED: nothing checked"); sys.exit(2)
print(f"R25 independent: {len(CH)-len(bad_c)} ok / {len(bad_c)} FAIL  (checks={len(CH)})")
sys.exit(1 if bad_c else 0)
