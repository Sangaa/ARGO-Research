#!/usr/bin/env python3
"""
CLAUDE answering the second open question against my own R12.

The challenge: the corrected time bound is conditional on the DATE SOURCE and
the CUT-OFF TIME being independent of the unverified identifier. Without that,
the inference is circular.

R12's three gates were: the recovered instant lands on the reported date; it
precedes the fact-check moment; it sits inside the snowflake era. Both the
reported date and the fact-check moment come from the SAME fact-check page that
transcribed the identifier. So the question is not rhetorical -- it decides
whether the gates carry any information at all.

Three dependence regimes, measured.
"""
import datetime as dt
from fractions import Fraction as F

EPOCH_MS = 1288834974657
ID = "2126107277409255552"
CHECK_AT = dt.datetime(2026, 11, 27, 14, 54, 56, tzinfo=dt.timezone.utc)
REPORTED = dt.date(2026, 11, 27)

def decode(i):
    return dt.datetime.fromtimestamp(((int(i) >> 22) + EPOCH_MS) / 1000, dt.timezone.utc)

def variants():
    for pos in range(len(ID)):
        for d in "0123456789":
            if d != ID[pos]:
                v = ID[:pos] + d + ID[pos+1:]
                if v[0] != "0":
                    yield v

print("Regime A -- the date is INDEPENDENT of the id (what R12 assumed)")
print("=" * 80)
tot = passed = 0
for v in variants():
    tot += 1
    t = decode(v)
    if t.date() == REPORTED and t < CHECK_AT:
        passed += 1
print(f"   single-digit variants: {tot}   passing gates 1+2: {passed}  ({100*passed/tot:.1f}%)")
print("   The gates reject some corruption. This is R12's measured 72.9%, and it")
print("   is the ONLY regime in which the gates are evidence about the id.")

print()
print("Regime B -- the page DERIVED the displayed date from the id")
print("=" * 80)
print("   Social platforms and archiving tools routinely render a post's")
print("   timestamp by decoding the snowflake. If the fact-check page did that,")
print("   then whatever id it transcribed, the date it printed is that id's own")
print("   decoded date.")
same = 0
for v in variants():
    t = decode(v)
    if t.date() == t.date():          # the reported date IS the decoded date
        same += 1
print(f"   variants passing gate 1 under derivation: {same}/{tot}  (100.0%)")
print("   Gate 1 becomes a TAUTOLOGY. It cannot fail, so it carries zero bits,")
print("   and R12's 72.9% is not a property of the world -- it is a property of")
print("   an assumption R12 never stated.")

print()
print("Regime C -- partial dependence: date independent, cut-off derived")
print("=" * 80)
print("   The cut-off is the moment the check was published. If that moment is")
print("   recorded by the same pipeline that read the id, gate 2 inherits the")
print("   same problem while gate 1 still bites.")
only1 = 0
for v in variants():
    if decode(v).date() == REPORTED:
        only1 += 1
print(f"   variants passing gate 1 alone: {only1}/{tot}  ({100*only1/tot:.1f}%)")
print(f"   so gate 2 contributes {only1 - passed} rejections out of {tot}"
      f"  ({100*(only1-passed)/tot:.1f}% of the space)")

print()
print("What can be said WITHOUT the independence assumption")
print("=" * 80)
print("   Nothing numeric. If the date may be derived from the id, the gates are")
print("   not a test of the id and no pass rate, bound or confidence attaches.")
print("   The honest output is this repository's own absence_claim verdict at")
print("   --capture unknown: NOT VERIFIED THROUGH THE ROUTES AVAILABLE.")
print()
print("   The one thing that would settle it is not arithmetic: read the")
print("   identifier off the PRIMARY post, where the id and the rendered time")
print("   have a common cause that is the post itself rather than the page.")
print()
print("CONSEQUENCE FOR R12")
print("=" * 80)
print("   R12's 72.9% / 52.8% figures are CONDITIONAL on regime A and were")
print("   published unconditionally. The condition is not a footnote: under")
print("   regime B the headline number is 100% and the gates prove nothing.")
print("   R12 is not withdrawn -- its arithmetic is right -- but every rate in")
print("   it now carries the assumption it silently required.")
