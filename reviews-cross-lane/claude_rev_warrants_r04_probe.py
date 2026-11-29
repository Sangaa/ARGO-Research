#!/usr/bin/env python3
"""CLAUDE review of cross-lane-evidence-warrants/R04, by measurement.

R04 is the claim-level follow-up R03 promised and my R03 review asked about. It
reads ONE representative record from each of 12 lanes and reports that R03's
five-element chain still appears at the claim level.

Two things are testable and both are tested here rather than read and accepted.

  (A) FIDELITY AND THE SNAPSHOT RACE. My R03 review found that R03's declared
      fingerprint list disagreed with its own declared snapshot for one file,
      because it read the parent state and then labelled the child. I proposed
      resolving the snapshot SHA first and reading AT it. Did R04 repeat the
      race or not? This is a check on whether a finding was acted on, which is
      the only honest way to know.

  (B) SELECTION. R04's sample is ONE record per lane, CHOSEN by the auditor, and
      the finding is "the chain appears in the sample". If the chosen records are
      systematically more elaborated than the ones not chosen, the finding is
      partly an artifact of the choice. Length is an objective, non-lexical proxy
      for elaboration -- a longer record mechanically has more room to contain
      five elements -- so I compare each chosen record's size against the size
      distribution of the records NOT chosen in the same lane.

PREDICTIONS, recorded before running:
  (P1) R04 did NOT repeat the race: all 12 fingerprints match its snapshot.
  (P2) The chosen records are LONGER than their lane's median unchosen record,
       more often than not. If so, R04's "yes" is partly a selection effect and
       should be read as "the chain appears in the most elaborated record of each
       lane", which is a weaker and more accurate statement.

Length is a crude proxy for elaboration and is reported as BOUNDED_PROXY. It is
not lexical, which is its one advantage over my R03 table.

No network. Standard library. Read-only.
"""
import pathlib
import statistics
import subprocess
import sys

ROOT = pathlib.Path("/home/claude/argo-research")
SNAP = "5f0df0da4363608d1a0ec13e9a0e9c3e5b41be83"
AUDIT = ROOT / "cross-lane-evidence-warrants" / "R04_CLAIM_LEVEL_CROSS_LANE_AUDIT_2026-11-29.md"
fails = []

def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True,
                          text=True).stdout.strip()

# parse the declared table: | `path` | `blob` |
declared = []
for line in AUDIT.read_text(encoding="utf-8").splitlines():
    if line.startswith("| `") and line.count("`") == 4:
        p = line.split("`")
        if len(p[3]) == 40:
            declared.append((p[1], p[3]))
print(f"declared records parsed: {len(declared)}")

print()
print("=" * 72)
print("(A) FIDELITY -- was the snapshot race repeated?")
print("=" * 72)
bad = []
for path, sha in declared:
    actual = git("rev-parse", f"{SNAP}:{path}")
    if actual != sha:
        bad.append((path, sha, actual))
        print(f"  MISMATCH {path}")
        print(f"    declared {sha[:12]}  at snapshot {actual[:12] or 'MISSING'}")
print(f"  mismatches at R04's declared snapshot: {len(bad)} of {len(declared)}")
p1 = not bad
print(f"  (P1) R04 did NOT repeat the race: {p1}")
if p1:
    print("  CONFIRMED AND WORTH SAYING PLAINLY: R03 had one fingerprint that did")
    print("  not match its own snapshot, I traced it to reading the parent and")
    print("  labelling the child, and proposed resolving the SHA first. R04, the")
    print("  next record in the same lane, has zero mismatches across 12 files.")
    print("  The finding was acted on inside the hour. I am recording that because")
    print("  a review that only ever reports defects cannot tell anyone whether")
    print("  reporting them changes anything.")
else:
    fails.append(f"(A) {len(bad)} fingerprints mismatch R04's snapshot")

