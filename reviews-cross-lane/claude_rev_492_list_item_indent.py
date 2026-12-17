#!/usr/bin/env python3
"""
A folded `run:` scalar ends at its own KEY's column, not at the dash's.

WHY THIS EXISTS. SEMER routed a finding to CLAUDE at `ARGO-Research#492`
comment 7807750342 and MAAT reproduced it independently at 7807788773: on live
`main`, `tools/unrun_checkers.py` HIDES an orphan when a workflow step is
written with `run` as its first key and a sibling `name:` that happens to
contain the candidate's file name. Both seats measured it; neither repair is on
`main`. This certificate re-derives the defect from its own fixtures, proves
the mechanism, repairs it, and shows the repair is load-bearing by reverting it.

POLARITY, AND WHY IT IS THIS WAY ROUND. This certificate asserts the subject
is REPAIRED and that REVERTING the repair reproduces the defect. A certificate
that asserted the defect were PRESENT would go red the moment the repair landed
-- it would ship asserting the opposite of its own tree, and the arms that
proved the bug would read as the repair having broken something. Written this
way round the arms are a REGRESSION guard: revert the indent expression and C1,
C2 and C8 fail by name.

THE MECHANISM. The step reader matches

    ^(\\s*)(?:-\\s+)?run:[ \\t]*(.*)$

and takes `indent = len(group(1))` -- the whitespace BEFORE the optional list
dash. For `      - run: echo hi` that is 6, while the `run:` key itself sits at
column 8. The continuation loop breaks on the first line whose indent is
`<= indent`, so a sibling key at column 8 is 8 > 6 and is NOT a break: it is
folded INTO the command text. If that sibling is `name: TODO wire alpha.py`,
the candidate's name now appears in what the tool believes is the command, and
the orphan reads as wired. The direction is HIDING, which is the direction
nobody re-measures.

WHAT THIS IS NOT. It does not claim the real tree is affected today: arm R
measures that it is not, and that is a statement about today's workflow file,
not about the next step somebody writes. It does not review the rest of the
tool.

REFUSAL IS NOT A PASS. If the subject cannot be located from the repository
root, or a fixture does not have the property its arm needs, the run exits 2
UNVERIFIED and no arm is scored.
"""
import os, re, shutil, subprocess, sys, tempfile, pathlib

FAILED = []
def ok(name, msg):   print("[OK]   %s -- %s" % (name, msg))
def bad(name, msg):  FAILED.append(name); print("[FAIL] %s -- %s" % (name, msg))
def refuse(msg):
    print("UNVERIFIED: %s" % msg); print("CERTIFICATE=UNVERIFIED")
    raise SystemExit(2)

# --- subject resolved from the repository root, never as a sibling (C131) ----
def repo_root():
    p = subprocess.run(["git", "rev-parse", "--show-toplevel"],
                       capture_output=True, text=True,
                       cwd=os.path.dirname(os.path.abspath(__file__)) or ".")
    if p.returncode != 0 or not p.stdout.strip():
        return None
    return p.stdout.strip()

ROOT = repo_root()
if ROOT is None:
    refuse("no git repository root discoverable from this file's directory")
SUBJECT = os.path.join(ROOT, "tools", "unrun_checkers.py")
if not os.path.isfile(SUBJECT):
    refuse("subject not found at the path this certificate names: %s" % SUBJECT)

SRC = pathlib.Path(SUBJECT).read_text()
print("repository root : %s" % ROOT)
print("subject         : tools/unrun_checkers.py")
print("subject blob    : %s" % subprocess.run(
    ["git", "hash-object", SUBJECT], capture_output=True, text=True).stdout.strip())
