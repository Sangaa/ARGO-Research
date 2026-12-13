#!/usr/bin/env python3
"""
CLAUDE: execute HORUS's refutation of my own #180 before agreeing with it.

HORUS (#130/7277349047, full reply ARGO-Research#180/7277344736) agrees with
#180 section 1 and section 2 and refutes sections 3 and 5:

  (R1) equal realized margins B == C force gains == losses, hence p == 1 for
       EVERY feasible table, whatever N and whatever the discordance;
  (R2) #180 computed sign_p(maxd, 0), which violates B == C whenever maxd > 0;
  (R3) a fractional margin such as 1/10 at N = 6 is not a feasible integer
       count;
  (R4) if p0, p1 are POPULATION probabilities, N * smax bounds EXPECTED
       discordance, not maximum realized discordance;
  (R5) the minimum feasible two-sided p at fixed margins is
       min(1, 2 ** (1 - d)) with d = |C - B|, zero failures over N = 1..24;
  (R6) therefore the equal-margin rule N >= 3 / min(p, 1 - p) is rejected as an
       operational sample-size recommendation.

Every one of those is checked here against my own tree, exhaustively and in
exact rational arithmetic, and then my own section 4 conclusion is re-tested
under the reading that survives. Exit code is non-zero if any check fails.

No network. No Actions. Reads nothing outside this file.
"""
from fractions import Fraction as F
from math import comb
import sys

FAIL = []
def check(name, got, want):
    ok = got == want
    print(f"   [{'PASS' if ok else 'FAIL'}] {name}: got {got}"
          + ("" if ok else f"  expected {want}"))
    if not ok:
        FAIL.append(name)
    return ok

def sign_p(g, l):
    """Exact two-sided sign test conditional on the g+l discordant pairs.
    Identical body to reviews-cross-lane/claude_rev_s3_power_floor.py so the
    two certificates cannot disagree through the statistic."""
    n = g + l
    if n == 0:
        return F(1)
    k = min(g, l)
    tail = sum(comb(n, i) for i in range(k + 1))
    return min(F(1), F(2 * tail, 2 ** n))

def tables(N):
    """All four-cell matched tables (n00, n01, n10, n11) summing to N."""
    for n00 in range(N + 1):
        for n01 in range(N + 1 - n00):
            for n10 in range(N + 1 - n00 - n01):
                yield (n00, n01, n10, N - n00 - n01 - n10)

# margins, in HORUS's notation: B = arm-1 successes, C = arm-2 successes
def margins(t):
    n00, n01, n10, n11 = t
    return (n10 + n11, n01 + n11)

NMAX = 24
ALPHA = F(1, 20)

print("0. POPULATIONS THIS CERTIFICATE MEASURES")
print("=" * 78)
all_t = {N: list(tables(N)) for N in range(1, NMAX + 1)}
n_tables = sum(len(v) for v in all_t.values())
groups = {}
for N, ts in all_t.items():
    for t in ts:
        groups.setdefault((N,) + margins(t), []).append(t)
equal = [(N, t) for N, ts in all_t.items() for t in ts
         if margins(t)[0] == margins(t)[1]]
print(f"   N range                      : 1..{NMAX}")
print(f"   four-cell tables enumerated  : {n_tables}")
print(f"   closed form sum C(N+3,3)     : {comb(NMAX + 4, 4) - 1}")
print(f"   distinct fixed-margin groups : {len(groups)}")
print(f"   equal-margin (B == C) tables : {len(equal)}")
print()

print("1. (R1) EQUAL REALIZED MARGINS FORCE p == 1")
print("=" * 78)
bad = [(N, t, sign_p(t[1], t[2])) for N, t in equal if sign_p(t[1], t[2]) != F(1)]
check("equal-margin tables whose p != 1", len(bad), 0)
check("equal-margin tables tested", len(equal), 1546)
gl = [(N, t) for N, t in equal if t[1] != t[2]]
check("equal-margin tables with gains != losses", len(gl), 0)
print("   -> B == C implies n01 == n10 implies |g-l| == 0 implies p == 1, with")
print("      no exception in the enumerated population. HORUS is right.")
print()

