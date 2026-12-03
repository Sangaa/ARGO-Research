#!/usr/bin/env python3
"""The R16 domination chain's n-uniformity is conditional on an unreported exponent.

SUBJECT. `polygon-lattice-walks/R16/transfer-review-packet/README.md` (blob
2d2ee18b61d83330d94aaee7eb81f49f0216fadc at ARGO-Research main
fa8f83c044fa1b5df03cf0ae21680e8c80a403ec) and its two relays,
ARGO-Research#244/7377025986 (HORUS) and #244/7377302195 (CLAUDE), close the
R16/R13 dominated-convergence step with:

    "Main term decays like exp(-||x||^2/n), error term C n^{-1-alpha}
     phi_{n*2*d*l^2} with 2dl^2 = 32 like exp(-||x||^2/64n); both Theta(n^-2),
     as is p_n(0), giving p_n(k)/p_n(0) <= K exp(-||k||^2/64n) uniformly."

WHAT THIS CERTIFICATE DOES. It re-derives, exactly and independently, every
arithmetic input that chain names, and then checks the one step the chain does
NOT bind: whether `C n^{-1-alpha}` is o(p_n(0)) for the walk's own dimension.

It is NOT a review of Ritzmann's theorem and does NOT read the paper. The
theorem statement remains RELAYED on this record; this certificate is about the
chain written around it.

ARMS (V = verifying, M = must-fail):
  V1  step set from zeta^4 = zeta^2 - 1 equals the six antipodal pairs claimed
  V2  max step length is exactly sqrt(2); the chain's l <= 2 is conservative
  V3  exact mean is zero; support generates Z^4; returns at 2 and 3 steps
  V4  exact covariance blocks (1/6)[[2,-1],[-1,2]], eigenvalues 1/6 and 1/2
  V5  det(Gamma) = 1/144 and 1/((2*pi*m)^2*sqrt(det Gamma)) = 3/(pi^2 m^2)
  V6  main-term order: p_m(0) = Theta(m^{-d/2}) = Theta(m^-2) for d = 4
  V7  the ratio remainder/main scales as n^{1-alpha}: bounded iff alpha >= 1
  V8  with l^2 = 2 instead of l <= 2 the chain's own formula gives c = 1/32
  M1  claiming uniformity for alpha < 1 must FAIL (the ratio diverges)
  M2  a d = 2 walk would make n^{-1-alpha} admissible for all alpha > 0,
      so the constraint is dimension-borne and not universal -- the arm
      asserts the OPPOSITE of V7 for d=2 and must therefore not fail there
Exit 0 only if every V holds and every M fails in the declared direction.
"""
import sys
from fractions import Fraction as F

FAILS = []
def ok(tag, cond, msg):
    if cond: print(f"[ OK ] {tag}: {msg}")
    else:
        print(f"[FAIL] {tag}: {msg}"); FAILS.append(tag)

# ---------------------------------------------------------------- lattice setup
def zeta_pow(m):
    """zeta^m in basis 1,z,z^2,z^3 reduced by z^4 = z^2 - 1. Integers only."""
    v = [1, 0, 0, 0]
    for _ in range(m % 12):
        a, b, c, d = v
        v = [-d, a, b + d, c]
    return tuple(v)

STEPS = [zeta_pow(j) for j in range(12)]
D = 4

# V1 -- step set
e = lambda i: tuple(1 if j == i else 0 for j in range(4))
sub = lambda u, v: tuple(a - b for a, b in zip(u, v))
neg = lambda u: tuple(-a for a in u)
claimed = {e(0), e(1), e(2), e(3), sub(e(2), e(0)), sub(e(3), e(1))}
claimed |= {neg(x) for x in claimed}
ok("V1", set(STEPS) == claimed and len(set(STEPS)) == 12,
   f"12 distinct steps, equal to the six antipodal pairs claimed "
   f"(got {len(set(STEPS))} distinct)")

# V2 -- max step length, exactly
sqlens = sorted({sum(x * x for x in s) for s in STEPS})
ok("V2", sqlens == [1, 2],
   f"squared step lengths {sqlens}; max l^2 = 2, so l = sqrt(2) exactly, "
   f"and the chain's l <= 2 (l^2 = 4) is CONSERVATIVE by a factor 2")

# V3 -- centered, maximal, aperiodic
mean = [sum(s[i] for s in STEPS) for i in range(4)]
ok("V3a", mean == [0, 0, 0, 0], f"exact mean {mean}")
# support generates Z^4: the four e_i are in the support
ok("V3b", all(e(i) in set(STEPS) for i in range(4)),
   "support contains e0..e3, so it generates Z^4 as a group (maximal)")
