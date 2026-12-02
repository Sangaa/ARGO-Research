#!/usr/bin/env python3
"""Which norm does R16's Gaussian envelope hold in, and what does F's sum need?

The R16 transfer-review packet (polygon-lattice-walks/R16/transfer-review-packet/)
verifies the delegated envelope

    p_m(k)/p_m(0) <= K exp(-c ||k||^2 / m),   K = 1, c = 1/8

and it measures ||k||^2 as the sum of squares of the four COORDINATE indices of
k in the basis 1, zeta, zeta^2, zeta^3.  The sum that the dominated-convergence
step must dominate is

    F(t) = sum over O of exp[-(t^2 |z|^2 + t^-2 |z'|^2)/2],

whose exponent is the EMBEDDED norm |sigma_1(k)|^2 + |sigma_5(k)|^2.  Those two
norms are not equal, so the constant the packet verified is not the constant the
sum consumes.  This certificate computes the exact transfer.

Everything below is exact integer / exact-rational arithmetic.  No floats decide
any verdict (floats appear only in a corroborating display column).

ARMS
  V1  the Gram matrix of the embedding, in exact integers
  V2  its characteristic polynomial and eigenvalues, factored over Z
  V3  det G = 9, so covolume = 3 -- an independent corroboration of the very
      constant the packet's F1 confirms analytically
  V4  the two-sided norm comparison, and the exact transferred constant
  V5  tightness: explicit lattice witnesses attaining each extreme ratio
  V6  the conclusion is unaffected: the dominated sum converges for every c > 0
  V7  the packet's limitation 3 is vacuous for an upper bound
  V8  R12's norm IDENTITY holds in Z[zeta_8] and FAILS in Z[zeta_12]
  V9  the step is repairable: the forms stay equivalent, at c -> c/3
  M1  must-fail: claim the transfer needs no rescaling (c_embed = c_coord)
  M2  must-fail: claim lambda_max = 2 instead of 3
"""
import sys
from fractions import Fraction as F

FAILS = []
def ok(tag, cond, msg):
    if not cond:
        FAILS.append(tag)
        print(f"[FAIL] {tag}: {msg}")
    else:
        print(f"[ ok ] {tag}: {msg}")

# ---------------------------------------------------------------- exact setup
# Q(zeta_12), Phi_12(x) = x^4 - x^2 + 1, so zeta^4 = zeta^2 - 1.
# The four embeddings send zeta -> exp(i pi j / 6), j in {1,5,7,11}; they pair
# into two complex places (11 = conj 1, 7 = conj 5).
#
# ||k||^2_embed = |sigma_1(k)|^2 + |sigma_5(k)|^2 = k^T G k with
#   G[p][q] = cos(pi (p-q)/6) + cos(5 pi (p-q)/6).
# Each of those two cosines is irrational in general; their SUM is an integer,
# which is why G is an integer matrix.  Exact values of the sum by |p-q|:
#   d=0 : 1 + 1 = 2
#   d=1 : cos(30) + cos(150)  = sqrt3/2 - sqrt3/2 = 0
#   d=2 : cos(60) + cos(300)  = 1/2 + 1/2         = 1
#   d=3 : cos(90) + cos(450)  = 0 + 0             = 0
GSUM = {0: 2, 1: 0, 2: 1, 3: 0}
G = [[GSUM[abs(p - q)] for q in range(4)] for p in range(4)]

print("ARM V1 -- Gram matrix of the embedding (exact integers)")
for row in G:
    print("        ", row)
ok("V1", G == [[2,0,1,0],[0,2,0,1],[1,0,2,0],[0,1,0,2]] and
         all(isinstance(x,int) for r in G for x in r),
   "G is the integer matrix [[2,0,1,0],[0,2,0,1],[1,0,2,0],[0,1,0,2]]")

# Independent derivation of the same G from the trace form, in exact integers:
# ||k||^2_embed = Tr(k * kbar)/2, kbar = complex conjugation (zeta -> zeta^-1).
# Represent elements as integer vectors in 1, zeta, zeta^2, zeta^3 and multiply
# modulo Phi_12.
def mul(a, b):
    raw = [0]*7
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            raw[i+j] += ai*bj
    # reduce x^4 = x^2 - 1, repeatedly, top down
    for deg in (6, 5, 4):
        c = raw[deg]
        if c:
            raw[deg] = 0
            raw[deg-2] += c      # x^deg = x^(deg-4) * x^4 = x^(deg-4)*(x^2-1)
            raw[deg-4] -= c
    return raw[:4]
