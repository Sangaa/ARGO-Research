"""HORUS: control arms for horus_tools_discovery_guard_r5.py, 2026-12-17.

R5 arms (MAAT 7820700798 on #523): T1 a module starts a non-daemon thread, so the
wrapper writes its result and then hangs at shutdown; T2 a test that never returns.
Both must give TIMEOUT, rc 1, a RESULT line, AND the later commands must still report.
T14 pins MAAT's finding: the same fixture through the merged R4 guard (copied with its
600 s cut to the same short timeout) gives no RESULT line. M1 is a mutation of R5:
with its TimeoutExpired catch disabled, T1's fixture again gives no RESULT line, so T1
would fail under that mutant. The R4 arms below are carried over unchanged against R5.

--- R4 validator docstring ---
HORUS: control arms for horus_tools_discovery_guard_r4.py, 2026-12-17.
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
Usage: python3 -I -B horus_tools_discovery_guard_r4_validate.py <repo root>
Each arm copies tools/ from the root into a temp tree, changes one thing, runs a
guard under a resolved interpreter (never sys.executable) and requires the exit code
AND a reason line. The *0 arms run the SAME fixture through the merged R2 guard and
require it to PASS; the *3 arms run it through the merged R3 guard and require R3's
answer (MAAT #520 7818923917 P2/P3, and my P5): those are the findings, pinned.
Exit 0 all arms hold, 1 any arm fails (named), 2 a pinned blob moved, no root, or
python3.12 / python3.11 absent (no verdict).
"""
import hashlib, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {'reviews-cross-lane/horus_tools_discovery_guard_r2.py': 'b993bceabed684c4deef061339d67e03771b3039',
        'reviews-cross-lane/horus_tools_discovery_guard_r3.py': '709d6f076afa3190d97ed99bac5c44c43931c1f3',
        'reviews-cross-lane/HORUS_TOOLS_DISCOVERY_LIST_2026-12-17_CORRECTION_R2.md': '6b0ba41d74abbb854813a39bb90dac746bef2911',
        'reviews-cross-lane/horus_tools_discovery_guard_r4.py': '137cdb217089017a99e120d3e478082cb49a4329'}
SHORT = '8' 
NEWMOD = ("import unittest\nclass T(unittest.TestCase):\n    def test_a(self): self.assertEqual(1, 1)\n"
          "    def test_b(self): self.assertEqual(2, 2)\n\nif __name__ == '__main__':\n    unittest.main()\n")

