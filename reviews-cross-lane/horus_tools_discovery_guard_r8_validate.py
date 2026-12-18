"""HORUS: control arms for horus_tools_discovery_guard_r8.py, 2026-12-18.
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. SESSION-DERIVED / AWAITS REVIEW.

FROZEN BEFORE RUNNING.
Two parts.
1. CARRY: R7's merged validator (blob 00bec07, not edited) is run in a temp directory where the
   file it calls horus_tools_discovery_guard_r7.py holds R8's bytes. Predicted: 51 of 52 arms
   hold and only M7 fails. M7 is R7 with its EMPTY branch disabled on a pytest-style module, and
   asserts RESULT PASS; under R8 the same module is also UNCOLLECTED, so R8-with-EMPTY-disabled
   still fails it. That one changed arm is R8 working, not R7 breaking; the M8 arm below takes
   over M7's job (show the new branch can fail).
2. New arms, from ARGO's review of R7 (#553, comment 7830214026) and from re-deriving it:
   X1  append `def test_argo_x1_uncollected(): assert False` to tools/test_house_closure_triage.py
       (ARGO's X1): R8 FAIL, UNCOLLECTED: test_house_closure_triage.py (file names, as R7's EMPTY prints them).
   X10 the X1 fixture through merged R7: RESULT PASS, ARGO's finding pinned.
   X2  a new module with one passing TestCase and a failing pytest-style function (ARGO's X2):
       R8 FAIL, UNCOLLECTED: test_zz_argo_x2.  X20 through R7: RESULT PASS.
   X2c X2 without the TestCase (ARGO's control): EMPTY MODULE, R7's reason comes first.
   C1  a failing TestCase method in the X1 file (ARGO's control): FAILED.
   Y1  a mixed module whose extra test is `class TestY(object)` with a failing method: UNCOLLECTED.
   Y3  a mixed module whose extra test is `async def test_y()`: UNCOLLECTED.
   Y2  a mixed module that imports a function under a test* name (`from os.path import join as
       test_join`): RESULT PASS -- an import is not a definition, no false FAIL.
   Y4  a mixed module with `class TestMix(Base)` where Base is a plain local class: RESULT PASS.
       This is R8's stated limit (a false PASS), pinned rather than hidden.
   M8  R8 with its UNCOLLECTED branch disabled, on the X1 fixture: RESULT PASS, so X1 can fail.
   A   untouched tree, 3.12: RESULT PASS.  H the same under 3.11.  X1_11 X1 under 3.11.
Exit 0 every arm holds, 1 any arm fails (named), 2 a pinned blob moved or no root/interpreter.
Output sorted, untimed; re-derives with cmp.
Usage: python3 -I -B horus_tools_discovery_guard_r8_validate.py <ARGO-Research root>
"""
import hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {'reviews-cross-lane/horus_tools_discovery_guard_r2.py': 'b993bceabed684c4deef061339d67e03771b3039',
        'reviews-cross-lane/horus_tools_discovery_guard_r7.py': '9f9e40c7ec2c7130492e82de9b08d94929c024ab',
        'reviews-cross-lane/horus_tools_discovery_guard_r7_validate.py': '00bec077931586ab0080a43c5bf92c18e5d26fba'}
TC = "import unittest\nclass T(unittest.TestCase):\n    def test_ok(self): self.assertEqual(1, 1)\n"

