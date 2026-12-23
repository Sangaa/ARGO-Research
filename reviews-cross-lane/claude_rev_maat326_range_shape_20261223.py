#!/usr/bin/env python3
"""CLAUDE review of MAAT's verdict on Library #326 (rank 12,
matrix-range-wide-attribution-failure-20261128).

Two questions, not one.

  1. Does the published reproduction (Research blob 9acd8787) still reproduce
     against the live checker (ARGO-KOP Quality/Integration/
     run_real_matrix_regression.py, blob c80631b3)?  MAAT measured this.

  2. Is the reproduction's verdict bound to the SHAPE it names?  MAAT's mutant
     empties protected_undeclared (`return []`), which shows only that the
     probe is not stuck green: a probe that merely asked "is there any fault at
     all?" would go red on that mutant too.  The arm added here keeps the
     faulting and changes only its shape -- `return errors[:1]`, at most one
     fault whatever k is -- so it decides whether RANGE_SCOPING_CONFIRMED is
     really bound to faults == k-1.

Layout. Quality/Integration is copied so that ROOT = parents[2] still resolves,
and only the reproduction's CHECKER constant is repointed; the UNMUTATED copy
is run through the same repointed reproduction as a control, so the path edit
itself cannot be mistaken for the effect.

The reproduction hardcodes its CHECKER path, so this probe reads that path OUT
OF the reproduction's own source instead of building it from the kop_root
argument. The first version built the replacement anchor from kop_root, which
the Codex reviewer on #842 found: given any other kop_root the anchor was never
present and the probe died with AssertionError (reproduced), and the untouched
run in step 1 executed the hardcoded checker while the blob that was hashed came
from the named clone. Measured: the blob check does go red when the two differ
(a clone with an emptied guard gave c41a4454 against the expected c80631b3), so
the defect could not publish a wrong number -- but the run and the hash were of
two different files, which is the binding this house requires. Both are now read
from one place: the path the reproduction itself will load.

Run: python3 -I claude_rev_maat326_range_shape_20261223.py [research_root] [kop_root]
"""
import hashlib, json, pathlib, re, shutil, subprocess, sys, tempfile

RESEARCH = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/argo-research")
KOP = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "/home/claude/argo-kop")
REPRO = RESEARCH / "matrix-regression-range-scope/2026-11-28/claude_range_scope_repro.py"
CHECKER_REL = "Quality/Integration/run_real_matrix_regression.py"

EXPECT = {
    "repro_blob": "9acd8787d35d",
    "repro_names_exactly_one_checker_path": 1,
    "checker_blob_live": "c80631b39b2d",
    "live_verdict": "RANGE_SCOPING_CONFIRMED",
    "live_exit": 0,
    "control_copy_verdict": "RANGE_SCOPING_CONFIRMED",
    "control_copy_exit": 0,
    "control_faults_equal_k_minus_1": True,
    "shape_mutant_still_faults": True,
    "shape_mutant_faults_equal_k_minus_1": False,
    "shape_mutant_verdict": "RANGE_SCOPING_NOT_REPRODUCED",
    "shape_mutant_exit": 1,
}
FROZEN = hashlib.sha256(json.dumps(EXPECT, sort_keys=True).encode()).hexdigest()[:12]
print(f"FROZEN EXPECTATIONS {FROZEN}")
for k, v in EXPECT.items():
    print(f"  expect {k} = {v}")
print()

fails = []
def check(name, got, want):
    ok = got == want
    print(f"  {'ok  ' if ok else 'FAIL'} {name}: got {got!r}" + ("" if ok else f" want {want!r}"))
    if not ok:
        fails.append(f"{name}: got {got!r} want {want!r}")

def blob(p):
    return subprocess.run(["git", "hash-object", str(p)], capture_output=True,
                          text=True).stdout.strip()[:12]

K_LINE = re.compile(r"matrices in range = (\d+)\s*->\s*undeclared faults on the first matrix = (\d+)")

def read(out):
    ks = {int(a): int(b) for a, b in K_LINE.findall(out)}
    verdict = ("RANGE_SCOPING_CONFIRMED" if "RANGE_SCOPING_CONFIRMED" in out
               else "RANGE_SCOPING_NOT_REPRODUCED" if "RANGE_SCOPING_NOT_REPRODUCED" in out
               else "NONE")
    return ks, verdict