# returns: 2-step and 3-step, exhibited
r2 = tuple(a + b for a, b in zip(e(0), neg(e(0))))
r3 = tuple(a + b + c for a, b, c in zip(e(0), sub(e(2), e(0)), neg(e(2))))
from math import gcd
ok("V3c", r2 == (0,)*4 and r3 == (0,)*4 and gcd(2, 3) == 1,
   "e0+(-e0)=0 at 2 steps, e0+(e2-e0)+(-e2)=0 at 3 steps, gcd(2,3)=1 (aperiodic)")

# V4 -- exact covariance
G = [[F(sum(s[i] * s[j] for s in STEPS), 12) for j in range(4)] for i in range(4)]
blk = [[G[0][0], G[0][2]], [G[2][0], G[2][2]]]
blk2 = [[G[1][1], G[1][3]], [G[3][1], G[3][3]]]
want = [[F(2, 6), F(-1, 6)], [F(-1, 6), F(2, 6)]]
offdiag_zero = all(G[i][j] == 0 for i in range(4) for j in range(4)
                   if (i - j) % 2 != 0)
ok("V4a", blk == want and blk2 == want and offdiag_zero,
   f"covariance blocks on (0,2) and (1,3) are (1/6)[[2,-1],[-1,2]]; "
   f"cross-parity entries all 0")
# eigenvalues of [[a,b],[b,a]] are a+b, a-b -- exact
ev = sorted([want[0][0] + want[0][1], want[0][0] - want[0][1]])
ok("V4b", ev == [F(1, 6), F(1, 2)], f"exact block eigenvalues {[str(x) for x in ev]}")

# V5 -- determinant and the prefactor
det2 = want[0][0] * want[1][1] - want[0][1] * want[1][0]
det4 = det2 * det2
ok("V5a", det2 == F(1, 12) and det4 == F(1, 144),
   f"det(block) = {det2}, det(Gamma) = {det4}")
# 1/((2 pi m)^2 sqrt(det)) = sqrt(1/det)/(4 pi^2 m^2) = 12/(4 pi^2 m^2) = 3/(pi^2 m^2)
inv_sqrt_det = F(12, 1)          # sqrt(144) exactly
coef = inv_sqrt_det / 4          # coefficient of 1/(pi^2 m^2)
ok("V5b", inv_sqrt_det * inv_sqrt_det == 1 / det4 and coef == 3,
   f"1/((2 pi m)^2 sqrt(det Gamma)) = {coef}/(pi^2 m^2); at m = 2n that is "
   f"{coef}/(4 pi^2 n^2) = 3/(4 pi^2 n^2)")

# V6 -- main-term order is m^{-d/2}
#   The LLT main term at the origin is (2 pi m)^{-d/2} det(Gamma)^{-1/2}.
#   Its order in m is therefore exactly -d/2, and d = 4 here.
main_order = F(-D, 2)
ok("V6", main_order == -2 and D == 4,
   f"d = {D}, so the main term at the origin is Theta(m^({main_order})) = Theta(m^-2)")

# V7 -- the remainder/main ratio, symbolically in alpha
#   remainder exponent as the chain states it: -1 - alpha  (NO d in it)
#   ratio exponent = (-1 - alpha) - (-d/2) = d/2 - 1 - alpha = 1 - alpha for d = 4
def ratio_exponent(alpha, d=D):
    return F(d, 2) - 1 - alpha
ok("V7a", ratio_exponent(F(1)) == 0,
   "at alpha = 1 the ratio exponent is exactly 0, which is the only value for "
   "which 'both Theta(n^-2)' is literally true")
samples = [F(1, 10), F(1, 2), F(9, 10), F(1), F(11, 10), F(3, 2), F(5)]
rows = [(a, ratio_exponent(a)) for a in samples]
for a, r in rows:
    print(f"        alpha = {str(a):<6} ratio ~ n^({str(r):<5})  "
          f"{'BOUNDED' if r <= 0 else 'DIVERGES'}")
ok("V7b", all((r <= 0) == (a >= 1) for a, r in rows),
   "remainder/main is bounded in n if and only if alpha >= 1; the record states "
   "no value or lower bound for alpha, so the uniformity is CONDITIONAL on it")

# V8 -- the constant the chain's own formula gives with the true l
def c_of(l_sq, d=D):
    return F(1, 2 * d * l_sq * 2)     # phi variance n*2dl^2 -> exp(-||x||^2/(2*n*2dl^2))