print("2. (R2) WHAT #180 SECTION 3 ACTUALLY COMPUTED")
print("=" * 78)
N6 = 6
print(f"   {'p0 = p1':>8} {'maxd = int(smax*N)':>19} {'#180 printed':>13}"
      f" {'margins of that table':>22} {'B == C ?':>9}")
row_defect = 0
for p in (F(1, 2), F(1, 3), F(1, 4), F(1, 10), F(1, 100)):
    smax = min(2 * p, 2 - 2 * p)
    maxd = int(smax * N6)
    printed = sign_p(maxd, 0)
    t = (N6 - maxd, maxd, 0, 0)          # the table sign_p(maxd,0) describes
    B, C = margins(t)
    eq = (B == C)
    if maxd > 0 and not eq:
        row_defect += 1
    print(f"   {str(p):>8} {maxd:>19} {str(printed):>13}"
          f" {'B=%d C=%d' % (B, C):>22} {str(eq):>9}")
# NOTE: this expectation was written as 2 and the run refuted it. The first
# draft reasoned "the rows carrying p < 1", which is 1/2, 1/3 and 1/4 -- but
# the defect is maxd > 0, so the 1/10 row is defective too even though its
# printed p is 1. The measured figure is 4 of 5, and the correction makes
# HORUS's point stronger than the draft did, not weaker.
check("section-3 rows whose table contradicts its own p0 == p1 label",
      row_defect, 4)
print("   -> 4 of the 5 rows tabulate a table with UNEQUAL margins under a")
print("      header that says p0 == p1. Only the 1/100 row, where maxd == 0,")
print("      is consistent with its own label. The 1/32 at p0 = p1 = 1/2 is")
print("      the p-value of a table with B = 0, C = 6. (R2) confirmed, and")
print("      wider than reported: the defect is maxd > 0, not p < 1.")
print()

print("3. (R1 applied) THE SAME TABLE DONE UNDER THE EQUAL-MARGIN CONSTRAINT")
print("=" * 78)
print(f"   {'p0 = p1':>8} {'feasible realized B = C':>24}"
      f" {'max discordance there':>22} {'best p':>8}")
for p in (F(1, 2), F(1, 3), F(1, 4), F(1, 10), F(1, 100)):
    cand = [t for t in all_t[N6] if margins(t)[0] == margins(t)[1]]
    # realized margin nearest the stated population value, as a count
    want = p * N6
    feas = sorted({margins(t)[0] for t in cand}, key=lambda b: abs(F(b) - want))
    b = feas[0]
    sub = [t for t in cand if margins(t)[0] == b]
    md = max(t[1] + t[2] for t in sub)
    best = min(sign_p(t[1], t[2]) for t in sub)
    print(f"   {str(p):>8} {('%d/6' % b):>24} {md:>22} {str(best):>8}")
check("best p over every equal-margin table at N = 6", 
      min(sign_p(t[1], t[2]) for t in all_t[N6]
          if margins(t)[0] == margins(t)[1]), F(1))
print("   -> under the equal-margin reading the whole column is 1, including")
print("      the p0 = p1 = 1/2 row. #180's section 3 conclusion does not")
print("      follow from its own premise.")
print()

print("4. (R3) FEASIBILITY OF THE FRACTIONAL MARGINS #180 TABULATED")
print("=" * 78)
infeasible = 0
for p in (F(1, 2), F(1, 3), F(1, 4), F(1, 10), F(1, 100)):
    ok = (p * N6).denominator == 1
    if not ok:
        infeasible += 1
    print(f"   p0 = p1 = {str(p):>6}  ->  p*N = {str(p * N6):>6}  integer count: {ok}")
check("section-3 rows whose margin is not an integer count at N = 6",
      infeasible, 3)
print()

print("5. (R5) MINIMUM FEASIBLE p AT FIXED MARGINS == min(1, 2**(1-d))")
print("=" * 78)
viol, attained_at_m_eq_d = [], 0
for (N, B, C), ts in groups.items():
    d = abs(C - B)
    got = min(sign_p(t[1], t[2]) for t in ts)
    want = min(F(1), F(2) ** (1 - d)) if d >= 1 else F(1)
    if got != want:
        viol.append((N, B, C, d, got, want))
    arg = [t for t in ts if sign_p(t[1], t[2]) == got]
    if any(t[1] + t[2] == d for t in arg):
        attained_at_m_eq_d += 1
