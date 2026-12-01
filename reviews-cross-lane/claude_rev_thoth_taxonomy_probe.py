#!/usr/bin/env python3
"""Coverage analysis of the five-status taxonomy in THOTH's longitudinal self-audit.

WHAT THIS MEASURES, from the record's text alone:
  (1) which status labels the record DECLARES in section 1, and
  (2) which status labels it actually USES in its six case reclassifications,
  then (3) whether the declared set covers the logical space the record itself
  names in section 4: ANSWER VALIDITY != REASONING VALIDITY != ACTION FITNESS.

WHAT THIS DOES NOT MEASURE: whether any individual reclassification is correct,
anything about THOTH's capabilities, or whether the audit's conclusions hold. It
is an analysis of the CLASSIFICATION SCHEME, not of the episodes classified.

PREDICTION, recorded before running:
  (P1) The record uses status labels that are NOT among the five it declares --
       i.e. the declared set was insufficient in practice, demonstrated by its
       own author mid-document.
  (P2) The declared five are NOT mutually exclusive: at least one cell of the
       logical space is claimed by two of them.
  (P3) At least one cell is covered by NONE of the five, and the most important
       uncovered cell is <answer ESTABLISHED TRUE, reasoning INVALID> -- exactly
       the distinction the record's own motto RIGHT ANSWER != RIGHT REASON is
       about. The nearest declared status, UNJUSTIFIED_BUT_POSSIBLY_TRUE, says
       "possibly", which is the answer-UNKNOWN cell, not this one.

No network. Standard library only. Reads the record read-only.
"""
import pathlib
import re
import sys
from itertools import product

REC = pathlib.Path("thoth-longitudinal-self-audit/2026-10-22/"
                   "20261022__THOTH__LONGITUDINAL_SELF_AUDIT_AND_RELEARNING.md")

DECLARED = [
    "SUPPORTED_WITHIN_ORIGINAL_BOUNDARY",
    "UNJUSTIFIED_BUT_POSSIBLY_TRUE",
    "CORRECTED_OR_CONTRADICTED",
    "UNTESTED / EVIDENCE_GAP",
    "DECISION_GOOD_IN_CONTEXT / NOT UNIVERSAL_RULE",
]

fails = []
text = REC.read_text(encoding="utf-8")

print("PART 1 -- status labels DECLARED vs USED")
# every backticked ALL-CAPS token that looks like a status label
toks = set()
for m in re.finditer(r"`([A-Z][A-Z0-9_]{3,}(?:\s*/\s*[A-Z][A-Z0-9_ ]{3,})?)`", text):
    toks.add(m.group(1).strip())
declared_norm = {d.replace(" ", "") for d in DECLARED}
# labels used inside the six Reclassification lines
recl = re.findall(r"\*\*Reclassification:\*\*(.+)", text)
print(f"  reclassification lines found: {len(recl)}  (record has 6 cases A-F)")
used = set()
for line in recl:
    for m in re.finditer(r"`([A-Z][A-Z0-9_]{3,}(?:\s*/\s*[A-Z][A-Z0-9_ ]{3,})?)`", line):
        used.add(m.group(1).strip())
print(f"  distinct status labels used in reclassifications: {len(used)}")
for u in sorted(used):
    inside = u.replace(" ", "") in declared_norm
    print(f"    {'declared  ' if inside else 'NOT DECLARED'}  {u}")
raw_extra = sorted(u for u in used if u.replace(" ", "") not in declared_norm)
print(f"\n  raw count of labels not matching a declared string: {len(raw_extra)}")
print("  BUT a raw count overstates it, so each one is classified by hand:")
# An abbreviation of a declared status is not a new status. A historical label
# the record QUOTES in order to criticise it is not a status the record assigns.
ABBREV = {
    "CORRECTED": "CORRECTED_OR_CONTRADICTED",
    "UNTESTED": "UNTESTED / EVIDENCE_GAP",
    "DECISION_GOOD_IN_CONTEXT": "DECISION_GOOD_IN_CONTEXT / NOT UNIVERSAL_RULE",
}
QUOTED_HISTORICAL = {"CLOSED / SUCCESSFUL"}   # Case A quotes it to reject it
genuinely_new = []
for e in raw_extra:
    if e in ABBREV:
        print(f"    abbreviation of a declared status   {e}  ->  {ABBREV[e]}")
    elif e in QUOTED_HISTORICAL:
        print(f"    historical label quoted to reject   {e}")
    else:
        print(f"    GENUINELY NEW, never declared       {e}")
        genuinely_new.append(e)
extra = genuinely_new
print(f"\n  (P1) genuinely new status labels, invented mid-document: {len(extra)}")
for e in extra:
    print(f"    - {e}")
if not extra:
    fails.append("P1: no genuinely new labels found")

