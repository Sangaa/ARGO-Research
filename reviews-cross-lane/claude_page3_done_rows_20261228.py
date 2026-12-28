#!/usr/bin/env python3
"""The two countable rows of ARGO's page 3 (KOP #959, comment 8138401938), re-measured.

ARGO asked this seat to attack the page's "done, with evidence" section.  Two of its claims
are countable without reading anyone's judgement:

  A. "38 merges since 17:38 on the 27th (Research 13, Library 18, KOP 7)".  The page gives
     no end to that window.  This measures it to the minute the page itself carries, 05:52
     Cairo = 03:52Z, and prints the list, so a different end can be read off it.
  B. "the engine searches 39 confirmed cards instead of 27".  Both ends are true, and they
     are not the same measurement: they differ in the Library commit AND in the eligibility
     rule.  This prints the pool at each of the three locks under both rules, so the step
     from 27 to 39 splits into the part the house confirmed and the part the rule changed.

usage: python3 -I reviews-cross-lane/claude_page3_done_rows_20261228.py --library <ARGO-Library clone>
       [--from 2026-12-27T15:38:00Z] [--to 2026-12-28T03:52:00Z] [--no-net]
`--library` must be a full clone: the lock commits are history, not the tip.
exit 0 measured, 2 something could not be read.
"""
import argparse, ast, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOOR = HERE.parent / "engine-use/use_engine.py"
REPOS = ("ARGO-Research", "ARGO-Library", "ARGO-KOP")
# The three locks of engine-use/use_engine.py, read from it rather than copied, so this
# file cannot drift from the door it measures.
def locks():
    tree = ast.parse(DOOR.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "LOCKS":
            return [(c, r) for c, _fp, r in ast.literal_eval(node.value)]
    raise SystemExit("UNVERIFIED: engine-use/use_engine.py no longer holds a LOCKS table")

def merges(repo, lo, hi, max_pages):
    got, page, covered = [], 1, False
    while page <= max_pages:
        out = subprocess.run(["gh", "api", "repos/Sangaa/%s/pulls?state=closed&sort=updated"
                              "&direction=desc&per_page=100&page=%d" % (repo, page)],
                             capture_output=True, text=True)
        if out.returncode:
            raise SystemExit("UNVERIFIED: cannot read %s (%s)" % (repo, out.returncode))
        rows = json.loads(out.stdout)
        if not rows:
            covered = True       # the history itself ran out: nothing is behind an empty page
            break
        got += rows
        if all((r["updated_at"] or "") < lo for r in rows):
            covered = True       # a whole page older than the window: nothing newer is behind it
            break
        page += 1
    if not covered:
        # Codex, review of this pull request: without that page the count is a floor, not a
        # count, and a wider --from or a later re-run is exactly where the cap is reached.
        print("UNVERIFIED: %s was not paged back past %s within the page cap; the count"
              " would be a floor, not a measurement" % (repo, lo))
        sys.exit(2)
    hit = sorted((r["merged_at"], r["number"]) for r in got
                 if r.get("merged_at") and lo <= r["merged_at"] <= hi)
    return hit, len(got)

def pool(library, at, rule):
    out = subprocess.run([sys.executable, "-I", "-B", str(DOOR), "pool",
                          "--library", str(library), "--at", at, "--rule", rule],
                         capture_output=True, text=True)
    if out.returncode:
        raise SystemExit("UNVERIFIED: pool refused at %s/%s: %s"
                         % (at[:8], rule, out.stderr.strip()[:200]))
    return json.loads(out.stdout)

ap = argparse.ArgumentParser()
ap.add_argument("--library", type=Path, required=True)
ap.add_argument("--from", dest="lo", default="2026-12-27T15:38:00Z")
ap.add_argument("--to", dest="hi", default="2026-12-28T03:52:00Z")
ap.add_argument("--no-net", action="store_true", help="skip claim A")
# A knob only so the refusal in merges() can be exercised: 1 page makes it fire.
ap.add_argument("--max-pages", type=int, default=20)
a = ap.parse_args()

print("A. merges in [%s, %s]   (the page's start; its end is not written, this is the"
      " minute the page carries)" % (a.lo, a.hi))
total = 0
if a.no_net:
    print("   skipped (--no-net)")
else:
    for repo in REPOS:
        hit, scanned = merges(repo, a.lo, a.hi, a.max_pages)
        total += len(hit)
        print("   %-14s %3d   (scanned %d closed pull requests)" % (repo, len(hit), scanned))
        print("      %s" % " ".join("#%d" % n for _, n in hit))
    print("   TOTAL %d   page says 38 (Research 13, Library 18, KOP 7)" % total)

print()
print("B. the eligible pool, at every lock, under both rules")
seen = {}
for commit, lock_rule in locks():
    for rule in ("v1", "v2"):
        d = pool(a.library, commit, rule)
        seen[(commit[:8], rule)] = d["eligible"]
        print("   at %s rule %s -> %2d eligible   ids_sha256 %s%s"
              % (commit[:8], rule, d["eligible"], d["ids_sha256"][:12],
                 "   <- this lock's own rule" if rule == lock_rule else ""))
first, last = locks()[0][0][:8], locks()[-1][0][:8]
print("   the step the page calls 27 -> 39, split by the dimension that moved:")
print("     %2d  at %s under v1, the first lock" % (seen[(first, "v1")], first))
print("     %2d  at %s under v1: the rule held, the corpus moved  -> +%d net from the corpus"
      % (seen[(last, "v1")], last, seen[(last, "v1")] - seen[(first, "v1")]))
print("     %2d  at %s under v2: the corpus held, the rule moved  -> +%d from the rule"
      % (seen[(last, "v2")], last, seen[(last, "v2")] - seen[(last, "v1")]))
print("     the cards v1 excludes grew from %d to %d over the same interval, so WHEN any of"
      % (seen[(first, "v2")] - seen[(first, "v1")], seen[(last, "v2")] - seen[(last, "v1")]))
print("     these cards reached T2 is NOT established here (Codex, review of this pull"
      " request): this is a split by dimension, not by confirmation history.")

# The page writes "27" as if it were one set.  The two v1 locks are both 27 and their
# fingerprints differ above, so the membership moved while the size did not.  `pool` gives
# no id list, but its `goes_out` is (current pool - that pool), and both pools are subsets
# of the current one (`comes_in` is empty for both), so comparing the two `goes_out` sets
# names exactly the cards that moved.
l1, l2 = locks()[0][0], locks()[1][0]
g1, g2 = pool(a.library, l1, "v1"), pool(a.library, l2, "v1")
if not g1["comes_in"] and not g2["comes_in"]:
    out1, out2 = set(g1["goes_out"]), set(g2["goes_out"])
    print("   and the two 27s are not the same 27:")
    for card in sorted(out1 - out2):
        print("     entered between the locks: %s" % card)
    for card in sorted(out2 - out1):
        print("     left between the locks:    %s" % card)
else:
    print("   (membership step not computed: a lock's pool is no longer a subset of the current one)")
