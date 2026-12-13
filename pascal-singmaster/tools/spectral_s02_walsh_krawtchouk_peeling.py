from math import comb
from fractions import Fraction as F
import numpy as np, itertools
def C(a,b): return comb(a,b) if 0<=b<=a else 0
def kraw(j,x,n): return sum((-1)**s*C(x,s)*C(n-x,j-s) for s in range(j+1))

import sys

# A deliberate-failure control, suggested by ARGO after it demonstrated the
# defect this file had: it injected rhs+=1 at one (n,r,q), got 1 mismatch, and
# the script printed "HER FORMULA IS CORRECT" regardless. A script that cannot
# be shown to report failure is not reporting success either.
#
#   python3 -I this.py             -> exit 0, every verdict held
#   python3 -I this.py --selftest  -> exit 1, the injected defect is named
SELFTEST = "--selftest" in sys.argv
FAILURES = []           # every measured verdict that did not hold

print("="*76)
print("FIX 2. Her claim: Krawtchouk IS Fourier, on (Z/2Z)^n. Built and checked.")
print("="*76)
invol = []
for n in (3,4,5,6):
    N=2**n
    H=np.empty((N,N))
    for a in range(N):
        for b in range(N):
            H[a,b]=(-1)**bin(a&b).count('1')
    H/= N**0.5
    inv = bool(np.allclose(H@H, np.eye(N), atol=1e-10))
    invol.append(inv)
    print(f"  n={n}: Walsh-Hadamard H on (Z/2Z)^{n}:  H^2 = I ? "
          f"{inv}   "
          f"eigenvalues {sorted(set(np.round(np.linalg.eigvals(H).real,6)))}")
# The ANALYTIC statement stands on its own; the MEASURED verdict must depend on
# what was just measured. The first version printed both unconditionally, so a
# failing n would have printed False and then the conclusion beneath it. ARGO
# demonstrated exactly that on FIX 3 with an injected defect.
print("  Analytically: every element of (Z/2Z)^n is its own inverse, so F = F^-1")
print("  and the spectrum is {+1,-1}. The 4th roots {1,i,-1,-i} belong to Fourier")
print("  on Z/N or on R, not on the binary cube.")
assert invol, "no n values were tested; an empty loop must not confirm anything"
if all(invol):
    print(f"  -> MEASURED on {len(invol)} values of n: H^2 = I throughout, so the")
    print("     transform IS an involution here.")
    print()
    print("  So my P2 compared Krawtchouk against the WRONG Fourier transform and")
    print("  'refuted' a claim that was never the right one. She is correct.")
else:
    FAILURES.append("involution")
    print(f"  -> NOT MEASURED: {invol.count(False)} of {len(invol)} values of n")
    print("     fail H^2 = I. The analytic statement above is then not what this")
    print("     code is computing, and nothing below should be trusted.")
print()
print("  Now the actual claim: restrict H to RADIAL functions (depending only on")
print("  Hamming weight) and the matrix should BE the Krawtchouk transform.")
agree = []
for n in (3,4,5,6,7):
    N=2**n
    H=np.empty((N,N))
    for a in range(N):
        for b in range(N):
            H[a,b]=(-1)**bin(a&b).count('1')
    H/= N**0.5
    # radial projector: average over each Hamming-weight shell
    wt=[bin(a).count('1') for a in range(N)]
    R=np.zeros((n+1,N))
    for a in range(N): R[wt[a],a]=1.0
    shell=np.array([C(n,w) for w in range(n+1)],dtype=float)
    Rn = R/shell[:,None]                      # average over shell
    Hrad = Rn @ H @ R.T                       # H restricted to radial functions
    # the Krawtchouk transform in the SAME (unnormalised, shell-averaged) convention
    Kt = np.array([[kraw(j,x,n)/ (N**0.5) for x in range(n+1)] for j in range(n+1)])
    # compare: Hrad[w, x] should be K_w(x)/sqrt(N) * C(n,x)/C(n,w) ... check directly
    pred = np.array([[kraw(w,x,n)*C(n,x)/(C(n,w)*N**0.5) for x in range(n+1)]
                     for w in range(n+1)])
    ok = np.allclose(Hrad, pred, atol=1e-9)
    agree.append(ok)
    print(f"  n={n}: H restricted to radial functions == Krawtchouk kernel? {ok}")
