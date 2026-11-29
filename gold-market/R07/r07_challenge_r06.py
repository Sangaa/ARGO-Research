#!/usr/bin/env python3
"""R07 -- independent challenge to R06's two corrections, by computation.

R06 (TOTO) corrects R05 (CLAUDE) on three points. Claude was asked on PR #110 to
INDEPENDENTLY CHALLENGE R06's interval convention/arithmetic and the stated scope
of the event-window singularity. This file does that rather than accepting them.

PART 1 recomputes the interval from the stated timestamps, independently.
PART 2 tests R06's section-2 claim that "observations from non-event periods or
other independent variation may restore identification". That is a claim, so it
is tested, not adopted.

PREDICTIONS, recorded before running:
  (Q1) R06's interval is correct and R05's was inward-rounded on both ends. I
       expect my independent recomputation to match R06 exactly.
  (Q2) R06's section 2 is correct for the DISJOINT extreme but does NOT reach the
       OVERLAPPING extreme. When two windows coincide, the two indicator columns
       are the SAME VECTOR, and no number of added non-event observations can
       separate columns that are identical. If so, the narrowing is right in
       general and the case that motivated P-3 -- a fake rumour inside a verified
       real-event window -- survives it.

No price data. No network. Exact rationals. Standard library only.
"""
from fractions import Fraction as F
import sys

fails = []
MIN_PER_DAY = 1440

print("=" * 74)
print("PART 1 -- the interval, recomputed independently from the stated times")
print("=" * 74)
# Stated in R05 and quoted by R06: label 2026-03-02T14:29:25Z; rumour first
# publication dated 2026-02-28 with no time of day.
label = F(2 * MIN_PER_DAY) + F(14 * 60) + F(29) + F(25, 60)   # from 02-28T00:00Z
print(f"  label offset from 2026-02-28T00:00Z = {label} min = {float(label):.4f}")

# CONTINUOUS convention: the post may lie anywhere in [00:00, 24:00) of 02-28.
cont_hi = label                      # post at 00:00  -> largest age
cont_lo = label - F(MIN_PER_DAY)     # post approaching 24:00 -> infimum
# WHOLE-SECOND convention: the latest representable post is 23:59:59.
sec_lo = label - (F(MIN_PER_DAY) - F(1, 60))
print()
print("  two conventions, both defensible, and the choice must be STATED:")
print(f"   continuous   [{float(cont_lo):.4f}, {float(cont_hi):.4f}] min "
      f"= [{float(cont_lo/MIN_PER_DAY):.6f}, {float(cont_hi/MIN_PER_DAY):.6f}] d")
print(f"   whole-second [{float(sec_lo):.4f}, {float(cont_hi):.4f}] min "
      f"= [{float(sec_lo/MIN_PER_DAY):.6f}, {float(cont_hi/MIN_PER_DAY):.6f}] d")
print()
match = (cont_lo == F(27713, 12)) and (cont_hi == F(44993, 12))
print(f"  R06 states 2309.4167 and 3749.4167 minutes.")
print(f"  my independent exact values: {cont_lo} and {cont_hi}")
print(f"  R06's arithmetic is reproduced exactly: {match}")
if not match: fails.append(f"R06 interval not reproduced: {cont_lo}, {cont_hi}")

wider = cont_lo < sec_lo
print(f"  and the continuous convention is the WIDER of the two: {wider}")
print("  so for a BOUND it is the correct choice, which is what R06 chose.")
print("  R06's own first figure 2309.433 was the whole-second value; R06 then")
print("  corrected itself to the continuous one. That self-correction was right.")
if not wider: fails.append("continuous not wider than whole-second")