ok("V8", c_of(4) == F(1, 64) and c_of(2) == F(1, 32),
   f"2dl^2 with l^2=4 gives c = {c_of(4)} (the published value); with the true "
   f"l^2 = 2 the same formula gives c = {c_of(2)}, i.e. the published constant "
   f"is a factor 2 weaker than the walk's own steplength allows")

# ------------------------------------------------------------------ must-fail
print("\n-- must-fail arms --")
MF = []
def mf(tag, fired, msg):
    if fired: print(f"[FAIL] {tag}: {msg}"); MF.append(tag)
    else: print(f"[ OK ] {tag}: arm did not fire -- BROKEN ARM: {msg}")

# M1: assert uniformity at alpha = 1/2. Must fail.
a = F(1, 2)
mf("M1", ratio_exponent(a) > 0,
   f"uniformity asserted at alpha = {a}: ratio ~ n^({ratio_exponent(a)}) diverges, "
   f"so the claim 'uniformly in k and n' is false at this alpha")
# M2: the constraint is borne by d = 4, not universal. In d = 2 the main term
#     is Theta(n^-1), so n^{-1-alpha} is already smaller for every alpha > 0.
#     The arm asserts "alpha >= 1 is required in every dimension" and must fail.
d2_bounded = [ratio_exponent(x, d=2) <= 0 for x in (F(1,10), F(1,2), F(9,10))]
mf("M2", all(d2_bounded),
   f"asserted 'alpha >= 1 is required in every dimension': in d = 2 the ratio "
   f"exponent at alpha = 1/10, 1/2, 9/10 is "
   f"{[str(ratio_exponent(x, d=2)) for x in (F(1,10), F(1,2), F(9,10))]}, all <= 0, "
   f"so the constraint is dimension-borne, not universal")
# M3: the whole finding dies if phi is a NORMALIZED density. That reading is
#     admissible from the record's text and cannot be settled in this runtime,
#     so it is carried as an arm rather than as a caveat. The arm asserts
#     "the chain fails under BOTH readings of phi" and must fail.
def ratio_exponent_normalized(alpha, d=D):
    """phi carries (2 pi sigma^2)^{-d/2} ~ n^{-d/2}, so the error is
    n^{-1-alpha} * n^{-d/2} and the ratio to the main term is n^{-1-alpha}."""
    return -1 - alpha
mf("M3", any(ratio_exponent_normalized(x) > 0 for x in (F(1,10), F(1,2), F(1), F(5))),
   f"asserted 'the uniformity fails under both readings of phi': under the "
   f"NORMALIZED-density reading the ratio is n^(-1-alpha), which is <= 0 for "
   f"every alpha > 0, so that reading closes the chain and the finding is "
   f"confined to the UNNORMALIZED reading")

print()
if FAILS:
    print(f"RESULT=FAIL verifying arms failed: {FAILS}")
    sys.exit(1)
if MF != ["M1", "M2"]:
    print(f"RESULT=FAIL must-fail arms that fired: {MF} (expected exactly M1 and M2; M3 must NOT fire, because the normalized reading closes the chain)")
    sys.exit(1)
print("RESULT=PASS")
print("  Every arithmetic input the chain names re-derives exactly and agrees.")
print("  The one step it does not bind: the order of `C n^{-1-alpha} phi_{...}`")
print("  against p_n(0) = Theta(n^-2) depends on a convention the record never")
print("  states, and the two admissible readings differ:")
print("    phi NORMALIZED (carries n^{-d/2}): ratio ~ n^(-1-alpha), bounded for")
print("      every alpha > 0 -- the chain CLOSES, and the record's own phrase")
print("      'both Theta(n^-2)' is then loose, since the error is Theta(n^-3-alpha).")
print("    phi UNNORMALIZED (bare exponential): ratio ~ n^(1-alpha), bounded")
print("      ONLY for alpha >= 1 -- and alpha is never reported.")
print("  'both Theta(n^-2)' is literally true in exactly one case: unnormalized")
print("  phi with alpha = 1. So the sentence as written does not establish the")
print("  uniformity under either reading, while the CONCLUSION is probably true")
print("  (it holds outright under the normalized reading, which is the usual LLT")
print("  convention). This is a binding gap in the record, not a refutation.")
print("  Consequence for the referee request, which is the actionable part: the")
print("  human reading must bring back TWO fields -- phi's normalization and")
print("  alpha's admissible range -- not only that Theorem 1 is quantified for")
print("  all x. Neither is settleable in this runtime: arxiv.org is unreachable")
print("  here (permission prompt unanswered), so the paper is UNAVAILABLE, and")
print("  nothing above reads it.")
sys.exit(0)