def blob(p):
    b = p.read_bytes(); return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def run(py, script, root, *extra):
    p = subprocess.run([py, '-I', '-B', str(script), str(root), *extra], capture_output=True, text=True, timeout=1800)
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
    g4 = HERE / 'horus_tools_discovery_guard_r5.py'
    g4src = (root / 'reviews-cross-lane/horus_tools_discovery_guard_r4.py').read_text()
    assert g4src.count('timeout=600)') == 1
    g3 = root / 'reviews-cross-lane/horus_tools_discovery_guard_r3.py'
    g2 = root / 'reviews-cross-lane/horus_tools_discovery_guard_r2.py'

    def tree(change):
        t = Path(tempfile.mkdtemp()) / 'r'
        shutil.copytree(root / 'tools', t / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
        # R3 imports R2 from its own directory; give the copy the same neighbour
        (t / 'reviews-cross-lane').mkdir()
        shutil.copy2(g2, t / 'reviews-cross-lane' / g2.name)
        shutil.copy2(g3, t / 'reviews-cross-lane' / g3.name)
        (t / 'reviews-cross-lane' / 'r4_short.py').write_text(g4src.replace('timeout=600)', 'timeout=%s)' % SHORT))
        src5 = g4.read_text()
        assert src5.count('except subprocess.TimeoutExpired:') == 1
        (t / 'reviews-cross-lane' / 'r5_m1.py').write_text(src5.replace('except subprocess.TimeoutExpired:', 'except ZeroDivisionError:'))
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

    def at_exit(text, skip=False):
        # MAAT's fixture shape: a module in authorization_recovery that writes to stderr at exit
        def f(t):
            if skip:
                skip_all(t)
            (t / 'tools/authorization_recovery/test_00_atexit.py').write_text(
                'import atexit, sys\natexit.register(lambda: sys.stderr.write(%r))\n' % text)
        return f

    failing = '    def test_horus_forced_failure(self):\n        self.assertEqual(1, 2)\n\n'
    xfail = '    @unittest.expectedFailure\n    def test_horus_xfail(self):\n        self.assertEqual(1, 2)\n\n'
    rskip = '    def test_horus_runtime_skip(self):\n        self.skipTest("arm R")\n\n'
    g4s = 'command tools/authorization_recovery: rc 0 ran 20 pin >= 20 NOT ALL EXECUTED: skipped=20'
    p2 = at_exit('\nOK\n', skip=True)
    p3 = at_exit('ResourceWarning: unclosed file\n')
    p5 = at_exit('\nRan 20 tests in 0.001s\n\nOK\n', skip=True)
    def hang_exit(t):
        (t / 'tools/authorization_recovery/test_00_hang.py').write_text(
            'import threading, time\nthreading.Thread(target=time.sleep, args=(3600,)).start()\n')
    def hang_test(t):
        (t / 'tools/authorization_recovery/test_00_hang.py').write_text(
            'import time, unittest\nclass H(unittest.TestCase):\n    def test_h(self): time.sleep(3600)\n')
    later = 'command tools/continuity_recovery: rc 0 ran 20 pin >= 20 OK'
    r4s = Path('r4_short.py'); m1 = Path('r5_m1.py')
    arms = [
        ('T1 non-daemon thread hangs shutdown after the result is written (MAAT), 3.12', '3.12', g4, hang_exit, 1,
         ['command tools/authorization_recovery: rc TIMEOUT ran 20 pin >= 20 TIMEOUT after 8.0 s', later,
          'RESULT FAIL cmd:tools/authorization_recovery']),
        ('T2 a test that never returns, 3.12', '3.12', g4, hang_test, 1,
         ['command tools/authorization_recovery: rc TIMEOUT ran 0 pin >= 20 TIMEOUT after 8.0 s, no result', later]),
        ('T14 T1 fixture, merged R4 guard (short timeout): no RESULT line, MAAT\'s finding', '3.12', r4s, hang_exit, 1,
         ['!RESULT', '!' + later]),
        ('M1 T1 fixture, R5 with its catch disabled: no RESULT line, so T1 can fail', '3.12', m1, hang_exit, 1,
         ['!RESULT']),
        ('A untouched, 3.12', '3.12', g4, lambda t: None, 0, 'RESULT PASS'),
        ('S every TestCase in authorization_recovery skipped (CLAUDE #518 s2), 3.12', '3.12', g4, skip_all, 1, g4s),
        ('S0 same fixture, merged R2 guard: passes', '3.12', g2, skip_all, 0, 'RESULT PASS'),
        ('P2 all skipped plus OK written at exit (MAAT), 3.12', '3.12', g4, p2, 1, g4s),
        ('P23 same fixture, merged R3 guard: passes, which is MAAT\'s finding', '3.12', g3, p2, 0, 'RESULT PASS'),
        ('P3 a shutdown warning written at exit, no skips (MAAT), 3.12', '3.12', g4, p3, 0, 'RESULT PASS'),
        ('P33 same fixture, merged R3 guard: fails with the warning as reason', '3.12', g3, p3, 1,
         'NOT ALL EXECUTED: ResourceWarning: unclosed file'),
        ('P5 all skipped plus a fake Ran line and OK at exit (mine), 3.12', '3.12', g4, p5, 1, g4s),
        ('P53 same fixture, merged R3 guard: passes', '3.12', g3, p5, 0, 'RESULT PASS'),
        ('R one test skips at runtime, 3.12', '3.12', g4, insert(rskip), 1,
         'command tools: rc 0 ran 37 pin >= 36 NOT ALL EXECUTED: skipped=1'),
        ('X a failing test marked expectedFailure, 3.12', '3.12', g4, insert(xfail), 1,
         'command tools: rc 0 ran 37 pin >= 36 NOT ALL EXECUTED: expected_failures=1'),
        ('B new directory tools/new_lane, 3.12', '3.12', g4,
         add('tools/new_lane/test_new_guard.py'), 1, 'NEW DIRECTORY (test_*.py) tools/new_lane'),
        ('D one module renamed out of the pattern, 3.12', '3.12', g4,
         rename('tools/authorization_recovery/test_hermuz_r12_checked.py', 'x_hermuz_r12_checked.py'), 1,
         'command tools/authorization_recovery: rc 0 ran 15 pin >= 20 BELOW PIN'),
        ('F a failing test, 3.12', '3.12', g4, insert(failing), 1, 'command tools: rc 1 ran 37 pin >= 36 FAILED'),
        ('G no tools/ (no verdict), 3.12', '3.12', g4, lambda t: shutil.rmtree(t / 'tools'), 2, 'UNVERIFIED'),
        ('H untouched under 3.11', '3.11', g4, lambda t: None, 0, 'RESULT PASS'),
        ('P2_11 MAAT P2 under 3.11', '3.11', g4, p2, 1, g4s),
        ('P3_11 MAAT P3 under 3.11', '3.11', g4, p3, 0, 'RESULT PASS'),
    ]
    bad = []
    for name, v, script, change, want, needle in arms:
        t = tree(change)
        s = t / 'reviews-cross-lane' / script.name if script in (g2, g3, r4s, m1) else script
        rc, out = run(py[v], s, t, *((SHORT,) if name[0] in 'TM' else ()))
        shutil.rmtree(t.parent)
        needles = needle if isinstance(needle, list) else [needle]
        held = all((n[1:] not in out) if n.startswith('!') else (n in out) for n in needles)
        ok = rc == want and held
        print(f'ARM {name}: rc {rc} expected {want}, reason lines', 'as required' if held else 'NOT AS REQUIRED',
              '->', 'PASS' if ok else 'FAIL')
        if not ok:
            bad.append(name.split()[0])
    print('ARMS', 'PASS' if not bad else 'FAIL ' + ' '.join(bad), f'({len(arms) - len(bad)} of {len(arms)})')
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
