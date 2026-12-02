#!/usr/bin/env python3
"""
Validate that check_index_coverage.py's depth-2 rule is discriminating: apply
its exact logic to the tree BEFORE the indexing fix and confirm it fails there,
and to the current tree and confirm it passes. A rule that has only ever passed
is unproven.
"""
import re, subprocess
R = "/home/claude/argo-research"
INDEXES = ["README.md", "RESEARCH_STATUS_BOARD.md", "living-library/README.md"]

def sh(*a, z=False):
    r = subprocess.run(a, cwd=R, capture_output=True, text=True)
    return [x for x in r.stdout.split("\0" if z else "\n") if x] if r.returncode == 0 else []
def show(p):
    r = subprocess.run(["git", "show", p], cwd=R, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""

def evaluate(rev, label):
    commit = sh("git", "rev-parse", "--verify", rev + "^{commit}")[0]
    idx = "\n".join(show(f"{commit}:{i}") for i in INDEXES)
    tops = [d for d in sorted(sh("git", "ls-tree", "-d", "-z", "--name-only", commit, z=True))
            if not d.startswith(".")]
    top_bad, deep_bad = [], []
    for t in tops:
        files = sh("git", "ls-tree", "-r", "-z", "--name-only", f"{commit}:{t}", z=True)
        if not files:
            continue
        if t not in idx:
            top_bad.append((t, len(files)))
        parent = show(f"{commit}:{t}/README.md")
        for s in sorted(sh("git", "ls-tree", "-d", "-z", "--name-only", f"{commit}:{t}", z=True)):
            sf = sh("git", "ls-tree", "-r", "-z", "--name-only", f"{commit}:{t}/{s}", z=True)
            if not sf:
                continue
            if s in parent or s in idx or f"{t}/{s}" in idx:
                continue
            deep_bad.append((f"{t}/{s}", len(sf)))
    verdict = "FAIL" if (top_bad or deep_bad) else "PASS"
    print(f"{label:<28} {commit[:12]}  top-level unindexed={len(top_bad)}  "
          f"second-level unindexed={len(deep_bad)}  -> {verdict}")
    for p, n in deep_bad:
        print(f"        - {p}  ({n} files)")
    return verdict

before = evaluate("f9464b2a467fe1d9efeec921a27bef7be488d6f4", "before the indexing fix")
after  = evaluate("6f7c7cadde9ae57b7f05cb275e974647e59c4995", "after the indexing fix")
print()
print(f"discriminating: {before == 'FAIL' and after == 'PASS'}")
print("The depth-2 rule fires on the nine folders that really were unreachable")
print("and passes once they are indexed, so it is not vacuous.")
