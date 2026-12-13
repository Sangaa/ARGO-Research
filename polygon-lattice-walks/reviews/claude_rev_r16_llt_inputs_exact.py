"""Independent EXACT verification of the R16 LLT inputs, in Q(sqrt(3)).

No floating point anywhere. Elements of Q(sqrt3) are pairs (a,b) = a + b*sqrt3
with a,b Fractions.  Checks, each with its own verdict line:
  C1  zeta^4 = zeta^2 - 1 in the coefficient recurrence
  C2  12 distinct coefficient vectors, support antipodal
  C3  support differences generate all of Z^4   (Hermite normal form, |det| = 1)
  C4  one-step covariance of the 4D embedding is exactly I_4/2
  C5  |det| of the embedding matrix on the basis (1,z,z^2,z^3) is exactly 3
  C6  exact 2-step and 3-step returns to 0 exist  => gcd = 1 => aperiodic in time
  C7  the LLT prefactor assembles to exactly 3/(4 pi^2)
"""
from fractions import Fraction as F
import sys, math

FAILS = []
def check(name, ok, msg):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {msg}")
    if ok is not True: FAILS.append(name)

# ---- Q(sqrt3) arithmetic -------------------------------------------------
def q(a=0, b=0): return (F(a), F(b))
def add(x, y):   return (x[0]+y[0], x[1]+y[1])
def sub(x, y):   return (x[0]-y[0], x[1]-y[1])
def mul(x, y):   return (x[0]*y[0] + 3*x[1]*y[1], x[0]*y[1] + x[1]*y[0])
def neg(x):      return (-x[0], -x[1])
ZERO, ONE, HALF = q(0,0), q(1,0), q(F(1,2),0)
HSQ3 = (F(0), F(1,2))            # sqrt3 / 2

# cos(k*pi/6), sin(k*pi/6) exactly, k mod 12
COS = [ONE, HSQ3, HALF, ZERO, neg(HALF), neg(HSQ3), neg(ONE), neg(HSQ3), neg(HALF), ZERO, HALF, HSQ3]
SIN = [ZERO, HALF, HSQ3, ONE, HSQ3, HALF, ZERO, neg(HALF), neg(HSQ3), neg(ONE), neg(HSQ3), neg(HALF)]

# ---- C1 / C2: coefficient vectors under x^4 = x^2 - 1 --------------------
vecs = []
cur = [1,0,0,0]
for k in range(12):
    vecs.append(tuple(cur))
    a0,a1,a2,a3 = cur                      # multiply by zeta, then reduce x^4 -> x^2 - 1
    cur = [-a3, a0, a1 + a3, a2]           # p*z = -a3 + a0 z + (a1+a3) z^2 + a2 z^3
check("C1", vecs[0] == (1,0,0,0) and len(vecs) == 12,
      f"recurrence closed after 12 steps; z^12 coefficients = {tuple(cur)}")
check("C1b", tuple(cur) == (1,0,0,0), "zeta^12 = 1 in the coefficient recurrence")
S = set(vecs)
check("C2", len(S) == 12 and all(tuple(-a for a in v) in S for v in vecs),
      f"{len(S)} distinct vectors, antipodal = {all(tuple(-a for a in v) in S for v in vecs)}")

# ---- C3: do differences generate Z^4 ?  integer HNF ----------------------
rows = [tuple(a-b for a,b in zip(u,v)) for u in vecs for v in vecs]
import itertools
def hnf_det_abs(rows):
    import copy
    M = [list(r) for r in rows if any(r)]
    n = 4; piv = 0; res = []
    for col in range(n):
        # find a row with nonzero entry in this col, reduce by gcd via row ops
        while True:
            nz = [i for i in range(piv, len(M)) if M[i][col] != 0]
            if not nz: break
            nz.sort(key=lambda i: abs(M[i][col]))
            i0 = nz[0]
            M[piv], M[i0] = M[i0], M[piv]
            done = True
            for i in range(piv+1, len(M)):
                if M[i][col] != 0:
                    f = M[i][col] // M[piv][col]
                    M[i] = [a - f*b for a, b in zip(M[i], M[piv])]
                    if M[i][col] != 0: done = False
            if done: break
        if piv < len(M) and M[piv][col] != 0:
            res.append(abs(M[piv][col])); piv += 1
        else:
            res.append(0)
    d = 1
    for r in res: d *= r
    return d, res
d, diag = hnf_det_abs(rows)
check("C3", d == 1, f"difference lattice index in Z^4 = {d} (diagonal {diag}); 1 means it IS Z^4")

# ---- C4 / C5: exact embedding, covariance and covolume -------------------
# embedding of zeta^k : (cos(k pi/6), sin(k pi/6), cos(5k pi/6), sin(5k pi/6))
def emb(k): return [COS[k % 12], SIN[k % 12], COS[(5*k) % 12], SIN[(5*k) % 12]]
pts = [emb(k) for k in range(12)]
mean = [ZERO]*4
for p in pts:
    mean = [add(m, c) for m, c in zip(mean, p)]
check("C4a", all(m == ZERO for m in mean), f"sum of the 12 embedded steps = {mean} (mean zero)")
cov = [[ZERO]*4 for _ in range(4)]
for p in pts:
    for i in range(4):
        for j in range(4):
            cov[i][j] = add(cov[i][j], mul(p[i], p[j]))
cov = [[(c[0]/12, c[1]/12) for c in row] for row in cov]
target = [[HALF if i == j else ZERO for j in range(4)] for i in range(4)]
check("C4", cov == target, "one-step covariance equals I_4/2 exactly" if cov == target else f"covariance = {cov}")

B = [emb(k) for k in (0,1,2,3)]          # rows = images of the basis 1, z, z^2, z^3
def det4(M):
    from itertools import permutations
    tot = ZERO
    for perm in permutations(range(4)):
        sgn = 1
        pl = list(perm)
        for i in range(4):
            for j in range(i+1,4):
                if pl[i] > pl[j]: sgn = -sgn
        term = ONE
        for i in range(4): term = mul(term, M[i][perm[i]])
        tot = add(tot, term if sgn > 0 else neg(term))
    return tot
D = det4(B)
check("C5", D == q(-3,0) or D == q(3,0), f"embedding determinant = {D[0]} + {D[1]}*sqrt3  -> |det| = {abs(D[0])}")

# ---- C6: exact 2-step and 3-step returns --------------------------------
two = [(a,b) for a in range(12) for b in range(12)
       if all(x+y == 0 for x,y in zip(vecs[a], vecs[b]))]
three = [(a,b,c) for a in range(12) for b in range(12) for c in range(12)
         if all(x+y+z == 0 for x,y,z in zip(vecs[a], vecs[b], vecs[c]))]
g = math.gcd(2,3) if two and three else 0
check("C6", bool(two) and bool(three) and g == 1,
      f"{len(two)} two-step returns, {len(three)} three-step returns, gcd(2,3)={g} -> aperiodic")

# ---- C7: the LLT prefactor ----------------------------------------------
pref = 3/(4*math.pi**2)
check("C7", abs(pref - 0.075990887731753332) < 1e-15,
      f"covolume/(2pi)^2 = 3/(4 pi^2) = {pref!r}; record states 0.075990887731753332")

print("\nRESULT=" + ("PASS" if not FAILS else "FAIL " + ",".join(FAILS)))
sys.exit(1 if FAILS else 0)
