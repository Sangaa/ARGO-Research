#!/usr/bin/env python3
"""
CLAUDE probe for cross-lane-evidence-warrants R02.

R02 states: "The root map lists 16 research lanes at this snapshot" and bases a
coverage inventory on the root README at 58a2b05.

Tested: at that snapshot, is the root README a complete index of the top-level
research directories actually present?

NOTE ON A BUG IN MY OWN FIRST PASS. I first read directory names with
`git ls-tree -d --name-only`, which C-QUOTES non-ASCII paths. The Arabic
tadabbur lane came back as "\330\252\330\257..." so it matched nothing in the
README and reported 0 files -- a false finding, since R02's table DOES list
that lane. Fixed here with -z (NUL-separated, unquoted). Any probe over this
repository must use -z, because the repository has Arabic paths.
"""
import re, subprocess

SNAP = "58a2b05ac2dfe9b8f37e42f30e6530e53fa7262f"
R = "/home/claude/argo-research"

def sh(*a, z=False):
    out = subprocess.run(a, cwd=R, capture_output=True, text=True).stdout
    return [x for x in out.split("\0" if z else "\n") if x]

commit = sh("git", "rev-parse", "--verify", SNAP + "^{commit}")[0]
dirs = sorted(sh("git", "ls-tree", "-d", "-z", "--name-only", commit, z=True))
dirs = [d for d in dirs if not d.startswith(".")]
readme = subprocess.run(["git", "show", f"{commit}:README.md"], cwd=R,
                        capture_output=True, text=True).stdout

print(f"resolved snapshot commit  : {commit}")
print(f"snapshot date             : "
      f"{subprocess.run(['git','log','-1','--format=%ci',commit],cwd=R,capture_output=True,text=True).stdout.strip()}")
print(f"top-level directories     : {len(dirs)}")

referenced, missing = [], []
for d in dirs:
    hit = (d in readme) or (re.search(r"\]\(\.?/?" + re.escape(d) + r"[/)]", readme) is not None)
    (referenced if hit else missing).append(d)

print(f"referenced in root README : {len(referenced)}")
print(f"NOT referenced            : {len(missing)}")
print(f"R02's stated lane count   : 16"
      f"   (= {len(referenced)} referenced minus the 2 non-lane entries"
      f" candidate-gates and living-library)")
print()
print("Directories absent from the root README index at this snapshot:")
for d in missing:
    files = sh("git", "ls-tree", "-r", "-z", "--name-only", f"{commit}:{d}", z=True)
    print(f"  - {d}  ({len(files)} files)")
    for f in files:
        print(f"        {f}")
print()
print("Cross-check: is the Arabic tadabbur lane referenced? ->",
      any("تدبرات" in d for d in referenced))
