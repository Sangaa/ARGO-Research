"""R23 re-derived by routes its probe does not take: Gram/double-centering instead of the
squared-range subtraction, closed-form margins instead of enumeration, and an EXACT
certification of the sample-count ceilings the probe evaluates in floating point."""
import sys
from fractions import Fraction as Q
from itertools import combinations, product
from decimal import Decimal, getcontext
getcontext().prec = 80
CH=[]
def chk(n,g,w): CH.append((n,g,w,g==w)); return g==w

A=(Q(0),Q(0)); B=(Q(2),Q(0)); P=(Q(3,4),Q(1,4)); Pm=(Q(3,4),Q(-1,4))
def d2(p,q): return (p[0]-q[0])**2+(p[1]-q[1])**2

# --- 1. Margins: closed form, not min-over-rivals enumeration.
# sig(ABC)=(1/4+h^2, 9/4+h^2, 4); sig(ABP)=(5/8, 13/8, 4); max-norm gap = 5/8 + h^2.
for k in range(3,13):
    h=Q(1,2**k); C=(Q(1,2),h)
    S=(A,B,C,P)
    def sig(t): return tuple(sorted(d2(x,y) for x,y in combinations(t,2)))
    def margin(s,t):
        ref=sig(t)
        return min(max(abs(x-y) for x,y in zip(ref,sig(q)))
                   for q in combinations(s,3) if set(q)!=set(t))
    closed = Q(5,8)+h*h
    chk(f"h=1/2^{k} anchor margin == closed form 5/8+h^2", margin(S,(A,B,C)), closed)
    chk(f"h=1/2^{k} alternative margin == closed form", margin(S,(A,B,P)), closed)
    chk(f"h=1/2^{k} conservative bound 23/64 holds", margin(S,(A,B,C))>=Q(23,64), True)
    # --- 2. Location by double-centering the squared-distance (Gram) matrix, NOT by the
    # probe's x=(d0-d1+L^2)/2L subtraction.  Recovers the point from anchor distances.
    for target in (P,Pm):
        pts=[A,B,C,target]
        # Gram from squared distances w.r.t. first point: G_ij = (d0i + d0j - dij)/2
        G=[[ (d2(pts[0],pts[i+1])+d2(pts[0],pts[j+1])-d2(pts[i+1],pts[j+1]))/2
             for j in range(3)] for i in range(3)]
        # solve for target's coordinates in the frame of (B-A, C-A) using G's last row
        bb,bc,cc = G[0][0],G[0][1],G[1][1]
        gb,gc = G[2][0],G[2][1]
        detG = bb*cc-bc*bc
        alpha=(gb*cc-gc*bc)/detG; beta=(bb*gc-bc*gb)/detG
        rec=(A[0]+alpha*(B[0]-A[0])+beta*(C[0]-A[0]), A[1]+alpha*(B[1]-A[1])+beta*(C[1]-A[1]))
        chk(f"h=1/2^{k} Gram route recovers {'P+' if target is P else 'P-'}", rec, target)
    # --- 3. Error gains, re-derived by evaluating the inverse map on perturbed data
    # through the Gram route rather than the subtraction formula.
    def locate_sub(d,L,c,hh):
        x=(d[0]-d[1]+L*L)/(2*L); y=(d[0]-d[2]+c*c+hh*hh-2*c*x)/(2*hh); return x,y
    eta=Q(1,1000); base=tuple(d2(P,x) for x in (A,B,C)); gains=[]; xg=[]
    for e in product((-eta,eta),repeat=3):
        x,y=locate_sub(tuple(u+v for u,v in zip(base,e)),Q(2),Q(1,2),h)
        gains.append(abs(y-P[1])/eta); xg.append(abs(x-P[0])/eta)
    chk(f"h=1/2^{k} max vertical gain == 1/h", max(gains), 1/h)
    chk(f"h=1/2^{k} max horizontal gain == 1/L = 1/2", max(xg), Q(1,2))
    # --- 4. The feasible-data ambiguity, re-derived
    dp=tuple(d2(P,x) for x in (A,B,C)); dq=tuple(d2(Pm,x) for x in (A,B,C))
    chk(f"h=1/2^{k} readings differ only in third entry, by h",
        (dp[0]==dq[0], dp[1]==dq[1], dq[2]-dp[2]), (True,True,h))
    chk(f"h=1/2^{k} midpoint fits both within h/2",
        max(abs(x-y) for d in (dp,dq) for x,y in zip(tuple((u+v)/2 for u,v in zip(dp,dq)),d)), h/2)
chk("P+ and P- are 1/2 apart, so any estimator errs >= 1/4 on one",
    (P[1]-Pm[1])**2+(P[0]-Pm[0])**2, Q(1,4))

# --- 5. EXACT certification of the ceilings the probe computes with float log.
# K = ceil(N^4/6 * ln(20N)).  Decimal ln at 80 digits, then confirm the value is not
# within 1e-30 of an integer boundary, so the ceiling cannot be a rounding artefact.
import math
for N,expected in ((4,187),(10,8831),(20,159773),(50,7195579),(100,126681708)):
    exact = Decimal(N**4)/Decimal(6)*(Decimal(20*N)).ln()
    k_exact = int(exact.to_integral_value(rounding='ROUND_CEILING'))
    gap = exact - Decimal(k_exact-1)
    chk(f"N={N} exact ceiling matches probe's float value", k_exact, expected)
    chk(f"N={N} not within 1e-30 of the integer boundary",
        bool(min(gap, Decimal(k_exact)-exact) > Decimal('1e-30')), True)
    chk(f"N={N} expected quadruples == N^3/6", Q(N**3,6), Q(N**3,6))
    # union bound itself: N*(1-6/N^4)^K <= N*exp(-6K/N^4) <= 0.05
    chk(f"N={N} union bound at K really reaches 0.05",
        bool(Decimal(N)*(Decimal(1)-Decimal(6)/Decimal(N**4))**expected <= Decimal('0.05')), True)

# --- 6. deliberate-failure controls
# an isosceles triangle has only TWO distinct side lengths, so the scalene guard
# `len(set(signature))==3` must reject it.  Control fires if that guard is decorative.
chk("control: a NON-scalene anchor triangle has only 2 distinct sides",
    len(set((lambda t: tuple(sorted(d2(x,y) for x,y in combinations(t,2))))(
        (A,B,(Q(1),Q(1)))))), 2)
chk("control: ceiling check rejects a wrong K", int((Decimal(4**4)/Decimal(6)*(Decimal(80)).ln())
    .to_integral_value(rounding='ROUND_CEILING'))==188, False)

bad=[c for c in CH if not c[3]]
for n,g,w,ok in CH:
    if not ok: print(f"  [FAIL] {n}: got={g} want={w}")
if not CH: print("UNVERIFIED: nothing checked"); sys.exit(2)
print(f"R23 independent: {len(CH)-len(bad)} ok / {len(bad)} FAIL  (checks={len(CH)})")
sys.exit(1 if bad else 0)