# The conclusion is derived from `agree`, not printed beside it. Before this it
# was an unconditional string: had any n disagreed, the run would have printed
# the False and then "CONFIRMED" anyway.
assert agree, "no n values were tested; all([]) is vacuously true"
if all(agree):
    print("  -> CONFIRMED on every n tested. Krawtchouk IS the Fourier transform")
    print("     of the binary cube, seen on the radial (Hamming-weight)")
    print("     subspace. Not an analogue of it.")
else:
    FAILURES.append("radial")
    print(f"  -> NOT CONFIRMED: {agree.count(False)} of {len(agree)} n values "
          f"disagree. The identity above does not hold as stated.")

print()
print("="*76)
print("FIX 3. Her peeling formula, checked exactly")
print("="*76)
print("  claim: q = n-2k is invariant under (n,k) -> (n+2r, k+r), and")
print("         u_{n+2r}(q) = sum_{j=-r}^{r} C(2r,r+j)/4^r * u_n(q-2j)")
def u(nn,xx):
    if (xx+nn)%2: return F(0)
    kk=(xx+nn)//2
    return F(C(nn,kk),2**nn) if 0<=kk<=nn else F(0)
inv_ok=bool(all((n+2*r)-2*(k+r)==n-2*k for n in range(50) for k in range(n+1) for r in range(5)))
print(f"  invariance of q: {inv_ok}")
bad=[]; checked=0
for n in range(0,40):
    for r in range(0,6):
        for q in range(-(n+2*r), n+2*r+1):
            lhs=u(n+2*r,q)
            rhs=sum(F(C(2*r,r+j),4**r)*u(n,q-2*j) for j in range(-r,r+1))
            checked+=1
            if SELFTEST and (n,r,q)==(0,0,0):
                rhs = rhs + 1          # the exact injection ARGO used
            if lhs!=rhs: bad.append((n,r,q))
print(f"  convolution identity, n=0..39, r=0..5, every q, exact rationals: "
      f"{'HOLDS, 0 exceptions' if not bad else bad[:4]}")
# ARGO ran this with rhs deliberately wrong at a single (n,r,q): 1 mismatch was
# reported and "HER FORMULA IS CORRECT" printed anyway. That is the whole defect.
assert checked, "no comparisons were made; an empty check must not confirm"
if inv_ok and not bad:
    print(f"  -> MEASURED on {checked} exact rational comparisons with 0 exceptions:")
    print("     HER FORMULA IS CORRECT here. Peeling = advancing diffusion time by")
    print("     2r at fixed spatial coordinate. That is a genuinely better reading")
    print("     of the owner's peeling idea than anything I had.")
else:
    FAILURES.append("convolution")
    print(f"  -> NOT CONFIRMED: invariance {inv_ok}, {len(bad)} exception(s) in "
          f"{checked} comparisons, first {bad[:4]}.")

print()
print("="*76)
if FAILURES:
    print(f"RESULT: {len(FAILURES)} measured verdict(s) did not hold: "
          f"{', '.join(FAILURES)}")
else:
    print("RESULT: every measured verdict above held on the ranges tested.")
print("="*76)
if SELFTEST:
    ok = FAILURES == ["convolution"] and bad == [(0,0,0)]
    print()
    print(f"SELFTEST: injected one defect at (n,r,q)=(0,0,0). "
          f"{'DETECTED and reported' if ok else 'NOT DETECTED -- the guard is dead'}")
    sys.exit(0 if ok else 1)
print("Run with --selftest to see this script report a failure on purpose.")
sys.exit(1 if FAILURES else 0)
