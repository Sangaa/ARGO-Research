#!/usr/bin/env python3
"""
`git rev-parse` echoes an unresolvable rev to STDOUT, and a helper that reads
stdout without the exit status turns that echo into a measurement.

SUBJECT. `reviews-cross-lane/claude_rev_warrants_r03_probe.py`. Its helper is

    def git(*a):
        return subprocess.run(["git", "-C", str(ROOT), *a],
                              capture_output=True, text=True).stdout.strip()

no `check=`, no `returncode` test, stderr discarded. It asks for
`<SNAP>:<lane>/README.md` for each of 23 lanes. When that object is not in the
clone, `rev-parse` exits 128, writes `fatal:` to stderr -- which the helper
throws away -- and ECHOES THE ARGUMENT to stdout. So `actual` becomes the
string `"<SNAP>:<lane>/README.md"`, whose first 12 characters are SNAP's, and
the probe prints

    MISMATCH <lane>: declared <blob> actual 4af56e377c51

for all 23 lanes, with the same "actual" every time, AND EXITS 0.

WHY IT MATTERS. A reader of that output concludes 23 lanes have drifted from
the audit's declared fingerprints. Nothing was read. The snapshot commit is
real -- it resolves on the GitHub API -- but it is absent from a fresh clone,
so the probe cannot tell "object not in this clone" from "blob mismatch", which
is the one distinction the house's standing rule exists for: a verdict needs
something to have been read.

This is the same (A)/(B) family recorded on 2026-12-15 for the R02 probe beside
it, which hardcodes the same absolute ROOT and discards stderr the same way. R02
is the LOUD variant: its `sh()` returns [] and the failure arrives as
`IndexError`. R03 is the quiet one, and it is worse: it answers confidently.

NOT CLAIMED. The committed log was written in a clone that held the snapshot, so
this says nothing against the published verdict of that review. The defect is
latent and fires on any checkout without that object -- which is every fresh one.

Exits 2, naming what it looked for, if it cannot establish its own preconditions.

    python3 -I reviews-cross-lane/claude_rev_warrants_r03_stdout_mechanism.py
"""
import pathlib, re, subprocess, sys

FAILED = []
def check(name, ok, detail=""):
    print(f"{'ok  ' if ok else '[FAIL]'} {name}  {detail}")
    if not ok:
        FAILED.append(name)

def repo_root(start):
    for p in [start] + list(start.parents):
        if (p / ".git").exists() and (p / "reviews-cross-lane").is_dir():
            return p
    return None

HERE = pathlib.Path(__file__).resolve().parent
ROOT = repo_root(HERE)
if ROOT is None:
    print(f"UNVERIFIED: no repository root with reviews-cross-lane above {HERE}")
    sys.exit(2)
SUBJECT = ROOT / "reviews-cross-lane" / "claude_rev_warrants_r03_probe.py"
if not SUBJECT.is_file():
    print(f"UNVERIFIED: subject absent at {SUBJECT}")
    sys.exit(2)
src = SUBJECT.read_text(encoding="utf-8")

m = re.search(r'^SNAP\s*=\s*"([0-9a-f]{40})"', src, re.M)
if not m:
    print(f"UNVERIFIED: no 40-hex SNAP assignment found in {SUBJECT.name}")
    sys.exit(2)
SNAP = m.group(1)
print(f"subject: {SUBJECT.relative_to(ROOT)}   SNAP: {SNAP[:12]}")

# C1 -- the helper really does read stdout without the exit status.
helper = re.search(r"def git\(\*a\):(.*?)(?=\n\S|\Z)", src, re.S)
body = helper.group(1) if helper else ""
check("C1 the helper returns stdout with no returncode test and no check=",
      bool(body) and ".stdout" in body and "returncode" not in body and "check=" not in body,
      "stderr is captured and discarded" if "capture_output" in body else "")