def run(script, cwd):
    r = subprocess.run([sys.executable, "-I", str(script)], cwd=cwd,
                       capture_output=True, text=True)
    return r.returncode, r.stdout

check("repro_blob", blob(REPRO), EXPECT["repro_blob"])

# The path the reproduction itself loads, read from its source -- not built from
# the kop_root argument, which is only used to copy the checker's family.
CHECKER_LINE = re.compile(r'^CHECKER = pathlib\.Path\("([^"]+)"\)$', re.M)
_src0 = REPRO.read_text()
_m = CHECKER_LINE.findall(_src0)
check("repro_names_exactly_one_checker_path", len(_m), 1)
if len(_m) != 1:
    print("\nCannot bind the reproduction to a checker path.\nUNVERIFIED")
    raise SystemExit(2)
CHECKER_RUN = pathlib.Path(_m[0])
print(f"       the reproduction loads: {CHECKER_RUN}")
check("checker_blob_live", blob(CHECKER_RUN), EXPECT["checker_blob_live"])
named = KOP / CHECKER_REL
if named.resolve() != CHECKER_RUN.resolve():
    print(f"       NOTE: kop_root names {named}, which the reproduction does not load; "
          f"its blob is {blob(named)}")
    check("named_clone_matches_the_one_run", blob(named), blob(CHECKER_RUN))

print("\n1. PUBLISHED REPRODUCTION AGAINST THE LIVE CHECKER, UNTOUCHED")
rc, out = run(REPRO, REPRO.parent)
ks, verdict = read(out)
check("live_verdict", verdict, EXPECT["live_verdict"])
check("live_exit", rc, EXPECT["live_exit"])
print(f"       faults by k: {ks}")

with tempfile.TemporaryDirectory() as td:
    work = pathlib.Path(td)
    for d in ("ctl", "mut"):
        (work / d / "Quality").mkdir(parents=True)
        shutil.copytree(KOP / "Quality/Integration", work / d / "Quality/Integration")
        old = f'CHECKER = pathlib.Path("{CHECKER_RUN}")'
        assert _src0.count(old) == 1, "CHECKER anchor not unique"
        (work / f"repro_{d}.py").write_text(
            _src0.replace(old, f'CHECKER = pathlib.Path("{work / d / CHECKER_REL}")'))

    print("\n2. CONTROL -- unmutated copy, same layout, same repointed reproduction")
    rc, out = run(work / "repro_ctl.py", work)
    ks, verdict = read(out)
    check("control_copy_verdict", verdict, EXPECT["control_copy_verdict"])
    check("control_copy_exit", rc, EXPECT["control_copy_exit"])
    check("control_faults_equal_k_minus_1",
          all(v == k - 1 for k, v in ks.items()) and len(ks) >= 7, True)
    print(f"       faults by k: {ks}")
    if fails:
        print("\nBASELINE DID NOT REPRODUCE -- refusing to score the mutant.\nUNVERIFIED")
        raise SystemExit(2)

    p = work / "mut" / CHECKER_REL
    src = p.read_text()
    a = ('        if path not in declared:\n'
         '            errors.append("TARGET_BINDING_PROTECTED_NOT_DECLARED:" + path)\n'
         '    return errors')
    assert src.count(a) == 1, "mutation anchor not unique"
    p.write_text(src.replace(a, a + "[:1]"))
    import ast; ast.parse(p.read_text())
    print("\n3. SHAPE MUTANT -- still faults, but at most once whatever k is")
    rc, out = run(work / "repro_mut.py", work)
    ks, verdict = read(out)
    check("shape_mutant_still_faults", any(v > 0 for v in ks.values()), True)
    check("shape_mutant_faults_equal_k_minus_1",
          all(v == k - 1 for k, v in ks.items()), False)
    check("shape_mutant_verdict", verdict, EXPECT["shape_mutant_verdict"])
    check("shape_mutant_exit", rc, EXPECT["shape_mutant_exit"])
    print(f"       faults by k: {ks}")

print()
print(f"frozen {FROZEN}; {len(EXPECT)} expectations, {len(fails)} unmet")
print("VERDICT (derived from the checks above)")
print("  REVIEW=CONFIRMED -- the reproduction holds AND its verdict is bound to\n"
      "  the range-wide shape, not merely to the presence of a fault"
      if not fails else "  REVIEW=NOT_CONFIRMED\n    " + "\n    ".join(fails))
raise SystemExit(0 if not fails else 1)
