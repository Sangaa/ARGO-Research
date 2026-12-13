#!/usr/bin/env python3
"""
H2 (my weaker hypothesis): the 8/8 agreement is explained by the crosswalk
being coarse enough that agreement is near-forced.

Test it honestly instead of assuming it.

Frozen HORUS label space (5 labels, from the record's own synthesis):
  WITHIN_SCOPE_REUSE, CONDITIONAL_METHOD_REUSE, NEW_BRIDGE_REQUIRED,
  NOT_ESTABLISHED, NOT_ASSESSABLE
R02 summary buckets (3): documented bridge, conditional method reuse,
  claim not established.

Crosswalk as published:
  WITHIN_SCOPE_REUSE        -> bridge
  CONDITIONAL_METHOD_REUSE  -> conditional
  NEW_BRIDGE_REQUIRED       -> not established
  NOT_ESTABLISHED           -> not established
  NOT_ASSESSABLE            -> (no bucket; would not match any case)
"""
from itertools import product
from fractions import Fraction

LABELS = ["WITHIN_SCOPE_REUSE", "CONDITIONAL_METHOD_REUSE",
          "NEW_BRIDGE_REQUIRED", "NOT_ESTABLISHED", "NOT_ASSESSABLE"]
MAP = {"WITHIN_SCOPE_REUSE": "bridge",
       "CONDITIONAL_METHOD_REUSE": "conditional",
       "NEW_BRIDGE_REQUIRED": "not_established",
       "NOT_ESTABLISHED": "not_established",
       "NOT_ASSESSABLE": None}

# R02 summary bucket per case, as published.
CASES = {"C1": "not_established", "C2": "conditional", "C3": "bridge",
         "C4": "not_established", "C5": "not_established",
         "C6": "not_established", "C7": "not_established",
         "C8": "not_established"}
# Frozen HORUS label per case, as published in the crosswalk table.
FROZEN = {"C1": "NEW_BRIDGE_REQUIRED", "C2": "CONDITIONAL_METHOD_REUSE",
          "C3": "WITHIN_SCOPE_REUSE",  "C4": "NEW_BRIDGE_REQUIRED",
          "C5": "NEW_BRIDGE_REQUIRED", "C6": "NEW_BRIDGE_REQUIRED",
          "C7": "NOT_ESTABLISHED",     "C8": "NOT_ESTABLISHED"}

print("1. Does the published crosswalk actually score 8/8 as a match?")
m = sum(MAP[FROZEN[c]] == CASES[c] for c in CASES)
print(f"   matches = {m} of {len(CASES)}   (reproduces the record's claim: {m==8})")

print("\n2. Bucket concentration")
from collections import Counter
bc = Counter(CASES.values())
for k, v in bc.most_common():
    print(f"   {k:<17} {v} of 8")

print("\n3. P(8/8) if the frozen reader had labelled uniformly at random")
p = Fraction(1)
for c in CASES:
    k = sum(1 for L in LABELS if MAP[L] == CASES[c])   # labels mapping to this bucket
    p *= Fraction(k, len(LABELS))
print(f"   P(all 8 match) = {p} = {float(p):.3e}")
print("   -> coarseness alone does NOT explain 8/8.  H2 refuted as sole cause.")

print("\n4. Residual real loss: which distinctions can the crosswalk NOT detect?")
collapsed = {}
for L, b in MAP.items():
    if b: collapsed.setdefault(b, []).append(L)
for b, ls in collapsed.items():
    if len(ls) > 1:
        print(f"   bucket '{b}' absorbs {len(ls)} distinct frozen labels: {', '.join(ls)}")
n_affected = sum(1 for c in CASES if len(collapsed.get(CASES[c], [])) > 1)
used = Counter(FROZEN[c] for c in CASES if len(collapsed.get(CASES[c], [])) > 1)
print(f"   cases sitting in a non-injective bucket: {n_affected} of 8")
print(f"   and the frozen reader actually used {len(used)} different labels there: {dict(used)}")
print("   -> on those cases a genuine NEW_BRIDGE_REQUIRED vs NOT_ESTABLISHED")
print("      disagreement is UNDETECTABLE by construction, and the frozen reader")
print("      did draw that distinction. Agreement was scored at a resolution")
print("      COARSER than the frozen coding itself.")
