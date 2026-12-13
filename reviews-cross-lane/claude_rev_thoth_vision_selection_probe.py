#!/usr/bin/env python3
"""How much headroom does "n=9 analysed of n=23 recruited" give, IF the
retention depended on the measure?

WHY THIS EXISTS. THOTH's vision/perception record flags, correctly, that the
Grosjean et al. (2012) eye-movement result it discusses "reported a conditional
n=9 analyzed after n=23 recruited". It flags it as a caveat and gives no
magnitude. This puts a number on the caveat.

WHAT IS AND IS NOT CLAIMED, and this is the whole point of the file:
  * MEASURED: what a selection-on-the-measure rule does at exactly 9-of-23,
    under a true null, for several plausible rules. This is a property of the
    numbers, computed here.
  * NOT ESTABLISHED, AND NOT ALLEGED: that this is what that paper did. The
    record states only the two counts. Real exclusion rules are usually about
    track quality, calibration loss or dropout, which may be independent of the
    effect. Nothing here is evidence about that paper's actual procedure, and no
    reader may take it as such. What is computed is the SIZE OF THE ROOM that
    those two counts leave, not a claim about what is in the room.

PREDICTION AS FIRST WRITTEN, AND THE RUN REFUTED HALF OF IT:
  (P1) "Selecting the 9 largest of 23 under a true null pushes the false-positive
       rate far above the nominal 5%."  -- REFUTED for magnitude selection. Keeping
       the 9 most EXTREME by |effect| fires at 5.00%, exactly nominal, because the
       retained set stays symmetric about zero: |.| selection inflates the sample
       SD and leaves the sample MEAN alone, and the one-sample t on the mean is
       therefore untouched. Keeping the 9 most POSITIVE fires at 98%.
  (P1') CORRECTED, and asserted below: the damage depends on whether the retention
       rule sees the SIGN. Signed selection is catastrophic; magnitude selection is
       invisible to a mean test. Two rules that a reader would lump together as
       "they kept the big ones" sit at 98% and 5%.
  (P2) HELD. Effect-blind selection (random 9 of 23) leaves the false-positive rate
       at nominal, so the ratio 9-of-23 carries no information by itself. The rule
       is what matters, and the record is right to ask what was conditional rather
       than to conclude from the counts.
  (P3) HELD in its corrected form: a rule correlated with the SIGNED effect
       interpolates between effect-blind and fully signed selection.

Pure standard library. Fixed seed. No network.
"""
import math
import random
import statistics
import sys

SEED = 20261128
N_RECRUIT, N_KEEP, TRIALS = 23, 9, 40000
ALPHA = 0.05

def t_crit(df, alpha=0.05):
    """Two-sided critical value, from a bisection on the exact t CDF."""
    def cdf(t):
        x = df / (df + t * t)
        return 1 - 0.5 * betainc_reg(df / 2, 0.5, x) if t > 0 else \
               0.5 * betainc_reg(df / 2, 0.5, x)
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if cdf(mid) < 1 - alpha / 2: lo = mid
        else: hi = mid
    return (lo + hi) / 2

def betainc_reg(a, b, x):
    """Regularised incomplete beta I_x(a,b), continued fraction (Lentz)."""
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    lbeta = math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)
    front = math.exp(math.log(x) * a + math.log(1 - x) * b - lbeta) / a
    f, c, d = 1.0, 1.0, 0.0
    for i in range(0, 300):
        m = i // 2
        if i == 0: num = 1.0
        elif i % 2 == 0: num = (m * (b - m) * x) / ((a + 2*m - 1) * (a + 2*m))
        else: num = -((a + m) * (a + b + m) * x) / ((a + 2*m) * (a + 2*m + 1))
        d = 1.0 + num * d
        if abs(d) < 1e-30: d = 1e-30
        d = 1.0 / d
        c = 1.0 + num / c
        if abs(c) < 1e-30: c = 1e-30
        f *= c * d
        if abs(1 - c * d) < 1e-12: break
    return front * (f - 1)

def one_sample_t(xs):
    n = len(xs)
    m = statistics.fmean(xs)
    sd = statistics.stdev(xs)
    return (m / (sd / math.sqrt(n))) if sd > 0 else 0.0, m

def run(rule, rng):
    """One experiment under a TRUE NULL: every subject's effect ~ N(0,1)."""
    subj = [rng.gauss(0.0, 1.0) for _ in range(N_RECRUIT)]
    if rule == "largest":                      # retain the 9 most extreme
        kept = sorted(subj, key=abs, reverse=True)[:N_KEEP]
    elif rule == "largest_signed":             # retain the 9 most positive
        kept = sorted(subj, reverse=True)[:N_KEEP]
    elif rule == "random":                     # retention independent of effect
        kept = rng.sample(subj, N_KEEP)
    elif rule == "partial":                    # quality score correlated r~.5
        scored = [(0.5 * s + 0.866 * rng.gauss(0, 1), s) for s in subj]
        kept = [s for _, s in sorted(scored, reverse=True)[:N_KEEP]]
    else:
        raise AssertionError(rule)
    t, m = one_sample_t(kept)
    return t, m, statistics.stdev(kept)

