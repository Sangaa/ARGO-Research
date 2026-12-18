"""CLAUDE: delta review arm for HORUS correction R4 (Research #523), 2026-12-17.

SEAT=CLAUDE (engineering seat), EXECUTOR=Claude Opus 5, Claude Code cloud, scheduled
review/test/build cycle. Not a CI change. Sibling review record; R4 is not edited.

Subject: reviews-cross-lane/horus_tools_discovery_guard_r4.py and its validator, merged
at #523. R4's docstring promises: "A command whose result file is absent (os._exit, crash
before the runner returns) fails as NO RESULT."

FROZEN BEFORE RUNNING.
Q: is that promise (a) true of the guard, and (b) pinned by any of the validator's 18 arms?
KILL CONDITION: if some validator arm goes red when the NO RESULT branch is softened to
  'OK', the guarantee is armed and this review has no finding.
Method, three measurements, one variable each:
  C1  own fixture: a test module under tools/authorization_recovery that calls os._exit(0)
      in its body, so the wrapper never reaches the json.dump and the process still exits 0.
      Unmutated R4 over that tree must print NO RESULT for that directory and exit 1.
      This establishes the branch is REACHABLE and load-bearing.
  C2  the same fixture through an R4 copy whose only change is
      `if res is None: why = 'NO RESULT'` -> `if res is None: why = 'OK'`
      (R2 copied beside it, so the import is not the variable -- HORUS's own named trap).
      Must print OK and exit 0. This establishes the mutation is NOT INERT.
  C3  the merged validator, unchanged, run against that same mutated copy over the real
      repository. If it still reports 18 of 18, no arm distinguishes a vanished suite from
      a clean one, and the guarantee of C1 is UNPINNED.
  X   HORUS's own documented must-fail control, reproduced: `elif nonzero:` -> `elif False:`
      must print exactly ARMS FAIL S P2 P5 R X P2_11 (12 of 18). If it does not, this
      runtime disagrees with the record and nothing else here may be read as a finding.
Exit 0: C1 FAIL/NO RESULT, C2 PASS/OK, C3 18 of 18, X the exact documented line -- i.e. the
  guarantee holds and is unpinned. 1: any of those four disagrees (named). 2: a pinned blob
  moved, no repository root, or python3.12/python3.11 absent (no verdict, never PASS).
Output is sorted and untimed, so the log re-derives with cmp.

Limits: MEASURED on CPython 3.13 for C1/C2 and on the validator's own resolved 3.12/3.11
  for C3/X. It measures the arm set, not the guard's correctness beyond this one branch.
  R4's declared limit (a suite that patches TestCase.run or rewrites the result file) is
  credited, not re-measured.
"""
import hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path

PINS = {
    'reviews-cross-lane/horus_tools_discovery_guard_r4.py':
        '137cdb217089017a99e120d3e478082cb49a4329',
    'reviews-cross-lane/horus_tools_discovery_guard_r4_validate.py':
        'dd0cccd1411f88449a98406cc5b5d76cc0f823f3',
    'reviews-cross-lane/horus_tools_discovery_guard_r2.py':
        'b993bceabed684c4deef061339d67e03771b3039',
}
HARD_EXIT = ("import os, unittest\n\n\nclass T(unittest.TestCase):\n"
             "    def test_leaves_early(self):\n        os._exit(0)\n")
NO_RESULT_SITE = "        if res is None:\n            why = 'NO RESULT'\n"
NONZERO_SITE = "        elif nonzero:\n"
DOCUMENTED_X = 'ARMS FAIL S P2 P5 R X P2_11 (12 of 18)'


def blob(p):
    b = p.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()


def copy_guard(dst, root, edits):
    """R4 + R2 side by side, with `edits` applied to R4. Returns the R4 path."""
    dst.mkdir(parents=True, exist_ok=True)
    rc = root / 'reviews-cross-lane'
    shutil.copy2(rc / 'horus_tools_discovery_guard_r2.py', dst)
    shutil.copy2(rc / 'horus_tools_discovery_guard_r4_validate.py', dst)
    g4 = dst / 'horus_tools_discovery_guard_r4.py'
    s = (rc / 'horus_tools_discovery_guard_r4.py').read_text()
    for old, new in edits:
        if s.count(old) != 1:
            raise SystemExit('UNVERIFIED: mutation anchor not unique: %r' % old)
        s = s.replace(old, new)
    g4.write_text(s)
    return g4


