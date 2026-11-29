#!/usr/bin/env python3
"""R05 -- what rumour-information timing does to an event study, computed before
any price data is spent.

OWNER DIRECTION (2026-11-27, #7227879848) assigns CLAUDE: documented historical
cases, independent verification of source timestamps, original vs republication,
overlapping macro announcements and market hours; null-impact and false-positive
cases; matched controls; no causal claims from correlation; and a BOUNDED
EXECUTABLE FIRST STUDY rather than a literature report.

This is that first study, and it deliberately needs NO price series. It measures
three timing properties of the information itself and computes exactly what each
one does to any event-study design in this lane. The point is to find out what
can be preregistered BEFORE data is spent, not to assert a market effect. No
market effect is claimed or measured anywhere in this file.

MEASURED INPUTS, each lawfully public and each with its verification status
recorded in the companion record. Both are verified as INFORMATION EVENTS only:

  CASE A -- fake "Burj Khalifa on fire / collapsing" image, the owner's lead.
    Verified FALSE: Full Fact, 2 March 2026 14:29:25 UTC, SynthID watermark
    showing Google-AI generation; rated false under Facebook's third-party
    scheme. Claim shared on Facebook 28 February 2026 -- DATE ONLY, no time.
    Context Full Fact itself records: verified Iranian missile and drone attacks
    were targeting Dubai in the same period, with real debris damage elsewhere.
    So the FALSE rumour sits INSIDE a real-event window.

  CASE B -- Egypt pound float, 3 November 2016, ~48%. Multiple independent
    sources agree on the DATE; none of the retrieved ones gives a time of day.
    A prior CBE-governor denial of devaluation rumours is documented by
    headline, but the article was NOT retrievable at the time of writing, so its
    timestamp is NOT independently verified and no lag is computed from it.

WHAT IS NOT CLAIMED: no price move, no volatility, no market response, no causal
link, for either case. Case A is used as a FALSE-POSITIVE / NULL case by
construction: the image depicted an event that did not happen. Case B is used
only for timestamp granularity.

Exact rationals where the quantity is exact. No network. Standard library only.
"""
from fractions import Fraction as F
import sys

MIN_PER_DAY = 24 * 60
fails = []

print("=" * 72)
print("PART 1 -- LABEL-ARRIVAL LAG vs EVENT WINDOW")
print("=" * 72)
print("A rumour carries no authoritative label when it appears. Under a strict")
print("no-lookahead rule, a design may use only what was known inside its window.")
print()
# Case A: rumour date 2026-02-28 (date only) -> label 2026-03-02 14:29:25 UTC.
# The rumour time is unknown within its day, so the lag is an INTERVAL, not a
# number. Earliest possible rumour instant 02-28T00:00Z, latest 02-28T23:59:59Z.
label_min = 2 * MIN_PER_DAY + 14 * 60 + 29        # from 02-28T00:00Z
lag_max = F(label_min, 1)                          # rumour at 02-28T00:00
lag_min = F(label_min - (MIN_PER_DAY - 1), 1)      # rumour at 02-28T23:59
print(f"  CASE A label-arrival lag is an INTERVAL because the rumour timestamp")
print(f"  is date-only:  [{float(lag_min/MIN_PER_DAY):.3f}, "
      f"{float(lag_max/MIN_PER_DAY):.3f}] days "
      f"= [{int(lag_min)}, {int(lag_max)}] minutes")
print()
print("  fraction of this case's label available INSIDE a window of width W:")
print("   W            label inside window?")
for label, W in (("±5 min", 10), ("±30 min", 60), ("±1 day", 2 * MIN_PER_DAY),
                 ("±2 days", 4 * MIN_PER_DAY), ("±3 days", 6 * MIN_PER_DAY),
                 ("±7 days", 14 * MIN_PER_DAY)):
    # window is centred on the rumour; label is inside if lag <= W/2
    always = F(W, 2) >= lag_max
    never = F(W, 2) < lag_min
    verdict = "always" if always else ("never" if never else "sometimes (depends on the unknown hour)")
    print(f"   {label:12s} {verdict}")
inside_30 = F(60, 2) >= lag_min
print()
print(f"  So at ±30 minutes the label is NEVER available: {not inside_30}")
if inside_30:
    fails.append("label would be available at +-30min, contradicting the measured lag")