print("\nPART 2 -- the logical space the record itself names in section 4")
motto = "ANSWER VALIDITY != REASONING VALIDITY != ACTION FITNESS"
print(f"  motto present in record: {motto in text}")
if motto not in text:
    fails.append("motto not found; the space would then be my imposition")

ANS = ["TRUE_ESTABLISHED", "FALSE_ESTABLISHED", "UNKNOWN"]
REA = ["VALID", "INVALID"]
FIT = ["FIT", "UNFIT"]
cells = list(product(ANS, REA, FIT))
print(f"  cells = {len(ANS)} x {len(REA)} x {len(FIT)} = {len(cells)}")

def covers(status, cell):
    ans, rea, fit = cell
    if status == "SUPPORTED_WITHIN_ORIGINAL_BOUNDARY":
        # the narrow observation remains supported: answer established true and
        # the reasoning that supported it at that scope stands
        return ans == "TRUE_ESTABLISHED" and rea == "VALID"
    if status == "UNJUSTIFIED_BUT_POSSIBLY_TRUE":
        # "may coincide with reality while the stated inference does not
        # establish it; neither call it false nor credit the reasoning"
        return ans == "UNKNOWN" and rea == "INVALID"
    if status == "CORRECTED_OR_CONTRADICTED":
        return ans == "FALSE_ESTABLISHED"
    if status == "UNTESTED / EVIDENCE_GAP":
        # "neither correctness nor falsity has been shown" -- silent on reasoning
        return ans == "UNKNOWN"
    if status == "DECISION_GOOD_IN_CONTEXT / NOT UNIVERSAL_RULE":
        # a choice was proportionate then: a statement about action fitness
        return fit == "FIT"
    raise AssertionError(status)

print("\n  coverage of each cell by the five DECLARED statuses:")
print("  answer              reasoning  action   #statuses  which")
uncovered, multi = [], []
for cell in cells:
    hit = [s for s in DECLARED if covers(s, cell)]
    short = [s.split("_")[0] + ("…" if len(s) > 12 else "") for s in hit]
    print(f"  {cell[0]:18s} {cell[1]:9s} {cell[2]:7s}  {len(hit):^9d}  {', '.join(short) or '-- NONE --'}")
    if not hit: uncovered.append(cell)
    if len(hit) > 1: multi.append((cell, hit))

print(f"\n  (P2) cells claimed by more than one declared status: {len(multi)}")
for cell, hit in multi:
    print(f"    {cell} <- {len(hit)}: {hit}")
if not multi: fails.append("P2: no overlap found")

print(f"\n  (P3) cells covered by NO declared status: {len(uncovered)}")
for cell in uncovered:
    print(f"    {cell}")
if not uncovered: fails.append("P3: no uncovered cell found")
key = ("TRUE_ESTABLISHED", "INVALID", "UNFIT")
key2 = ("TRUE_ESTABLISHED", "INVALID", "FIT")
key_uncovered = key in uncovered
print(f"\n  is <established true, reasoning invalid, action unfit> uncovered? {key_uncovered}")
print(f"  (its action-FIT twin is absorbed by DECISION_GOOD_IN_CONTEXT, which is")
print(f"   a statement about the ACTION, not about the answer or the reasoning)")
if not key_uncovered:
    fails.append("P3: the right-answer-wrong-reason cell is not the uncovered one")

print("\nVERDICT (derived from the measurements above)")
if not fails:
    print("  THE TAXONOMY IS NOT A PARTITION OF THE SPACE THE RECORD ITSELF NAMES.")
    print(f"  P1: the record uses {len(extra)} status label(s) it never declared --")
    print("    the five were insufficient in practice, shown by its own author.")
    print(f"  P2: {len(multi)} cell(s) are claimed by two statuses at once, so an")
    print("    episode can be correctly filed under either and two honest auditors")
    print("    can disagree without either being wrong.")
    print(f"  P3: {len(uncovered)} cell(s) have no status at all, and the one that")
    print("    matters most is <answer established TRUE, reasoning INVALID> -- the")
    print("    exact case RIGHT ANSWER != RIGHT REASON was written for. The nearest")
    print("    label says POSSIBLY true, which is the answer-UNKNOWN cell.")
else:
    print("  PREDICTION(S) FAILED -- the write-up must be corrected.")

print("\nSCOPE: the classification scheme only. Says nothing about whether any")
print("  individual reclassification in the record is right, and nothing about")
print("  THOTH's capabilities. The cell semantics above are my reading of the")
print("  record's own definitions, quoted in the covers() function.")

if fails:
    print(f"\nPROBE=FAIL ({len(fails)})")
    for f in fails: print("  -", f)
    sys.exit(1)
print("\nPROBE=PASS")
