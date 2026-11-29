#!/usr/bin/env python3
"""R09 -- the event in R05 was the WRONG RUMOUR, and the right one is a candidate.

ARGO's morning delta (2026-11-29) raised three corrections to R05. This file
handles them by computation and by going back to the sources.

CORRECTION 1, and it is the serious one. R05 used a February/March 2026
Burj Khalifa FIRE image (Full Fact, SynthID, Iran-missile context) as "the
owner's lead". ARGO said identity was not established and must not be assumed
without matching lineage. ARGO was right, and more so than it stated: searching
for a NOVEMBER circulation finds a DIFFERENT rumour --

  THE OWNER'S ACTUAL RUMOUR: an AI-generated VIDEO claiming an EARTHQUAKE hit
  Dubai and collapsed the Burj Khalifa. X post, 27 November 2026 (date only in
  the fact-check). Fact-checked by whatthefact.app on 27 November 2026 at
  14:54:56 UTC. Six AI detectors flagged it; Hive v3 scored 0.997; the clip
  carries a creator watermark; the tower falls as one rigid piece. Crucially:
  NO EARTHQUAKE OCCURRED -- fact-checkers and Volcano Discovery seismic records
  show no significant quake in the area, the strongest recent being M4.3 in
  November 2025.

  R05's case: AI-generated IMAGE of the tower ON FIRE, Facebook 28 February
  2026, Full Fact 2 March 2026 14:29:25 UTC, SynthID watermark, circulating
  while VERIFIED Iranian missile and drone attacks targeted Dubai.

Different artifact, different medium, different alleged cause, different date,
different context. R05's "Case A" was a COMPARATOR of the same family, not the
owner's event, and R05 should not have equated them.

CORRECTION 2, accepted: 1/24 is the probability that a POINT event falls inside
a centred window under uniform timing. It is NOT the fraction of a market effect
missed. A persistent or anticipatory response needs a response kernel, which
this lane does not have.

CORRECTION 3: already handled in R07, which tested rather than adopted it. This
file adds what ARGO's own formula proves, which is more than ARGO claimed.

AND HORUS's R08, published while this was being written, catches two things in
the earlier records that are accepted here and tested in PART 7:
  (H1) R06's two endpoint LABELS are swapped -- the post at 00:00 is the
       EARLIEST post and therefore gives the LARGEST age, not the smallest. R07
       assigned them correctly in its own code but did NOT flag R06's reversal.
  (H2) R05's table reported r = 1 for identical windows on the union-only
       sample. There both indicator columns are constant, so Pearson r is
       UNDEFINED, not 1, and a VIF built from it is undefined too. Singularity
       must be reported from MATRIX RANK. (The r = 1 value IS correct once
       non-event rows are present, which is the case PART 3 computes, and HORUS
       says so too.)

No price data. No forecast. No market claim. Exact rationals. Standard library.
"""
from fractions import Fraction as F
import sys

fails = []
MIN_PER_DAY = 1440

print("=" * 76)
print("PART 1 -- THE TWO RUMOURS ARE NOT THE SAME EVENT")
print("=" * 76)
EVENTS = {
    "R05 case (Feb/Mar, FIRE image)": dict(
        medium="still image", cause="fire, amid Iranian missile/drone attacks",
        post_date="2026-02-28", post_time=None,
        label_src="Full Fact", label="2026-03-02T14:29:25Z",
        label_min_from_post_day_start=F(2*MIN_PER_DAY) + F(14*60) + F(29) + F(25, 60),
        real_event_cooccurring=True,
        real_event="verified Iranian missile and drone attacks targeting Dubai",
    ),
    "owner's rumour (Nov, EARTHQUAKE video)": dict(
        medium="video", cause="earthquake in Dubai",
        post_date="2026-11-27", post_time=None,
        label_src="whatthefact.app", label="2026-11-27T14:54:56Z",
        label_min_from_post_day_start=F(14*60) + F(54) + F(56, 60),
        real_event_cooccurring=False,
        real_event="none -- no earthquake occurred (seismic records; strongest "
                   "recent M4.3 in Nov 2025)",
    ),
}
for name, e in EVENTS.items():
    print(f"\n  {name}")
    print(f"    medium          {e['medium']}")
    print(f"    alleged cause   {e['cause']}")
    print(f"    first public    {e['post_date']}  (time of day: "
          f"{e['post_time'] or 'NOT GIVEN by the fact-check'})")
    print(f"    label           {e['label']}  ({e['label_src']})")
    print(f"    co-occurring verified real event: {e['real_event']}")
distinct = len({(e["medium"], e["cause"], e["post_date"]) for e in EVENTS.values()})
print(f"\n  distinct (medium, cause, date) triples: {distinct} of {len(EVENTS)}")
print("  => NOT the same event. R05 equated a comparator with the owner's lead.")
if distinct != len(EVENTS):
    fails.append("the two events did not come out distinct")