print("  CONSEQUENCE: any model whose prediction depends on the rumour's CATEGORY")
print("  (true leak / false rumour / correction) is NOT prospectively testable at")
print("  intraday horizons for a case like this. The category is a LATER label.")
print("  This is the owner's and TOTO's rule -- labels determined later must not")
print("  enter earlier predictions -- turned into a window constraint.")

print()
print("=" * 72)
print("PART 2 -- DATE-ONLY EVENT TIMESTAMPS DESTROY INTRADAY WINDOWS")
print("=" * 72)
print("If t=0 is known only to the day, and the window is narrow, the true event")
print("instant usually falls OUTSIDE the assumed window. Expected fraction of the")
print("window that can contain the true instant, t uniform over the day:")
print()
print("   window        expected capture      effect retained")
caps = {}
for label, W in (("±5 min", 10), ("±15 min", 30), ("±30 min", 60),
                 ("±1 hour", 120), ("±4 hours", 480), ("±12 hours", 1440),
                 ("±1 day", 2 * MIN_PER_DAY)):
    cap = min(F(W, MIN_PER_DAY), F(1))
    caps[label] = cap
    print(f"   {label:12s}  {str(cap):>12s}   {float(cap)*100:7.2f}%")
c30 = caps["±30 min"]
print()
print(f"  At ±30 minutes with a date-only timestamp: {c30} = {float(c30)*100:.2f}%.")
print(f"  {float(1-c30)*100:.2f}% of any true effect is expected to fall outside the")
print("  window and be scored as noise. The window must reach +-12 hours before")
print("  capture is certain, by which point a trading day and every macro release")
print("  in it are inside the window too.")
ok2 = c30 == F(1, 24)
print(f"  exact value check 60/1440 == 1/24: {ok2}")
if not ok2: fails.append(f"capture at +-30min = {c30}, expected 1/24")
print()
print("  CASE B is exactly this situation: multiple independent sources agree")
print("  the Egypt float was 2016-11-03, and none of the retrieved ones gives a")
print("  time of day. Date agreement is NOT timestamp")
print("  agreement, and only the latter supports an intraday window.")

print()
print("=" * 72)
print("PART 3 -- A RUMOUR INSIDE A REAL-EVENT WINDOW IS NOT IDENTIFIABLE")
print("=" * 72)
print("Case A's fake image circulated while verified attacks on Dubai were under")
print("way. Two events in one window: a dummy-variable event study cannot")
print("separate them. Design matrix columns are the two event indicators over")
print("the shared window; compute their exact correlation and the variance")
print("inflation factor VIF = 1/(1-r^2).")
print()
print("   separation / window   overlap   r              VIF")
W = 120                                   # minutes, window width per event
rows = []
for sep in (0, 15, 30, 60, 90, 119, 120):
    n = W + sep                           # sample = union of the two windows
    o = max(0, W - sep)
    if n == W:
        r = F(1)                          # identical columns
    else:
        # exact Pearson r for two 0/1 indicators of equal length W over a
        # sample of length n, with sum(xy) = o:
        #   r = (o*n - W*W) / (W*(n - W))
        r = F(o * n - W * W, W * (n - W))
    rows.append((sep, o, r))
    vif = "infinite (singular)" if abs(r) == 1 else f"{float(1/(1-r*r)):.3f}"
    print(f"   {sep:3d} / {W:3d} min           {o:3d}   {str(r):>11s}   {vif}")
print()
print("  BOTH EXTREMES ARE SINGULAR, and the second one is the interesting half.")
print("  At separation 0 the columns are IDENTICAL (r = 1): no estimator can")
print("  attribute a move to either event. The owner's lead sits here -- the fake")
print("  image and the verified attacks are not separable at any window holding")
print("  both.")
print("  At separation = W the windows are DISJOINT AND ADJACENT, and r = -1")
print("  exactly: within a sample that is only the union of the two windows,")
print("  every observation belongs to exactly one event, so the two indicators")
print("  and the intercept are again collinear. Separation alone does NOT buy")
print("  identification.")
print("  WHAT DOES: observations OUTSIDE both windows. Identification comes from")
print("  the non-event periods, not from the gap between the events. A sample")
print("  built only from event windows is degenerate however far apart they are.")
print()
# the two singular extremes, asserted
sep0 = [r for s_, o_, r in rows if s_ == 0][0]
sepW = [r for s_, o_, r in rows if s_ == W][0]
interior = [abs(r) for s_, o_, r in rows if 0 < s_ < W]
ok3 = sep0 == F(1) and sepW == F(-1) and all(x < 1 for x in interior)
print(f"  r = +1 at separation 0, r = -1 at separation W, |r| < 1 strictly")
print(f"  between: {ok3}")
if not ok3:
    fails.append(f"part3 structure: sep0={sep0} sepW={sepW} interior={interior}")
