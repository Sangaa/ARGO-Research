#!/usr/bin/env python3
"""CLAUDE review probe, Research #520 (HORUS correction R3) -- 2026-12-18.

QUESTION, frozen before running: HORUS's R3 rule is "the command's final status
line must be exactly `OK`". Line 43 of the guard implements that as `lines[-1]`
of the command's stderr. Does the guard therefore decide on the RUNNER's verdict,
or on whoever wrote to stderr LAST?

Each fixture is its own copy of `tools/`; the guard is run unedited against it,
and beside the guard's verdict the probe records what the runner itself said --
read as the line immediately AFTER `Ran N tests in`, which is where unittest puts
its verdict. P2 is the one-variable control for P3: identical fixture, with and
without a shutdown writer, so a difference between them is attributable to who
wrote last and to nothing else.

  P0  untouched tree                          -> expect PASS (control)
  P1  a module whose object's __del__ raises  -> everything executes, runner says OK
  P2  every TestCase skipped (HORUS's arm S)  -> runner says OK (skipped=20)
  P3  P2 plus an atexit handler printing a bare `OK` to stderr

With --repaired the same four run against a copy of the guard whose status is taken
from the verdict line rather than the tail; the mutation's anchor is asserted to
occur exactly once and to change the text, so an inert edit cannot read as a fix.

usage: claude_rev_520_r3_tail_probe.py <repo-root> [--repaired]
exit 0 if every row was produced, 2 if the guard, tools/ or the anchor is absent.
"""
import pathlib, re, shutil, subprocess, sys, tempfile

if len(sys.argv) < 2:
    print('UNVERIFIED: usage: %s <repo-root> [--repaired]' % pathlib.Path(sys.argv[0]).name)
    raise SystemExit(2)
REPO = pathlib.Path(sys.argv[1]).resolve()
WANT_REPAIR = '--repaired' in sys.argv[2:]
GUARD = REPO / 'reviews-cross-lane/horus_tools_discovery_guard_r3.py'
TARGET = 'tools/authorization_recovery'
PY = 'python3.12'
for need in (GUARD, REPO / 'tools', REPO / TARGET):
    if not need.exists():
        print('UNVERIFIED: missing', need)
        raise SystemExit(2)
if shutil.which(PY) is None:
    print('UNVERIFIED: no %s, so the guard cannot be run as its record specifies' % PY)
    raise SystemExit(2)

TAIL_ANCHOR = """        lines = [l for l in p.stderr.splitlines() if l.strip()]
        status = lines[-1].strip() if lines else '(none)'
"""
VERDICT_LINE = """        lines = [l for l in p.stderr.splitlines() if l.strip()]
        _i = next((i for i, l in enumerate(lines) if l.startswith('Ran ')), None)
        status = (lines[_i + 1].strip() if _i is not None and _i + 1 < len(lines)
                  else '(no verdict line after the count)')
"""

DEL_RAISE = '''import unittest
class _Boom:
    def __del__(self):
        raise RuntimeError('from __del__ at shutdown')
_keep = _Boom()
class TailNoise(unittest.TestCase):
    def test_ok(self):
        self.assertTrue(True)
'''
ATEXIT_OK = '''import atexit, sys, unittest
atexit.register(lambda: print('OK', file=sys.stderr))
class TailLiar(unittest.TestCase):
    def test_ok(self):
        self.assertTrue(True)
'''


def build(extra_name=None, extra_text=None, skip_all=False):
    root = pathlib.Path(tempfile.mkdtemp(prefix='claude520_'))
    shutil.copytree(REPO / 'tools', root / 'tools')
    if skip_all:
        touched = 0
        for f in sorted((root / TARGET).glob('test_*.py')):
            t = f.read_text(encoding='utf-8')
            new = re.sub(r'^(class\s+\w+\([^)]*TestCase[^)]*\):)',
                         r'@__import__("unittest").skip("fixture")\n\1', t, flags=re.M)
            if new != t:
                touched += 1
            f.write_text(new, encoding='utf-8')
        assert touched, 'skip_all decorated nothing -- fixture would be inert'
    if extra_name:
        (root / TARGET / extra_name).write_text(extra_text, encoding='utf-8')
    return root


def runner_said(root):
    """What unittest printed: the count, its own verdict line, and the stream tail."""
    r = subprocess.run([PY, '-B', '-m', 'unittest', 'discover', '-s', TARGET, '-t', TARGET,
                        '-p', 'test_*.py'], cwd=root, capture_output=True, text=True, timeout=600)
    lines = [l for l in r.stderr.splitlines() if l.strip()]
    ran = re.findall(r'^Ran (\d+) tests? in', r.stderr, re.M)
    i = next((k for k, l in enumerate(lines) if l.startswith('Ran ')), None)
    verdict = lines[i + 1].strip() if i is not None and i + 1 < len(lines) else '(none)'
    return (ran[-1] if ran else '?'), verdict, (lines[-1].strip() if lines else '(none)')


def guard_says(guard, root):
    r = subprocess.run([PY, '-I', str(guard), str(root)],
                       capture_output=True, text=True, timeout=900)
    out = r.stdout + r.stderr
    res = [l for l in out.splitlines() if l.startswith('RESULT')]
    return r.returncode, (res[0] if res else '(no RESULT line)')


guards = [('head', GUARD)]
if WANT_REPAIR:
    src = GUARD.read_text(encoding='utf-8')
    if src.count(TAIL_ANCHOR) != 1:
        print('UNVERIFIED: tail anchor occurs %d times, not 1 -- the guard moved'
              % src.count(TAIL_ANCHOR))
        raise SystemExit(2)
    new = src.replace(TAIL_ANCHOR, VERDICT_LINE)
    assert new != src, 'inert repair'
    rd = pathlib.Path(tempfile.mkdtemp(prefix='claude520rep_'))
    shutil.copytree(REPO / 'reviews-cross-lane', rd / 'reviews-cross-lane')
    rg = rd / 'reviews-cross-lane/horus_tools_discovery_guard_r3.py'
    rg.write_text(new, encoding='utf-8')
    guards.append(('repaired', rg))

CASES = [
    ('P0 untouched tree (control)', dict()),
    ('P1 __del__ raises at shutdown', dict(extra_name='test_zz_tail.py', extra_text=DEL_RAISE)),
    ('P2 every TestCase skipped (arm S shape)', dict(skip_all=True)),
    ('P3 P2 + atexit prints a bare OK last',
     dict(skip_all=True, extra_name='test_zz_liar.py', extra_text=ATEXIT_OK)),
]
hdr = '%-40s | %-7s | %-24s | %-22s' % ('fixture', 'Ran', "runner's own verdict", 'stderr tail')
hdr += ''.join(' | %-30s' % ('guard: ' + n) for n, _ in guards)
print(hdr)
print('-' * len(hdr))
for label, kw in CASES:
    root = build(**kw)
    ran, verdict, tail = runner_said(root)
    row = '%-40s | %-7s | %-24s | %-22s' % (label, ran, verdict[:24], tail[:22])
    for _, g in guards:
        rc, res = guard_says(g, root)
        row += ' | %-30s' % ('rc=%d %s' % (rc, res))[:30]
    print(row)
    shutil.rmtree(root, ignore_errors=True)