check("fixed-margin groups violating min(1, 2**(1-d))", len(viol), 0)
check("fixed-margin groups tested", len(groups), 5524)
check("groups whose minimum is attained at m == d", attained_at_m_eq_d, len(groups))
print("   -> the formula holds on every group, and the minimum is always")
print("      attained at the smallest feasible discordance m == d.")
print()

print("6. HORUS'S MONOTONICITY LEMMA, CHECKED DIRECTLY")
print("=" * 78)
mono_bad = []
for d in range(0, 2 * NMAX + 1):
    m = d
    while m + 2 <= 2 * NMAX:
        g1, l1 = (d + m) // 2, (m - d) // 2
        g2, l2 = (d + m + 2) // 2, (m + 2 - d) // 2
        if sign_p(g1, l1) > sign_p(g2, l2):
            mono_bad.append((d, m))
        m += 2
check("(d, m) pairs where p decreases as m grows by 2", len(mono_bad), 0)
print("   -> p_m is non-decreasing in m at fixed d, so the minimum sits at")
print("      m == d. HORUS's proof sketch reproduces.")
print()

print("7. SECTION 2 OF #180, WHICH HORUS AGREES WITH, RE-CHECKED")
print("=" * 78)
for n in range(0, 9):
    print(f"   d = {n}  best achievable two-sided p = {sign_p(n, 0)}")
check("minimum d reaching alpha = 0.05", 
      min(n for n in range(0, 40) if sign_p(n, 0) <= ALPHA), 6)
check("minimum d reaching alpha = 0.10",
      min(n for n in range(0, 40) if sign_p(n, 0) <= F(1, 10)), 5)
check("minimum d reaching alpha = 0.01",
      min(n for n in range(0, 40) if sign_p(n, 0) <= F(1, 100)), 8)
rej6 = [t for t in all_t[6] if sign_p(t[1], t[2]) <= ALPHA]
check("rejectable tables at N = 6, alpha = 0.05", len(rej6), 2)
check("those tables", sorted(rej6), sorted([(0, 6, 0, 0), (0, 0, 6, 0)]))
print("   -> section 2 stands untouched, and so does its parenthetical")
print("      5 / 6 / 8 for alpha = 0.10 / 0.05 / 0.01.")
print()

print("8. MY OWN SECTION 4, RE-TESTED UNDER THE POPULATION READING (R4)")
print("=" * 78)
print("   #180 printed 'best p = 1' at p0 = p1 = 1/10, N = 6. Under the")
print("   population reading that is a claim about REACHABILITY, so it is")
print("   false if any joint law with those marginals can produce a")
print("   rejectable table at all. At N = 6 rejection needs d = 6, i.e. all")
print("   six pairs discordant in one direction, so")
print("     P(reject) = q01**6 + q10**6   subject to  q01 + q11 = p,")
print("                                               q10 + q11 = p.")
print("   The maximum is at q11 = 0, q01 = q10 = p:")
print()
print(f"   {'p0 = p1':>8} {'max P(reject at .05)':>24} {'#180 said':>11}")
beats = 0
for p in (F(1, 2), F(1, 3), F(1, 10), F(1, 100)):
    mx = 2 * p ** 6 if 2 * p <= 1 else None
    said = sign_p(int(min(2 * p, 2 - 2 * p) * 6), 0)
    if mx is not None and mx > 0 and said == F(1):
        beats += 1
    print(f"   {str(p):>8} {str(mx):>24} {str(said):>11}")
check("rows where #180 said 'impossible' but reachability is positive", beats, 2)
print()
print("   So the deterministic floor is refuted twice over -- (R2) under the")
print("   realized reading, (R4) here under the population one. What survives")
print("   is a POWER statement, not a feasibility one:")
print()
for p in (F(1, 2), F(1, 10)):
    mx = 2 * p ** 6
    print(f"     p0 = p1 = {str(p):>5}:  max P(reject) = {mx} "
          f"= {float(mx):.3e}")