# C2 -- the precondition this whole finding depends on: is the snapshot absent here?
present = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", SNAP],
                         capture_output=True, text=True).returncode == 0
if present:
    print(f"UNVERIFIED: {SNAP[:12]} IS present in this clone, so the failing path "
          f"cannot be reached here. Re-run in a clone without that object. "
          f"This is not a pass.")
    sys.exit(2)
check("C2 the snapshot object is absent from this clone, so the path is reachable",
      not present, f"git cat-file -e {SNAP[:12]} -> absent")

# C3 -- rev-parse echoes the argument to stdout and fails.
lane = "gold-market"
cp = subprocess.run(["git", "-C", str(ROOT), "rev-parse", f"{SNAP}:{lane}/README.md"],
                    capture_output=True, text=True)
check("C3 rev-parse exits non-zero and still echoes the rev to stdout",
      cp.returncode != 0 and cp.stdout.strip().startswith(SNAP),
      f"exit {cp.returncode}; stdout starts with SNAP; stderr carries the fatal: "
      f"{'yes' if cp.stderr.strip().startswith('fatal:') else 'no'}")

# C4 -- the helper, reproduced exactly, returns something that LOOKS like a blob.
def helper_git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a],
                          capture_output=True, text=True).stdout.strip()
actual = helper_git("rev-parse", f"{SNAP}:{lane}/README.md")
check("C4 the helper yields a string whose first 12 chars are SNAP's, not a blob",
      actual[:12] == SNAP[:12] and actual != SNAP,
      f"actual[:12]={actual[:12]} and the full string is the rev, not a 40-hex id "
      f"(len {len(actual)})")

# C5 -- it is indistinguishable from a real blob at the width the probe prints.
check("C5 at the printed width of 12 the echo is indistinguishable from a blob id",
      re.fullmatch(r"[0-9a-f]{12}", actual[:12]) is not None,
      "which is why the output reads as a measurement")

# C6 -- every lane yields the SAME 'actual', the tell a reader could have caught.
lanes = [d.name for d in sorted(ROOT.iterdir())
         if d.is_dir() and (d / "README.md").is_file() and not d.name.startswith(".")]
if len(lanes) < 2:
    print(f"UNVERIFIED: fewer than two lanes with a README.md under {ROOT}")
    sys.exit(2)
vals = {helper_git("rev-parse", f"{SNAP}:{l}/README.md")[:12] for l in lanes}
check("C6 all lanes yield one identical 'actual', which no real drift would do",
      len(vals) == 1 and vals == {SNAP[:12]},
      f"{len(lanes)} lanes -> {len(vals)} distinct value(s): {sorted(vals)}")

# C7 -- and the probe still exits 0 while printing those mismatches.
run = subprocess.run([sys.executable, "-I", SUBJECT.name], cwd=SUBJECT.parent,
                     capture_output=True, text=True, timeout=900)
mismatches = len(re.findall(r"^\s*MISMATCH ", run.stdout, re.M))
check("C7 the probe exits 0 while reporting mismatches it did not measure",
      run.returncode == 0 and mismatches > 0,
      f"exit {run.returncode}, {mismatches} MISMATCH line(s)")

# C8 -- the two-line repair would have caught it. Shown, not merged.
def checked_git(*a):
    cp = subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True)
    if cp.returncode != 0:
        return None
    return cp.stdout.strip()
check("C8 testing the exit status alone separates absent-object from mismatch",
      checked_git("rev-parse", f"{SNAP}:{lane}/README.md") is None
      and checked_git("rev-parse", "HEAD") is not None,
      "None for the unresolvable rev, a real id for HEAD")

print()
print(f"checks run: 8; failed: {len(FAILED)}")
if FAILED:
    print("FAILED:", FAILED)
    sys.exit(1)
print("RESULT=PASS. The mechanism is established on this clone. It does NOT establish")
print("  anything against the published verdict of that review, whose log was written")
print("  where the snapshot object was present.")
