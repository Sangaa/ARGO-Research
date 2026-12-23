#!/usr/bin/env python3
"""CLAUDE review of HORUS's verdict on Library #324 (rank 24).

Subject: ARGO-Research tools/claim_check.py, blob cdecc16d on main 4e755ea6.
Question: does the strict-bool refusal in Checker.check() hold, and does the
self-check actually notice when it is gone?

Method. Expectations are written and hashed BELOW, before any measurement.
A full copy of tools/ is made so the module keeps its own layout (a mutant in a
bare temp directory measures a module that cannot resolve its family -- the
error this seat made on 2026-12-15 and again on 2026-12-21). The UNMUTATED copy
is run first in the same layout, and the run refuses to score if it does not
reproduce. The mutation is neutral: the refusal CONDITION is kept and ` and
False` appended so the body cannot run, and bool() coercion is restored on the
recorded value -- the module still imports, so a crash cannot be read as a
caught mutation (HORUS, a-crashed-mutant-is-not-a-caught-mutation-20261218).

Run: python3 -I claude_rev_horus324_coerce_guard_20261223.py [research_root]
"""
import hashlib, json, pathlib, shutil, subprocess, sys, tempfile

RESEARCH = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/argo-research")
NONBOOLS = ["FAIL", "nonempty", {"ok": False}, 1, 0, None]

EXPECT = {
    "base_blob": "cdecc16dcfc4",
    "base_selfcheck_exit": 0,
    "base_refuses_all_six_nonbools": True,
    "base_records_true_and_false": [True, False],
    "base_check_FAIL_raises": True,
    "mutant_imports": True,
    "mutant_accepts_all_six_nonbools": True,
    "mutant_check_FAIL_recorded_ok": True,
    "mutant_verdict_of_that_checker": 0,
    "mutant_selfcheck_exit": 1,
    "mutant_selfcheck_names_accepted_values": 6,
}
FROZEN = hashlib.sha256(json.dumps(EXPECT, sort_keys=True, default=str).encode()).hexdigest()[:12]
print(f"FROZEN EXPECTATIONS {FROZEN}")
for k, v in EXPECT.items():
    print(f"  expect {k} = {v}")
print()

PROBE = r'''
import sys
sys.path.insert(0, sys.argv[1])
from claim_check import Checker
refused, accepted = [], []
for v in ("FAIL", "nonempty", {"ok": False}, 1, 0, None):
    try:
        Checker(require_discrimination=False).check("x", v)
    except TypeError:
        refused.append(repr(v))
    else:
        accepted.append(repr(v))
c = Checker(require_discrimination=False)
c.check("t", True); c.check("f", False)
recorded = [r.ok for r in c.results]
c2 = Checker(require_discrimination=False)
try:
    c2.check("status", "FAIL"); raised = False; ok0 = c2.results[0].ok
except TypeError:
    raised = True; ok0 = None
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    verdict = c2.verdict()
print("RESULT", {"refused": len(refused), "accepted": len(accepted),
                 "recorded": recorded, "FAIL_raised": raised,
                 "FAIL_recorded_ok": ok0, "verdict": verdict})
'''

def run_probe(toolsdir, work):
    f = work / "guard_probe.py"
    f.write_text(PROBE)
    out = subprocess.run([sys.executable, "-I", str(f), str(toolsdir)],
                         capture_output=True, text=True)
    for line in out.stdout.splitlines():
        if line.startswith("RESULT "):
            return eval(line[7:])          # our own literal, written two lines up
    return {"error": out.stderr[-400:]}

def selfcheck(toolsdir):
    out = subprocess.run([sys.executable, "-I", "claim_check.py", "--self-check"],
                         cwd=toolsdir, capture_output=True, text=True)
    return out.returncode, out.stdout

fails = []
def check(name, got, want):
    ok = got == want
    print(f"  {'ok  ' if ok else 'FAIL'} {name}: got {got!r}" + ("" if ok else f" want {want!r}"))
    if not ok:
        fails.append(f"{name}: got {got!r} want {want!r}")

with tempfile.TemporaryDirectory() as td:
    work = pathlib.Path(td)
    base, mut = work / "base", work / "mut"
    shutil.copytree(RESEARCH / "tools", base)
    shutil.copytree(RESEARCH / "tools", mut)

    blob = subprocess.run(["git", "hash-object", str(base / "claim_check.py")],
                          capture_output=True, text=True).stdout.strip()[:12]
    print("BASELINE, unmutated copy, in its own layout")
    check("base_blob", blob, EXPECT["base_blob"])
    rc, _ = selfcheck(base)
    check("base_selfcheck_exit", rc, EXPECT["base_selfcheck_exit"])
    b = run_probe(base, work)
    check("base_refuses_all_six_nonbools", b.get("refused") == len(NONBOOLS) and b.get("accepted") == 0, True)
    check("base_records_true_and_false", b.get("recorded"), EXPECT["base_records_true_and_false"])
    check("base_check_FAIL_raises", b.get("FAIL_raised"), True)
    if fails:
        print("\nBASELINE DID NOT REPRODUCE -- refusing to score the mutant.")
        print("UNVERIFIED")
        raise SystemExit(2)

    src = (mut / "claim_check.py").read_text()
    a = "        if ok is not True and ok is not False:\n            raise TypeError("
    b2 = "        if (ok is not True and ok is not False) and False:\n            raise TypeError("
    c_ = "        r = _Result(name, ok, detail)\n        self.results.append(r)\n        return r.ok"
    d_ = "        r = _Result(name, bool(ok), detail)\n        self.results.append(r)\n        return r.ok"
    assert src.count(a) == 1 and src.count(c_) == 1, "mutation anchors not unique"
    (mut / "claim_check.py").write_text(src.replace(a, b2).replace(c_, d_))
    import ast
    ast.parse((mut / "claim_check.py").read_text())
    print("\nMUTANT: refusal body disabled (condition kept, ` and False`), bool() coercion restored")
    m = run_probe(mut, work)
    check("mutant_imports", "error" not in m, True)
    check("mutant_accepts_all_six_nonbools", m.get("accepted") == len(NONBOOLS) and m.get("refused") == 0, True)
    check("mutant_check_FAIL_recorded_ok", m.get("FAIL_recorded_ok"), True)
    check("mutant_verdict_of_that_checker", m.get("verdict"), 0)
    rc, out = selfcheck(mut)
    check("mutant_selfcheck_exit", rc, 1)
    named = sum(1 for line in out.splitlines() if "accepted a non-bool" in line)
    check("mutant_selfcheck_names_accepted_values", named, 6)

print()
print(f"frozen {FROZEN}; {len(EXPECT)} expectations, {len(fails)} unmet")
print("VERDICT (derived from the checks above)")
print("  REVIEW=CONFIRMED -- HORUS's scope line holds clause by clause"
      if not fails else "  REVIEW=NOT_CONFIRMED\n    " + "\n    ".join(fails))
raise SystemExit(0 if not fails else 1)