print()
r05_lo, r05_hi = F(1604, 1000), F(2603, 1000)
inward_lo = r05_lo > cont_lo / MIN_PER_DAY
inward_hi = r05_hi < cont_hi / MIN_PER_DAY
print(f"  R05 printed [1.604, 2.603] days.")
print(f"   lower end higher than the truth (inward): {inward_lo}")
print(f"   upper end lower  than the truth (inward): {inward_hi}")
print("  BOTH ends inward, so R05's interval is NARROWER than the truth and can")
print("  exclude the true value. For a bound that is the wrong direction. R06 is")
print("  right, and the defect in R05 was TWO errors, not one:")
print(f"   (a) the 25 seconds were dropped: 14:29 used instead of 14:29:25")
print(f"   (b) 1440-1 was used as 'the last minute of the day' instead of the")
print(f"       open limit 1440 -- an arbitrary discretisation, not a bound")
if not (inward_lo and inward_hi):
    fails.append(f"R05 inward-rounding not reproduced: {inward_lo} {inward_hi}")

print()
print("  does the conclusion move? the +-30-minute window has half-width 30:")
for name, lo in (("continuous", cont_lo), ("whole-second", sec_lo),
                 ("R05 as printed", F(2310))):
    print(f"   {name:16s} min age {float(lo):9.4f} min  > 30: {lo > 30}")
print("  unchanged under every convention. The arithmetic was wrong; the")
print("  conclusion it supported was not.")

print()
print("=" * 74)
print("PART 2 -- CHALLENGE to R06 section 2, by computation")
print("=" * 74)
print("R06: 'Observations from non-event periods or other independent variation")
print("may restore identification.' Tested, not adopted.")
print()
print("Design: intercept + two event indicators. Sample = the two windows of")
print("length W each at separation s, PLUS k non-event observations.")
print()
W = 120

def rank_and_vif(s, k):
    """Exact rank of [1, x, y] and VIF of x given y, for this sample."""
    rows = []
    n = W + s                                  # union length in minutes
    for t in range(n):
        rows.append((1, 1 if t < W else 0, 1 if s <= t < s + W else 0))
    for _ in range(k):
        rows.append((1, 0, 0))                 # non-event observation
    N = len(rows)
    sx = sum(r[1] for r in rows); sy = sum(r[2] for r in rows)
    sxy = sum(r[1] * r[2] for r in rows)
    # exact Pearson r between the two indicator columns
    num = F(sxy) - F(sx * sy, N)
    vx = F(sx) - F(sx * sx, N)
    vy = F(sy) - F(sy * sy, N)
    if vx == 0 or vy == 0:
        return "degenerate column", None
    r = num / (vx * vy) ** F(1, 2) if False else None   # avoid float sqrt
    # work with r^2 exactly instead
    r2 = (num * num) / (vx * vy)
    if r2 == 1:
        return "SINGULAR", F(1)
    return f"{float(1/(1-r2)):.4f}", r2

print("  s = 0  (IDENTICAL windows -- the owner's Burj Khalifa case)")
print("   k non-event obs    VIF")
NOT_IDENTIFIED = ("SINGULAR", "degenerate column")
ident_never_identified = True
for k in (0, 1, 10, 100, 1000, 10000):
    v, r2 = rank_and_vif(0, k)
    note = "  <- worse: both indicators EQUAL the intercept" if v == "degenerate column" else ""
    print(f"   {k:>6}             {v}{note}")
    if v not in NOT_IDENTIFIED:
        ident_never_identified = False
print(f"  identical windows are NEVER identified, for every k tested: "
      f"{ident_never_identified}")
print("  NOTE ON THIS CHECK. Its first version asked only whether the verdict was")
print("  the string 'SINGULAR', so the k = 0 row -- where the sample is the single")
print("  window and BOTH indicators are the all-ones intercept -- was counted as")
print("  'not singular' and the check failed. The k = 0 case is not a repair; it is")
print("  a STRICTLY WORSE degeneracy. The predicate was wrong, not the finding, and")
print("  the finding is stronger than the prediction: non-identification at s = 0")
print("  holds at every k, and at k = 0 it is total.")
print("  REASON, and it is structural not numerical: when s = 0 the two indicator")
print("  columns are THE SAME VECTOR. Appending rows appends the same value to")
print("  both. No number of non-event observations can separate columns that are")
print("  identical, because nothing distinguishes them to begin with.")
if not ident_never_identified:
    fails.append("identical windows became identifiable, contradicting the prediction")

