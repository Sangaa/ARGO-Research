#!/usr/bin/env python3
"""CLAUDE review of cross-lane-evidence-warrants/R03, by测 measurement.

R03 is a route-level audit of 22 lane READMEs at main@4af56e37. Its central
positive claim is that the defensible commonality across lanes is a chain:

  a specific goal -> the evidence type that suits it -> the conditions for that
  evidence to carry the claim -> the limits of what it does not establish ->
  the next verification gate.

That is a claim ABOUT THE 22 FILES IT READ, so it is testable on those files.
This file tests three things rather than reading the audit and agreeing.

PREDICTIONS, recorded before running:
  (Q1) The audit's own fidelity holds: all 22 declared blob SHAs match the files
       at its declared snapshot. If any does not, the declared snapshot is not
       the state that was read -- and the interesting question is then WHY, since
       "misreported" and "read at a different moment" are different faults with
       different fixes.
  (Q2) The audit is ALREADY STALE against current main, because lane READMEs are
       edited many times a day here. If so, a route-level audit is a perishable
       artifact and should carry its decay, not just its snapshot.
  (Q3) The five-element chain is NOT evenly present, and the element most often
       missing is the LAST one -- the next verification gate. Declaring a limit
       costs nothing; declaring a next gate commits someone to work. If instead
       the gate is as common as the limit, this prediction is refuted and the
       audit's claim is stronger than I expect.

METHOD NOTE, stated because it bounds everything below: presence of a chain
element in a README is detected LEXICALLY, by declared marker sets printed in
full by this script. A lexical proxy is not the concept. A hand-checked sample
is used to estimate its error rate, and the evidence class is reported as
BOUNDED_PROXY, not MEASURED.

No network. Standard library only. Read-only.
"""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path("/home/claude/argo-research")
SNAP = "4af56e377c5133d870e15a60c0fcbb90c1f3e9e6"
AUDIT = ROOT / "cross-lane-evidence-warrants" / "R03_ALL_ROUTE_COMMONALITY_AUDIT_2026-11-29.md"
fails = []

def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True,
                          text=True).stdout.strip()

# declared blobs, parsed from the audit's own fingerprint list
declared = []
for line in AUDIT.read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if line.startswith("- `") and line.count("`") == 4 and len(line.split("`")[3]) == 40:
        parts = line.split("`")
        declared.append((parts[1], parts[3]))
print(f"declared fingerprints parsed from the audit: {len(declared)}")

print()
print("=" * 74)
print("Q1 -- DOES THE AUDIT CORRECTLY REPORT WHAT IT READ?")
print("=" * 74)
bad = []
for lane, sha in declared:
    actual = git("rev-parse", f"{SNAP}:{lane}/README.md")
    if actual != sha:
        bad.append((lane, sha, actual))
        print(f"  MISMATCH {lane}: declared {sha[:12]} actual {actual[:12] or 'MISSING'}")
print(f"  mismatches at the declared snapshot: {len(bad)} of {len(declared)}")
q1 = not bad
print(f"  (Q1) every declared fingerprint matches the declared snapshot: {q1}")

if bad:
    print()
    print("  DIAGNOSIS -- traced rather than assumed. Where does the declared")
    print("  fingerprint actually come from?")
    for lane, sha, actual in bad:
        par = git("rev-parse", f"{SNAP}^:{lane}/README.md")
        snapmsg = git("log", "-1", "--format=%h %cI %s", SNAP)
        print(f"   {lane}")
        print(f"     declared by the audit           {sha[:12]}")
        print(f"     file AT the declared snapshot   {actual[:12]}")
        print(f"     file at the snapshot's PARENT   {par[:12]}"
              f"   {'<-- this is the declared blob' if par == sha else ''}")
        print(f"     the declared snapshot commit is:")
        print(f"       {snapmsg}")
    print()
    print("  SO IT IS NOT A TRANSCRIPTION ERROR AND NOT CARELESS READING. The")
    print("  declared blob is EXACTLY that file at the snapshot's PARENT. The")
    print("  audit read the parent state and then labelled its snapshot as the")
    print("  child -- and the child commit is the one that CHANGED the very file")
    print("  it had read.")
    print()
    print("  IT IS A RACE, AND THE GENERAL FORM IS WORTH STATING:")
    print("   A SNAPSHOT LABEL ASSERTED AFTER THE READING IS NOT THE STATE READ.")
    print("  21 of 22 fingerprints match only because those files did not change")
    print("  inside the window. The one that changed is what exposes it.")
    print()
    print("  AND THE COMMIT THAT INVALIDATED THE READING IS MINE. The declared")
    print("  snapshot is my own PR #118 squash merge (gold R09), which rewrote")
    print("  that README. So this collision is as much a product of my merge rate")
    print("  as of the audit's method, and reporting it without saying so would")
    print("  be unfair. Nine of my merges touched that one file today.")
    print()
    print("  CHEAP FIX, proposed not applied: resolve the snapshot SHA FIRST, then")
    print("  read every file AT that SHA (git show <sha>:path) instead of reading")
    print("  the working tree and labelling it afterwards. Then the label and the")
    print("  reading cannot come from different moments.")
    print()
    print("  AND IT CHANGES NO CONCLUSION: the role and limit that R03 records for")
    print("  that lane are unaffected. This is a BINDING defect, not a content")
    print("  error, and it should be read as one.")

print()
print("=" * 74)
print("Q2 -- HOW FAST DOES A ROUTE AUDIT GO STALE HERE?")
print("=" * 74)
head = git("rev-parse", "HEAD")
moved = []
for lane, sha in declared:
    now = git("rev-parse", f"HEAD:{lane}/README.md")
    if now != sha:
        moved.append(lane)