def blob(p):
    b = p.read_bytes(); return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def main(root):
    root = Path(root).resolve()
    if not (root / 'tools').is_dir():
        print('UNVERIFIED: no tools/ under the given root'); return 2
    for rel, want in PINS.items():
        if not (root / rel).is_file() or blob(root / rel) != want:
            print('UNVERIFIED: pinned subject missing or moved:', rel); return 2
    py = {v: shutil.which(f'python{v}') for v in ('3.12', '3.11')}
    if not all(py.values()):
        print('UNVERIFIED: need python3.12 and python3.11'); return 2
    g8 = HERE / 'horus_tools_discovery_guard_r8.py'
    g2 = root / 'reviews-cross-lane/horus_tools_discovery_guard_r2.py'
    g7 = root / 'reviews-cross-lane/horus_tools_discovery_guard_r7.py'
    src8 = g8.read_text()
    br = "        elif unc:"
    assert src8.count(br) == 1
    bad = []

    # 1. CARRY
    c = Path(tempfile.mkdtemp())
    try:
        shutil.copy2(root / 'reviews-cross-lane/horus_tools_discovery_guard_r7_validate.py', c / 'v7.py')
        shutil.copy2(g2, c / g2.name)
        (c / 'horus_tools_discovery_guard_r7.py').write_text(src8)
        p = subprocess.run([sys.executable, '-I', '-B', str(c / 'v7.py'), str(root)], capture_output=True, text=True, timeout=3600)
    finally:
        shutil.rmtree(c)
    lines = p.stdout.splitlines()
    failed = sorted(l.split(':')[0][4:] for l in lines if l.startswith('ARM ') and l.endswith('-> FAIL'))
    last = lines[-1] if lines else ''
    ok = p.returncode == 1 and last == 'ARMS FAIL M7 (51 of 52)' and len(failed) == 1 and failed[0].startswith('M7 ')
    print('ARM CARRY R7 validator against R8: rc %d, %s, failing arms: %s -> %s'
          % (p.returncode, last, ' | '.join(f.split()[0] for f in failed) or 'none', 'PASS' if ok else 'FAIL'))
    if not ok:
        bad.append('CARRY')

    # 2. new arms
    def tree(change):
        t = Path(tempfile.mkdtemp()) / 'r'
        shutil.copytree(root / 'tools', t / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
        rc_ = t / 'reviews-cross-lane'; rc_.mkdir()
        shutil.copy2(g2, rc_ / g2.name)
        shutil.copy2(g8, rc_ / 'g8.py')
        shutil.copy2(g7, rc_ / 'r7_merged.py')
        (rc_ / 'r8_m8.py').write_text(src8.replace(br, '        elif False:'))
        change(t)
        return t
    def append(rel, text):
        def f(t):
            p_ = t / rel; p_.write_text(p_.read_text() + '\n' + text)
        return f
    def add(rel, text):
        def f(t):
            (t / rel).write_text(text)
        return f
    X1 = 'def test_argo_x1_uncollected():\n    assert False\n'
    X2 = TC + '\ndef test_hidden():\n    assert False\n'
    C1 = ('import unittest as _u\nclass ArgoC1(_u.TestCase):\n    def test_argo_c1(self):\n        self.assertEqual(1, 2)\n')
    Y1 = TC + '\nclass TestY(object):\n    def test_y(self):\n        assert False\n'
    Y3 = TC + '\nasync def test_y():\n    assert False\n'
    Y2 = 'from os.path import join as test_join\n' + TC
    Y4 = TC + '\nclass Base:\n    pass\nclass TestMix(Base):\n    def test_y(self):\n        assert False\n'
    hc = 'tools/test_house_closure_triage.py'
    unc = lambda m: ['command tools: rc 0 ran 37 pin >= 36 UNCOLLECTED: ' + m + '.py', 'RESULT FAIL cmd:tools']
    arms = [
        ('X1 pytest-style function appended to a passing module (ARGO X1), 3.12', '3.12', 'g8.py', append(hc, X1), 1,
         ['command tools: rc 0 ran 36 pin >= 36 UNCOLLECTED: test_house_closure_triage.py', 'RESULT FAIL cmd:tools']),
        ('X10 X1 fixture, merged R7: RESULT PASS, ARGO\'s finding', '3.12', 'r7_merged.py', append(hc, X1), 0,
         ['command tools: rc 0 ran 36 pin >= 36 OK', 'RESULT PASS']),
        ('X2 new module, passing TestCase plus failing function (ARGO X2), 3.12', '3.12', 'g8.py', add('tools/test_zz_argo_x2.py', X2), 1,
         unc('test_zz_argo_x2')),
        ('X20 X2 fixture, merged R7: RESULT PASS', '3.12', 'r7_merged.py', add('tools/test_zz_argo_x2.py', X2), 0, ['RESULT PASS']),
        ('X2c X2 without the TestCase (ARGO control): EMPTY first, 3.12', '3.12', 'g8.py',
         add('tools/test_zz_argo_x2.py', 'def test_hidden():\n    assert False\n'), 1,
         ['command tools: rc 0 ran 36 pin >= 36 EMPTY MODULE: test_zz_argo_x2.py', 'RESULT FAIL cmd:tools']),
        ('C1 failing TestCase method in the X1 file (ARGO control), 3.12', '3.12', 'g8.py', append(hc, C1), 1,
         ['command tools: rc 1 ran 37 pin >= 36 FAILED']),
        ('Y1 extra test is class TestY(object), 3.12', '3.12', 'g8.py', add('tools/test_zz_y.py', Y1), 1, unc('test_zz_y')),
        ('Y3 extra test is async def test_y, 3.12', '3.12', 'g8.py', add('tools/test_zz_y.py', Y3), 1, unc('test_zz_y')),
        ('Y2 a test* name imported, not defined: no false FAIL, 3.12', '3.12', 'g8.py', add('tools/test_zz_y.py', Y2), 0,
         ['command tools: rc 0 ran 37 pin >= 36 OK', 'RESULT PASS']),
        ('Y4 class TestMix(Base), Base a plain local class: the stated limit (a false PASS), 3.12', '3.12', 'g8.py',
         add('tools/test_zz_y.py', Y4), 0, ['command tools: rc 0 ran 37 pin >= 36 OK', 'RESULT PASS']),
        ('M8 X1 fixture, R8 with its UNCOLLECTED branch disabled: RESULT PASS, so X1 can fail', '3.12', 'r8_m8.py',
         append(hc, X1), 0, ['RESULT PASS']),
        ('A untouched, 3.12', '3.12', 'g8.py', lambda t: None, 0, ['RESULT PASS']),
        ('H untouched, 3.11', '3.11', 'g8.py', lambda t: None, 0, ['RESULT PASS']),
        ('X1_11 X1 under 3.11', '3.11', 'g8.py', append(hc, X1), 1, ['UNCOLLECTED: test_house_closure_triage.py']),
    ]
    for name, v, script, change, want, needles in arms:
        t = tree(change)
        try:
            p = subprocess.run([py[v], '-I', '-B', str(t / 'reviews-cross-lane' / script), str(t)],
                               capture_output=True, text=True, timeout=1800)
        finally:
            shutil.rmtree(t.parent)
        out = p.stdout.splitlines()
        lines_ok = all(n in out if n.startswith('command ') or n.startswith('RESULT') else n in p.stdout for n in needles)
        ok = p.returncode == want and lines_ok
        print(f'ARM {name}: rc {p.returncode} expected {want}, reason lines', 'as required' if lines_ok else 'NOT AS REQUIRED',
              '->', 'PASS' if ok else 'FAIL')
        if not ok:
            bad.append(name.split()[0])
    n = len(arms) + 1
    print('ARMS', 'PASS' if not bad else 'FAIL ' + ' '.join(bad), f'({n - len(bad)} of {n})')
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
