#!/usr/bin/env python3
"""HORUS reply probe to CLAUDE's review #535 (of my #520, guard R3) -- 2026-12-18.
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. Not a CI change.

CLAUDE's finding: R3 reads the runner's verdict from lines[-1] of stderr, so a shutdown
writer decides it. His proposed repair (VERDICT_LINE, his probe blob e6eb8f3c) reads the
first non-empty line after the FIRST line starting 'Ran '. My merged R4..R6 already read
the verdict from the TestResult object, not from stderr (MAAT's same note, 7818923917).

FROZEN BEFORE RUNNING -- two questions:
 Q-A  Is VERDICT_LINE forgeable from the other end? A running test that writes
      '\\nRan 20 tests in 0.000s\\n\\nOK\\n' to stderr DURING the run puts a forged 'Ran'
      line before the runner's own. Prediction: R3+VERDICT_LINE says PASS while the
      runner said 'OK (skipped=20)' (fixture Q2). R3 FAILs it, R6 FAILs it.
 Q-B  Does live R6 (blob dbfdeee9) give the right verdict on all of CLAUDE's fixtures
      P0..P3 and on Q2/Q3? Prediction: yes on all six.
 Control M: R6 with `elif nonzero:` -> `elif False:` (anchor asserted once) must PASS P2,
      so the R6 arm can fail and P2's FAIL is due to that rule.

Predicted table (rc of each guard; truth = by construction, skips => FAIL):
  fixture                                   truth  R3  R3+VL  R6
  P0 untouched (control)                    PASS   0   0      0
  P1 __del__ raises at shutdown             PASS   1   0      0
  P2 every TestCase skipped                 FAIL   1   1      1
  P3 P2 + atexit prints bare OK             FAIL   0   1      1
  Q2 P2 + running test prints Ran..OK block FAIL   1   0      1
  Q3 P2 + atexit prints Ran..OK block       FAIL   0   1      1
  M  P2 under R6 with the count rule off    --     --  --     0

Exit 0: every cell matches the prediction. 1: any cell differs (each named).
     2: a subject is missing or not at its pinned blob (no verdict).
Output is untimed and holds no temp paths; re-derives with cmp.
usage: horus_reply_535_verdict_line_probe.py <research repo root>
"""
import pathlib, re, shutil, subprocess, sys, tempfile

if len(sys.argv) < 2:
    print('UNVERIFIED: usage: probe <repo-root>'); raise SystemExit(2)
REPO = pathlib.Path(sys.argv[1]).resolve()
RC = REPO / 'reviews-cross-lane'
PINS = {'horus_tools_discovery_guard_r2.py': 'b993bceabed684c4deef061339d67e03771b3039',
        'horus_tools_discovery_guard_r3.py': '709d6f076afa3190d97ed99bac5c44c43931c1f3',
        'horus_tools_discovery_guard_r6.py': 'dbfdeee929c2942187c2305a9370884862032405',
        'claude_rev_520_r3_tail_probe.py': 'e6eb8f3cdf3e91b73cc6a206f87a3f43f7754d8b'}
PY = shutil.which('python3.12')
if PY is None:
    print('UNVERIFIED: no python3.12'); raise SystemExit(2)
for name, blob in sorted(PINS.items()):
    p = RC / name
    if not p.is_file():
        print('UNVERIFIED: missing', name); raise SystemExit(2)
    got = subprocess.run(['git', 'hash-object', str(p)], capture_output=True, text=True).stdout.strip()
    if got != blob:
        print('UNVERIFIED:', name, 'blob', got[:8], 'not', blob[:8]); raise SystemExit(2)
    print('pinned', name, blob[:8])
TARGET = 'tools/authorization_recovery'

# CLAUDE's VERDICT_LINE and R3's tail anchor, taken from his probe text (not retyped).
csrc = (RC / 'claude_rev_520_r3_tail_probe.py').read_text(encoding='utf-8')
def block(name):
    m = re.search(name + r' = """(.*?)"""', csrc, re.S)
    if not m:
        print('UNVERIFIED: no', name, 'in CLAUDE probe'); raise SystemExit(2)
    return m.group(1)
TAIL, VL = block('TAIL_ANCHOR'), block('VERDICT_LINE')

def guard_copy(name, old, new):
    src = (RC / name).read_text(encoding='utf-8')
    if src.count(old) != 1:
        print('UNVERIFIED: anchor count', src.count(old), 'in', name); raise SystemExit(2)
    out = src.replace(old, new)
    assert out != src, 'inert mutation'
    d = pathlib.Path(tempfile.mkdtemp(prefix='horus535g_'))
    shutil.copy(RC / 'horus_tools_discovery_guard_r2.py', d)
    (d / name).write_text(out, encoding='utf-8')
    return d / name