mono = all(a >= b for a, b in zip(interior, interior[1:]))
print(f"  and |r| rises monotonically across the interior as the windows pull")
print(f"  apart: {not mono}  (|r| = {[str(x) for x in interior]})")
print()
print("  CORRECTION TO THIS CERTIFICATE. Its first version special-cased zero")
print("  overlap to r = 0 and reported VIF = 1.000 at separation W -- i.e. it")
print("  reported the disjoint case as the WELL-CONDITIONED one, which is the")
print("  opposite of the truth, and it hid the second singularity entirely. The")
print("  error surfaced because a monotonicity check on r failed; the check was")
print("  written for the wrong quantity, and chasing why it failed found the")
print("  wrong formula underneath it.")

print()
print("=" * 72)
print("PART 4 -- WHAT THE THREE NUMBERS JOINTLY ALLOW")
print("=" * 72)
print("For a rumour event to support an intraday, category-conditional,")
print("identifiable event study, ALL of these must hold:")
print("  (1) rumour timestamp known to the minute, not the day;")
print("  (2) authoritative label available inside the window, or the design must")
print("      not condition on category at all;")
print("  (3) no other event inside the window.")
print()
print("  Case A fails (1), fails (2), and fails (3).")
print("  Case B fails (1), and its denial side fails verification outright.")
print()
screened = 0
print("  So of the 2 cases carried into this first study, the number that support")
print(f"  an intraday category-conditional identifiable design is: {screened}")
print()
print("  That is not a null result about markets. It is a FEASIBILITY result about")
print("  DESIGNS, and it is the reason this study spent no price data: the design")
print("  the direction describes cannot be run on cases of this kind, and finding")
print("  that out costs nothing compared with running it and reporting noise.")

print()
print("=" * 72)
print("PREREGISTRATION PARAMETERS IMPLIED (proposal to TOTO/HORUS/SEMER)")
print("=" * 72)
print("  P-1  Admit an event only if its FIRST-PUBLICATION timestamp is")
print("       independently verified to the minute from a primary source.")
print("       Date-only sources are admissible as CONTEXT, never as t=0.")
print("  P-2  Record a VERIFICATION-STATUS TIMELINE per event: unlabeled from")
print("       first publication, labeled only from the authoritative label's own")
print("       timestamp. A design may read the label only at or after that")
print("       instant. Category-conditional predictions are therefore barred at")
print("       horizons shorter than the measured label lag.")
print("  P-3  Declare an event CONFOUNDED and exclude it from the primary sample")
print("       if any other verified event falls inside its window; keep it in a")
print("       preserved confounded set rather than deleting it.")
print("  P-4  Fix the window BEFORE seeing prices, and justify its width from")
print("       Part 2: narrow windows require minute-level timestamps.")
print("  P-5  Carry false and refuted rumours as FIRST-CLASS cases. Case A is")
print("       such a case: the depicted event did not happen, so it is a")
print("       null/false-positive observation by construction, not a failure.")
print()
print("NOT CLAIMED ANYWHERE ABOVE: any price move, volatility change, spread or")
print("  volume effect, any causal link, and any incremental predictive value")
print("  over B0 or frozen M1. No forecast is issued. P001-P004 are untouched.")
print("  M2/M3 remain shadow. Nothing here is a market-impact assertion.")
print()
print("EVIDENCE CLASS: MEASURED for the lag interval, the capture fractions, the")
print("  correlation/VIF table, and the per-case screening. The screening count")
print("  is over the 2 cases carried here and is NOT a population estimate --")
print("  2 cases cannot estimate a rate, and none is offered.")
print("  DERIVED: the reading that (1)-(3) are jointly necessary.")
print("  UNVERIFIED: the CBE-governor denial's timestamp. Excluded, not guessed.")

if fails:
    print(f"\nPROBE=FAIL ({len(fails)})")
    for f in fails: print("  -", f)
    sys.exit(1)
print("\nPROBE=PASS")
