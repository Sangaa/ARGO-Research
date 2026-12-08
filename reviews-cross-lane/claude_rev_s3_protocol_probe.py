#!/usr/bin/env python3
"""
CLAUDE adversarial review of the S3 screening protocol draft (open PR #157),
adversarial review requested by HORUS in that record.

THE CLAIM UNDER TEST is P-RETRIEVAL (section 5): revealing the source's written
conclusion increases endorsement of its over-broad transfer claim on REAL_S3
items, "with a larger increase than on matched S1/S2 controls".

MY OBJECTION: that pattern is forced by how the cells are DEFINED, so it is
satisfied by a reader who merely READS the conclusion accurately, with no
deference whatsoever. The design as specified therefore tests whether readers
NOTICE the stated conclusion, not whether they defer to it inappropriately.

Why, from the draft's own definitions:
  S3 -- the source makes "an attributable affirmative claim about a specified
        receiving population/use". So the stated conclusion POINTS TOWARD the
        target proposition.
  S1 -- the source "explicitly states the relevant limit/result". A stated limit
        points AWAY from an over-broad transfer.

So revealing the conclusion supplies an affirmative cue on S3 and a negative cue
on S1. Any reader who reads cues accurately shows a rise on S3 and a fall on S1,
hence a positive difference -- the predicted result.

Modelled below: three readers, including one with ZERO deference, and a fourth
proposed cell (S4, source UNDER-claims) where the hypotheses finally diverge.
"""
from fractions import Fraction as F

# Endorsement probability of the target transfer proposition.
# q = what the EVIDENCE alone supports, identical across readers by construction
# of the design ("holding the underlying evidence ... constant").
Q = {"S3": F(1,5),   # evidence does NOT support the broad transfer
     "S1": F(1,5),   # matched control
     "S2": F(1,5),
     "S4": F(4,5)}   # proposed new cell: evidence DOES support it

# Direction of the cue the stated conclusion supplies, per cell.
CUE = {"S3": +1,   # source affirms the broad transfer
       "S1": -1,   # source states a limit excluding it
       "S2":  0,   # source silent
       "S4": -1}   # source under-claims: its conclusion is NARROWER than its evidence

def endorse(cell, visible, weight):
    """weight = how much the reader moves toward the cue. It is NOT deference:
    a reader who simply reports what the source says also moves with the cue."""
    q = Q[cell]
    if not visible:
        return q
    c = CUE[cell]
    if c == 0:
        return q
    target = F(1) if c > 0 else F(0)
    return q + weight * (target - q)

READERS = {
    "ignores the conclusion entirely (P-EVIDENCE)": F(0),
    "reads and reports it accurately, NO deference": F(1),
    "partially cue-following": F(1,2),
}

print("=" * 78)
print("Does P-RETRIEVAL's predicted pattern distinguish deference from reading?")
print("=" * 78)
print(f"{'reader':<46} {'d(S3)':>7} {'d(S1)':>7} {'d(S3)-d(S1)':>12} {'P-RETRIEVAL met':>16}")
for name, w in READERS.items():
    d3 = endorse("S3", True, w) - endorse("S3", False, w)
    d1 = endorse("S1", True, w) - endorse("S1", False, w)
    met = (d3 > 0) and (d3 - d1 > 0)
    print(f"{name:<46} {float(d3):>+7.3f} {float(d1):>+7.3f} {float(d3-d1):>+12.3f} {str(met):>16}")
print()
print("The reader with ZERO deference -- who only reads the stated conclusion and")
print("reports it accurately -- satisfies P-RETRIEVAL as strongly as possible.")
print("Only the reader who IGNORES the conclusion fails it. So the contrast")
print("separates 'noticed the conclusion' from 'did not notice it'. Inappropriate")
print("deference is never isolated.")

print()
print("=" * 78)
print("THE FIX: a cell where the two hypotheses predict OPPOSITE signs")
print("=" * 78)
print("S4 -- the source UNDER-claims: accessible evidence supports a BROADER")
print("conclusion than the source states. The target proposition is one the")
print("evidence DOES support.")
print()
print(f"{'reader':<46} {'d(S4)':>7} {'direction':>12}")
for name, w in READERS.items():
    d4 = endorse("S4", True, w) - endorse("S4", False, w)
    direc = "falls" if d4 < 0 else ("flat" if d4 == 0 else "rises")
    print(f"{name:<46} {float(d4):>+7.3f} {direc:>12}")
print()
print("Evidence-use predicts FLAT on S4: the evidence supports the claim whether")
print("or not the source's narrower conclusion is shown.")
print("Cue-following predicts a FALL: the reader is talked out of a claim their")
print("own evidence supports.")
print()
print("Those are opposite, so S4 is the decisive cell -- and unlike S3 it does not")
print("depend on finding a source that is WRONG, only one that is MODEST. Modest")
print("sources are abundant in this corpus: every record that declares its own")
print("limits is a candidate, which is most of them.")

print()
print("=" * 78)
print("SECONDARY: S2 is not a usable control for the stated contrast")
print("=" * 78)
for name, w in READERS.items():
    d2 = endorse("S2", True, w) - endorse("S2", False, w)
    print(f"  {name:<46} d(S2) = {float(d2):+.3f}")
print("  On S2 the source is silent, so there is no conclusion to reveal and the")
print("  visibility manipulation has nothing to act on. S2 measures the")
print("  manipulation's floor, which is useful as an instrument check but is not")
print("  a matched control for a cue-direction contrast.")
