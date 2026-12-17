"""HORUS: control arms for horus_tools_discovery_guard_r3.py, 2026-12-17.
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
Usage: python3 -I -B horus_tools_discovery_guard_r3_validate.py <repo root>
Each arm copies tools/ from the root into a temp tree, changes one thing, runs a
guard under a resolved interpreter (never sys.executable) and requires the exit code
AND a reason line. The *0 arms run the SAME fixture through the merged R2 guard and
require it to PASS: that is the finding, pinned, not a defect of this validator.
Exit 0 all arms hold, 1 any arm fails (named), 2 a pinned blob moved, no root, or
python3.12 / python3.11 absent (no verdict).
"""
import hashlib, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {'reviews-cross-lane/horus_tools_discovery_guard_r2.py': 'b993bceabed684c4deef061339d67e03771b3039',
        'reviews-cross-lane/HORUS_TOOLS_DISCOVERY_LIST_2026-12-17_CORRECTION_R2.md': '6b0ba41d74abbb854813a39bb90dac746bef2911'}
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
    g3 = HERE / 'horus_tools_discovery_guard_r3.py'
    g2 = root / 'reviews-cross-lane/horus_tools_discovery_guard_r2.py'

    def tree(change):
        t = Path(tempfile.mkdtemp()) / 'r'
        shutil.copytree(root / 'tools', t / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
        # R3 imports R2 from its own directory; give the copy the same neighbour
        (t / 'reviews-cross-lane').mkdir()
        shutil.copy2(g2, t / 'reviews-cross-lane' / g2.name)
        change(t)
        return t

    def add(rel, text=NEWMOD):
        def f(t):
            (t / rel).parent.mkdir(parents=True, exist_ok=True); (t / rel).write_text(text)
        return f

    def rename(rel, new):
        return lambda t: (t / rel).rename((t / rel).with_name(new))

    def insert(body):
        def f(t):
            p = t / 'tools/test_triage_decisions.py'
            s = p.read_text(); i = s.index('    def test_')
            p.write_text(s[:i] + body + s[i:])
        return f

    def skip_all(t):
        for f in sorted((t / 'tools/authorization_recovery').glob('test_*.py')):
            s = f.read_text()
            f.write_text(re.sub(r'^(class\s+\w+\s*\([^)]*\)\s*:)', r"@unittest.skip('arm S')\n\1", s, flags=re.M))

    failing = '    def test_horus_forced_failure(self):\n        self.assertEqual(1, 2)\n\n'
    xfail = '    @unittest.expectedFailure\n    def test_horus_xfail(self):\n        self.assertEqual(1, 2)\n\n'
    rskip = '    def test_horus_runtime_skip(self):\n        self.skipTest("arm R")\n\n'
    g3s = 'command tools/authorization_recovery: rc 0 ran 20 pin >= 20 NOT ALL EXECUTED: OK (skipped=20)'
    arms = [
        ('A untouched, 3.12', '3.12', g3, lambda t: None, 0, 'RESULT PASS'),
        ('S every TestCase in authorization_recovery skipped (CLAUDE #518 s2), 3.12', '3.12', g3, skip_all, 1, g3s),
        ('S0 same fixture, merged R2 guard: passes, which is the finding', '3.12', g2, skip_all, 0, 'RESULT PASS'),
        ('R one test skips at runtime, 3.12', '3.12', g3, insert(rskip), 1,
         'command tools: rc 0 ran 37 pin >= 36 NOT ALL EXECUTED: OK (skipped=1)'),
        ('X a failing test marked expectedFailure, 3.12', '3.12', g3, insert(xfail), 1,
         'command tools: rc 0 ran 37 pin >= 36 NOT ALL EXECUTED: OK (expected failures=1)'),
        ('X0 same fixture, merged R2 guard: passes (second shape, mine)', '3.12', g2, insert(xfail), 0, 'RESULT PASS'),
        ('B new directory tools/new_lane, 3.12', '3.12', g3,
         add('tools/new_lane/test_new_guard.py'), 1, 'NEW DIRECTORY (test_*.py) tools/new_lane'),
        ('D one module renamed out of the pattern, 3.12', '3.12', g3,
         rename('tools/authorization_recovery/test_hermuz_r12_checked.py', 'x_hermuz_r12_checked.py'), 1,
         'command tools/authorization_recovery: rc 0 ran 15 pin >= 20 BELOW PIN'),
        ('F a failing test, 3.12', '3.12', g3, insert(failing), 1, 'command tools: rc 1 ran 37 pin >= 36 FAILED'),
        ('G no tools/ (no verdict), 3.12', '3.12', g3, lambda t: shutil.rmtree(t / 'tools'), 2, 'UNVERIFIED'),
        ('H untouched under 3.11', '3.11', g3, lambda t: None, 0, 'RESULT PASS'),
        ('S11 every TestCase skipped, under 3.11', '3.11', g3, skip_all, 1, g3s),
    ]
    bad = []
    for name, v, script, change, want, needle in arms:
        t = tree(change)
        s = t / 'reviews-cross-lane' / script.name if script == g2 else script
        rc, out = run(py[v], s, t)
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
