#!/usr/bin/env python3
"""
Certificate: are this repository's certificates runnable by a reader?

Two structural properties decide whether a certificate's verdict is a property
of the repository or of one machine:

  (A) PATH    an absolute path literal outside the repository, so the script
              reads whichever checkout happens to sit there -- or nothing.
  (B) STATUS  a subprocess helper that never inspects the exit status, so a
              failed `git` read returns "" and the caller scores it as data.

A probe can have a path to a failing exit (tools/check_probes_can_fail.py) and
still be decided by (A) or (B): it fails, but for a reason outside the record.

The repository root is discovered, never hardcoded -- that being defect (A).
Exits 1 if any tracked .py carries either property.
"""
import ast, pathlib, re, subprocess, sys

def git(*a):
    r = subprocess.run(["git", *a], capture_output=True, text=True)
    if r.returncode != 0:                      # defect (B) is what this refuses
        sys.exit(f"git {' '.join(a)} failed rc={r.returncode}: {r.stderr.strip()}")
    return r.stdout

ROOT = pathlib.Path(git("rev-parse", "--show-toplevel").strip())
HEAD = git("rev-parse", "HEAD").strip()
files = [f for f in git("ls-files", "-z", "*.py").split("\0") if f]

ABS = re.compile(r'["\'](/(?:home|Users|root|tmp|mnt|var)/[^"\']*)["\']')
fails, path_hits, status_hits = [], [], []

for f in files:
    text = (ROOT / f).read_text(encoding="utf-8", errors="replace")
    for lit in sorted(set(ABS.findall(text))):
        path_hits.append((f, lit))
    if "subprocess" in text:
        guarded = ("returncode" in text or "check=True" in text
                   or "check_output" in text)
        if not guarded:
            status_hits.append(f)

print(f"repository root discovered: {ROOT}")
print(f"HEAD                      : {HEAD}")
print(f"tracked .py scanned       : {len(files)}")
print()
print("=" * 72)
print("(A) absolute path literals outside the repository")
print("=" * 72)
print(f"  files affected: {len({f for f, _ in path_hits})}   literals: {len(path_hits)}")
for f, lit in path_hits:
    print(f"    {f}")
    print(f"        -> {lit}")
if path_hits:
    fails.append(f"(A) {len({f for f, _ in path_hits})} files read from an absolute path outside the repository")

print()
print("=" * 72)
print("(B) subprocess readers that never inspect exit status")
print("=" * 72)
print(f"  files affected: {len(status_hits)}")
for f in status_hits:
    print(f"    {f}")
if status_hits:
    fails.append(f"(B) {len(status_hits)} files score a failed command as an empty result")

print()
union = sorted({f for f, _ in path_hits} | set(status_hits))
print(f"union of (A) and (B): {len(union)} of {len(files)} tracked .py")
for f in union:
    which = ("A" if f in {g for g, _ in path_hits} else "") + ("B" if f in status_hits else "")
    print(f"    [{which:<2}] {f}")

print()
for m in fails:
    print(f"[FAIL] {m}")
print(f"CERTIFICATE={'FAIL' if fails else 'PASS'} ({len(fails)})")
sys.exit(1 if fails else 0)