print()
print("=" * 72)
print("(B) SELECTION -- is the chosen record the most elaborated one?")
print("=" * 72)
print("One record per lane, chosen by the auditor. Compared against the records")
print("NOT chosen in the same lane, by size in bytes at the same snapshot.")
print()
print("  lane                                  chosen    lane median   rank")
rows = []
for path, _ in declared:
    lane = path.split("/")[0]
    # every .md in the lane at the snapshot, excluding READMEs
    listing = git("ls-tree", "-r", "--name-only", SNAP, lane).splitlines()
    mds = [f for f in listing if f.endswith(".md") and not f.endswith("README.md")]
    sizes = {}
    for f in mds:
        out = git("cat-file", "-s", f"{SNAP}:{f}")
        if out.isdigit():
            sizes[f] = int(out)
    if path not in sizes or len(sizes) < 2:
        print(f"  {lane:36s} {sizes.get(path,0):>7}    (only {len(sizes)} record(s); "
              f"no choice to measure)")
        continue
    mine = sizes[path]
    others = [v for k, v in sizes.items() if k != path]
    med = statistics.median(others)
    # rank 1 = largest
    rank = sorted(sizes.values(), reverse=True).index(mine) + 1
    rows.append((lane, mine, med, rank, len(sizes)))
    print(f"  {lane:36s} {mine:>7}    {med:>11.0f}   {rank}/{len(sizes)}")

if rows:
    above = sum(1 for _, m, med, _, _ in rows if m > med)
    top3 = sum(1 for _, _, _, r, n in rows if r <= 3)
    isbig = sum(1 for _, _, _, r, _ in rows if r == 1)
    print()
    print(f"  lanes where a real choice existed: {len(rows)}")
    print(f"  chosen record LONGER than the lane's median unchosen: "
          f"{above}/{len(rows)}")
    print(f"  chosen record in the lane's top 3 by size: {top3}/{len(rows)}")
    print(f"  chosen record is the lane's LONGEST: {isbig}/{len(rows)}")
    p2 = above > len(rows) / 2
    print(f"  (P2) the chosen records skew long: {p2}")
    if p2:
        print()
        print("  SO THE FINDING NEEDS A NARROWER WORDING. R04 shows the chain")
        print("  appears in the most elaborated record of each lane, not in a")
        print("  typical one. That is still worth knowing -- it says the chain is")
        print("  reachable and is reached where effort went -- but it is NOT")
        print("  evidence that the chain is the lane's normal practice, and R04's")
        print("  'yes' reads as if it were.")
        print("  The cheap repair is a second pass on a RANDOMLY drawn record per")
        print("  lane, declared before it is read, which costs the same and")
        print("  answers the stronger question.")
    else:
        print()
        print("  PREDICTION REFUTED. The chosen records do not skew long, so this")
        print("  particular selection worry does not apply and R04's wording")
        print("  stands as far as this test can see.")
else:
    print("  no lane had enough records to measure a choice")
    p2 = None

print()
print("=" * 72)
print("WHAT THIS DOES NOT TEST")
print("=" * 72)
print("  * Whether any of R04's 12 readings is CORRECT. I did not re-derive a")
print("    single claim in its table; I tested its fidelity and its selection.")
print("  * Whether length actually tracks elaboration. It is a crude proxy, and a")
print("    short record can carry the whole chain in four lines. Its one")
print("    advantage over my R03 keyword table is that it is not lexical.")
print("  * Whether the auditor chose by elaboration or by some other criterion.")
print("    I measured the OUTCOME of the choice, not its intent, and the record")
print("    says it chose a 'representative' record, which is not a stated rule.")
print()
print("EVIDENCE CLASS: MEASURED for the 12 fingerprint comparisons and every byte")
print("  size and rank. BOUNDED_PROXY for reading size as elaboration.")

if fails:
    print(f"\nPROBE=FAIL ({len(fails)})")
    for f in fails: print("  -", f)
    sys.exit(1)
print("\nPROBE=PASS")