crit = t_crit(N_KEEP - 1, ALPHA)
print(f"nominal two-sided alpha = {ALPHA}, df = {N_KEEP-1}, critical |t| = {crit:.4f}")
print(f"true effect = 0 in every run.  {TRIALS} simulated experiments per rule.\n")
print("  retention rule                     false positives   mean estimate   sample SD   inflation")
res = {}
for rule, label in (("random", "random 9 of 23 (effect-blind)"),
                    ("partial", "quality score corr. r=0.5 with effect"),
                    ("largest_signed", "the 9 most positive of 23"),
                    ("largest", "the 9 most extreme of 23")):
    rng = random.Random(SEED)
    hits = 0; ests = []; sds = []
    for _ in range(TRIALS):
        t, m, sd = run(rule, rng)
        if abs(t) > crit: hits += 1
        ests.append(m); sds.append(sd)
    fpr = hits / TRIALS
    res[rule] = (fpr, statistics.fmean(ests), statistics.fmean(sds))
    print(f"  {label:36s} {fpr*100:6.2f}%        {statistics.fmean(ests):+7.4f}     "
          f"{statistics.fmean(sds):6.3f}     {fpr/ALPHA:5.1f}x")

fails = []
fpr_rand, _, sd_rand = res["random"]
fpr_part, _, sd_part = res["partial"]
fpr_big, m_big, sd_big = res["largest"]
fpr_pos, m_pos, sd_pos = res["largest_signed"]

print("\n(P1) AS FIRST WRITTEN -- REFUTED, and this is the finding:")
print(f"   most-POSITIVE of 23:  {fpr_pos*100:6.2f}%   mean {m_pos:+.4f}   SD {sd_pos:.3f}")
print(f"   most-EXTREME  of 23:  {fpr_big*100:6.2f}%   mean {m_big:+.4f}   SD {sd_big:.3f}")
print("   My prediction said BOTH would inflate. Magnitude selection does not.")
print("   MECHANISM, visible in the two columns above: |.| selection keeps a set")
print("   symmetric about zero, so it raises the sample SD while leaving the mean")
print(f"   at zero ({m_big:+.4f}); a mean test divides by that larger SD and is")
print("   therefore unmoved. Signed selection moves the mean itself.")
ok1 = (fpr_pos > 0.90) and (abs(fpr_big - ALPHA) < 0.01) and (sd_big > sd_rand)
print(f"   (P1') signed catastrophic AND magnitude at nominal AND SD inflated: {ok1}")
if not ok1: fails.append(f"P1' fpr_pos={fpr_pos} fpr_big={fpr_big} sd_big={sd_big} sd_rand={sd_rand}")

print("\n(P2) effect-blind selection leaves it at nominal:")
ok2 = abs(fpr_rand - ALPHA) < 0.01
print(f"   random 9 of 23: {fpr_rand*100:.2f}%  (nominal {ALPHA*100:.0f}%)   at nominal: {ok2}")
print("   SO THE RATIO 9-of-23 IS NOT BY ITSELF EVIDENCE OF ANYTHING.")
if not ok2: fails.append(f"P2 fpr_rand={fpr_rand}")

print("\n(P3) a rule correlated with the SIGNED effect interpolates:")
ok3 = fpr_rand < fpr_part < fpr_pos
print(f"   effect-blind {fpr_rand*100:.2f}%  <  r=0.5 {fpr_part*100:.2f}%  <  "
      f"fully signed {fpr_pos*100:.2f}%   ordered: {ok3}")
print("   (the comparison base is the SIGNED rule, not the magnitude rule --")
print("    the first version of this check used the magnitude rule and failed,")
print("    which is how the P1 refutation above was found)")
if not ok3: fails.append(f"P3 not ordered: {fpr_rand} {fpr_part} {fpr_pos}")

print("\nVERDICT (derived from the measurements above)")
if not fails:
    print("  THE RECORD'S CAVEAT IS THE RIGHT CAVEAT, AND ITS SIZE DEPENDS ENTIRELY")
    print("  ON ONE THING THE COUNTS CANNOT SHOW: WHETHER THE RULE SAW THE SIGN.")
    print(f"  retaining the 9 most POSITIVE of 23:  {fpr_pos*100:5.1f}% false positives,")
    print(f"    mean estimate {m_pos:+.3f} where the truth is 0  ({fpr_pos/ALPHA:.0f}x nominal)")
    print(f"  retaining the 9 most EXTREME of 23:   {fpr_big*100:5.2f}% -- at nominal,")
    print(f"    because the mean stays {m_big:+.3f} while the SD rises to {sd_big:.2f}")
    print(f"  a quality score correlated r=0.5 with the signed effect: {fpr_part*100:.1f}%")
    print(f"  effect-blind retention (random 9 of 23): {fpr_rand*100:.2f}%, i.e. nominal")
    print("  So 9-of-23 is not a red flag and not a clean bill. Two rules a reader")
    print("  would both describe as 'they kept the big ones' sit at 98% and 5%. The")
    print("  record asks the right question by asking what was CONDITIONAL; the ratio")
    print("  on its own cannot answer it in either direction.")
else:
    print("  PREDICTION(S) FAILED -- the write-up must be corrected.")

print("\nSCOPE, AND A HARD LIMIT")
print("  This measures what selection rules do at 9-of-23 under a true null.")
print("  It is NOT evidence about Grosjean et al. (2012) or any real study, whose")
print("  actual exclusion rule is not stated in the record and was not consulted")
print("  here. Legitimate quality-based exclusion is the 'random' row, not the")
print("  'largest' row. No claim is made or implied about that paper's conduct.")
print("  One-sample t on a single per-subject difference score; no multiplicity,")
print("  no clustering, no publication filter, normal errors.")

if fails:
    print(f"\nPROBE=FAIL ({len(fails)})")
    for f in fails: print("  -", f)
    sys.exit(1)
print("\nPROBE=PASS")