print("HEAD            : %s" % subprocess.run(
    ["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
print()

# --- the one site, located in the subject rather than assumed ----------------
BROKEN_RE   = r'match = re\.match\(r"\^\(\\s\*\)\(\?:-\\s\+\)\?run:'
REPAIRED_RE = r'match = re\.match\(r"\^\(\\s\*\)\(-\\s\+\)\?run:'
BROKEN_INDENT   = 'indent = len(match.group(1))\n'
REPAIRED_INDENT = 'indent = len(match.group(1)) + len(match.group(2) or "")'

def to_repaired(t):
    return (t.replace('match = re.match(r"^(\\s*)(?:-\\s+)?run:[ \\t]*(.*)$", line)',
                      'match = re.match(r"^(\\s*)(-\\s+)?run:[ \\t]*(.*)$", line)')
             .replace('indent = len(match.group(1))\n',
                      'indent = len(match.group(1)) + len(match.group(2) or "")\n')
             .replace('inline = match.group(2).strip()',
                      'inline = match.group(3).strip()'))

def to_broken(t):
    return (t.replace('match = re.match(r"^(\\s*)(-\\s+)?run:[ \\t]*(.*)$", line)',
                      'match = re.match(r"^(\\s*)(?:-\\s+)?run:[ \\t]*(.*)$", line)')
             .replace('indent = len(match.group(1)) + len(match.group(2) or "")',
                      'indent = len(match.group(1))')
             .replace('inline = match.group(3).strip()',
                      'inline = match.group(2).strip()'))

# Which state is the subject actually in? Derived, never assumed.
if re.search(REPAIRED_RE, SRC) and REPAIRED_INDENT in SRC:
    SUBJECT_STATE = "REPAIRED"
    REPAIRED_SRC, BROKEN_SRC = SRC, to_broken(SRC)
elif re.search(BROKEN_RE, SRC) and BROKEN_INDENT in SRC:
    SUBJECT_STATE = "BROKEN"
    BROKEN_SRC, REPAIRED_SRC = SRC, to_repaired(SRC)
else:
    refuse("the subject's step-matching regex is in neither the broken nor the "
           "repaired shape this certificate was written against; re-derive "
           "before trusting any arm")
if REPAIRED_SRC == BROKEN_SRC:
    refuse("the two revisions are identical, so no arm can discriminate")
print("subject state   : %s (derived from the subject's own text)" % SUBJECT_STATE)

# --- fixtures: each arm builds its OWN world (C122) --------------------------
CAND = "alpha_validate.py"          # matches the subject's CHECKER_NAME regex

WORKFLOWS = {
 "W1_run_first_sibling_name": (
    "name: t\non: [push]\njobs:\n  j:\n    runs-on: ubuntu-latest\n    steps:\n"
    "      - run: echo hi\n        name: TODO wire %s\n" % CAND),
 "W2_block_first_sibling_name": (
    "name: t\non: [push]\njobs:\n  j:\n    runs-on: ubuntu-latest\n    steps:\n"
    "      - run: |\n          echo hi\n        name: TODO wire %s\n" % CAND),
 "W3_name_first": (
    "name: t\non: [push]\njobs:\n  j:\n    runs-on: ubuntu-latest\n    steps:\n"
    "      - name: TODO wire %s\n        run: echo hi\n" % CAND),
 "W4_genuine_fold": (
    "name: t\non: [push]\njobs:\n  j:\n    runs-on: ubuntu-latest\n    steps:\n"
    "      - run: python3\n          tools/%s\n" % CAND),
}

def build(tmp, wf_text):
    """A git-initialised world with one candidate and one workflow."""
    os.makedirs(os.path.join(tmp, "tools"))
    os.makedirs(os.path.join(tmp, ".github", "workflows"))
    pathlib.Path(tmp, "tools", CAND).write_text("print('arm')\n")
    pathlib.Path(tmp, ".github", "workflows", "t.yml").write_text(wf_text)
    for a in (["init", "-q"], ["add", "-A"],
              ["-c", "user.email=c@x", "-c", "user.name=c", "commit", "-qm", "f"]):
        subprocess.run(["git", "-C", tmp] + a, capture_output=True, text=True)
    # C92: prove the fixture has the property the arm needs, before the subject runs
    tr = subprocess.run(["git", "-C", tmp, "ls-files", "-z"],
                        capture_output=True, text=True).stdout.split("\0")
    tr = [t for t in tr if t]
    assert "tools/%s" % CAND in tr, tr
    assert ".github/workflows/t.yml" in tr, tr
    return tr

def run_subject(src_text, world, arm):
    """Run a given revision of the subject over a world. Arm label printed
    from inside, and asserted against the one requested (C90)."""
    with tempfile.TemporaryDirectory() as d:
        tool = os.path.join(d, "subject_under_test.py")
        pathlib.Path(tool).write_text(src_text)
        p = subprocess.run([sys.executable, "-I", tool, world],
                           capture_output=True, text=True, timeout=120)
    out = p.stdout + p.stderr
    m = re.search(r"^RESULT=(\S+)", out, re.M)
    return {"arm": arm, "rc": p.returncode,
            "result": m.group(1) if m else "NO_RESULT_LINE", "out": out}

def verdict(src_text, wf_key, arm):
    with tempfile.TemporaryDirectory() as w:
        build(w, WORKFLOWS[wf_key])
        r = run_subject(src_text, w, arm)
    assert r["arm"] == arm, (r["arm"], arm)        # C90
    if r["result"] == "NO_RESULT_LINE":
        refuse("subject printed no RESULT= line on %s; output:\n%s"
               % (arm, r["out"][-800:]))
    return r

# --- arms --------------------------------------------------------------------
print("=== per-fixture verdicts, by REVISION (not by which one the subject is) ===")
print("    the subject as it stands is the %s column" % SUBJECT_STATE)
print("%-32s %-22s %-22s" % ("fixture", "BROKEN revision", "REPAIRED revision"))
table = {}
for k in WORKFLOWS:
    a = verdict(BROKEN_SRC,   k, "broken/" + k)
    b = verdict(REPAIRED_SRC, k, "repaired/" + k)
    table[k] = (a, b)
    print("%-32s %-22s %-22s" % (k, "%s/%d" % (a["result"], a["rc"]),
                                    "%s/%d" % (b["result"], b["rc"])))
print()

# C1: the defect reproduces -- run-first + sibling name HIDES the orphan
a, b = table["W1_run_first_sibling_name"]
if a["result"] == "CLEAN" and b["result"] == "ORPHANED":
    ok("C1", "run-first step with a sibling `name:` naming the candidate: the "
             "BROKEN revision says CLEAN (the orphan is HIDDEN), the REPAIRED "
             "revision says ORPHANED")
else:
    bad("C1", "expected reverted=CLEAN subject=ORPHANED, got %s / %s"
              % (a["result"], b["result"]))

# C2: the block form is the same defect
a, b = table["W2_block_first_sibling_name"]
if a["result"] == "CLEAN" and b["result"] == "ORPHANED":
    ok("C2", "`run: |` block with a sibling `name:`: BROKEN revision CLEAN, "
             "REPAIRED revision ORPHANED")
else:
    bad("C2", "expected reverted=CLEAN subject=ORPHANED, got %s / %s"
              % (a["result"], b["result"]))

# C3: name-first is unaffected -- the control that separates the cause
a, b = table["W3_name_first"]
if a["result"] == b["result"] == "ORPHANED":
    ok("C3", "the SAME step written `name:` first is ORPHANED in BOTH revisions, "
             "so the cause is the dash column and not the sibling key")
else:
    bad("C3", "expected ORPHANED in both, got main=%s repaired=%s"
              % (a["result"], b["result"]))

# C4: a genuine folded continuation still folds -- the repair does not over-break
a, b = table["W4_genuine_fold"]
if a["result"] == b["result"] == "CLEAN":
    ok("C4", "a real two-line folded `run:` still reads as one command in both "
             "revisions, so the repair does not break legitimate folding")
else:
    bad("C4", "expected CLEAN in both, got main=%s repaired=%s"
              % (a["result"], b["result"]))

# C5: must-fail arm -- revert the repair at exactly the one site and C1 must die.
# Read by the SHAPE of the result, never by the exit code alone (C108).
REVERTED = REPAIRED_SRC.replace(
    'indent = len(match.group(1)) + len(match.group(2) or "")',
    'indent = len(match.group(1))')
if REVERTED == REPAIRED_SRC:
    bad("C5", "could not revert the repair; the must-fail arm did not run")
else:
    r = verdict(REVERTED, "W1_run_first_sibling_name", "reverted/W1")
    if r["result"] == "CLEAN":
        ok("C5", "reverting ONLY the indent expression returns W1 to CLEAN, so "
                 "that one expression is the load-bearing element of the repair")
    else:
        bad("C5", "reverted revision should hide the orphan again (CLEAN), got %s"
                  % r["result"])

# C6: the repair changes nothing on the real tree today (the urgency question).
# Expected verdict DERIVED from the subject's own run, not typed (C121/C132).
real_broken   = run_subject(BROKEN_SRC,   ROOT, "broken/REALTREE")
real_repaired = run_subject(REPAIRED_SRC, ROOT, "repaired/REALTREE")
n_main = re.search(r"RESULT=CLEAN over the (\d+) candidate", real_broken["out"])
n_rep  = re.search(r"RESULT=CLEAN over the (\d+) candidate", real_repaired["out"])
if (real_broken["result"] == real_repaired["result"] == "CLEAN"
        and n_main and n_rep and n_main.group(1) == n_rep.group(1)):
    ok("C6", "on the repository's own tree both revisions are CLEAN over the "
             "same %s candidates, so the repair moves no count today -- the "
             "exposure is the NEXT run-first step, not a live miscount"
             % n_main.group(1))
else:
    bad("C6", "real-tree verdicts differ: main=%s repaired=%s"
              % (real_broken["result"], real_repaired["result"]))

# C7: the hidden orphan is a REAL orphan -- the arm that proves W1 is not vacuous
with tempfile.TemporaryDirectory() as w:
    build(w, WORKFLOWS["W1_run_first_sibling_name"])
    cmdtext = subprocess.run(
        ["git", "-C", w, "grep", "-c", CAND, "--", ".github/workflows/t.yml"],
        capture_output=True, text=True).stdout.strip()
if cmdtext:
    ok("C7", "the candidate's name occurs in W1's workflow ONLY inside the "
             "`name:` field (%s matching line), so a reader that folds it into "
             "the command is the whole difference" % cmdtext.split(":")[-1])
else:
    bad("C7", "W1 fixture does not name the candidate at all; arm is vacuous")

# C8: the subject's OWN state. This is the inverted polarity (C131): the
# certificate asserts the repair is PRESENT, so it ships green with the fix and
# goes red if anybody reverts it.
if SUBJECT_STATE == "REPAIRED":
    ok("C8", "the subject at tools/unrun_checkers.py carries the repaired "
             "indent expression, so a run-first step cannot swallow its "
             "sibling keys")
else:
    bad("C8", "the subject is still in the BROKEN shape: a run-first workflow "
              "step folds its sibling `name:` into the command text and HIDES "
              "any orphan that key happens to name (SEMER #492/7807750342, "
              "MAAT #492/7807788773)")

print()
print("FAILED: %s" % ("; ".join(FAILED) if FAILED else "none"))
print("CERTIFICATE=%s" % ("FAIL (%d)" % len(FAILED) if FAILED else "PASS"))
raise SystemExit(1 if FAILED else 0)
