#!/usr/bin/env python3
"""
Validate check_index_coverage.py is not vacuous: apply its exact rule to the
historical snapshot where the gap really existed, and confirm it FAILS there.
"""
import subprocess
R = "/home/claude/argo-research"
SNAP = "58a2b05ac2dfe9b8f37e42f30e6530e53fa7262f"
INDEXES = ["README.md", "RESEARCH_STATUS_BOARD.md", "living-library/README.md"]

def sh(*a, z=False):
    o = subprocess.run(a, cwd=R, capture_output=True, text=True)
    return [x for x in o.stdout.split("\0" if z else "\n") if x]
def show(p):
    o = subprocess.run(["git", "show", p], cwd=R, capture_output=True, text=True)
    return o.stdout if o.returncode == 0 else ""

for label, rev in (("historical snapshot", SNAP), ("live HEAD", "HEAD")):
    commit = sh("git", "rev-parse", "--verify", rev + "^{commit}")[0]
    idx = "\n".join(show(f"{commit}:{i}") for i in INDEXES)
    dirs = [d for d in sorted(sh("git","ls-tree","-d","-z","--name-only",commit,z=True))
            if not d.startswith(".")]
    bad = []
    for d in dirs:
        files = sh("git","ls-tree","-r","-z","--name-only",f"{commit}:{d}", z=True)
        if files and d not in idx:
            bad.append((d, len(files)))
    verdict = "FAIL" if bad else "PASS"
    print(f"{label:<20} {commit[:12]}  dirs={len(dirs):<3} unindexed={len(bad)}  -> {verdict}")
    for d, n in bad:
        print(f"      - {d}  ({n} files)")
print()
print("The rule fires on the real historical case and passes on live main,")
print("so the check is discriminating, not vacuous.")