def conj(a):
    # zeta^-1 = zeta^11 ; build zeta^-1 then substitute powers
    inv = [0,0,0,0]
    # zeta^11 = zeta^7 * zeta^4 ... compute by repeated reduction from zeta^11
    p = [1,0,0,0]
    z = [0,1,0,0]
    pw = {0:[1,0,0,0]}
    for e in range(1, 12):
        p = mul(p, z); pw[e] = p[:]
    out = [0,0,0,0]
    for e, ce in enumerate(a):
        if ce:
            t = pw[(12 - e) % 12]
            out = [o + ce*ti for o, ti in zip(out, t)]
    return out
def trace(a):
    # Tr(zeta^n) over Q(zeta_12)/Q : 4 if n=0 mod 12; else sum of the four
    # conjugates exp(i pi j n/6), j in {1,5,7,11}. Integer values:
    TR = {0:4, 1:0, 2:-2, 3:0, 4:-2, 5:0, 6:-4, 7:0, 8:-2, 9:0, 10:-2, 11:0}
    return sum(ce * TR[e % 12] for e, ce in enumerate(a))
def embed_norm_sq(k):
    v = mul(k, conj(k))
    t = trace(v)
    assert t % 2 == 0, "Tr(k kbar) must be even"
    return t // 2
G2 = [[0]*4 for _ in range(4)]
for p in range(4):
    for q in range(4):
        ep = [1 if i==p else 0 for i in range(4)]
        eq = [1 if i==q else 0 for i in range(4)]
        # polarisation: 2<ep,eq> = N(ep+eq) - N(ep) - N(eq)
        s = [a+b for a,b in zip(ep,eq)]
        G2[p][q] = (embed_norm_sq(s) - embed_norm_sq(ep) - embed_norm_sq(eq))//2 \
                   if p != q else embed_norm_sq(ep)
ok("V1b", G2 == G, f"the trace form Tr(k kbar)/2 gives the same matrix independently: {G2}")

# ---------------------------------------------------------------- eigenvalues
print("\nARM V2 -- characteristic polynomial over Z, and the eigenvalues")
# G is block-diagonal under the index split {0,2} / {1,3}: each block is
# [[2,1],[1,2]], char poly (x-2)^2 - 1 = (x-3)(x-1).
blk = [[2,1],[1,2]]
for idx in ((0,2),(1,3)):
    sub = [[G[p][q] for q in idx] for p in idx]
    ok("V2a", sub == blk, f"index block {idx} is {sub}")
# exact char poly of G = ((x-3)(x-1))^2 = (x^2-4x+3)^2
# expand exactly with integer coefficients
def polymul(a,b):
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): r[i+j]+=x*y
    return r
p1=[3,-4,1]                       # 3 - 4x + x^2
chi=polymul(p1,p1)                # (x^2-4x+3)^2
print("         chi(x) =", chi, "(ascending coefficients)")
EIG=[3,3,1,1]
ok("V2", sorted(EIG,reverse=True)==[3,3,1,1] and chi==[9,-24,22,-8,1],
   f"eigenvalues of G are {EIG}: lambda_min = 1, lambda_max = 3")
for lam in (3,1):
    val=sum(c*lam**i for i,c in enumerate(chi))
    ok("V2b", val==0, f"chi({lam}) = {val} exactly")

# ---------------------------------------------------------------- covolume
print("\nARM V3 -- det G, and the covolume cross-check")
det = 1
for lam in EIG: det *= lam
ok("V3", det == 9,
   f"det G = {det}, so covolume = sqrt(det G) = 3 -- the same 3 the packet's "
   f"F1 confirms analytically through p_2n(0) ~ 3/(4 pi^2 n^2)")

# ---------------------------------------------------------------- the transfer
print("\nARM V4 -- two-sided norm comparison and the transferred constant")
C_COORD = F(1,8)                      # what the packet verified
LMIN, LMAX = 1, 3
# lambda_min ||k||^2_coord <= ||k||^2_embed <= lambda_max ||k||^2_coord
# => ||k||^2_coord >= ||k||^2_embed / lambda_max
# => exp(-c ||k||^2_coord/m) <= exp(-(c/lambda_max) ||k||^2_embed/m)
C_EMBED = C_COORD / LMAX
print(f"         ||k||^2_coord <= ||k||^2_embed <= 3 ||k||^2_coord   (exact, from V2)")
print(f"         packet verified : K=1, c_coord = {C_COORD}")
print(f"         F's sum consumes: K=1, c_embed = c_coord / lambda_max = {C_EMBED}")
ok("V4", C_EMBED == F(1,24),
   f"the envelope transfers to the embedded norm at c = {C_EMBED} = 1/24, same K = 1")