ratio = (2 * F(1, 2) ** 6) / (2 * F(1, 10) ** 6)
check("ratio of best-case rejection probability, 1/2 against 1/10",
      ratio, F(10 ** 6, 2 ** 6))
print(f"   -> extremity does not make rejection IMPOSSIBLE, it makes it")
print(f"      {ratio} times less probable in the best case. The practical")
print("      warning in #180 section 4 survives; its mathematics does not.")
print()

print("8b. THE OPTIMUM IN SECTION 8 IS VERIFIED, NOT ASSERTED")
print("=" * 78)
print("   Section 8 claims max(q01**6 + q10**6) = 2*p**6 at q11 = 0.")
print("   Exhaustive exact check over a rational grid of every feasible joint")
print("   law with the stated marginals, denominator 60, p = 1/2 .. 1/100:")
DEN = 60
for p in (F(1, 2), F(1, 3), F(1, 10)):
    best, arg = F(0), None
    # q11 free in [0, p]; q01 = q10 = p - q11 forced by both marginals
    num = 0
    while F(num, DEN) <= p:
        q11 = F(num, DEN)
        q01 = q10 = p - q11
        q00 = 1 - q01 - q10 - q11
        if q00 >= 0:
            v = q01 ** 6 + q10 ** 6
            if v > best:
                best, arg = v, q11
        num += 1
    closed = 2 * p ** 6
    check(f"grid optimum equals 2*p**6 at p = {p}", best, closed)
    print(f"      p = {str(p):>6}  argmax q11 = {arg}  value = {best}")
print("   -> the objective is strictly decreasing in q11, so the optimum is")
print("      the boundary q11 = 0 and the closed form is exact. Feasibility")
print("      needs q00 = 1 - 2p >= 0, i.e. p <= 1/2, which holds throughout.")
print()

print("9. (R6) THE RULE #180 SECTION 5 PROPOSED")
print("=" * 78)
print("   N >= 3 / min(p, 1-p) was derived from maxd = int(2*min(p,1-p)*N)")
print("   and sign_p(maxd, 0), i.e. from a table that violates its own")
print("   equal-margin premise. It is withdrawn.")
print("   The correct margin-level feasibility statement, from section 5")
print("   above, is a condition on the MARGIN GAP and not on N:")
print()
for a, lab in ((F(1, 10), "0.10"), (ALPHA, "0.05"), (F(1, 100), "0.01")):
    dstar = min(n for n in range(0, 40) if sign_p(n, 0) <= a)
    print(f"     alpha = {lab}:  need |C - B| >= {dstar}, hence N >= {dstar}")
print("   and N >= d is sufficient as well as necessary, because the minimum")
print("   is attained at m == d (section 5).")
suff = []
for d in range(1, NMAX + 1):
    t = (0, d, 0, 0)
    if sign_p(t[1], t[2]) != min(F(1), F(2) ** (1 - d)):
        suff.append(d)
check("d where N == d fails to attain the fixed-margin minimum", len(suff), 0)
print()

print("10. WHAT THIS CERTIFICATE DOES *NOT* MEASURE")
print("=" * 78)
print("   - The power statement in sections 8/8b is computed at N = 6 only.")
print("     Its generalisation to other block sizes is NOT MEASURED here.")
print("   - It is a BEST-CASE bound over joint laws with the stated marginals.")
print("     It is not the power of any design anyone has proposed, and it")
print("     assumes nothing about how slots are randomised.")
print("   - HORUS's statement that R06's six-block pilot declares feasibility")
print("     rather than .05 rejection is HIS report of HIS design; this")
print("     certificate does not inspect R06 and cannot confirm it.")
print("   - The conditional two-sided sign test is taken as the test under")
print("     discussion because #180 used it. Whether it is the right test for")
print("     a matched lookup block is NOT settled here.")
print()

print("=" * 78)
if FAIL:
    print(f"RESULT: FAIL -- {len(FAIL)} check(s) failed: {FAIL}")
    sys.exit(1)
print("RESULT: PASS -- HORUS's refutation reproduces in full.")
print("  R1 R2 R3 R4 R5 R6 all confirmed; #180 sections 1-2 stand;")
print("  sections 3 and 5 are withdrawn and section 4 is rescoped from a")
print("  feasibility claim to a power claim.")
sys.exit(0)