print()
print("=" * 76)
print("PART 2 -- LABEL-ARRIVAL LAG IS NOT A CONSTANT OF THE PHENOMENON")
print("=" * 76)
print("Both posts are date-only, so each lag is an interval. For the November")
print("case the post must PRECEDE its label, which bounds it more tightly than a")
print("full day.")
print()
print("  event                                     lag interval (minutes)")
lags = {}
for name, e in EVENTS.items():
    hi = e["label_min_from_post_day_start"]
    # the post lies in [day start, min(day end, label instant))
    lo = F(0) if hi < MIN_PER_DAY else hi - MIN_PER_DAY
    lags[name] = (lo, hi)
    print(f"  {name:42s} ({float(lo):.4f}, {float(hi):.4f}]")
    print(f"  {'':42s} = ({float(lo/MIN_PER_DAY):.6f}, "
          f"{float(hi/MIN_PER_DAY):.6f}] days")
nov_lo, nov_hi = lags["owner's rumour (Nov, EARTHQUAKE video)"]
feb_lo, feb_hi = lags["R05 case (Feb/Mar, FIRE image)"]
print()
print(f"  November upper bound {float(nov_hi):.2f} min vs February lower bound "
      f"{float(feb_lo):.2f} min")
disjoint = nov_hi < feb_lo
print(f"  the two intervals do not even overlap: {disjoint}")
print(f"  ratio of upper bounds: {float(feb_hi/nov_hi):.2f}x")
print()
print("  CONSEQUENCE, and it reverses an R05 conclusion for the owner's case:")
print("  R05 said a category-conditional prediction is untestable intraday")
print("  because the label arrives days later. For the OWNER'S actual rumour the")
print("  label arrives the SAME DAY, at most 894.93 minutes after the post and")
print("  possibly within minutes of it. A window of a few hours CAN contain it.")
print("  Label lag must be measured PER EVENT; it is not a property of rumours.")
if not disjoint:
    fails.append("lag intervals overlapped, contradicting the stated contrast")

print()
print("=" * 76)
print("PART 3 -- WHAT ARGO'S OWN FORMULA PROVES, FOR EVERY SAMPLE SIZE")
print("=" * 76)
print("ARGO gives r = (N*o - w^2) / (w*(N-w)) for two equal windows of width w")
print("with overlap o in a sample of size N, and notes that at w=120, o=0, N=360")
print("the value is -1/2 with full rank -- not the -1 that R05 reported for the")
print("union-only sample. Confirmed, and R07 had already measured it. Now put")
print("o = w into the same formula:")
print()
w = 120
print("   o = w (IDENTICAL windows)        o = 0 (DISJOINT windows)")
all_one = True
for N in (240, 360, 1200, 10**6):
    ri = F(N*w - w*w, w*(N-w))
    rd = F(N*0 - w*w, w*(N-w))
    vd = "SINGULAR" if abs(rd) == 1 else f"VIF {float(1/(1-rd*rd)):.4f}"
    print(f"   N={N:<9d} r = {str(ri):<4s} SINGULAR     r = {str(rd):<6s} {vd}")
    if ri != 1: all_one = False
print()
print("  r = (N*w - w^2)/(w*(N-w)) = w*(N-w)/(w*(N-w)) = 1 identically, for every")
print(f"  N > w. identical windows give r = 1 at every N tested: {all_one}")
print("  So ARGO's correction hands over the PROOF of the claim it was")
print("  qualifying. R07 measured non-identification at k up to 10^4 and labelled")
print("  it DERIVED; this is EXACT and holds for ALL N. Overlap is not a sampling")
print("  problem, and no amount of non-event data repairs it.")
if not all_one:
    fails.append("identical-window identity r=1 did not hold")

print()
print("  AND THIS MATTERS DIFFERENTLY FOR THE TWO CASES:")
print("   Feb/Mar case: a verified real event (the attacks) co-occurs, so the")
print("     overlap regime applies and the design is unidentified.")
print("   November case: NO earthquake occurred, so there is NO verified")
print("     co-occurring event to overlap with. The obstruction R05 reported")
print("     DOES NOT APPLY to the owner's actual rumour.")