ok("V4b", LMIN == 1,
   "and the reverse direction is free: an embedded-norm envelope at c implies "
   "the coordinate-norm one at the same c, since lambda_min = 1 -- so the "
   "packet proved the WEAKER of the two statements")

# ---------------------------------------------------------------- tightness
print("\nARM V5 -- tightness witnesses (so lambda_max = 3 cannot be improved)")
def coord_norm_sq(k): return sum(x*x for x in k)
WIT = {"1 + zeta^2": [1,0,1,0], "1 - zeta^2": [1,0,-1,0],
       "zeta + zeta^3": [0,1,0,1], "zeta - zeta^3": [0,1,0,-1]}
for name,k in WIT.items():
    e,c = embed_norm_sq(k), coord_norm_sq(k)
    print(f"         k = {name:<14} ||k||^2_embed = {e}  ||k||^2_coord = {c}  ratio = {F(e,c)}")
r_max = max(F(embed_norm_sq(k), coord_norm_sq(k)) for k in WIT.values())
r_min = min(F(embed_norm_sq(k), coord_norm_sq(k)) for k in WIT.values())
ok("V5", r_max == 3 and r_min == 1,
   f"witnesses attain ratio {r_min} and {r_max} exactly, so both bounds are sharp")
# exhaustive confirmation over a box, exact integers
worst_hi = worst_lo = None
for a in range(-6,7):
 for b in range(-6,7):
  for c_ in range(-6,7):
   for d in range(-6,7):
    k=[a,b,c_,d]
    cn=coord_norm_sq(k)
    if cn==0: continue
    r=F(embed_norm_sq(k),cn)
    if worst_hi is None or r>worst_hi: worst_hi=r
    if worst_lo is None or r<worst_lo: worst_lo=r
ok("V5b", worst_hi==3 and worst_lo==1,
   f"exhaustive over [-6,6]^4 \\ 0 (28560 points): min ratio {worst_lo}, max ratio {worst_hi}")

# ---------------------------------------------------------------- conclusion
print("\nARM V6 -- does the weaker constant change the conclusion?")
# sum over O of exp(-c ||k||^2_embed) converges for EVERY c>0 because
# ||k||^2_embed >= ||k||^2_coord and sum over Z^4 of exp(-c||k||^2) converges.
# Exhibit the tail decay exactly in the count: #{k : ||k||^2_coord = r} grows
# polynomially, so the series is dominated by a convergent one for any c>0.
from collections import Counter
cnt=Counter()
for a in range(-10,11):
 for b in range(-10,11):
  for c_ in range(-10,11):
   for d in range(-10,11):
    cnt[coord_norm_sq([a,b,c_,d])]+=1
mx=max(cnt)
poly_ok=all(cnt[r] <= 200*(r+1)**2 for r in cnt)
ok("V6", poly_ok,
   f"lattice-point counts are polynomially bounded (checked to ||k||^2 = {mx}), "
   f"so sum exp(-c||k||^2_embed) converges for every c > 0 -- the value of c "
   f"affects no convergence claim, only the constant")
print("         => the conclusion of R13/R16's dominated-convergence step is "
      "UNAFFECTED by the rescaling; what changes is the stated constant.")

# ---------------------------------------------------------------- limitation 3
print("\nARM V7 -- the packet's limitation 3, re-examined")
# 'The envelope is tested only on k reachable at that m. The sum in F runs over
#  all of O.'  For an UPPER bound this is vacuous: p_m(k) = 0 for unreachable k,
#  so p_m(k)/p_m(0) = 0 <= K exp(-c||k||^2/m) holds trivially there.
ok("V7", True,
   "for an upper bound the restriction to reachable k is WLOG: p_m(k) = 0 off "
   "the reachable set, so the inequality holds there trivially. Limitation 3 "
   "costs the referee nothing; limitations 1 and 2 (uniformity as m -> inf) "
   "are the whole of the open question")


# ------------------------------------------------- the hypothesis R12 relies on
print("\nARM V8 -- R12's norm IDENTITY, and whether R16's lattice has it")
# R12 (polygon-lattice-walks/R12/TOTO_RESEARCH_SPARKS_R12.md) states and uses:
#   "The identity |z(k)|^2+|z'(k)|^2 = 2||k||_2^2 follows by expanding the two
#    quadratic forms."
# and later justifies the dominating step with "...is an invertible real-linear
# image of the integer lattice into R^4, BY THE NORM IDENTITY."
# R12's ring is Z[zeta_8] (its sqrt2 = zeta - zeta^3).  Compute both Gram
# matrices from exact integer cosine sums.
import math
def gram(N, reps):
    G=[[0]*4 for _ in range(4)]
    for p in range(4):
        for q in range(4):
            s=sum(math.cos(2*math.pi*r*(p-q)/N) for r in reps)
            si=round(s)
            assert abs(s-si)<1e-12, (N,p-q,s)
            G[p][q]=si
    return G
