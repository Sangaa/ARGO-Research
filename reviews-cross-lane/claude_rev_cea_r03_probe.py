#!/usr/bin/env python3
"""
CLAUDE probe for cross-lane-claim-evidence-audit R03.

R03's correction is right: if the analyst sees the complete frame's SIZE, N is
observed and the audit is redundant. Its fix is a custodian who withholds the
frame total and the unsampled records.

H_sidechannel: a leak SURVIVES that fix. R03 withholds an AGGREGATE, but the
design still requires the analyst to see the five sampled records -- R03 itself
says "the analyst must correctly match sampled failures to the request
register", which cannot be done without per-record detail. If frame records
carry an order-informative identifier (a sequential case/ticket number, an
autoincrement key), five draws from 1..N give the classical maximum-based
population estimator, and that channel may be MORE informative about N than the
match count J the design was built around.

Test: compare the two worlds' separability under
  (a) the designed statistic J                      -- the intended channel
  (b) the maximum sampled identifier                -- the side channel
  (c) both together
all exactly, and check which dominates.
"""
from fractions import Fraction
from math import comb

M, n = 80, 5
NA, NB = 100, 200

def tv(p, q): return sum(abs(a - b) for a, b in zip(p, q)) / 2

# ---------- (a) the designed channel: match count J ----------
def pmf_J(N):
    tot = comb(N, n)
    return [Fraction(comb(M, j) * comb(N - M, n - j), tot) for j in range(n + 1)]

jA, jB = pmf_J(NA), pmf_J(NB)
tv_J = tv(jA, jB)

# ---------- (b) the side channel: maximum sampled identifier ----------
# IDs are 1..N. P(max = m) = C(m-1, n-1)/C(N, n) for m = n..N.
def pmf_max(N, support):
    tot = comb(N, n)
    out = []
    for m in support:
        out.append(Fraction(comb(m - 1, n - 1), tot) if n <= m <= N else Fraction(0))
    return out

support = list(range(n, NB + 1))
mA, mB = pmf_max(NA, support), pmf_max(NB, support)
tv_max = tv(mA, mB)

print("=" * 70)
print("Separability of the two worlds, by channel (exact rationals)")
print("=" * 70)
print(f"  (a) designed statistic J (match count)   TV = {float(tv_J):.6f}")
print(f"  (b) side channel: max sampled identifier TV = {float(tv_max):.6f}")
print(f"\n  minimum total error of a single equal-prior binary test, 1 - TV:")
print(f"      via J    : {float(1 - tv_J):.4f}")
print(f"      via maxID: {float(1 - tv_max):.4f}")
print(f"\n  the side channel is more informative by a factor of "
      f"{float((1 - tv_J) / (1 - tv_max)):.1f}x in total error")

# the decisive, closed-form statement
p_leak = Fraction(comb(NA, n), comb(NB, n))
print(f"\n  Closed form: a test that declares N=100 whenever every sampled id")
print(f"  is <= 100 has type-I error exactly 0, and type-II error exactly")
print(f"      C(100,5)/C(200,5) = {p_leak} = {float(p_leak):.6f}")
print(f"  So the identifier alone decides between the two worlds with total")
print(f"  error {float(p_leak):.4f}, against {float(1 - tv_J):.4f} for the")
print(f"  statistic the design was built around.")

# ---------- (c) which attributes actually leak ----------
print("\n" + "=" * 70)
print("Not every per-record attribute leaks -- the distinction matters")
print("=" * 70)
print("  sequential / autoincrement id  : LEAKS. 1..N is a known initial")
print("     segment, so extreme-value statistics of the sample bound N.")
print("  global sequence number         : LEAKS, same reason.")
print("  timestamp in a FIXED window    : does NOT leak on its own. n draws")
print("     from N events are ~uniform over the window whatever N is, so the")
print("     sampled times carry no information about the total.")
print("  opaque / hashed handle         : does NOT leak -- but see below.")

print("\n" + "=" * 70)
print("The consequence: verifiability and non-disclosure are in conflict")
print("=" * 70)
print("  An opaque handle closes the leak, but the analyst then CANNOT look the")
print("  record up in the request register, so the match R03 requires is")
print("  impossible. To close the channel the CUSTODIAN must perform the match")
print("  and report only J.")
print("  But R03's assumption (2) -- 'the request match is accurate and has no")
print("  false positives' -- was an assumption the ANALYST could in principle")
print("  check by doing the matching. Moved to the custodian it becomes")
print("  unverifiable by the party who bears the inference.")
print("\n  So R03's access boundary is not merely underspecified; the two")
print("  requirements pull against each other:")
print("      disclose enough to VERIFY the match  ->  leak N")
print("      disclose little enough to HIDE N     ->  cannot verify the match")
print("  R03's next gate asks 'what the analyst can observe' and 'how request")
print("  matching is validated' as two independent questions. They are one.")
