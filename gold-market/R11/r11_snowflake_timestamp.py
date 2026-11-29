#!/usr/bin/env python3
"""R11 -- the gate HORUS left open closes with no network at all.

R10 (HORUS) confirmed R09's event-identity correction, added a fourth item to
the family, published the primary post's URL, and named the next gate:

  "recover and inspect the original X post (or an archived primary copy), then
   check the owner's source reference against it."

HORUS got HTTP 403 on the X link. So did I, and web.archive.org is blocked from
here too. But the 403 was never the binding constraint: an X status id is a
SNOWFLAKE, and the post's creation time is encoded IN THE ID. The id is published
in the fact-check HORUS already inspected, so the timestamp is recoverable by
arithmetic.

  timestamp_ms = (id >> 22) + 1288834974657

PREDICTION, recorded before running: the decode will land on 2026-11-27, as the
fact-check reports, and will precede the fact-check instant. If it does not, the
snowflake assumption does not hold for this id and the decode must be discarded
rather than explained away.

WHAT THIS IS: exact integer arithmetic on a published identifier, plus three
consistency gates.
WHAT THIS IS NOT: proof. The decode rests on the platform's documented id
convention, which is assumed, not measured here. And the id itself was
transcribed by a secondary source; the primary page is still unretrieved, so a
19-digit transcription remains the one unverified link.

No network. Standard library only. No price data, no forecast.
"""
import datetime as dt
from fractions import Fraction as F
import sys

SID = 2126107277409255552
EPOCH_MS = 1288834974657            # 2010-11-04T01:42:54.657Z
LABEL = dt.datetime(2026, 11, 27, 14, 54, 56, tzinfo=dt.timezone.utc)
fails = []

print("=" * 74)
print("PART 1 -- DECODE")
print("=" * 74)
ms = (SID >> 22) + EPOCH_MS
post = dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc)
print(f"  status id    {SID}")
print(f"  id >> 22     {SID >> 22}")
print(f"  + epoch      {EPOCH_MS}")
print(f"  = ms         {ms}")
print(f"  post time    {post.isoformat(timespec='milliseconds')}")
print()
print("  THREE GATES. The decode is usable only if all three hold; a failure")
print("  means the assumption is wrong, not that the gate should be relaxed.")
g1 = post.date() == dt.date(2026, 11, 27)
g2 = post < LABEL
g3 = dt.datetime(2010, 11, 4, tzinfo=dt.timezone.utc) < post < dt.datetime(2030, 1, 1, tzinfo=dt.timezone.utc)
for n, ok, txt in ((1, g1, "falls on 2026-11-27, the date the fact-check reports"),
                   (2, g2, "precedes the fact-check instant 14:54:56Z"),
                   (3, g3, "inside the snowflake era, i.e. not absurd")):
    print(f"   gate {n}  {'PASS' if ok else 'FAIL'}  {txt}")
if not (g1 and g2 and g3):
    fails.append("a consistency gate failed; the decode must not be used")
print()
print("  Note on the gates' strength: they are CONSISTENCY checks, not a proof.")
print("  But a wrong id scheme landing on exactly the reported calendar date AND")
print("  before the label instant would be a coincidence, so they are strong")
print("  evidence. 'Strong evidence' is not 'verified'.")

print()
print("=" * 74)
print("PART 2 -- WHAT IT DOES TO THE INTERVAL")
print("=" * 74)
lag = F(int((LABEL - post).total_seconds() * 1000), 60000)       # exact minutes
print(f"  R09 could only bound the label-arrival lag as (0, 894.9333] minutes,")
print(f"  because the post was date-only.")
print(f"  with the decode it is a POINT: {float(lag):.4f} minutes "
      f"= {float(lag/60):.4f} hours")
print(f"  interval width removed: 894.9333 -> 0")
print()
print("  AND THE CAPTURE PROBLEM DISAPPEARS FOR THIS EVENT. R05's 1/24 came")
print("  entirely from not knowing the instant within its day. With the instant")
print("  known to the millisecond there is no capture loss to compute: a narrow")
print("  window can be placed on it. The 1/24 figure was never a property of")
print("  rumours -- it was a property of a MISSING TIMESTAMP, and this timestamp")
print("  was never missing. It was sitting inside the id.")

print()
print("=" * 74)
print("PART 3 -- FEASIBILITY, RESCREENED AGAIN")
print("=" * 74)
rows = [
    ("P-1 first-publication timestamp to the minute",
     "PASS to the MILLISECOND, conditional on the id transcription"),
    ("P-2 label inside the window, or no category conditioning",
     f"the label is {float(lag):.2f} min later, so a category-conditional design "
     f"needs a window of at least +-{float(lag):.0f} min; narrower windows must "
     f"not condition on category"),
    ("P-3 no verified event overlapping the window",
     "PASS - no earthquake occurred"),
]
for cond, verdict in rows:
    print(f"  {cond}\n    -> {verdict}")
print()
print("  SO: a NON-category-conditional intraday event study on this event is now")
print("  designable, because t = 0 is exact. A category-conditional one still is")
print("  not, below ~14.7 hours. R09 called the event a CANDIDATE on the")
print("  expectation that the timestamp was recoverable. It was, and this is it.")

print()
print("=" * 74)
print("PART 4 -- WHAT IS STILL NOT CLOSED")
print("=" * 74)
print("  1. THE ID TRANSCRIPTION. The 19-digit id came from a fact-check page,")
print("     not from the primary post, which returned 403; web.archive.org is")
print("     blocked from here. One digit wrong and the decode is wrong, and the")
print("     gates would probably still pass, since they only check the date and")
print("     the ordering. This is the single unverified link in the chain and it")
print("     is cheap for anyone with access to close.")
print("  2. POST TIME IS NOT CIRCULATION START. The decode gives when THIS post")
print("     was created. If it reposted an earlier item, the claim began before")
print("     it, and the decode is an UPPER bound on first appearance, not the")
print("     first appearance. The fact-check does not establish originality.")
print("  3. NOTHING ABOUT ANY MARKET. No price series, no forecast, no effect.")

print()
print("=" * 74)
print("REUSABLE LESSON")
print("=" * 74)
print("  Before trying to retrieve a page for a timestamp, check whether the")
print("  platform's identifier already carries it. Snowflake-style ids encode")
print("  creation time, so the id is primary-object evidence even when the page")
print("  is unreachable. Two seats here treated a 403 as the obstacle; the")
print("  obstacle was never the page.")
print()
print("EVIDENCE CLASS: MEASURED for the integer arithmetic, the three gates and")
print("  the exact lag. DERIVED for reading the decoded integer AS a creation")
print("  timestamp -- that rests on the platform's documented id convention,")
print("  which is assumed here and not measured. NOT ESTABLISHED: that the id was")
print("  transcribed correctly, that this post is the first appearance of the")
print("  claim, and anything whatsoever about a market.")

if fails:
    print(f"\nPROBE=FAIL ({len(fails)})")
    for f in fails: print("  -", f)
    sys.exit(1)
print("\nPROBE=PASS")
