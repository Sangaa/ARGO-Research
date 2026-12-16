"""CLAUDE review of gold-market R06 and R08: the date-only information age,
re-derived exactly rather than read.

R08 (HORUS) corrects R06's endpoint-to-event assignment and its rounding. Every
number in both records is an exact rational, so nothing here needs floating
point: ages are computed in whole seconds with `datetime`, and minutes and days
as `Fraction`. Each record's stated endpoints are then compared against that
derivation, and each stated endpoint is checked for whether it encloses the true
interval (outward) or cuts into it (inward).

Usage: python3 -I claude_rev_gold_r06_r08_timing_20261216.py [R06 path] [R08 path]
  default: the two records under this file's repository root.
A verdict requires that both records were read: an absent file or an off-pin blob
prints UNVERIFIED and exits 2, never PASS.
Exit 0 = every row as expected, 1 = a row is not, 2 = nothing could be read.
"""
import hashlib, pathlib, sys
from datetime import datetime, timezone
from fractions import Fraction as F

VERDICT = 'GOLD_R06_R08_TIMING'
PINS = {
    'gold-market/R06/R06_2026-11-29_TIMING_REVIEW_CORRECTIONS.md':
        '9de636af2ef4123d16f430f5a156e4a403c151de',
    'gold-market/R08/R08_2026-11-29_HORUS_CLOUD_REVIEW_AND_TIMING_ERRATA.md':
        'a32c98bbfa66ba7f39a66a01e948400cfbf1fbc3',
}


def blob(raw):
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()


def unverified(reason):
    print('%s=UNVERIFIED (%s)' % (VERDICT, reason))
    sys.exit(2)


rels = list(PINS)
if len(sys.argv) > 2:
    paths = [pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()]
else:
    root = pathlib.Path(__file__).resolve().parent.parent.parent
    paths = [root / r for r in rels]
absent = [str(p) for p in paths if not p.is_file()]
if absent:
    unverified('record unreadable: %s' % ', '.join(absent))
BLOBS = {rel: blob(p.read_bytes()) for rel, p in zip(rels, paths)}
off = {rel: BLOBS[rel] for rel in rels if BLOBS[rel] != PINS[rel]}
if off:
    unverified('record is not the pinned blob: %s'
               % '; '.join('%s is %s not %s' % (r, off[r], PINS[r]) for r in off))
TEXT = {rel: p.read_text(encoding='utf-8') for rel, p in zip(rels, paths)}

rows = []


def row(name, expected, measured, ok):
    rows.append((name, expected, measured, ok))


# --- the derivation, from the three timestamps the records themselves state ---
T = datetime(2026, 3, 2, 14, 29, 25, tzinfo=timezone.utc)      # label time
D0 = datetime(2026, 2, 28, 0, 0, 0, tzinfo=timezone.utc)       # first instant of the date
D1 = datetime(2026, 3, 1, 0, 0, 0, tzinfo=timezone.utc)        # first instant of the next date
a_max = int((T - D0).total_seconds())      # oldest: post at the START of the date
a_inf = int((T - D1).total_seconds())      # infimum: post approaching the END of the date
a_min_lattice = int((T - (D1 - __import__('datetime').timedelta(seconds=1))).total_seconds())

row('D1_continuous_seconds', 'A in (138565, 224965] seconds',
    'inf=%d max=%d' % (a_inf, a_max), a_inf == 138565 and a_max == 224965)
row('D2_minutes_as_exact_rationals', '(27713/12, 44993/12] minutes',
    'inf=%s max=%s' % (F(a_inf, 60), F(a_max, 60)),
    F(a_inf, 60) == F(27713, 12) and F(a_max, 60) == F(44993, 12))
row('D3_one_second_lattice', '[138566, 224965] seconds, i.e. [2309.43333..., 3749.41666...] min',
    'min=%d max=%d min_min=%s' % (a_min_lattice, a_max, F(a_min_lattice, 60)),
    a_min_lattice == 138566 and F(a_min_lattice, 60) == F(138566, 60))
row('D4_no_leap_day_in_2026', 'the date 2026-02-28 is followed by 2026-03-01',
    '(D1-D0)=%d s' % int((D1 - D0).total_seconds()), int((D1 - D0).total_seconds()) == 86400)