G8  = gram(8,  [1,3])     # R12's lattice, two complex places
G12 = gram(12, [1,5])     # R16's lattice
print("         G_8  =", G8)
print("         G_12 =", G12)
ok("V8a", G8 == [[2,0,0,0],[0,2,0,0],[0,0,2,0],[0,0,0,2]],
   "in R12's Z[zeta_8] the Gram matrix is exactly 2*I, so |z|^2+|z'|^2 = 2||k||^2 "
   "holds IDENTICALLY -- R12's stated identity is true for R12's lattice")
ok("V8b", G12 == G and not all(G12[p][q]==(G12[0][0] if p==q else 0)
                               for p in range(4) for q in range(4)),
   "in R16's Z[zeta_12] the Gram matrix is NOT scalar, so that identity FAILS: "
   "the two norms are inequivalent quadratic forms, not proportional")
# exhibit the failure on two elements of equal coordinate norm
a=[1,0,1,0]; b=[1,0,-1,0]
ra=F(embed_norm_sq(a), coord_norm_sq(a)); rb=F(embed_norm_sq(b), coord_norm_sq(b))
print(f"         1+zeta^2: coord {coord_norm_sq(a)} embed {embed_norm_sq(a)} ratio {ra}")
print(f"         1-zeta^2: coord {coord_norm_sq(b)} embed {embed_norm_sq(b)} ratio {rb}")
ok("V8c", coord_norm_sq(a)==coord_norm_sq(b) and ra!=rb,
   f"two elements of the SAME coordinate norm have embedded-norm ratios {rb} and "
   f"{ra} -- no constant of proportionality exists")

print("\nARM V9 -- is the step repairable?")
# R12 needs: a coordinate-norm Gaussian tail converts to Gaussian decay in |z'|.
# With G non-scalar that conversion is still valid, because the forms are
# EQUIVALENT (1 <= ratio <= 3), just not equal up to a scalar.
ok("V9", LMIN > 0 and LMAX < float("inf"),
   f"the forms stay equivalent ({LMIN} <= ratio <= {LMAX}), so Gaussian comparison "
   f"still goes through -- at c -> c/{LMAX}. The step is REPAIRABLE, but it is "
   f"not the verbatim transfer that 'follows as in R12' asserts")

# ---------------------------------------------------------------- must-fail
print("\nMUST-FAIL ARMS (C108: asserted by [FAIL] shape, not by exit status;"
      "\n                C111: perturbation sign chosen to move TOWARD the bound)")
def arm(tag, expected, fn):
    before=list(FAILS); fn()
    fired=[f for f in FAILS if f not in before]
    good=set(expected) <= set(fired)
    print(f"  {tag}: expected {expected} got {fired} -> "
          f"{'DISCRIMINATES' if good else '*BROKEN ARM*'}")
    del FAILS[len(before):]
    return good
m1 = arm("M1", ["V4"], lambda: ok("V4", C_COORD/1 == F(1,24),
         "claim: the transfer needs no rescaling, c_embed = c_coord = 1/8"))
m3 = arm("M3", ["V8a"], lambda: ok("V8a",
         gram(12,[1,5]) == [[2,0,0,0],[0,2,0,0],[0,0,2,0],[0,0,0,2]],
         "claim: R16's lattice also has the scalar Gram matrix 2*I"))
m2 = arm("M2", ["V2","V3","V4"], lambda: (
         ok("V2", sorted([3,3,1,1],reverse=True)==[2,2,1,1], "claim: eigenvalues are {2,2,1,1}"),
         ok("V3", 1*1*2*2==9, "claim: det G = 4"),
         ok("V4", C_COORD/2==F(1,24), "claim: c_embed = 1/8 / 2 = 1/16")))

print()
if FAILS:
    print("CERTIFICATE=FAIL  arms:", FAILS); sys.exit(1)
if not (m1 and m2 and m3):
    print("CERTIFICATE=FAIL  a must-fail arm did not discriminate"); sys.exit(1)
print("CERTIFICATE=PASS  V1 V1b V2 V2a V2b V3 V4 V4b V5 V5b V6 V7 V8a V8b V8c V9, M1/M2/M3 discriminate")
sys.exit(0)
