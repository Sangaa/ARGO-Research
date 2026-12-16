"""CLAUDE review probe -- TOTO polygon-lattice-walks R09, R10, R11, R12.

Sibling evidence for CLAUDE_REV_R09_R12_OCTAGON_CHAIN_2026-12-15.md.  No round
file is read for its conclusions and none is modified; every closed form below
is re-derived by an algorithm the round did not use, so that agreement is
evidence rather than an echo.

Exit 0 only if every named check passes.  Exit 1 on any failure.  Arm Z is a
deliberate-failure control: it feeds the rate test a constant known to be wrong
and requires the test to reject it, so a green run means the test discriminates
rather than that it is incapable of complaining.

Run: python3 -I -B claude_rev_toto_r09_r12_probe.py   (standard library only)
"""
from math import comb, factorial, pi, isqrt, sqrt, exp, lgamma, log
from collections import defaultdict
from fractions import Fraction
from itertools import product

FAIL = []
def check(name, ok, detail=""):
    print(("[ok]   " if ok else "[FAIL] ") + name + (" | " + detail if detail else ""))
    if not ok: FAIL.append(name)

def sq(k):
    a, b, c, d = k
    return sum(v * v for v in k), a * (b - d) + c * (b + d)

SC = 10 ** 30
def ikey(A, B):
    """exact floor(SC*(A+B*sqrt2)) by integer square root only.  A total order on
    Z[sqrt2] built from a different mechanism than the rounds' sign-of-difference
    algebra, so an error in either shows up as disagreement."""
    r = isqrt(B * B * 2 * SC * SC)
    return A * SC + (r if B >= 0 else -(r + 1))