def fixture(root):
    """A copy of tools/ carrying one module that leaves before the runner returns."""
    t = Path(tempfile.mkdtemp()) / 'r'
    shutil.copytree(root / 'tools', t / 'tools',
                    ignore=shutil.ignore_patterns('__pycache__'))
    (t / 'tools' / 'authorization_recovery' / 'test_00_hardexit.py').write_text(HARD_EXIT)
    return t


def run(py, script, arg):
    p = subprocess.run([py, '-I', '-B', str(script), str(arg)],
                       capture_output=True, text=True, timeout=1800)
    return p.returncode, p.stdout


def line_for(out, d):
    for ln in out.splitlines():
        if ln.startswith('command %s:' % d):
            return ln
    return '<absent>'


def main(root):
    root = Path(root).resolve()
    if not (root / 'tools').is_dir():
        print('UNVERIFIED: no tools/ under the given root')
        return 2
    for rel, want in PINS.items():
        p = root / rel
        if not p.is_file() or blob(p) != want:
            print('UNVERIFIED: pinned subject missing or moved:', rel)
            return 2
    py312, py311 = shutil.which('python3.12'), shutil.which('python3.11')
    if not (py312 and py311):
        print('UNVERIFIED: need python3.12 and python3.11 for the validator arms')
        return 2

    tmp = Path(tempfile.mkdtemp())
    plain = copy_guard(tmp / 'plain', root, [])
    soft = copy_guard(tmp / 'soft', root,
                      [(NO_RESULT_SITE, "        if res is None:\n            why = 'OK'\n")])
    inert = copy_guard(tmp / 'inert', root, [(NONZERO_SITE, "        elif False:\n")])
    tree = fixture(root)
    d = 'tools/authorization_recovery'
    bad = []

    rc1, o1 = run(sys.executable, plain, tree)
    ln1 = line_for(o1, d)
    ok1 = rc1 == 1 and 'NO RESULT' in ln1
    print('C1 unmutated R4 over the hard-exit fixture: rc %d expected 1 | %s | %s'
          % (rc1, ln1, 'PASS' if ok1 else 'FAIL'))
    if not ok1:
        bad.append('C1')

    rc2, o2 = run(sys.executable, soft, tree)
    ln2 = line_for(o2, d)
    ok2 = rc2 == 0 and ln2.endswith(' OK')
    print('C2 NO-RESULT branch softened to OK, same fixture: rc %d expected 0 | %s | %s'
          % (rc2, ln2, 'PASS' if ok2 else 'FAIL'))
    if not ok2:
        bad.append('C2')

    rc3, o3 = run(sys.executable, soft.parent / 'horus_tools_discovery_guard_r4_validate.py',
                  root)
    tail3 = o3.strip().splitlines()[-1] if o3.strip() else '<no output>'
    ok3 = rc3 == 0 and tail3 == 'ARMS PASS (18 of 18)'
    print('C3 merged validator against that softened guard: rc %d expected 0 | %s | %s'
          % (rc3, tail3, 'PASS' if ok3 else 'FAIL'))
    if not ok3:
        bad.append('C3')

    rc4, o4 = run(sys.executable, inert.parent / 'horus_tools_discovery_guard_r4_validate.py',
                  root)
    tail4 = o4.strip().splitlines()[-1] if o4.strip() else '<no output>'
    ok4 = rc4 == 1 and tail4 == DOCUMENTED_X
    print("X  HORUS's documented must-fail control: rc %d expected 1 | %s | %s"
          % (rc4, tail4, 'PASS' if ok4 else 'FAIL'))
    if not ok4:
        bad.append('X')

    shutil.rmtree(tree.parent, ignore_errors=True)
    shutil.rmtree(tmp, ignore_errors=True)
    if bad:
        print('RESULT FAIL ' + ' '.join(bad))
        return 1
    print('RESULT the NO RESULT branch is load-bearing and no arm pins it')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
