#!/usr/bin/env python3
"""
Validate that check_index_coverage.py's depth-2 rule is discriminating: apply
its exact logic to the tree BEFORE the indexing fix and confirm it fails there,
and to the current tree and confirm it passes. A rule that has only ever passed
is unproven.

2026-12-15, CLAUDE. Three repairs, none of which changes what is measured; the
figures this prints are the figures it printed before.

  1. It had NO PATH TO A FAILING EXIT. It printed `discriminating: <value>` and
     then, unconditionally, "so it is not vacuous" -- so with the two revisions
     swapped it printed `discriminating: False`, printed the claim beneath it,
     and exited 0. That is the 2026-12-01 defect this repository wrote
     tools/check_probes_can_fail.py to find, in the one file whose whole purpose
     is to prove a rule is not vacuous. The closing claim is now conditional and
     non-discrimination exits 1.
  2. The repository root was the absolute path /home/claude/argo-research. It is
     now derived from this file's own location, so the validator is about the
     tree it ships in rather than about one machine's layout.
  3. A revision git cannot resolve raised IndexError from a bare [0]. An input
     that contributed nothing is UNVERIFIED with exit 2 -- never a pass, and
     never a crash that reads like one. A shallow or partial clone lacking the
     pinned commits reaches this path, which is how it was found.

Exit 0 discriminating / 1 not discriminating / 2 unverified.
"""
import pathlib, re, subprocess, sys

R = str(pathlib.Path(__file__).resolve().parent)
INDEXES = ["README.md", "RESEARCH_STATUS_BOARD.md", "living-library/README.md"]
BEFORE = "f9464b2a467fe1d9efeec921a27bef7be488d6f4"
AFTER  = "6f7c7cadde9ae57b7f05cb275e974647e59c4995"

def sh(*a, z=False):
    r = subprocess.run(a, cwd=R, capture_output=True, text=True)
    return [x for x in r.stdout.split("\0" if z else "\n") if x] if r.returncode == 0 else []
def show(p):
    r = subprocess.run(["git", "show", p], cwd=R, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""

class Unverified(Exception):
    """An input that contributed nothing. Reported, never absorbed."""

def evaluate(rev, label):
    resolved = sh("git", "rev-parse", "--verify", rev + "^{commit}")
    if not resolved:
        raise Unverified(f"{label}: git cannot resolve {rev} in {R} "
                         f"(absent object, or a shallow/partial clone)")
    commit = resolved[0]
    idx = "\n".join(show(f"{commit}:{i}") for i in INDEXES)
    if not idx.strip():
        raise Unverified(f"{label}: none of {INDEXES} could be read at {commit[:12]}")
    tops = [d for d in sorted(sh("git", "ls-tree", "-d", "-z", "--name-only", commit, z=True))
            if not d.startswith(".")]
    if not tops:
        raise Unverified(f"{label}: no top-level directories listed at {commit[:12]}")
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

def main():
    try:
        before = evaluate(BEFORE, "before the indexing fix")
        after  = evaluate(AFTER,  "after the indexing fix")
    except Unverified as e:
        print()
        print(f"UNVERIFIED: {e}")
        print("A revision that contributed nothing is not a pass. Fetch the")
        print("pinned commits, or run this in a clone that carries them.")
        return 2

    discriminating = before == "FAIL" and after == "PASS"
    print()
    print(f"discriminating: {discriminating}")
    if discriminating:
        print("The depth-2 rule fires on the nine folders that really were unreachable")
        print("and passes once they are indexed, so it is not vacuous.")
        return 0
    print(f"NOT DISCRIMINATING: expected FAIL before and PASS after; "
          f"measured before={before} after={after}.")
    print("The depth-2 rule is unproven on this pair of revisions. The claim")
    print("that it is not vacuous is NOT made.")
    return 1

if __name__ == "__main__":
    sys.exit(main())
