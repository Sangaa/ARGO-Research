"""R24 re-derived, and the steps its probe PRINTS but never COMPUTES are closed here:
the matrix inverse behind 3/(8h^2) and 1/(8+8h^2/3), and the eigenvalue 3/4 the prose
cites for the shared-reading covariance.  Exact rational arithmetic throughout; the two
eigenvalue comparisons are done by exact squaring, never by float sqrt."""
import sys
from fractions import Fraction as Q
from itertools import combinations, product
CH=[]
def chk(n,g,w): CH.append((n,g,w,g==w)); return g==w

def scatter(a):
    n=len(a); mx=Q(sum(Q(p[0]) for p in a),n); my=Q(sum(Q(p[1]) for p in a),n)
    u=[(Q(p[0])-mx,Q(p[1])-my) for p in a]
    return (sum(p[0]*p[0] for p in u), sum(p[0]*p[1] for p in u), sum(p[1]*p[1] for p in u))
def det(s): return s[0]*s[2]-s[1]*s[1]
def inv(s):
    d=det(s); return (s[2]/d, -s[1]/d, s[0]/d)
def lam_max(s):
    """largest eigenvalue of [[a,b],[b,c]] as an exact Fraction when it is rational,
    else (tr, disc) so comparisons stay exact."""
    a,b,c=s; tr=a+c; disc=(a-c)**2+4*b*b
    r=Q(disc).limit_denominator(10**12)
    # exact integer/rational square root test
    num,den=r.numerator,r.denominator
    import math
    sn,sd=math.isqrt(num),math.isqrt(den)
    if sn*sn==num and sd*sd==den: return (tr+Q(sn,sd))/2
    return None

# --- 1. Area identity by a second route: det(M^T M) for the n x 3 design, vs n*det(S).
def MtM_det(a):
    rows=[(Q(1),Q(p[0]),Q(p[1])) for p in a]
    M=[[sum(r[i]*r[j] for r in rows) for j in range(3)] for i in range(3)]
    return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1])
           -M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])
           +M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
grid=list(product(range(-1,2),repeat=2)); n_checked=0; redundant=0
for n in range(3,7):
    for a in combinations(grid,n):
        s=scatter(a); D=det(s); T=s[0]+s[2]
        area_sum=sum(((b[0]-p[0])*(c[1]-p[1])-(b[1]-p[1])*(c[0]-p[0]))**2
                     for p,b,c in combinations(a,3))
        if not chk(f"area identity n*detS == sum (2*Area)^2 {a}", n*D, area_sum): pass
        if not chk(f"Cauchy-Binet det(M^T M) == n*detS {a}", MtM_det(a), n*D): pass
        if not chk(f"trace budget 4detS <= T^2 {a}", bool(4*D<=T*T), True): pass
        # the probe's third assertion `T/(4D) >= 1/T` is ALGEBRAICALLY THE SAME as 4D<=T^2
        if D: redundant += 1 if ((T/(4*D)>=1/T) == (4*D<=T*T)) else 0
        n_checked+=1
print(f"  grid subsets checked: {n_checked}; subsets where the probe's 2nd and 3rd trace "
      f"assertions are provably the same inequality: {redundant}")
chk("grid subset count matches the round's 420", n_checked, 420)

# --- 2. The variance numbers: computed from the inverse, not retyped from the prose.
for k in range(1,13):
    h=Q(1,2**k)
    g1=((-1,0),(1,0),(0,h)); g2=((0,-1),(0,1),(h,0))
    s,t=scatter(g1),scatter(g2)
    chk(f"h=1/2^{k} group-1 scatter", s, (Q(2),Q(0),2*h*h/3))
    chk(f"h=1/2^{k} group-2 scatter", t, (2*h*h/3,Q(0),Q(2)))
    z=tuple(x+y for x,y in zip(s,t))
    chk(f"h=1/2^{k} combined scatter is isotropic", (z[0]==z[2], z[1]==0), (True,True))
    # worst directional variance = (sigma^2/4) * lambda_max(S^{-1})
    lm_single = lam_max(inv(s)); lm_comb = lam_max(inv(z))
    chk(f"h=1/2^{k} single-group worst variance == 3/(8h^2)",
        lm_single/4 if lm_single is not None else None, 3/(8*h*h))
    chk(f"h=1/2^{k} combined worst variance == 1/(8+8h^2/3)",
        lm_comb/4 if lm_comb is not None else None, 1/(4*z[0]))
    chk(f"h=1/2^{k} combined worst variance closed form", 1/(4*z[0]), 1/(8+8*h*h/3))
    chk(f"h=1/2^{k} each single group is singular in the limit but the sum is not",
        (det(s)>0, det(t)>0, det(z)>0), (True,True,True))
# h -> 0 limit stated by the round: combined tends to sigma^2/8
chk("combined worst variance at h=1/2^12 is within 1e-6 of 1/8",
    bool(abs(1/(8+8*Q(1,2**12)**2/3) - Q(1,8)) < Q(1,10**6)), True)
# h = 0 exactly: individual inverses do not exist, combined does
s0,t0=scatter(((-1,0),(1,0),(0,0))),scatter(((0,-1),(0,1),(0,0)))
z0=tuple(x+y for x,y in zip(s0,t0))
chk("at h=0 both single-group scatters are singular", (det(s0),det(t0)), (0,0))
chk("at h=0 the combined scatter is nonsingular", det(z0)>0, True)
chk("at h=0 combined worst variance is exactly 1/8", lam_max(inv(z0))/4, Q(1,8))

# --- 3. Shared-reading covariance AND the eigenvalue 3/4 the prose asserts unasserted.
errs=[(Q(e[0]-e[1],2),Q(e[0]-e[2],2)) for e in product((-1,1),repeat=3)]
cov=tuple(Q(sum(p[i]*p[j] for p in errs),8) for i,j in ((0,0),(0,1),(1,1)))
chk("shared-reading covariance entries", cov, (Q(1,2),Q(1,4),Q(1,2)))
chk("shared-reading LARGEST EIGENVALUE is 3/4 (prose claim, unasserted in the probe)",
    lam_max(cov), Q(3,4))
chk("treating the contrasts as independent would say 1/2, understating it",
    lam_max((Q(1,2),Q(0),Q(1,2))), Q(1,2))
chk("the understatement factor is 3/2", Q(3,4)/Q(1,2), Q(3,2))

# --- 4. deliberate-failure controls
chk("control: area identity must FAIL for a wrongly-centred scatter",
    (lambda a: 3*det((lambda u:(sum(p[0]*p[0] for p in u),sum(p[0]*p[1] for p in u),
        sum(p[1]*p[1] for p in u)))([(Q(p[0]),Q(p[1])) for p in a]))
        == sum(((b[0]-p[0])*(c[1]-p[1])-(b[1]-p[1])*(c[0]-p[0]))**2
               for p,b,c in combinations(a,3)))(((0,0),(1,0),(0,1))), False)
chk("control: a non-isotropic combined scatter must not report the isotropic variance",
    lam_max(inv((Q(4),Q(0),Q(1))))/4 == 1/(4*Q(4)), False)

bad=[c for c in CH if not c[3]]
for n,g,w,ok in CH:
    if not ok: print(f"  [FAIL] {n}: got={g} want={w}")
if not CH: print("UNVERIFIED: nothing checked"); sys.exit(2)
print(f"R24 independent: {len(CH)-len(bad)} ok / {len(bad)} FAIL  (checks={len(CH)})")
sys.exit(1 if bad else 0)