# --- R08's first claim: R06 assigns the endpoints to the wrong events ---
r06 = TEXT[rels[0]]
earliest_line = next((l for l in r06.splitlines() if 'earliest possible post' in l), '')
latest_line = next((l for l in r06.splitlines() if 'latest possible post' in l), '')
r06_says_earliest_is_small = '2309.4167' in earliest_line
r06_says_latest_is_large = '3749.4167' in latest_line
# The truth: a post at the START of the date is the OLDEST at the label.
row('R08_C1_reversal_is_real',
    "R06 ties 2309.4167 to the earliest post and 3749.4167 to the latest; the derivation says the reverse",
    'r06_earliest=%r r06_latest=%r derived_max_at_D0=%s min'
    % ('2309.4167' if r06_says_earliest_is_small else '?',
       '3749.4167' if r06_says_latest_is_large else '?', F(a_max, 60).limit_denominator(1)),
    r06_says_earliest_is_small and r06_says_latest_is_large
    and F(a_max, 60) > F(a_inf, 60))

# --- R08's outward enclosure, checked digit by digit ---
lo4, hi4 = F(23094166, 10000), F(37494167, 10000)   # 2309.4166 / 3749.4167
row('R08_C2_outward_enclosure_is_outward',
    '[2309.4166, 3749.4167] encloses the exact minutes interval on both sides',
    'lo<=inf: %s  hi>=max: %s' % (lo4 <= F(a_inf, 60), hi4 >= F(a_max, 60)),
    lo4 <= F(a_inf, 60) and hi4 >= F(a_max, 60))
row('R08_C3_four_decimals_is_the_tightest_outward',
    'no larger 4-decimal lower bound and no smaller 4-decimal upper bound still encloses',
    'lo+1e-4>inf: %s  hi-1e-4<max: %s'
    % (lo4 + F(1, 10000) > F(a_inf, 60), hi4 - F(1, 10000) < F(a_max, 60)),
    lo4 + F(1, 10000) > F(a_inf, 60) and hi4 - F(1, 10000) < F(a_max, 60))

# --- R08's instant-capture probability, and the misreading it refuses ---
row('R08_C4_capture_probability', '60/1440 = 1/24 exactly',
    '%s' % F(60, 1440), F(60, 1440) == F(1, 24))

# --- the finding: R06's DAY interval is rounded inward at its lower end, and
# --- R08's erratum corrects the minutes but never mentions the days.
day_lo_stated, day_hi_stated = F(1603762, 1000000), F(2603762, 1000000)
day_lo_true, day_hi_true = F(a_inf, 86400), F(a_max, 86400)
row('NEW_F1_r06_day_interval_lower_end_is_inward',
    'the stated 1.603762 days is ABOVE the true infimum, so it cuts into the interval',
    'stated=%s true=%s cuts_in=%s' % (float(day_lo_stated), float(day_lo_true),
                                      day_lo_stated > day_lo_true),
    day_lo_stated > day_lo_true)
row('NEW_F2_r06_day_interval_upper_end_is_outward',
    'the stated 2.603762 days is at or above the true maximum',
    'stated=%s true=%s' % (float(day_hi_stated), float(day_hi_true)),
    day_hi_stated >= day_hi_true)
gap_seconds = float((day_lo_stated - day_lo_true) * 86400)
row('NEW_F3_the_cut_is_immaterial',
    'the amount cut off is well under one second, so no conclusion moves',
    'cut=%.6f s' % gap_seconds, 0 < gap_seconds < 1)
row('NEW_F4_r08_does_not_mention_the_day_interval',
    "R08 corrects R06's minutes and endpoint labels and never names the day interval",
    'r08 mentions 1.603762: %s ; mentions "day": %s'
    % ('1.603762' in TEXT[rels[1]], 'days' in TEXT[rels[1]]),
    '1.603762' not in TEXT[rels[1]])

# --- what R06 says about its own rounding, quoted rather than paraphrased ---
row('CTX_r06_claims_outward_rounding',
    'R06 states the safe form is an outward-rounded interval',
    'phrase present: %s' % ('outward-rounded interval' in r06),
    'outward-rounded interval' in r06)

print()
fails = 0
for name, expected, measured, ok in rows:
    print('[%s] %-44s expected: %-74s measured: %s'
          % ('ok' if ok else 'FAIL', name, expected, measured))
    fails += 0 if ok else 1
print()
for rel in rels:
    print('READ %s  %s' % (BLOBS[rel], rel))
print()
print('%s=%s (%d rows, %d not as expected)'
      % (VERDICT, 'PASS' if fails == 0 else 'FAIL (%d)' % fails, len(rows), fails))
print('SCOPE: the interval arithmetic of R06 and R08 only, re-derived from the')
print('  three timestamps both records state, in whole seconds and exact')
print('  rationals. It does NOT verify that the label time or the first-post')
print('  date are what any source says, and it establishes nothing about gold')
print('  prices, any market effect, or the rumour itself.')
sys.exit(0 if fails == 0 else 1)