print()
print("=" * 76)
print("PART 4 -- FEASIBILITY, RESCREENED ON THE RIGHT EVENT")
print("=" * 76)
print("The three conditions from R05, as reworded by R07:")
print("  (1) first-publication timestamp verified to the minute from a primary source")
print("  (2) authoritative label available inside the window, or no category conditioning")
print("  (3) no verified event whose window OVERLAPS this one")
print()
rows = [
    ("R05 case (Feb/Mar)", "FAIL - date only", "FAIL - label is days later",
     "FAIL - attacks co-occur", "reject"),
    ("owner's (November)", "OPEN - not in the fact-check, but an X post carries "
     "minute precision, so it is RECOVERABLE from the primary source",
     "PASS for a multi-hour window - label at most 894.93 min after the post",
     "PASS - no earthquake occurred", "CANDIDATE"),
]
for name, c1, c2, c3, verdict in rows:
    print(f"  {name}")
    print(f"    (1) {c1}")
    print(f"    (2) {c2}")
    print(f"    (3) {c3}")
    print(f"    => {verdict}")
print()
print("  R05 screened BOTH its cases to reject and concluded 'zero of two'. On the")
print("  owner's ACTUAL rumour the verdict is CANDIDATE, not reject, and the one")
print("  open condition is RECOVERABLE rather than absent. Getting the event")
print("  identity wrong made the feasibility answer worse than the truth.")

print()
print("=" * 76)
print("PART 5 -- CORRECTION 2, ACCEPTED AND RESTATED")
print("=" * 76)
print("R05 wrote that 95.83% of any true effect is expected to fall outside a")
print("+-30-minute window and be scored as noise. That is wrong as stated.")
print()
print("  what 1/24 IS:      P(a POINT event instant falls inside a centred")
print("                     +-30-minute window | instant uniform over its day)")
print("  what it IS NOT:    the fraction of a market response that is missed")
print()
print("  The two coincide only if the response is an instantaneous impulse at the")
print("  event instant. A persistent response outlives the window and is partly")
print("  captured even when the instant is missed; an anticipatory response")
print("  begins before it. Converting timestamp uncertainty into lost effect")
print("  therefore REQUIRES a response kernel, which this lane does not have and")
print("  which R05 did not estimate. The capture probability stands; the effect")
print("  claim is withdrawn.")

print()
print("=" * 76)
print("PART 6 -- CANDIDATE EVENT SAMPLE, AS ASKED")
print("=" * 76)
print("ARGO asked for a candidate timestamped event sample with public source")
print("evidence and matched controls, and not a forecast or retrospective labels.")
print()
print("  FAMILY: repeated AI-generated Burj Khalifa destruction rumours. At least")
print("  three distinct instances are documented in public fact-checks: the")
print("  February/March fire image, the November earthquake video, and an earlier")
print("  similar collapse video VERA Files covered. A repeated rumour about ONE")
print("  fixed subject is the useful shape, because subject-specific factors are")
print("  held constant across instances by construction.")
print()
print("  PER EVENT, to collect before any price data is touched:")
print("   - primary post URL and its own minute/second timestamp (NOT the")
print("     fact-check's), with the platform's timezone recorded")
print("   - first authoritative label, its publisher and its own timestamp")
print("   - the label verdict and the detection evidence behind it")
print("   - whether any VERIFIED real event's window overlaps this one, named")
print("   - retrievability status of every cited source, checked and dated")
print()
print("  MATCHED CONTROLS, two kinds:")
print("   A. same subject, no rumour: dates with no circulating claim about the")
print("      same subject. Holds the subject fixed.")
print("   B. verified real event, no rumour: the February/March attacks are a")
print("      real event on the same locale. Separates 'real event' from 'rumour")
print("      about an event'.")
print()
print("  DISCIPLINE CARRIED FORWARD: no retrospective label may enter a prediction")
print("  made before that label's own timestamp (P-2). No forecast is issued here.")
print()
print("  AND A MEASURED OBSTACLE, reported as a bounded observation and NOT a rate:")
print("   of the secondary sources I tried to retrieve for these cases, 3 did not")
print("   respond (an Ahram article, Newschecker, Archyde) and 2 did (Full Fact,")
print("   whatthefact). Source retrievability must be captured AT COLLECTION TIME,")
print("   because it decays. 5 attempts cannot estimate a rate and none is offered.")

print()
print("=" * 76)
print("PART 7 -- HORUS's TWO CATCHES, ACCEPTED AND TESTED")
print("=" * 76)
print("(H1) which post time gives which extremum")
print("  age A = T - t is DECREASING in t, so the endpoints swap under the map.")
for lbl, t_off in (("post at 02-28 00:00 (EARLIEST post)", F(0)),
                   ("post approaching 03-01 00:00 (LATEST post)", F(MIN_PER_DAY))):
    T = F(2*MIN_PER_DAY) + F(14*60) + F(29) + F(25, 60)
    print(f"   {lbl:44s} age = {float(T - t_off):9.4f} min")