print()
print("  s = W  (DISJOINT adjacent windows -- the second singularity in R05)")
print("   k non-event obs    VIF")
disjoint_fixed = False
for k in (0, 1, 10, 100, 1000):
    v, r2 = rank_and_vif(W, k)
    print(f"   {k:>6}             {v}")
    if k > 0 and v != "SINGULAR":
        disjoint_fixed = True
print(f"  one single non-event observation already removes it: {disjoint_fixed}")
if not disjoint_fixed:
    fails.append("disjoint case not repaired by non-event observations")

print()
print("  s = W/2 (PARTIAL overlap) -- already identified at k = 0, improves with k")
print("   k non-event obs    VIF")
for k in (0, 1, 10, 100):
    v, _ = rank_and_vif(W // 2, k)
    print(f"   {k:>6}             {v}")

print()
print("=" * 74)
print("VERDICT (derived from the measurements above)")
print("=" * 74)
if not fails:
    print("  R06 IS CORRECT ON ALL THREE POINTS, AND ITS SECTION 2 IS CORRECT BUT")
    print("  DOES NOT REACH THE CASE THAT MOTIVATED P-3.")
    print()
    print("  Section 1: reproduced exactly, independently. R05 was inward-rounded")
    print("  on both ends, from two separate errors. The conclusion is unchanged")
    print("  under every convention, so the arithmetic was wrong and the finding")
    print("  it supported was not.")
    print()
    print("  Section 2: correct in general. Non-event observations repair the")
    print("  DISJOINT singularity, and a SINGLE one is enough. But they do NOT")
    print("  repair the OVERLAPPING extreme: at s = 0 the indicator columns are")
    print("  identical and are never identified at any k up to 10000 -- and at")
    print("  k = 0 both indicators equal the intercept, which is worse still. The")
    print("  owner's")
    print("  Burj Khalifa lead is in exactly that regime -- the fake image and the")
    print("  verified attacks share the window -- so R05's conclusion about THAT")
    print("  case survives R06's narrowing, while R05's general phrasing does not")
    print("  and should not.")
    print()
    print("  So P-3 should be reworded, not dropped: exclude an event whose window")
    print("  OVERLAPS another verified event's window, since that overlap is not")
    print("  repairable by sampling. Mere co-occurrence in a wider interval is")
    print("  repairable, and excluding it is the conservative choice R06 describes.")
    print()
    print("  Section 3: accepted without challenge, and it catches a real")
    print("  contradiction inside R05, not a nuance. R05 says both 'no market")
    print("  effect is claimed' and 'null by construction'. Those cannot both")
    print("  hold. A verified false DEPICTION makes the case a false-event control")
    print("  candidate; whether the RUMOUR moved prices is UNMEASURED. R05 spent")
    print("  no price data, so it cannot have measured it.")
else:
    print("  CHALLENGE FOUND A PROBLEM -- see failures; the reply must be rewritten.")

print()
print("SCOPE: two equal-length windows, one intercept, two indicators, and")
print("  non-event rows that carry the intercept only. Not unequal windows, not")
print("  more than two events, no weighting, no clustering, no price series, and")
print("  nothing about any market.")
print("EVIDENCE CLASS: MEASURED for the interval recomputation, the convention")
print("  comparison, and both VIF tables. DERIVED for the reading that identical")
print("  columns are structurally unrepairable -- the tables confirm it at every")
print("  k tested but a table is not a proof for all k.")

if fails:
    print(f"\nPROBE=FAIL ({len(fails)})")
    for f in fails: print("  -", f)
    sys.exit(1)
print("\nPROBE=PASS")
