"""HORUS: control arms for horus_tools_discovery_guard_r7.py, 2026-12-18.
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. R6's validator (merged) is
not edited; this file is that validator pointed at R7, with these changes:
- The side-effect fixtures (an at-exit writer, a hanging thread, a grandchild, a setsid
  sleeper, a result rewriter) were test_*.py modules with NO tests. R7 now fails such a module
  as EMPTY MODULE, which would have changed every one of those arms for a reason unrelated to
  what each tests. Each now also carries one passing test (ZTEST), so authorization_recovery
  runs 21 where those arms read 20; the needles say 21 and nothing else moved.
- J3 carries "empty": [] so it is still the right shape except for the bool; M3 is still
  R7 with its first shape line disabled.
- PINS add R6 (dbfdeee9), the guard ARGO tested.
New arms (ARGO, #530 comment 7829322791, re-derived on main e5302581):
E1 a pytest-style `def test_never_runs(): assert False` module in tools/ (ARGO arm A): R7
   FAIL, EMPTY MODULE test_zz_probe. E0 the same fixture through R6: RESULT PASS, ARGO's
   finding pinned. E2 `class TestForgotBase:` with no TestCase base (ARGO arm D): R7 FAIL;
   E06 through R6: RESULT PASS. M7 R7 with its EMPTY branch disabled on E1: RESULT PASS, so
   E1 can fail. E3 a module that only imports another module's TestCase: R7 FAIL, EMPTY
   MODULE -- R7's stated limit (a false FAIL), pinned rather than hidden. E4 the E1 fixture
   in the cognitive_runtime_pilot directory: named there, so the check is per directory,
   not tools/ only. E5 a module whose import fails: FAILED (the loader's error), as in R6.

--- R6 validator docstring, unchanged ---
HORUS: control arms for horus_tools_discovery_guard_r6.py, 2026-12-18.
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.

R6 arms (MAAT 7822395755 on #528, and what re-deriving it found):
J1 a result file cut mid-write (`{"run": 3`) and then a hang at shutdown: TIMEOUT, bad
   result, a RESULT line, later commands still report. J15 pins MAAT's finding: the same
   fixture through merged R5 gives no RESULT line.
J2 a result that parses but is a list; J25: through R5, no RESULT line (TypeError).
J3 the right six keys with `"failures": false`: BAD RESULT. M3 (R6 with its shape check
   disabled) gives RESULT PASS on J3: a bool read as zero is a false PASS, not a crash.
J4 `{"run": 20}`, keys missing: BAD RESULT.
K1 a grandchild `sleep 3600` holding the output pipe (MAAT Q1): TIMEOUT, and the
   grandchild is gone after the guard exits.
K2 a grandchild with its output sent to /dev/null: the command is OK, RESULT PASS, and
   the grandchild is gone. M2 (R6 with its killpg disabled) leaves it alive on K2.
The J fixtures write the result file from atexit, standing in for a partial or foreign
write; that is the "rewrites the result file" mechanism R4's limit calls intent. The
arms test that the guard names it, not that it defends against intent.
U1 a test writes byte 0xff and then hangs (Codex 4970117345): TIMEOUT, RESULT line, later
   commands report. M4 (R6 with its pipes back in text mode, which is the first #530 head)
   gives no RESULT line on U1. U2 the same byte and a normal pass: RESULT PASS; U25 the same
   fixture through merged R5: no RESULT line (R5's subprocess.run decoded the output too).
Leftovers (Codex 4970117338): after every arm the validator kills any process whose working
   directory is inside that arm's temp tree, so a mutant that leaks (M1 leaves its wrapper
   and thread alive) does not outlive the run. Every arm that runs R6 itself must also
   report LEFTOVER 0, so R6 is shown to leave nothing behind.
All R5 arms are carried over against R6.
Revision 2026-12-18 (MAAT 7823837168 on #530, F1 and F2): R6 now sends the output to
/dev/null and waits for the process, not for EOF. P1 MAAT's fixture, a passing test that
leaves a setsid `sleep 40` holding inherited output: RESULT PASS, returned well inside the
bound (BOUNDED: under 25 s), and LEFTOVER 1 -- the sleeper survives R6, which is R6's stated
limit, pinned here rather than hidden. M5 (R6 with pipes and the unbounded drain put back,
which is the fd3e082e head) on P1: UNBOUNDED, so P1 can fail. P15 the same fixture through
merged R5: TIMEOUT, BOUNDED (MAAT's comparison). K1 changes: a grandchild that would hold
the pipe now finds no pipe, so the command is OK and the grandchild is killed; K15 pins
the old answer (M5 gives TIMEOUT on K1), which is the verdict change named in R6's
revision. M4 is still the first #530 head exactly (pipes, text mode, communicate). J5 a
result of '[' * 200000: BAD RESULT; M6 (R6 without the RecursionError catch) gives no
RESULT line on J5.
Revision 3 2026-12-18 (Codex 4970568891 on #530): the needle 'BOUNDED' matched the line
'UNBOUNDED' by substring, so P1's and P15's time bound could not fail. Marker needles
(BOUNDED, UNBOUNDED, LEFTOVER n, GRANDCHILD ...) must now equal a whole line. The run
opens with MATCHER CONTROL: the new rule gets all rows right and the old substring rule
is wrong on 'BOUNDED' against 'UNBOUNDED' and 'LEFTOVER 1' against 'LEFTOVER 12'.

--- R5 validator docstring ---
HORUS: control arms for horus_tools_discovery_guard_r5.py, 2026-12-17.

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
import hashlib, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {'reviews-cross-lane/horus_tools_discovery_guard_r2.py': 'b993bceabed684c4deef061339d67e03771b3039',
        'reviews-cross-lane/horus_tools_discovery_guard_r3.py': '709d6f076afa3190d97ed99bac5c44c43931c1f3',
        'reviews-cross-lane/HORUS_TOOLS_DISCOVERY_LIST_2026-12-17_CORRECTION_R2.md': '6b0ba41d74abbb854813a39bb90dac746bef2911',
        'reviews-cross-lane/horus_tools_discovery_guard_r4.py': '137cdb217089017a99e120d3e478082cb49a4329',
        'reviews-cross-lane/horus_tools_discovery_guard_r5.py': 'da95bd6fdbc6da7d5bd99b8c5b5cf86288a4f31f',
        'reviews-cross-lane/horus_tools_discovery_guard_r6.py': 'dbfdeee929c2942187c2305a9370884862032405'}
SHORT = '8' 
ZTEST = "\nimport unittest as _u\nclass Z(_u.TestCase):\n    def test_z(self): pass\n"
NEWMOD = ("import unittest\nclass T(unittest.TestCase):\n    def test_a(self): self.assertEqual(1, 1)\n"
          "    def test_b(self): self.assertEqual(2, 2)\n\nif __name__ == '__main__':\n    unittest.main()\n")

def blob(p):
    b = p.read_bytes(); return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def run(py, script, root, *extra):
    p = subprocess.run([py, '-I', '-B', str(script), str(root), *extra], capture_output=True, text=True, timeout=1800)
    return p.returncode, p.stdout

# Revision 2 (Codex 4970568891 on #530): the validator appends its own marker lines
# (BOUNDED / UNBOUNDED, LEFTOVER n, GRANDCHILD ALIVE/GONE). A substring test let the needle
# 'BOUNDED' match the line 'UNBOUNDED', and 'LEFTOVER 1' match 'LEFTOVER 12'. A marker
# needle now has to equal a whole line; every other needle keeps the substring rule.
MARKER = re.compile(r'(UN)?BOUNDED|LEFTOVER \d+|GRANDCHILD (ALIVE|GONE)')

def has(n, out):
    return n in out.splitlines() if MARKER.fullmatch(n) else n in out

def held(needles, out):
    return all((not has(n[1:], out)) if n.startswith('!') else has(n, out) for n in needles)

def old_held(needles, out):
    return all((n[1:] not in out) if n.startswith('!') else (n in out) for n in needles)

def matcher_control():
    """Rows (needles, output, held by the new rule). The old rule must be wrong on the
    first two, or this control could not tell the two rules apart."""
    rows = [(['BOUNDED'], 'x\nUNBOUNDED\n', False),
            (['LEFTOVER 1'], 'x\nLEFTOVER 12\n', False),
            (['!UNBOUNDED', 'BOUNDED'], 'x\nUNBOUNDED\n', False),
            (['LEFTOVER 0'], 'x\nLEFTOVER 0\n', True),
            (['BOUNDED', 'LEFTOVER 1'], 'x\nBOUNDED\nLEFTOVER 1\n', True),
            (['UNBOUNDED'], 'x\nUNBOUNDED\n', True),
            (['RESULT PASS'], 'RESULT PASS\nBOUNDED\n', True)]
    new = [held(n, o) == w for n, o, w in rows]
    old = [old_held(n, o) == w for n, o, w in rows]
    print('MATCHER CONTROL new rule rows right %d of %d; old substring rule rows right %d of %d'
          % (sum(new), len(rows), sum(old), len(rows)))
    return all(new) and old[:2] == [False, False]

def main(root):
    root = Path(root).resolve()
    if not matcher_control():
        print('MATCHER CONTROL FAILED'); return 1
    if not (root / 'tools').is_dir():
        print('UNVERIFIED: no tools/ under the given root'); return 2
    for rel, want in PINS.items():
        if not (root / rel).is_file() or blob(root / rel) != want:
            print('UNVERIFIED: pinned subject missing or moved:', rel); return 2
    py = {v: shutil.which(f'python{v}') for v in ('3.12', '3.11')}
    if not all(py.values()):
        print('UNVERIFIED: need python3.12 and python3.11'); return 2
    g4 = HERE / 'horus_tools_discovery_guard_r7.py'
    g6 = root / 'reviews-cross-lane/horus_tools_discovery_guard_r6.py'
    g5 = root / 'reviews-cross-lane/horus_tools_discovery_guard_r5.py'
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
        shutil.copy2(g5, t / 'reviews-cross-lane' / 'r5_merged.py')
        assert src5.count('os.killpg(p.pid, signal.SIGKILL)') == 1
        (t / 'reviews-cross-lane' / 'r6_m2.py').write_text(src5.replace('os.killpg(p.pid, signal.SIGKILL)', 'pass'))
        shape = "    if type(r) is not dict or sorted(r) != sorted(KEYS + ('empty',)) or any(type(r[k]) is not int for k in KEYS):"
        assert src5.count(shape) == 1
        (t / 'reviews-cross-lane' / 'r6_m3.py').write_text(src5.replace(shape, '    if False:'))
        dn = 'stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,'
        pipes = 'stdout=subprocess.PIPE, stderr=subprocess.PIPE,'
        w1, w2 = 'p.wait(timeout=timeout)', '            p.kill()\n            p.wait()'
        assert src5.count(dn) == 1 and src5.count(w1) == 1 and src5.count(w2) == 1
        old_head = src5.replace(w1, 'p.communicate(timeout=timeout)').replace(w2, '            p.communicate()')
        (t / 'reviews-cross-lane' / 'r6_m5.py').write_text(old_head.replace(dn, pipes))
        (t / 'reviews-cross-lane' / 'r6_m4.py').write_text(old_head.replace(dn, pipes + ' text=True,'))
        rec = 'except (ValueError, RecursionError):'
        assert src5.count(rec) == 1
        (t / 'reviews-cross-lane' / 'r6_m6.py').write_text(src5.replace(rec, 'except ValueError:'))
        shutil.copy2(g6, t / 'reviews-cross-lane' / 'r6_merged.py')
        em = "        elif res['empty']:"
        assert src5.count(em) == 1
        (t / 'reviews-cross-lane' / 'r7_m7.py').write_text(src5.replace(em, '        elif False:'))
        t.joinpath('gc.pid').write_text('')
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
                'import atexit, sys\natexit.register(lambda: sys.stderr.write(%r))\n' % text + ZTEST)
        return f

    failing = '    def test_horus_forced_failure(self):\n        self.assertEqual(1, 2)\n\n'
    xfail = '    @unittest.expectedFailure\n    def test_horus_xfail(self):\n        self.assertEqual(1, 2)\n\n'
    rskip = '    def test_horus_runtime_skip(self):\n        self.skipTest("arm R")\n\n'
    g4s = 'command tools/authorization_recovery: rc 0 ran 20 pin >= 20 NOT ALL EXECUTED: skipped=20'
    g4z = 'command tools/authorization_recovery: rc 0 ran 21 pin >= 20 NOT ALL EXECUTED: skipped=20'
    p2 = at_exit('\nOK\n', skip=True)
    p3 = at_exit('ResourceWarning: unclosed file\n')
    p5 = at_exit('\nRan 20 tests in 0.001s\n\nOK\n', skip=True)
    def hang_exit(t):
        (t / 'tools/authorization_recovery/test_00_hang.py').write_text(
            'import threading, time\nthreading.Thread(target=time.sleep, args=(3600,)).start()\n' + ZTEST)
    def hang_test(t):
        (t / 'tools/authorization_recovery/test_00_hang.py').write_text(
            'import time, unittest\nclass H(unittest.TestCase):\n    def test_h(self): time.sleep(3600)\n')
    later = 'command tools/continuity_recovery: rc 0 ran 20 pin >= 20 OK'
    r4s = Path('r4_short.py'); m1 = Path('r5_m1.py')
    r5m = Path('r5_merged.py'); m2 = Path('r6_m2.py'); m3 = Path('r6_m3.py'); m4 = Path('r6_m4.py')
    m5 = Path('r6_m5.py'); m6 = Path('r6_m6.py'); r6m = Path('r6_merged.py'); m7 = Path('r7_m7.py')
    PYTEST = 'def test_never_runs():\n    assert False\n'
    NOBASE = 'class TestForgotBase:\n    def test_never_runs(self):\n        assert False\n'
    def reuse(t):
        d = t / 'tools/continuity_recovery'
        cands = sorted(d.glob('test_*.py'))
        (d / 'test_zz_reuse.py').write_text('from %s import *\n' % cands[0].stem)
    def setsid_sleeper(t):
        (t / 'tools/authorization_recovery/test_00_setsid.py').write_text(
            'import subprocess\nsubprocess.Popen(["sleep", "40"], start_new_session=True)\n' + ZTEST)
    def ff(hang):
        def f(t):
            (t / 'tools/authorization_recovery/test_00_ff.py').write_text(
                'import sys, time, unittest\nclass F(unittest.TestCase):\n    def test_ff(self):\n'
                '        sys.stdout.buffer.write(b"\\xff"); sys.stdout.flush()%s\n'
                % ('; time.sleep(3600)' if hang else ''))
        return f
    def at_exit_write(text, hang=False):
        def f(t):
            (t / 'tools/authorization_recovery/test_00_result.py').write_text(
                'import atexit, sys, time\n'
                'def w():\n    open(sys.argv[2], "w").write(%r)\n%s'
                'atexit.register(w)\n' % (text, '    time.sleep(3600)\n' if hang else '') + ZTEST)
        return f
    def grandchild(devnull):
        def f(t):
            (t / 'tools/authorization_recovery/test_00_gc.py').write_text(
                'import subprocess\nfrom pathlib import Path\n'
                'p = subprocess.Popen(["sleep", "3600"]%s)\n'
                'Path(__file__).resolve().parents[2].joinpath("gc.pid").write_text(str(p.pid))\n'
                % (', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL' if devnull else '') + ZTEST)
        return f
    j1 = at_exit_write('{"run": 3', hang=True)
    j2 = at_exit_write('[]')
    j3 = at_exit_write('{"empty": [], "errors": 0, "expected_failures": 0, "failures": false, "run": 20, '
                       '"skipped": 0, "unexpected_successes": 0}')
    j4 = at_exit_write('{"run": 20}')
    j5 = at_exit_write('[' * 200000)
    bad_ar = 'command tools/authorization_recovery: rc 0 ran 0 pin >= 20 BAD RESULT'
    arms = [
        ('T1 non-daemon thread hangs shutdown after the result is written (MAAT), 3.12', '3.12', g4, hang_exit, 1,
         ['command tools/authorization_recovery: rc TIMEOUT ran 21 pin >= 20 TIMEOUT after 8.0 s', later,
          'RESULT FAIL cmd:tools/authorization_recovery']),
        ('T2 a test that never returns, 3.12', '3.12', g4, hang_test, 1,
         ['command tools/authorization_recovery: rc TIMEOUT ran 0 pin >= 20 TIMEOUT after 8.0 s, no result', later]),
        ('T14 T1 fixture, merged R4 guard (short timeout): no RESULT line, MAAT\'s finding', '3.12', r4s, hang_exit, 1,
         ['!RESULT', '!' + later]),
        ('M1 T1 fixture, the subject guard (R7 here) with its catch disabled: no RESULT line, so T1 can fail', '3.12', m1, hang_exit, 1,
         ['!RESULT']),
        ('J1 result cut mid-write, then a hang at shutdown (MAAT), 3.12', '3.12', g4, j1, 1,
         ['command tools/authorization_recovery: rc TIMEOUT ran 0 pin >= 20 TIMEOUT after 8.0 s, bad result', later,
          'RESULT FAIL cmd:tools/authorization_recovery']),
        ('J15 J1 fixture, merged R5: no RESULT line, MAAT\'s finding', '3.12', r5m, j1, 1, ['!RESULT', '!' + later]),
        ('J2 result is a JSON list, 3.12', '3.12', g4, j2, 1, [bad_ar, later, 'RESULT FAIL cmd:tools/authorization_recovery']),
        ('J25 J2 fixture, merged R5: no RESULT line', '3.12', r5m, j2, 1, ['!RESULT', '!' + later]),
        ('J3 six keys, failures is false (a bool), 3.12', '3.12', g4, j3, 1, [bad_ar, later]),
        ('M3 J3 fixture, R7 with its shape check disabled: a false PASS', '3.12', m3, j3, 0, 'RESULT PASS'),
        ('J4 result with only run, 3.12', '3.12', g4, j4, 1, [bad_ar, later]),
        ('J5 result nested 200000 deep (MAAT F2), 3.12', '3.12', g4, j5, 1, [bad_ar, later]),
        ('M6 J5 fixture, R7 without the RecursionError catch: no RESULT line', '3.12', m6, j5, 1, ['!RESULT', '!' + later]),
        ('K1 grandchild that would hold the output (MAAT Q1): no pipe now, OK, grandchild killed, 3.12', '3.12', g4,
         grandchild(False), 0, ['command tools/authorization_recovery: rc 0 ran 21 pin >= 20 OK', 'RESULT PASS', 'GRANDCHILD GONE']),
        ('K15 K1 fixture, R7 with the fd3e082e pipes and drain (M5): TIMEOUT, the verdict a leftover used to change', '3.12', m5, grandchild(False), 1,
         ['command tools/authorization_recovery: rc TIMEOUT ran 21 pin >= 20 TIMEOUT after 8.0 s', 'GRANDCHILD GONE']),
        ('P1 a passing test leaves a setsid sleeper holding inherited output (MAAT F1), 3.12', '3.12', g4, setsid_sleeper, 0,
         ['command tools/authorization_recovery: rc 0 ran 21 pin >= 20 OK', 'RESULT PASS', 'BOUNDED', 'LEFTOVER 1']),
        ('M5 P1 fixture, R7 with the fd3e082e pipes and unbounded drain: returns only when the sleeper exits', '3.12', m5, setsid_sleeper, 1,
         ['UNBOUNDED']),
        ('P15 P1 fixture, merged R5: TIMEOUT but on time (MAAT\'s comparison)', '3.12', r5m, setsid_sleeper, 1,
         ['command tools/authorization_recovery: rc TIMEOUT ran 21 pin >= 20 TIMEOUT after 8.0 s', 'BOUNDED']),
        ('K2 grandchild with output to /dev/null, 3.12', '3.12', g4, grandchild(True), 0, ['RESULT PASS', 'GRANDCHILD GONE']),
        ('M2 K2 fixture, R7 with its killpg disabled: the grandchild outlives the guard', '3.12', m2, grandchild(True), 0,
         ['RESULT PASS', 'GRANDCHILD ALIVE']),
        ('K2_11 K2 under 3.11', '3.11', g4, grandchild(True), 0, ['RESULT PASS', 'GRANDCHILD GONE']),
        ('U1 a test writes 0xff and hangs (Codex), 3.12', '3.12', g4, ff(True), 1,
         ['command tools/authorization_recovery: rc TIMEOUT ran 0 pin >= 20 TIMEOUT after 8.0 s, no result', later,
          'RESULT FAIL cmd:tools/authorization_recovery']),
        ('M4 U1 fixture, R7 with text-mode pipes (the first #530 head): no RESULT line', '3.12', m4, ff(True), 1, ['!RESULT', '!' + later]),
        ('U2 a test writes 0xff and passes, 3.12', '3.12', g4, ff(False), 0,
         ['command tools/authorization_recovery: rc 0 ran 21 pin >= 20 OK', 'RESULT PASS']),
        ('U25 U2 fixture, merged R5: no RESULT line', '3.12', r5m, ff(False), 1, ['!RESULT', '!' + later]),
        ('E1 a pytest-style failing test in tools/ (ARGO arm A), 3.12', '3.12', g4, add('tools/test_zz_probe.py', PYTEST), 1,
         ['command tools: rc 0 ran 36 pin >= 36 EMPTY MODULE: test_zz_probe', 'RESULT FAIL cmd:tools']),
        ('E0 E1 fixture, merged R6: RESULT PASS, ARGO\'s finding', '3.12', r6m, add('tools/test_zz_probe.py', PYTEST), 0,
         ['command tools: rc 0 ran 36 pin >= 36 OK', 'RESULT PASS']),
        ('E2 a test class with no TestCase base (ARGO arm D), 3.12', '3.12', g4, add('tools/test_zz_probe.py', NOBASE), 1,
         ['command tools: rc 0 ran 36 pin >= 36 EMPTY MODULE: test_zz_probe', 'RESULT FAIL cmd:tools']),
        ('E06 E2 fixture, merged R6: RESULT PASS', '3.12', r6m, add('tools/test_zz_probe.py', NOBASE), 0, 'RESULT PASS'),
        ('M7 E1 fixture, R7 with its EMPTY branch disabled: RESULT PASS, so E1 can fail', '3.12', m7,
         add('tools/test_zz_probe.py', PYTEST), 0, 'RESULT PASS'),
        ('E3 a module that only imports another module\'s TestCase: EMPTY (the stated limit, a false FAIL), 3.12', '3.12', g4,
         reuse, 1, ['command tools/continuity_recovery: rc 0 ran ', 'pin >= 20 EMPTY MODULE: test_zz_reuse']),
        ('E4 E1 fixture in cognitive_runtime_pilot: named per directory, 3.12', '3.12', g4,
         add('tools/cognitive_runtime_pilot/test_zz_probe.py', PYTEST), 1,
         ['command tools/cognitive_runtime_pilot: rc 0 ran 24 pin >= 24 EMPTY MODULE: test_zz_probe', 'command tools: rc 0 ran 36 pin >= 36 OK']),
        ('E5 a module whose import fails: FAILED, as in R6, 3.12', '3.12', g4, add('tools/test_zz_probe.py', 'import no_such_module_horus\n'), 1,
         'command tools: rc 1 ran 37 pin >= 36 FAILED'),
        ('E1_11 E1 under 3.11', '3.11', g4, add('tools/test_zz_probe.py', PYTEST), 1, 'EMPTY MODULE: test_zz_probe'),
        ('A untouched, 3.12', '3.12', g4, lambda t: None, 0, 'RESULT PASS'),
        ('S every TestCase in authorization_recovery skipped (CLAUDE #518 s2), 3.12', '3.12', g4, skip_all, 1, g4s),
        ('S0 same fixture, merged R2 guard: passes', '3.12', g2, skip_all, 0, 'RESULT PASS'),
        ('P2 all skipped plus OK written at exit (MAAT), 3.12', '3.12', g4, p2, 1, g4z),
        ('P23 same fixture, merged R3 guard: passes, which is MAAT\'s finding', '3.12', g3, p2, 0, 'RESULT PASS'),
        ('P3 a shutdown warning written at exit, no skips (MAAT), 3.12', '3.12', g4, p3, 0, 'RESULT PASS'),
        ('P33 same fixture, merged R3 guard: fails with the warning as reason', '3.12', g3, p3, 1,
         'NOT ALL EXECUTED: ResourceWarning: unclosed file'),
        ('P5 all skipped plus a fake Ran line and OK at exit (mine), 3.12', '3.12', g4, p5, 1, g4z),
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
        ('P2_11 MAAT P2 under 3.11', '3.11', g4, p2, 1, g4z),
        ('P3_11 MAAT P3 under 3.11', '3.11', g4, p3, 0, 'RESULT PASS'),
    ]
    bad = []
    for name, v, script, change, want, needle in arms:
        t = tree(change)
        s = t / 'reviews-cross-lane' / script.name if script in (g2, g3, r4s, m1, r5m, m2, m3, m4, m5, m6, r6m, m7) else script
        t0 = time.monotonic()
        rc, out = run(py[v], s, t, *((SHORT,) if (name[0] in 'TMJKU' or name.split()[0] in ('P1', 'P15')) else ()))
        out += '\n' + ('BOUNDED' if time.monotonic() - t0 < 25 else 'UNBOUNDED') + '\n'
        pid = (t / 'gc.pid').read_text().strip()
        if pid:
            st = Path('/proc/%s/status' % pid)
            alive = st.exists() and '\tZ' not in st.read_text().split('State:')[1].split('\n')[0]
            out += '\nGRANDCHILD ' + ('ALIVE' if alive else 'GONE') + '\n'
            if alive:
                os.kill(int(pid), 9)
        left = 0
        for proc in sorted(Path('/proc').glob('[0-9]*')):
            try:
                cwd = os.readlink(proc / 'cwd')
            except OSError:
                continue
            if cwd == str(t) or cwd.startswith(str(t) + '/') or cwd.startswith(str(t) + ' (deleted)'):
                try:
                    os.kill(int(proc.name), 9); left += 1
                except OSError:
                    pass
        out += '\nLEFTOVER %d\n' % left
        if script == g4 and not any(n.startswith('LEFTOVER') for n in (needle if isinstance(needle, list) else [needle])):
            needle = (needle if isinstance(needle, list) else [needle]) + ['LEFTOVER 0']
        shutil.rmtree(t.parent)
        needles = needle if isinstance(needle, list) else [needle]
        lines_ok = held(needles, out)
        ok = rc == want and lines_ok
        print(f'ARM {name}: rc {rc} expected {want}, reason lines', 'as required' if lines_ok else 'NOT AS REQUIRED',
              '->', 'PASS' if ok else 'FAIL')
        if not ok:
            bad.append(name.split()[0])
    print('ARMS', 'PASS' if not bad else 'FAIL ' + ' '.join(bad), f'({len(arms) - len(bad)} of {len(arms)})')
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
