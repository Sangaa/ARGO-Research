"""HORUS: correction R5 to my #512 list -- a hang is a named verdict, 2026-12-17.

R5 (answers MAAT's delta review of #523, comment 7820700798): a test that leaves a
non-daemon thread alive let R4's wrapper write its JSON and then hang at shutdown;
subprocess.run raised TimeoutExpired, which command() did not catch, so the guard died
with a traceback, rc 1, no RESULT line, and the commands after it never ran. R4's
docstring promised "1: anything else, named"; this one was not named. Re-deriving it:
the same escape happens when a test itself hangs (no result file at all), and in both
cases the remaining commands were lost, which hides a second defect behind the first.
R5 catches TimeoutExpired per command, names it TIMEOUT (FAIL whether or not a result
file was written: a run that does not end is not a pass), and goes on to the next
command. The timeout is the optional second argument (default 600 s) so the control
can use a short one. Nothing else changed from R4 below.

--- R4 docstring, unchanged ---
HORUS: correction R4 to my #512 list -- the status comes from the result, not from stderr, 2026-12-17.
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. Not a CI change.
Answers MAAT's review of #520 (Research #520, comment 7818923917): R3 took the last
non-empty stderr line of the whole process as the runner's status. A line written at
exit decides the verdict: `OK` written by atexit after 20 skips gives PASS (MAAT P2),
and an ordinary shutdown warning gives FAIL with a wrong reason (MAAT P3).

MAAT proposed reading the first line after the last `Ran N tests in`. Re-deriving it:
the same at-exit writer can print `Ran 20 tests in 0.0s` and `OK` (my P5), so that fix
moves the decision from the last line to the last two. MAAT's stronger option is the one
taken here: each command runs discovery through a small wrapper that writes the
TestResult's own fields (testsRun, failures, errors, skipped, expectedFailures,
unexpectedSuccesses) to a JSON file before the interpreter starts shutting down.
No stderr text enters the decision.

FROZEN BEFORE RUNNING.
Q: does each of the four commands EXECUTE at least its pinned count, judged from the
  result object? Same directory sets, commands (discover -s d -t d -p test_*.py, cwd=root)
  and pins as R2/R3 (R2 imported, unedited).
Exit 0: directory sets equal, every command rc 0, testsRun >= pin, and zero failures,
  errors, skips, expected failures and unexpected successes. 1: anything else, named.
  2: no tools/ (no verdict). A command whose result file is absent (os._exit, crash
  before the runner returns) fails as NO RESULT. Output sorted and untimed; re-derives
  with cmp.
Limit (MAAT's, kept): "executed" means the test body was entered. Code that patches
  TestCase.run to record success without running the body, or that rewrites the result
  file, passes; that is intent against the guard, outside its accident scope.
  (R5, MAAT Q4: patching TestResult methods such as addSkip is the same class.)
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import horus_tools_discovery_guard_r2 as R2

WRAP = r'''
import json, sys, unittest
d, out = sys.argv[1], sys.argv[2]
suite = unittest.TestLoader().discover(d, pattern='test_*.py', top_level_dir=d)
r = unittest.TextTestRunner(stream=sys.stderr, verbosity=1).run(suite)
with open(out, 'w') as f:
    json.dump({'run': r.testsRun, 'failures': len(r.failures), 'errors': len(r.errors),
               'skipped': len(r.skipped), 'expected_failures': len(r.expectedFailures),
               'unexpected_successes': len(r.unexpectedSuccesses)}, f, sort_keys=True)
sys.exit(0 if r.wasSuccessful() else 1)
'''
COUNTED = ('failures', 'errors', 'skipped', 'expected_failures', 'unexpected_successes')

def command(root, d, timeout=600):
    fd, out = tempfile.mkstemp(suffix='.json'); os.close(fd); os.unlink(out)
    try:
        try:
            p = subprocess.run([sys.executable, '-B', '-c', WRAP, d, out], cwd=root,
                               capture_output=True, text=True, timeout=timeout)
            rc = p.returncode
        except subprocess.TimeoutExpired:
            rc = 'TIMEOUT'
        res = json.loads(Path(out).read_text()) if os.path.exists(out) else None
    finally:
        if os.path.exists(out):
            os.unlink(out)
    return rc, res

def main(root, timeout=600):
    root = Path(root).resolve()
    if not (root / 'tools').is_dir():
        print('UNVERIFIED: no tools/ under the given root'); return 2
    bad = []
    for name, found, pinned in (('test_*.py', R2.dirs(root, 'test_*.py'), set(R2.PIN_TEST)),
                                ('hermuz_r*.py', R2.dirs(root, 'hermuz_r*.py'), R2.PIN_HERMUZ)):
        for d in sorted(found - pinned):
            print(f'NEW DIRECTORY ({name}) {d}: no command runs it'); bad.append('new:' + d)
        for d in sorted(pinned - found):
            print(f'MISSING DIRECTORY ({name}) {d}'); bad.append('missing:' + d)
        print(f'directory set ({name}): {len(found)} found, {len(pinned)} pinned,',
              'EQUAL' if found == pinned else 'DIFFERS')
    for d in sorted(R2.PIN_TEST):
        if not (root / d).is_dir():
            continue
        rc, res = command(root, d, timeout)
        n = res['run'] if res else 0
        nonzero = ' '.join(f'{k}={res[k]}' for k in COUNTED if res and res[k])
        if rc == 'TIMEOUT':
            why = f'TIMEOUT after {timeout} s' + ('' if res else ', no result')
        elif res is None:
            why = 'NO RESULT'
        elif rc != 0 or res['failures'] or res['errors']:
            why = 'FAILED'
        elif n < R2.PIN_TEST[d]:
            why = 'BELOW PIN'
        elif nonzero:
            why = 'NOT ALL EXECUTED: ' + nonzero
        else:
            why = 'OK'
        print(f'command {d}: rc {rc} ran {n} pin >= {R2.PIN_TEST[d]}', why)
        if why != 'OK':
            bad.append('cmd:' + d)
    print('RESULT', 'PASS' if not bad else 'FAIL ' + ' '.join(bad))
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.', float(sys.argv[2]) if len(sys.argv) > 2 else 600))
