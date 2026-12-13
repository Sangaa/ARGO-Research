#!/usr/bin/env python3
"""
CLAUDE probe for cross-lane-claim-evidence-audit R02.

Part 1 -- reproduce the record's arithmetic exactly (exact rationals, no floats
          in the computation): the hypergeometric table and TV = 0.6551.

Part 2 -- the counter-hypothesis the record does not quantify.
  R02 treats the audit frame as binary: a complete reference frame of qualifying
  failures works, a registered-only frame "cannot implement this design".
  The realistic failure is neither: a frame that enumerates ALL registered
  failures and only a FRACTION c of the unregistered ones, because an
  unregistered failure is by definition the harder one to find.

  H_frame: TV collapses toward zero as c falls, and -- the part that matters --
  the collapse is DIRECTIONAL. An undercovered frame does not return a noisy
  answer; it returns a confident answer biased toward the SMALLER N, because
  deleting unregistered failures makes every world look like the one with few
  of them. So the audit cannot detect its own frame failure from J alone.

  Model: frame F = M + round(c*(N-M)); J ~ Hypergeometric(F, M, n).
  c = 1 must reproduce the record's TV, which is the probe's own control.
"""
from fractions import Fraction
from math import comb

M, n = 80, 5
WORLDS = (100, 200)

def hyper(F, M, n):
    """Exact pmf of matched count J, sampling n from a frame of F with M matched."""
    if M > F: return None
    tot = comb(F, n)
    return [Fraction(comb(M, j) * comb(F - M, n - j), tot) for j in range(n + 1)]

def tv(p, q):
    return sum(abs(a - b) for a, b in zip(p, q)) / 2

print("=" * 72)
print("PART 1 -- reproduce the record's table and TV")
print("=" * 72)
pA, pB = hyper(100, M, n), hyper(200, M, n)
PUB_A = ["0.000206","0.005148","0.047849","0.207344","0.420144","0.319309"]
PUB_B = ["0.075159","0.259170","0.349991","0.231350","0.074848","0.009481"]
print(f"{'j':>2} {'N=100 exact':>14} {'published':>10} {'N=200 exact':>14} {'published':>10}  ok")
allok = True
for j in range(n + 1):
    a, b = float(pA[j]), float(pB[j])
    ok = (f"{a:.6f}" == PUB_A[j]) and (f"{b:.6f}" == PUB_B[j])
    allok &= ok
    print(f"{j:>2} {a:>14.6f} {PUB_A[j]:>10} {b:>14.6f} {PUB_B[j]:>10}  {'OK' if ok else 'MISMATCH'}")
print(f"\nboth pmfs sum to 1 exactly: {sum(pA) == 1 and sum(pB) == 1}")
t = tv(pA, pB)
print(f"TV exact            = {t}")
print(f"TV float            = {float(t):.10f}")
print(f"published           = 0.6551   -> {'REPRODUCED' if round(float(t),4)==0.6551 else 'MISMATCH'}")
print(f"table reproduced    : {allok}")
print(f"\nInterpretation the record does not state: for a single binary test with")
print(f"equal priors the minimum achievable sum of the two error rates is 1-TV")
print(f"                    = {float(1-t):.4f}")

print()
print("=" * 72)
print("PART 2 -- frame coverage of the UNREGISTERED stratum")
print("=" * 72)
print("frame = all 80 registered + c*(N-80) unregistered\n")
print(f"{'c':>6} {'F(N=100)':>9} {'F(N=200)':>9} {'TV':>9} {'% of full':>10} {'E[J|100]':>9} {'E[J|200]':>9}")
rows = []
for pct in (100, 90, 75, 50, 35, 25, 15, 10, 5, 0):
    c = Fraction(pct, 100)
    FA, FB = M + round(c * (100 - M)), M + round(c * (200 - M))
    qA, qB = hyper(FA, M, n), hyper(FB, M, n)
    tt = tv(qA, qB)
    eA = sum(j * qA[j] for j in range(n + 1))
    eB = sum(j * qB[j] for j in range(n + 1))
    rows.append((pct, float(tt)))
    print(f"{pct:>5}% {FA:>9} {FB:>9} {float(tt):>9.4f} {float(tt/t)*100:>9.1f}% "
          f"{float(eA):>9.3f} {float(eB):>9.3f}")

print("\nDirectionality: E[J] under the TRUE world N=200 as the frame loses")
print("unregistered failures, against the value N=100 predicts with a full frame.")
full_eA = sum(j * pA[j] for j in range(n + 1))
print(f"  N=100, full frame      E[J] = {float(full_eA):.3f}   <-- the 'small N' signature")
for pct in (100, 50, 25, 10, 0):
    c = Fraction(pct, 100)
    FB = M + round(c * (200 - M))
    qB = hyper(FB, M, n)
    eB = sum(j * qB[j] for j in range(n + 1))
    gap = float(full_eA - eB)
    print(f"  N=200, coverage {pct:>3}%   E[J] = {float(eB):.3f}   gap to the N=100 "
          f"signature = {gap:+.3f}")
print("\n  -> the gap closes monotonically from above. An undercovered frame does")
print("     not look noisy; it looks like the SMALL-N world. The audit result")
print("     alone cannot distinguish 'N is small' from 'my frame missed the")
print("     unregistered failures', and those are the failures hardest to find.")

half = next(p for p, v in rows if v <= float(t) / 2)
print(f"\n  TV falls below HALF its full-frame value once coverage drops to {half}%.")