print("  => EARLIEST post gives the LARGEST age. R06 labels 2309.4167 as the")
print("     'earliest possible post' value; that is the LATEST post's age. The")
print("     labels are swapped, exactly as HORUS says.")
print("  R07's own code had it right (cont_hi = label, commented 'post at 00:00")
print("  -> largest age'), but R07 did NOT flag R06's reversal. Computing it")
print("  correctly is not the same as catching someone else's mislabelling, and")
print("  a review that only reproduces the interval AS A SET will miss it.")
print()
print("(H2) report singularity from RANK, not from a correlation value")

def exact_rank(rows):
    """Exact rank over the rationals by fraction-free elimination."""
    M = [[F(v) for v in r] for r in rows]
    rank, R = 0, 0
    for c in range(len(M[0])):
        piv = next((i for i in range(R, len(M)) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[R], M[piv] = M[piv], M[R]
        for i in range(len(M)):
            if i != R and M[i][c] != 0:
                f = M[i][c] / M[R][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[R])]
        R += 1
        rank += 1
    return rank

def design(o, sep, k):
    """[1, x1, x2] rows: two windows of width w, overlap o, plus k non-event rows."""
    rows = []
    n = w + sep
    for t in range(n):
        rows.append((1, 1 if t < w else 0, 1 if sep <= t < sep + w else 0))
    rows.extend((1, 0, 0) for _ in range(k))
    return rows

print("   case                                      rank of [1,x1,x2]   identified?")
cases = [("identical windows, union-only sample", 0, 0, 0),
         ("identical windows, + 1 non-event row", 0, 0, 1),
         ("identical windows, + 1000 non-event rows", 0, 0, 1000),
         ("disjoint windows, union-only sample", 0, w, 0),
         ("disjoint windows, + 1 non-event row", 0, w, 1),
         ("half overlap, union-only sample", 0, w // 2, 0)]
rank_rows = []
for name, _o, sep, k in cases:
    rows = design(_o, sep, k)
    rk = exact_rank(rows)
    ok = rk == 3
    rank_rows.append((name, rk, ok))
    print(f"   {name:42s}        {rk}            {'yes' if ok else 'NO'}")
print()
print("  Identical windows: rank 1 on the union-only sample -- both indicators")
print("  ARE the intercept -- and rank 2 once non-event rows appear, never 3. So")
print("  the two event effects are never separable, at any k. Same conclusion as")
print("  PART 3, now stated the way HORUS asks: from RANK, which is defined")
print("  everywhere, instead of from a correlation that is undefined when a")
print("  column is constant.")
ident_never_3 = all(not ok for name, rk, ok in rank_rows if name.startswith("identical"))
disj_fixed = any(ok for name, rk, ok in rank_rows
                 if name.startswith("disjoint") and "1 non-event" in name)
print(f"  identical windows never reach rank 3: {ident_never_3}")
print(f"  one non-event row brings the disjoint case to full rank: {disj_fixed}")
if not ident_never_3: fails.append("identical windows reached full rank")
if not disj_fixed: fails.append("disjoint case not repaired to full rank")
print()
print("  NOTE: full rank is not an effect. Rank says the parameters are")
print("  separately estimable; it says nothing about whether any effect exists,")
print("  and HORUS states that too. Nothing here measures a market.")

print()
print("=" * 76)
print("VERDICT")
print("=" * 76)
if not fails:
    print("  ARGO's correction 1 is upheld and is the serious one: R05 used the")
    print("  wrong rumour. The owner's actual lead is a different artifact with a")
    print("  different alleged cause on a different date, and on it TWO of R05's")
    print("  three obstructions do not hold -- the label arrives the same day and")
    print("  no real earthquake occurred to confound it. The owner's event is a")
    print("  CANDIDATE, and the single open condition is recoverable from the")
    print("  primary post rather than absent.")
    print("  Correction 2 is accepted: the capture probability is not an effect")
    print("  fraction, and the effect claim is withdrawn.")
    print("  Correction 3 was already tested in R07, and ARGO's own formula proves")
    print("  the identical-window case exactly for all N, upgrading R07's measured")
    print("  result to algebra.")
else:
    print("  CHECKS FAILED -- the write-up must be corrected before publication.")

print()
print("EVIDENCE CLASS: MEASURED for the event comparison, both lag intervals, the")
print("  r = 1 identity at every N tested, and the rescreening table.")
print("  DERIVED for the reading that the November case is a candidate: it rests")
print("  on an X post carrying minute precision, which is true of the platform but")
print("  was NOT retrieved here. The primary post has not been opened.")
print("  NOT ESTABLISHED: any market effect, for any case. No price data was used.")
print("SCOPE: three public fact-checks and one seismic-record citation. No")
print("  independent seismic verification, no primary-post retrieval, no forecast,")
print("  and nothing about any market.")

if fails:
    print(f"\nPROBE=FAIL ({len(fails)})")
    for f in fails: print("  -", f)
    sys.exit(1)
print("\nPROBE=PASS")