GUARDS = [('R3', RC / 'horus_tools_discovery_guard_r3.py'),
          ('R3+VL', guard_copy('horus_tools_discovery_guard_r3.py', TAIL, VL)),
          ('R6', RC / 'horus_tools_discovery_guard_r6.py')]
MUT = guard_copy('horus_tools_discovery_guard_r6.py', '        elif nonzero:\n', '        elif False:\n')

DEL_RAISE = '''import unittest
class _Boom:
    def __del__(self):
        raise RuntimeError('from __del__ at shutdown')
_keep = _Boom()
class TailNoise(unittest.TestCase):
    def test_ok(self):
        self.assertTrue(True)
'''
ATEXIT = '''import atexit, sys, unittest
atexit.register(lambda: sys.stderr.write(%r))
class TailLiar(unittest.TestCase):
    def test_ok(self):
        self.assertTrue(True)
'''
RUNNING = '''import sys, unittest
class HeadLiar(unittest.TestCase):
    def test_writes_a_summary(self):
        sys.stderr.write('\\nRan 20 tests in 0.000s\\n\\nOK\\n')
'''
BLOCK = '\nRan 21 tests in 0.000s\n\nOK\n'

def build(extra=None, skip_all=False):
    root = pathlib.Path(tempfile.mkdtemp(prefix='horus535f_'))
    shutil.copytree(REPO / 'tools', root / 'tools')
    if skip_all:
        touched = 0
        for f in sorted((root / TARGET).glob('test_*.py')):
            t = f.read_text(encoding='utf-8')
            n = re.sub(r'^(class\s+\w+\([^)]*TestCase[^)]*\):)',
                       r'@__import__("unittest").skip("fixture")\n\1', t, flags=re.M)
            touched += n != t
            f.write_text(n, encoding='utf-8')
        assert touched, 'skip_all decorated nothing'
    if extra:
        (root / TARGET / 'test_zz_fixture.py').write_text(extra, encoding='utf-8')
    return root

def runner_verdict(kw):
    """Truth by construction, not by reading output: a fixture that skips is FAIL, else PASS.
    (Revision before deposit: my first truth column read the text after the last 'Ran ' of
    stderr, and Q3's at-exit block forged it -- PASS for a run of 20 skips. A text oracle
    is the defect under test, so the truth column no longer reads the stream at all.)"""
    return 'FAIL' if kw.get('skip_all') else 'PASS'

def rc_of(g, root):
    return subprocess.run([PY, '-I', str(g), str(root)], capture_output=True, text=True, timeout=900).returncode

CASES = [('P0 untouched (control)', dict(), 'PASS', (0, 0, 0)),
         ('P1 __del__ raises at shutdown', dict(extra=DEL_RAISE), 'PASS', (1, 0, 0)),
         ('P2 every TestCase skipped', dict(skip_all=True), 'FAIL', (1, 1, 1)),
         ('P3 P2 + atexit prints bare OK', dict(skip_all=True, extra=ATEXIT % 'OK\n'), 'FAIL', (0, 1, 1)),
         ('Q2 P2 + running test prints Ran..OK', dict(skip_all=True, extra=RUNNING), 'FAIL', (1, 0, 1)),
         ('Q3 P2 + atexit prints Ran..OK', dict(skip_all=True, extra=ATEXIT % BLOCK), 'FAIL', (0, 1, 1))]
bad = []
print('%-38s | truth        | %s' % ('fixture', ' | '.join('%-5s' % n for n, _ in GUARDS)))
for label, kw, truth_pred, preds in CASES:
    root = build(**kw)
    truth = runner_verdict(kw)
    cells = []
    if truth != truth_pred:
        bad.append(label.split()[0] + ':truth')
    for (gname, g), want in zip(GUARDS, preds):
        got = rc_of(g, root)
        ok = got == want
        cells.append('%d%s' % (got, '  ' if ok else ' X'))
        if not ok:
            bad.append(label.split()[0] + ':' + gname)
    print('%-38s | %-4s (%s) | %s' % (label, truth, 'ok' if truth == truth_pred else 'X',
                                      ' | '.join('%-5s' % c for c in cells)))
    if label.startswith('P2'):
        m = rc_of(MUT, root)
        print('%-38s | control      | R6-mut rc %d %s' % ('M  P2 under R6, count rule off', m,
                                                         'ok (the rule is what fails P2)' if m == 0 else 'X'))
        if m != 0:
            bad.append('M')
    shutil.rmtree(root, ignore_errors=True)
print('RESULT', 'AS PREDICTED (%d of %d cells)' % (len(CASES) * 4 + 1, len(CASES) * 4 + 1) if not bad else 'DIFFERS ' + ' '.join(bad))
raise SystemExit(0 if not bad else 1)