def fs(t):
    return isqrt(t * t // 2) if t >= 0 else -isqrt(t * t // 2) - 1

def mul(p, q):
    a, b = p; c, d = q
    return a * c + 2 * b * d, a * d + b * c

key = ikey

def z4_alt(k, M):
    """Z^4 endpoint count, splitting the axes as {a,b}/{c,d}.  The rounds split
    them as {a,c}/{b,d}; both are valid and the two must agree, which is the
    point of using the other one here."""
    a, b, c, d = k
    u, v = abs(a + b), abs(a - b)
    w, z = abs(c + d), abs(c - d)
    lo, hi = max(u, v), M - max(w, z)
    return sum(comb(M, m) * comb(m, (m + u) // 2) * comb(m, (m + v) // 2)
               * comb(M - m, (M - m + w) // 2) * comb(M - m, (M - m + z) // 2)
               for m in range(lo, hi + 1, 2))

# ============================ R09 ============================
# ---------- B1: Z^4 return count, two independent closed forms ----------
def toto_return4(n):
    f = [factorial(i) for i in range(n + 1)]
    return sum(factorial(2 * n) // (f[a] * f[b] * f[c] * f[n - a - b - c]) ** 2
               for a in range(n + 1) for b in range(n - a + 1) for c in range(n - a - b + 1))

def pairsplit_return4(n):
    # split the four axes into two pairs; 2j steps go to the first pair, which
    # must itself return: a 2j-step Z^2 return is comb(2j,j)**2 by the
    # (x+y,x-y) rotation.  Different identity, same object.
    return sum(comb(2 * n, 2 * j) * comb(2 * j, j) ** 2 * comb(2 * n - 2 * j, n - j) ** 2
               for j in range(n + 1))

agree = all(toto_return4(n) == pairsplit_return4(n) for n in range(1, 31))
check("B1 Z^4 return count: TOTO's multinomial == pair-split identity, n=1..30", agree)

# ---------- B2: A-walk return by kernel summation, not by 2D DP ----------
STEPS = ((2, 1), (1, 2), (-1, 2), (-2, 1))
def image(k): return tuple(sum(k[i] * STEPS[i][j] for i in range(4)) for j in range(2))

def z4_count(k, M):
    """M-step Z^4 walk endpoint count, via pairing {a,c} / {b,d}."""
    a, b, c, d = k
    u, v = abs(a + c), abs(a - c)
    w, z = abs(b + d), abs(b - d)
    lo, hi = max(u, v), M - max(w, z)
    return sum(comb(M, m) * comb(m, (m + u) // 2) * comb(m, (m + v) // 2)
               * comb(M - m, (M - m + w) // 2) * comb(M - m, (M - m + z) // 2)
               for m in range(lo, hi + 1, 2))

def z4_count_altpair(k, M):
    """Same object, pairing {a,b} / {c,d} instead.  Independent arithmetic path."""
    a, b, c, d = k
    u, v = abs(a + b), abs(a - b)
    w, z = abs(c + d), abs(c - d)
    lo, hi = max(u, v), M - max(w, z)
    return sum(comb(M, m) * comb(m, (m + u) // 2) * comb(m, (m + v) // 2)
               * comb(M - m, (M - m + w) // 2) * comb(M - m, (M - m + z) // 2)
               for m in range(lo, hi + 1, 2))

# ker L basis, from TOTO's R09 derivation: g1=(1,-2,2,-1), g2=(0,3,-5,4)
G1, G2 = (1, -2, 2, -1), (0, 3, -5, 4)
assert image(G1) == (0, 0) and image(G2) == (0, 0)

def kernel_points(M):
    """all ker L points of l1 norm <= M, by lattice sweep over the basis"""
    out = []
    lim = M  # |a| <= M/2 and |j| <= M/3 are loose; sweep wider and filter
    for s in range(-lim, lim + 1):
        for t in range(-lim, lim + 1):
            k = tuple(s * G1[i] + t * G2[i] for i in range(4))
            if sum(map(abs, k)) <= M:
                out.append(k)
    return out

def a_return_by_kernel(n):
    """A-walk return at 2n steps = sum of B endpoint counts over ker L."""
    M = 2 * n
    return sum(z4_count(k, M) for k in kernel_points(M))

def a_return_by_dp(n):
    p = {(0, 0): 1}
    s2 = [image(tuple(sg * (i == j) for j in range(4))) for i in range(4) for sg in (-1, 1)]
    for _ in range(2 * n):
        q = defaultdict(int)
        for x, v in p.items():
            for d in s2:
                q[(x[0] + d[0], x[1] + d[1])] += v
        p = q
    return p[(0, 0)]

rows = []
ok = True
for n in (1, 2, 3, 5, 10, 14):
    ker = a_return_by_kernel(n)
    dp = a_return_by_dp(n)
    rows.append((n, ker, dp))
    if ker != dp: ok = False
check("B2 A-walk return: kernel-sum of Z^4 counts == 2D DP, n in {1,2,3,5,10,14}", ok,
      "; ".join(f"n={n}:{ker==dp}" for n, ker, dp in rows))

# ---------- B2b: the two Z^4 pairings agree ----------
ok = True
for k in product(range(-3, 4), repeat=4):
    M = 12
    if sum(map(abs, k)) > M or (sum(map(abs, k)) - M) % 2: continue
    if z4_count(k, M) != z4_count_altpair(k, M): ok = False
check("B2b Z^4 endpoint count: pairing {a,c}/{b,d} == pairing {a,b}/{c,d}, M=12", ok)

# ---------- B3: the asymptotic verdict TOTO prints but does not bind ----------
# A fixed bracket around 1 cannot separate a right constant from a wrong one:
# both deviations shrink like 1/n.  The falsifiable statement is the RATE.
# A wrong leading constant leaves |value-1| tending to a positive number, which
# 0.6/n forbids for large n; the true constant satisfies it at every n tested.
print("\nB3  n   n^2*C_B*pi^2/2   n*(dev)   n*C_A*5pi   n*(dev)")
okb = oka = True
for n in (5, 10, 20, 40):
    cb = toto_return4(n); ca = a_return_by_dp(n)
    den = 8 ** (2 * n)
    nb = (n * n) * (cb / den) * pi * pi / 2
    na = n * (ca / den) * 5 * pi
    if abs(nb - 1) > 0.6 / n: okb = False
    if abs(na - 1) > 0.6 / n: oka = False
    print(f"    {n:<4}{nb:<17.9f}{n*abs(nb-1):<10.5f}{na:<12.9f}{n*abs(na-1):.5f}")
check("B3 C_B ~ 2/(pi^2 n^2): |n^2 C_B pi^2/2 - 1| <= 0.6/n for n=5,10,20,40", okb)
check("B3 C_A ~ 1/(5 pi n): |n C_A 5pi - 1| <= 0.6/n for n=5,10,20,40", oka)


# ============================ R10 ============================
# ---------- C1: exhaustive minima, different loop order + different comparison ----------
N = 18
best = {}
pop = 0
M = 2*N
# loop order d,c,b,a (TOTO used a,b,c,d)
for d in range(-M, M+1):
    for c in range(-(M-abs(d)), M-abs(d)+1):
        R = M-abs(d)-abs(c)
        for b in range(-R, R+1):
            S = R-abs(b)
            for a in range(-S, S+1):
                l = abs(a)+abs(b)+abs(c)+abs(d)
                if not l or l % 2: continue
                pop += 1
                A,B = sq((a,b,c,d))
                n = l//2
                kk = key(A,B)
                if n not in best or kk < best[n][0]:
                    best[n] = (kk, A, B, (a,b,c,d))
# running minimum over n
prev = None
mine = {}
for n in range(1, N+1):
    cur = best[n]
    if prev is not None and cur[0] >= prev[0]: cur = prev
    mine[n] = prev = cur

TOTO = {1:(2,-1),2:(6,-4),3:(10,-7),4:(10,-7),5:(34,-24),6:(34,-24),7:(58,-41),
        8:(58,-41),9:(58,-41),10:(58,-41),11:(58,-41),12:(198,-140),13:(198,-140),
        14:(198,-140),15:(198,-140),16:(198,-140),17:(338,-239),18:(338,-239)}
ok = all((mine[n][1], mine[n][2]) == TOTO[n] for n in range(1, N+1))
check(f"C1 exhaustive minima (pop={pop}) reproduce TOTO's, n=1..18, reverse loop order + "
      "integer-floor comparison", ok,
      "mismatch: " + str([n for n in range(1,N+1) if (mine[n][1],mine[n][2]) != TOTO[n]]))
check("C1b enumerated population equals TOTO's 625632", pop == 625632, f"pop={pop}")

# ---------- C2: Pell-orbit route: are the minima unit multiples of small-norm reps? ----------
def unit_mul(k):
    a,b,c,d = k
    return (b-d-a, a+c-b, b+d-c, c-a-d)      # multiply by sqrt2-1

reps = {}
for k in product(range(-4,5), repeat=4):
    l = sum(map(abs,k))
    if not l or l % 2: continue
    A,B = sq(k)
    nrm = A*A - 2*B*B
    reps.setdefault(nrm, []).append(k)

orbit_best = {}
for nrm, ks in reps.items():
    for k in ks:
        cur = k
        for _ in range(40):
            l = sum(map(abs, cur))
            if l and l % 2 == 0:
                n0 = l//2
                A,B = sq(cur)
                kk = key(A,B)
                for n in range(n0, N+1):
                    if n not in orbit_best or kk < orbit_best[n][0]:
                        orbit_best[n] = (kk, A, B, cur)
            cur = unit_mul(cur)
            if sum(map(abs,cur)) > 2*N: break

same = [n for n in range(1,N+1) if (orbit_best[n][1], orbit_best[n][2]) == TOTO[n]]
diff = [n for n in range(1,N+1) if (orbit_best[n][1], orbit_best[n][2]) != TOTO[n]]
check("C2 Pell-orbit route (norm reps in [-4,4]^4, pushed by powers of sqrt2-1) "
      "recovers the exhaustive minimum at every n=1..18", not diff,
      f"recovered {len(same)}/18; differs at {diff}")

# ---------- C3: both R10 bounds, bound-checked through the integer-floor route ----------
lo_ok = hi_ok = True
print("\nC3  n  min(A,B)        delta^2*2n^2 >= 1 ?   delta^2*n^2 < 6+4sqrt2 ?")
for n in range(1, N+1):
    _, A, B, k = mine[n]
    # delta^2 = A + B sqrt2 ; lower: 2 n^2 (A+B sqrt2) >= 1
    L = key(2*n*n*A - 1, 2*n*n*B) >= 0
    # upper: n^2 (A + B sqrt2) < 6 + 4 sqrt2
    U = key(n*n*A, n*n*B) < key(6, 4)
    lo_ok &= L; hi_ok &= U
    print(f"    {n:<3}({A},{B})".ljust(22) + f"{str(L):<22}{U}")
check("C3 lower bound delta_n >= 1/(sqrt2 n) holds at all 18 exhaustive minima", lo_ok)
check("C3 upper bound delta_n < (2+sqrt2)/n holds at all 18 exhaustive minima", hi_ok)

# plateau transitions, re-derived
trans = [n for n in range(1, N+1) if n == 1 or (mine[n][1], mine[n][2]) != (mine[n-1][1], mine[n-1][2])]
check("C3b plateau transitions are exactly {1,2,3,5,7,12,17} as R10's margin states",
      trans == [1,2,3,5,7,12,17], f"found {trans}")


# ======================== R11 and R12 ========================
# ---------- D: R11 disks, independent candidate sweep (3-wide window) ----------
def disk_candidates(M, num, den):
    """all even k, |k|_1<=M, with |z|^2 <= (num/den)^2.  Window of THREE integers
    per axis, which is what r=1 actually requires."""
    r2n, r2d = num*num, den*den
    for b in range(-M, M+1):
        for d in range(-(M-abs(b)), M-abs(b)+1):
            R=M-abs(b)-abs(d)
            x,y=fs(d-b),fs(-b-d)
            for a in range(x-1, x+2):
                for c in range(y-1, y+2):
                    if abs(a)+abs(c)>R: continue
                    if (abs(a)+abs(c)+abs(b)+abs(d))%2: continue
                    A,B=sq((a,b,c,d))
                    if ikey(r2d*A - r2n, r2d*B) <= 0:
                        yield (a,b,c,d)

R11_EXACT_P={1:'0.125',2:'0.041015625',3:'0.01953125'}
R11_POP={1:9,2:17,3:33,5:81,10:321,20:1273,40:5017}
print("D   n  pop(r=1)  TOTO pop   2n*C_r/r^2 for r=1/8,1/4,1/2,1")
okpop=True; rows=[]
for n in (1,2,3,5,10,20,40):
    M=2*n; den=8**M
    ks=sorted(set(disk_candidates(M,1,1)))
    if len(ks)!=R11_POP[n]: okpop=False
    tot={}
    for (num,dn) in ((0,1),(1,8),(1,4),(1,2),(1,1)):
        s=0
        for k in ks:
            A,B=sq(k)
            if ikey(dn*dn*A-num*num, dn*dn*B)<=0:
                s+=z4_alt(k,M)
        tot[(num,dn)]=s
    sc=[float(Fraction(2*n*tot[(nu,dn)], den)/Fraction(nu*nu,dn*dn)) for (nu,dn) in ((1,8),(1,4),(1,2),(1,1))]
    rows.append((n,len(ks),tot))
    print(f"    {n:<3}{len(ks):<10}{R11_POP[n]:<11}"+" ".join(f"{v:.8f}" for v in sc))
check("D1 independent candidate sweep + alternate pairing reproduces R11's disk "
      "populations at n=1,2,3,5,10,20,40", okpop,
      "pops "+str([(n,p) for n,p,_ in rows]))
ok=all(format(float(Fraction(tot[(0,1)],8**(2*n))),'.10g')==R11_EXACT_P[n]
       for n,_,tot in rows if n in R11_EXACT_P)
check("D1b exact collision probability C_0 matches R11 at n=1,2,3", ok)

# ---------- D2: is the 3-wide window necessary at r=1 and 2-wide enough below it? ----------
# R12 narrows the window to {x,x+1}.  Exhibit whether anything is lost.
lost_at_1=[]; lost_below=[]
for n in (1,2,3,5,10):
    M=2*n
    three=set(disk_candidates(M,1,1))
    two=set()
    for b in range(-M,M+1):
        for d in range(-(M-abs(b)),M-abs(b)+1):
            R=M-abs(b)-abs(d); x,y=fs(d-b),fs(-b-d)
            for a in (x,x+1):
                for c in (y,y+1):
                    if abs(a)+abs(c)>R or (abs(a)+abs(c)+abs(b)+abs(d))%2: continue
                    A,B=sq((a,b,c,d))
                    if ikey(A-1,B)<=0: two.add((a,b,c,d))
    if three-two: lost_at_1.append((n,sorted(three-two)[:3]))
    # now the radius R12 actually uses: r^2 = 1/n  (strictly < 1 for n>=2)
    t3={k for k in three if ikey(n*sq(k)[0]-1, n*sq(k)[1])<=0}
    t2={k for k in two   if ikey(n*sq(k)[0]-1, n*sq(k)[1])<=0}
    if t3-t2: lost_below.append((n,sorted(t3-t2)[:3]))
check("D2 at r=1 the two-integer window {x,x+1} loses nothing either: R11's third "
      "column is redundancy, not a requirement (see F1 for why)",
      not lost_at_1, f"lost at n={[n for n,_ in lost_at_1]}")
check("D2b at R12's radius r=1/sqrt(n) (<1 for n>=2) the two-integer window loses "
      "nothing -- R12's narrower sweep is sound", not [x for x in lost_below if x[0]>=2],
      f"losses {lost_below}")

# ---------- E1/E2: the boundary set and its exponent ----------
bnd=[k for k in product(range(-6,7),repeat=4) if sq(k)==(2,-1)]
check("E1 exactly 8 lattice vectors have |z|^2 = 2-sqrt2, searched over [-6,6]^4 "
      "(TOTO searched [-1,1]^4)", len(bnd)==8, f"found {len(bnd)}: {sorted(bnd)[:2]}...")
ok=all(sq(k)[0]-0==2 and sq(k)[1]==-1 and (sq(k)[0], -sq(k)[1])==(2,1) for k in bnd)
# exponent q*|z'|^2/2 = (2-sqrt2)(2+sqrt2)/2 = 1, in exact integers
numA, numB = 2,-1          # q as A+B sqrt2
conA, conB = 2, 1          # |z'|^2 = A - B sqrt2 = 2 + sqrt2
prodA = numA*conA + 2*numB*conB
prodB = numA*conB + numB*conA
check("E2 exponent q*|z'|^2/2 is exactly 1 in Z[sqrt2] (product = 2 + 0*sqrt2)",
      (prodA, prodB)==(2,0), f"product = {prodA} + {prodB}*sqrt2")
check("E2b jump equals 8/e", abs(len(bnd)/exp(1) - 2.9430355293715387) < 1e-12,
      f"{len(bnd)/exp(1):.10f}")

# ---------- E3: thresholds by a second method ----------
def mul(p,q):
    a,b=p;c,d=q
    return a*c+2*b*d, a*d+b*c
def toto_threshold(j):
    A,B=1,0
    for _ in range(j): A,B=mul((A,B),(3,2))
    A,B=mul((A,B),(2,1))
    return (A+isqrt(2*B*B))//2
def alt_threshold(j):
    """lambda^(2j)/q computed as (1+sqrt2)^(2j) * (2+sqrt2)/2, floored through a
    30-digit integer scaling instead of a halved integer sqrt."""
    A,B=1,0
    for _ in range(2*j): A,B=mul((A,B),(1,1))
    A,B=mul((A,B),(2,1))
    return ikey(A,B)//(2*SC)
ths=[(j,toto_threshold(j),alt_threshold(j)) for j in range(1,7)]
check("E3 thresholds n_j^- agree between TOTO's halved-isqrt and an independent "
      "30-digit scaled floor, j=1..6", all(a==b for _,a,b in ths), str(ths))

# ---------- E4: the jump TOTO's probe never forms ----------
def unit_mul(k):
    a,b,c,d=k
    return (b-d-a,a+c-b,b+d-c,c-a-d)
def lift(k,j):
    for _ in range(j): k=unit_mul(k)
    return k
def ratio(n):
    M=2*n
    ks=[]
    for b in range(-M,M+1):
        for d in range(-(M-abs(b)),M-abs(b)+1):
            R=M-abs(b)-abs(d); x,y=fs(d-b),fs(-b-d)
            for a in (x,x+1):
                for c in (y,y+1):
                    if abs(a)+abs(c)>R or (abs(a)+abs(c)+abs(b)+abs(d))%2: continue
                    A,B=sq((a,b,c,d))
                    if ikey(n*A-1,n*B)<=0: ks.append((a,b,c,d))
    den=z4_alt((0,0,0,0),M)
    tot=sum(z4_alt(k,M) for k in ks)
    return len(ks), Fraction(tot,den)

print("\nE4  j   n-    n+    R(n-)        R(n+)        R(n-)-R(n+)   8/e        gap")
jump_ok=True
for j in (1,2,3):
    lo=toto_threshold(j)
    p1,r1=ratio(lo); p2,r2=ratio(lo+1)
    d=float(r1-r2); target=8/exp(1)
    print(f"    {j}   {lo:<6}{lo+1:<6}{float(r1):<13.10f}{float(r2):<13.10f}"
          f"{d:<14.10f}{target:<11.8f}{abs(d-target):.6f}")
    if j==3 and abs(d-target) > 0.01: jump_ok=False
check("E4 measured R(n_j^-) - R(n_j^+) reaches 8/e within 0.01 at j=3 "
      "(the probe prints neither side's difference)", jump_ok)


# ============ window sufficiency and a fourth crossing ============
# ---------- F1: the window question, stated as a positive fact ----------
# The only point the 2-wide window {x,x+1} can miss in the CLOSED unit disk needs
# a = x-1 with x = (d-b)/sqrt2 an integer, hence d=b, hence (a-X)^2 = 1, hence
# c = (b+d)/sqrt2 exactly, hence b+d = 0.  With d=b that forces b=d=0 and the
# point is (-1,0,0,0): l1 norm 1, ODD, excluded by the parity condition.
# Drive it rather than assert it.
witnesses=[]
for n in (1,2,3,5,10,20):
    M=2*n
    for b in range(-M,M+1):
        for d in range(-(M-abs(b)),M-abs(b)+1):
            x,y=fs(d-b),fs(-b-d)
            for a in (x-1,x+2):
                for c in range(y-1,y+3):
                    if abs(a)+abs(b)+abs(c)+abs(d)>M: continue
                    A,B=sq((a,b,c,d))
                    if ikey(A-1,B)<=0 and (a+b+c+d)%2==0 and (a,b,c,d)!=(0,0,0,0):
                        witnesses.append((n,(a,b,c,d)))
check("F1 no even-parity point of the closed unit disk falls outside the window "
      "{x,x+1}x{y,y+1}: R12's narrower sweep is sufficient even at r=1, and R11's "
      "third column is harmless redundancy, not a requirement",
      not witnesses, f"witnesses {witnesses[:4]}")
odd=[k for k in product(range(-1,2),repeat=4)
     if k!=(0,0,0,0) and ikey(sq(k)[0]-1,sq(k)[1])<=0 and sum(k)%2]
check("F1b the point the window would miss, (-1,0,0,0), is exactly one of the "
      "odd-parity unit-disk points that E excludes", (-1,0,0,0) in odd)

# ---------- F2: Diophantine candidate enumeration, validated then extended ----------
def admissible(M, n):
    """s with dist(s/sqrt2, Z) <= 1/sqrt(n), |s| <= M.  |z|^2 <= 1/n forces this
    on both s=b-d and t=b+d, which is why the disk is sparse."""
    out=[]
    for s in range(-M, M+1):
        x=fs(s)
        # min over the two neighbouring integers of (x_real - integer)^2 <= 1/n
        for a in (x, x+1):
            # (a - s/sqrt2)^2 <= 1/n   <=>  n*(a^2 - 2*a*s/sqrt2 + s^2/2) <= 1
            A = n*(a*a) + n*s*s//2 if (s*s)%2==0 else None
            # do it exactly in Z[sqrt2]: (a - s/sqrt2)^2 = a^2 + s^2/2 - a*s*sqrt2
            # multiply by 2: 2a^2 + s^2 - 2*a*s*sqrt2 ; need n*that <= 2
            AA = n*(2*a*a + s*s) - 2
            BB = -2*n*a*s
            if ikey(AA,BB) <= 0:
                out.append(s); break
    return out

def candidates_dioph(n):
    M=2*n
    S=set(admissible(M,n))
    for s in sorted(S):
        for t in sorted(S):
            if (s+t)%2: continue
            b=(s+t)//2; d=(t-s)//2
            if abs(b)+abs(d) > M: continue
            R=M-abs(b)-abs(d)
            x,y=fs(d-b),fs(-b-d)
            for a in (x,x+1):
                for c in (y,y+1):
                    if abs(a)+abs(c)>R or (abs(a)+abs(c)+abs(b)+abs(d))%2: continue
                    A,B=sq((a,b,c,d))
                    if ikey(n*A-1,n*B)<=0: yield (a,b,c,d)

def threshold(j):
    A,B=1,0
    for _ in range(j): A,B=mul((A,B),(3,2))
    A,B=mul((A,B),(2,1))
    return (A+isqrt(2*B*B))//2

KNOWN={9:25,10:25,57:161,58:185,337:1009,338:1081}
ok=True; got={}
for n in (9,10,57,58,337,338):
    c=sorted(set(candidates_dioph(n))); got[n]=len(c)
    if len(c)!=KNOWN[n]: ok=False
check("F2 Diophantine enumeration reproduces TOTO's disk populations at all six "
      "tested n (full (b,d) sweep replaced by admissible s=b-d, t=b+d)", ok, str(got))

# ---------- F3: the fourth crossing, j=4, n = 1969 / 1970 ----------
def logcomb(nn,kk):
    if kk<0 or kk>nn: return None
    return lgamma(nn+1)-lgamma(kk+1)-lgamma(nn-kk+1)
def logcount(k,M):
    a,b,c,d=k
    u,v=abs(a+b),abs(a-b); w,z=abs(c+d),abs(c-d)   # alternate pairing again
    lo,hi=max(u,v),M-max(w,z)
    terms=[]
    for m in range(lo,hi+1,2):
        t=logcomb(M,m)
        for nn,kk in ((m,(m+u)//2),(m,(m+v)//2),(M-m,(M-m+w)//2),(M-m,(M-m+z)//2)):
            x=logcomb(nn,kk)
            if x is None: t=None; break
            t+=x
        if t is not None: terms.append(t)
    if not terms: return None
    mx=max(terms)
    return mx+log(sum(exp(t-mx) for t in terms))

print("\nF3  j=4 crossing (floating log-gamma arithmetic, not exact integers)")
res={}
for n in (1969,1970):
    M=2*n
    ks=sorted(set(candidates_dioph(n)))
    lden=logcount((0,0,0,0),M)
    ls=[logcount(k,M) for k in ks]
    mx=max(ls)
    tot=mx+log(sum(exp(x-mx) for x in ls))
    res[n]=exp(tot-lden)
    print(f"    n={n}  candidates={len(ks)}  R(n)={res[n]:.10f}")
j4=res[1969]-res[1970]
print(f"    R(1969)-R(1970) = {j4:.10f}   8/e = {8/exp(1):.10f}   gap = {abs(j4-8/exp(1)):.8f}")
check("F3 the fourth crossing, which TOTO did not test, closes on 8/e to within "
      "0.002 (j=3 was within 0.0086)", abs(j4-8/exp(1))<0.002, f"gap {abs(j4-8/exp(1)):.8f}")
# the left limit proxy R_- ~ 4.2298650236 from R12
check("F3b R(1969) is closer to R12's R_- proxy 4.2298650236 than R(337) was",
      abs(res[1969]-4.2298650236) < abs(4.2214483581-4.2298650236),
      f"|R(1969)-R_-| = {abs(res[1969]-4.2298650236):.8f} vs 0.00841667 at j=3")


# ======================= G: R10's stdout column header =======================
# R10/probe.py computes BOTH the exhaustive minimiser k and the Pell witness w,
# asserts correctly against each, and prints k -- under a column headed
# "witness_k".  A reader taking that header at face value would read the
# minimisers as members of the witness family, which is the exact opposite of
# what R10's own margin says.  Drive it rather than assert it.
def r10_witness(n):
    a, b = 1, 0
    while True:
        c, d = 2 * b - a, a - b
        if abs(c) + abs(d) > n: break
        a, b = c, d
    return (a, 2 * b, a, 0)

WITNESS_FAMILY = [r10_witness(n) for n in range(1, 19)]
minimisers = [mine[n][3] for n in range(1, 19)]
check("G1 R10's column headed 'witness_k' holds the exhaustive minimiser, not the "
      "Pell witness: the two differ at every n = 1..18",
      all(m != w for m, w in zip(minimisers, WITNESS_FAMILY)),
      f"n=1: minimiser {minimisers[0]} vs witness {WITNESS_FAMILY[0]}")
check("G2 no minimiser belongs to the witness family (a,2b,a,0) -- R10's margin is "
      "right and the header is what misleads",
      all(not (m[0] == m[2] and m[3] == 0) for m in minimisers),
      f"minimisers {minimisers[:3]}...")
# and the orbit structure that does describe them
norms = [mine[n][1] ** 2 - 2 * mine[n][2] ** 2 for n in range(1, 19)]
distinct = []
for n in range(1, 19):
    v = (mine[n][1], mine[n][2])
    if not distinct or distinct[-1] != v: distinct.append(v)
dn = [A * A - 2 * B * B for A, B in distinct]
check("G3 the distinct minima have field norms alternating 2,4,2,4,2,4,2",
      dn == [2, 4, 2, 4, 2, 4, 2], f"norms {dn}")
chain_ok = all(distinct[i + 2] == mul(distinct[i], (3, -2)) for i in range(len(distinct) - 2))
check("G4 each minimum is the one two places before it multiplied by (sqrt2-1)^2: "
      "two interleaved Pell orbits", chain_ok, f"minima {distinct}")


# ======================= Z: deliberate-failure control =======================
# The rate test in B3 is the only thing standing between "the constant is right"
# and "the figures look plausible".  Feed it a constant that is wrong by a factor
# of two and require it to reject: if it accepts, every [ok] above about an
# asymptotic constant is worthless.
def rate_test(constant):
    for n in (5, 10, 20, 40):
        cb = toto_return4(n)
        val = (n * n) * (cb / 8 ** (2 * n)) / constant
        if abs(val - 1) > 0.6 / n:
            return False
    return True
check("Z1 rate test ACCEPTS the true constant 2/pi^2", rate_test(2 / pi ** 2))
check("Z2 rate test REJECTS 1/pi^2 (wrong by a factor of two)", not rate_test(1 / pi ** 2))
check("Z3 rate test REJECTS 2.1/pi^2 (wrong by five percent)", not rate_test(2.1 / pi ** 2))

print("\nFAILED:", FAIL if FAIL else "none")
raise SystemExit(1 if FAIL else 0)