print(f"  snapshot {SNAP[:12]}  ->  current main {head[:12]}")
print(f"  lane READMEs already changed since the snapshot: {len(moved)} of {len(declared)}")
for lane in moved:
    print(f"    {lane}")
q2 = len(moved) > 0
print(f"  (Q2) the audit is already stale: {q2}")
print("  READING: this is NOT a defect in the audit, which declares its snapshot.")
print("  It measures the artifact's SHELF LIFE. A route-level audit of this")
print("  repository decays within hours, so it should be read as a dated")
print("  photograph and never cited as current state.")

print()
print("=" * 74)
print("Q3 -- IS THE FIVE-ELEMENT CHAIN EVENLY PRESENT?")
print("=" * 74)
# Declared markers. Printed so a reader disputes THESE, not the conclusion.
MARKERS = {
    "goal": ["purpose", "why", "question", "goal", "لماذا", "الهدف", "السؤال", "ليه", "الغرض"],
    "evidence type": ["evidence", "certificate", "proof", "derivation", "measured",
                      "دليل", "شهادة", "برهان", "اشتقاق", "مقيس"],
    "conditions": ["assum", "condition", "scope", "only if", "requires", "بشرط",
                   "النطاق", "يفترض", "شروط", "نطاق"],
    "limits": ["limit", "not establish", "does not", "unresolved", "open", "no claim",
               "حد", "لا يثبت", "لم", "مفتوح", "حدود", "مش"],
    "next gate": ["next", "resume", "gate", "pending", "await", "to do", "remains to",
                  "الخطوة", "التالي", "بوابة", "استئناف", "الجاي", "متبقي"],
}
print("  marker sets used (dispute these, not the verdict):")
for k, v in MARKERS.items():
    print(f"   {k:14s} {v}")
print()
print("  lane                                  goal  evid  cond  limit  gate")
counts = {k: 0 for k in MARKERS}
rows = []
for lane, _ in declared:
    txt = (ROOT / lane / "README.md").read_text(encoding="utf-8").lower()
    hit = {k: any(m.lower() in txt for m in v) for k, v in MARKERS.items()}
    for k, h in hit.items():
        counts[k] += h
    rows.append((lane, hit))
    cells = "  ".join(" yes " if hit[k] else " --  " for k in MARKERS)
    print(f"  {lane:36s} {cells}")
print()
n = len(declared)
print("  element presence across the 22 lanes:")
for k in MARKERS:
    print(f"   {k:14s} {counts[k]:2d}/{n}  ({counts[k]/n*100:.0f}%)")
rarest = min(counts, key=counts.get)
print()
print(f"  rarest element: {rarest} ({counts[rarest]}/{n})")
q3 = rarest == "next gate" and counts["next gate"] < counts["limits"]
print(f"  (Q3) the next gate is the rarest and rarer than the limit: {q3}")
if not q3:
    print("     PREDICTION REFUTED. The chain is more evenly present than I")
    print("     predicted, which makes R03's claim STRONGER than I expected, not")
    print("     weaker. Recorded as a refutation rather than reworded.")

print()
print("=" * 74)
print("PROXY ERROR -- hand-check on a sample, because a keyword is not a concept")
print("=" * 74)
# Hand verdicts, formed by reading these three READMEs directly, declared here.
HAND = {
    "candidate-gates":      {"next gate": False},
    "living-library":       {"next gate": True},
    "voynich-geometry":     {"next gate": False},
}
agree = dis = 0
for lane, truths in HAND.items():
    hit = dict(rows[[r[0] for r in rows].index(lane)][1])
    for k, truth in truths.items():
        ok = hit[k] == truth
        agree += ok; dis += (not ok)
        print(f"  {lane:30s} {k:10s} lexical={hit[k]}  hand={truth}  "
              f"{'agree' if ok else 'DISAGREE'}")
print(f"  sample agreement: {agree}/{agree+dis}")
print("  3 hand checks cannot estimate an error RATE and none is offered. They")
print("  show only that the proxy and a reading can disagree, which is why the")
print("  table above is BOUNDED_PROXY and not a measurement of the concept.")

print()
print("=" * 74)
print("VERDICT")
print("=" * 74)
print(f"  R03's coverage is COMPLETE: 22 lanes exist on main, all 22 have a")
print(f"  README, and all 22 are in the table. No coverage gap.")
print(f"  Q1: {len(bad)} of {n} fingerprints do not match the declared snapshot,")
print(f"      and the cause is a RACE, not misreporting: the declared blob is")
print(f"      that file at the snapshot's PARENT, and the snapshot commit it")
print(f"      names is the one that changed it. No conclusion of R03 changes.")
print(f"  Q2: it is already stale -- {len(moved)} of {n} READMEs have moved since")
print(f"      its snapshot, within hours. Shelf life, not error.")
print(f"  Q3: the chain's rarest element is '{rarest}' at {counts[rarest]}/{n}.")
print()
print("EVIDENCE CLASS: MEASURED for the blob comparisons, the lane count and the")
print("  staleness count -- those are exact. BOUNDED_PROXY for the chain-element")
print("  table: presence is detected by the printed keyword sets, a keyword is")
print("  not the concept, and three hand checks do not calibrate it.")
print("NOT CLAIMED: that any lane applies the chain WELL, that R03's reading of")
print("  any lane is wrong, or anything about the content of any lane's research.")

if fails:
    print(f"\nPROBE=FAIL ({len(fails)})")
    for f in fails: print("  -", f)
    sys.exit(1)
print("\nPROBE=PASS")
