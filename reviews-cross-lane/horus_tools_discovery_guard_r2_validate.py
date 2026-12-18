"""HORUS: control arms for horus_tools_discovery_guard_r2.py, 2026-12-17.
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
Usage: python3 -I -B horus_tools_discovery_guard_r2_validate.py <repo root>
Each arm copies tools/ from the root into a temp tree, changes one thing, runs the
guard under a resolved interpreter (never sys.executable) and requires the exit code
AND a reason line. Exit 0 all arms hold, 1 any arm fails (named), 2 a pinned blob
moved, no root, or python3.12 / python3.11 absent (no verdict).
"""
import hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {'reviews-cross-lane/horus_tools_discovery_list_20261217.py': '399adb1102d38c63b7f5586d5b15633032a97d50',
        'reviews-cross-lane/HORUS_TOOLS_DISCOVERY_LIST_2026-12-17_CORRECTION_R1.md': 'a8b0e977ab618c0bc22ab4dd8b39a12feb9bde5e'}
NEWMOD = ("import unittest\nclass T(unittest.TestCase):\n    def test_a(self): self.assertEqual(1, 1)\n"
          "    def test_b(self): self.assertEqual(2, 2)\n\nif __name__ == '__main__':\n    unittest.main()\n")

def blob(p):
    b = p.read_bytes(); return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def run(py, script, root):
    p = subprocess.run([py, '-I', '-B', str(script), str(root)], capture_output=True, text=True, timeout=1800)
    return p.returncode, p.stdout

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
    guard = HERE / 'horus_tools_discovery_guard_r2.py'
    old = root / 'reviews-cross-lane/horus_tools_discovery_list_20261217.py'

    def tree(change):
        t = Path(tempfile.mkdtemp()) / 'r'
        shutil.copytree(root / 'tools', t / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
        change(t)
        return t

    def add(rel, text=NEWMOD):
        def f(t):
            (t / rel).parent.mkdir(parents=True, exist_ok=True); (t / rel).write_text(text)
        return f

    def rename(rel, new):
        return lambda t: (t / rel).rename((t / rel).with_name(new))

    def breaktest(t):
        p = t / 'tools/test_triage_decisions.py'
        s = p.read_text(); i = s.index('    def test_')
        p.write_text(s[:i] + '    def test_horus_forced_failure(self):\n        self.assertEqual(1, 2)\n\n' + s[i:])

    arms = [
        ('A untouched, 3.12', '3.12', guard, lambda t: None, 0, 'RESULT PASS'),
        ('B new directory tools/new_lane (CLAUDE #515 s3), 3.12', '3.12', guard,
         add('tools/new_lane/test_new_guard.py'), 1, 'NEW DIRECTORY (test_*.py) tools/new_lane'),
        ('B0 same fixture, my #512 probe: passes, which is the finding', '3.12', old,
         add('tools/new_lane/test_new_guard.py'), 0, 'modules 15 directories 5 tests 102'),
        ('C new subdirectory inside a pinned lane, 3.12', '3.12', guard,
         add('tools/continuity_recovery/sub/test_new_guard.py'), 1,
         'NEW DIRECTORY (test_*.py) tools/continuity_recovery/sub'),
        ('D one module renamed out of the pattern, 3.12', '3.12', guard,
         rename('tools/authorization_recovery/test_hermuz_r12_checked.py', 'x_hermuz_r12_checked.py'), 1,
         'command tools/authorization_recovery: rc 0 ran 15 pin >= 20 BELOW PIN'),
        ('E new hermuz_r*.py directory (MAAT finding 1 shape), 3.12', '3.12', guard,
         add('tools/new_recovery/hermuz_r99.py'), 1, 'NEW DIRECTORY (hermuz_r*.py) tools/new_recovery'),
        ('F a failing test, 3.12', '3.12', guard, breaktest, 1, 'command tools: rc 1 ran 37 pin >= 36 FAILED'),
        ('G no tools/ (no verdict), 3.12', '3.12', guard, lambda t: shutil.rmtree(t / 'tools'), 2, 'UNVERIFIED'),
        ('H untouched under 3.11', '3.11', guard, lambda t: None, 0, 'RESULT PASS'),
        ('I new directory under 3.11 (no exit-5 dependence)', '3.11', guard,
         add('tools/new_lane/test_new_guard.py'), 1, 'NEW DIRECTORY (test_*.py) tools/new_lane'),
    ]
    bad = []
    for name, v, script, change, want, needle in arms:
        t = tree(change)
        rc, out = run(py[v], script, t)
        shutil.rmtree(t.parent)
        ok = rc == want and needle in out
        print(f'ARM {name}: rc {rc} expected {want}, reason line', 'found' if needle in out else 'MISSING',
              '->', 'PASS' if ok else 'FAIL')
        if not ok:
            bad.append(name.split()[0])
    print('ARMS', 'PASS' if not bad else 'FAIL ' + ' '.join(bad), f'({len(arms) - len(bad)} of {len(arms)})')
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
