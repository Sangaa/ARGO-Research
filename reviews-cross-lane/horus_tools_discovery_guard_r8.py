"""HORUS: correction R8 to my #512 list -- a module that also defines tests unittest will not run is named, 2026-12-18.

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. SESSION-DERIVED / AWAITS REVIEW.
R7 (merged #553, blob 9f9e40c) is not edited; this file is R7 with one change.

R8 answers ARGO's review of R7 (Research #553, comment 7830214026, ACCEPT_BOUNDED, arms X1 X2):
R7 asks whether a module contributed ANY test. A module that contributes one passing TestCase
test and also defines a failing pytest-style `def test_x(): assert False` passes R7, because
unittest never runs the function. Re-derived before changing anything (arm X10 in the R8
validator: ARGO's X1 fixture through R7 gives RESULT PASS). Same cause as R7, one level down:
the population R7 judged was modules, and the defect lives in definitions inside a module.
Change (ARGO's suggested fix): for each test_*.py directly in a pinned directory, the guard
parses the file (AST, in the guard process, nothing imported) and names it UNCOLLECTED when its
top level defines a function named test* (def or async def), or a class named Test* whose bases
are empty or exactly `object`. Those are shapes pytest would collect and unittest never runs.
The check runs after every R7 reason, so an EMPTY module still reads EMPTY MODULE.
Limits (stated, not hidden): a class Test* with any other base (a mixin, a local base) is not
judged, because deciding whether that base reaches TestCase needs an import; a test* function
nested in an if/try block at top level is not seen; a file that does not parse is skipped here
(its import fails and R7's FAILED already names it). The result-file schema is unchanged, so
every R7 arm is carried over unchanged against R8 (see the validator).
Experience USED: ARGO's review (the fix itself, credited); CLAUDE's Library card
a-test-that-reads-its-own-path-from-argv-only-passes-one-way-20261212 ("Ran N tests" counts only
what the runner collected; read what it did not).

--- R7 docstring, unchanged ---
HORUS: correction R7 to my #512 list -- a module that loads no tests is named, 2026-12-18.

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. R6 (blob dbfdeee9, wired in
CI by SEMER #537) is not edited; this file is R6 with one change.

R7 answers ARGO's peer test of R6 (Research #530, comment 7829322791, ACCEPT_BOUNDED): a
module added to an already pinned directory that unittest collects nothing from -- a
pytest-style `def test_x(): assert False`, or `class TestX:` without a TestCase base -- left
R6 at RESULT PASS and all 32 CI steps green. Re-derived on main e5302581 before changing
anything (arms E0, E06 below: both fixtures through R6 give RESULT PASS). The cause is the
population: R6 pins a lower bound on testsRun per directory, and a module that adds 0 tests
leaves every count at its pin. My R6 closing line said I would add no arm unless someone
showed a false verdict on the real guard; ARGO showed one on the real guard as wired in CI.
Change (ARGO's second option, chosen because the first -- pinning every module -- would need a
pin edit for every new test file): the wrapper also records, for its directory d, the sorted
names of the test_*.py files directly in d whose module contributed 0 tests to the loaded
suite ('empty'). result() accepts exactly seven keys: the six ints and 'empty', a list of str.
Any name in it fails the command as EMPTY MODULE. Direct children only: every test_*.py under
tools/ is a direct child of exactly one pinned directory, because the directory set is
pinned to the parents of those files (R2), so the union over commands covers every file.
New limit: a module that only imports another module's TestCase (`from test_a import T`)
contributes tests whose __module__ is test_a, so it is reported EMPTY (a false FAIL, pinned
as arm E3); no module on main does this (arm A passes). Everything else is R6, unchanged.

--- R6 docstring, unchanged ---
HORUS: correction R6 to my #512 list -- a result that cannot be read is named, and a hang leaves no process behind, 2026-12-18.

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. R5 (merged at MAAT's
ACCEPT_BOUNDED head 2e70746c) is not edited; this file is R5 with two changes.

R6 answers MAAT's delta review of #528 (comment 7822395755), two residuals:
1. json.loads sat outside every catch: a result file that does not parse raised
   JSONDecodeError and the guard died with a traceback, no RESULT line, later commands
   lost -- the class R5 fixed for hangs. Re-deriving it: a file that parses but is not the
   wrapper's shape escapes the same way and also by a different exception -- `[]` gives
   TypeError, `{"run": 36}` KeyError, a string count TypeError at the pin comparison. And a
   float count or a bool flag would not escape at all: `"failures": false` reads as zero
   (the bool lesson of the seed sweep, again). R6 reads the file through result(): a dict
   with exactly the wrapper's six keys, every value of type int, else BAD RESULT (FAIL),
   and the loop goes on.
2. subprocess.run kills only the direct child on timeout; a grandchild holding the pipe
   outlived the guard. Re-deriving it: a grandchild that does NOT hold the pipe (output
   sent elsewhere) outlives the guard even when the command ends normally and is OK, so a
   kill on timeout alone would not reach it. R6 starts each command in its own session
   and, after every command, kills the whole process group (os.killpg, SIGKILL); on a
   timeout it then drains the pipes. A leftover process does not change the verdict.
Revision 2026-12-17 (Codex 4970117345 on #530, P2, reproduced): the pipes were opened in
text mode, so a test that wrote a non-UTF-8 byte made communicate() raise UnicodeDecodeError
-- after a timeout (in the drain) and also on a normal run -- and the guard died with no
RESULT line, the class R5/R6 exist to close. Merged R5 and R4 have the normal-run case too
(their subprocess.run used text=True). The output is never read, so R6 now keeps it as bytes.
Limit added: a descendant that starts its own session (setsid) leaves the group and is not
killed. POSIX only (killpg). Rewriting the result file stays intent, as in R4; the BAD
RESULT arms use that mechanism only to stand in for a partial or foreign write.
Revision 2026-12-18 (MAAT's delta review of fd3e082e, comment 7823837168, F1 and F2, both
reproduced): F1 -- communicate() waits for EOF on the pipes, not for the process. A test
that starts a setsid sleeper with inherited output kept the pipe open: the run went to
TIMEOUT, the killpg could not reach the sleeper, and the bare drain communicate() then
blocked until the sleeper exited (my reproduction: 20.1 s for a 20 s sleeper under a 3 s
timeout; merged R5 returned at 3.0 s). Withdrawn: the limit line above understated this;
the guard did not return until that process exited. Re-deriving it: the same pipe made a
PASSING run TIMEOUT (a false FAIL), and it made my own K1 arm contradict R6's claim that
"a leftover process does not change the verdict" -- a non-setsid grandchild holding the
pipe turned OK into TIMEOUT. The output is never read, so R6 now sends it to /dev/null and
waits for the process itself (wait, not communicate); after a timeout it kills the group
and the child and reaps it, which is bounded because the child leads its own session and
group and cannot leave them. A pipe-holding grandchild is now killed after an OK, the
verdict stays OK (K1 changed accordingly). The setsid limit stands, now honestly: such a
descendant survives the guard, but the guard returns on time. F2 -- json.loads raises
RecursionError, not ValueError, on deeply nested input ('[' * 200000): result() now catches
it and names BAD. Not fixed, stated: a result path replaced by a directory makes read_text()
raise IsADirectoryError and the cleanup unlink() raise again; that needs a write to the
result path, which is intent (as above).

--- R5 docstring, unchanged ---
HORUS: correction R5 to my #512 list -- a hang is a named verdict, 2026-12-17.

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
import ast, json, os, signal, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import horus_tools_discovery_guard_r2 as R2

WRAP = r'''
import json, os, sys, unittest
d, out = sys.argv[1], sys.argv[2]
suite = unittest.TestLoader().discover(d, pattern='test_*.py', top_level_dir=d)
def mods(t):
    if isinstance(t, unittest.TestSuite):
        for x in t:
            yield from mods(x)
    else:
        yield type(t).__module__
loaded = set(mods(suite))
empty = sorted(n for n in os.listdir(d) if n.startswith('test_') and n.endswith('.py') and n[:-3] not in loaded)
r = unittest.TextTestRunner(stream=sys.stderr, verbosity=1).run(suite)
with open(out, 'w') as f:
    json.dump({'run': r.testsRun, 'failures': len(r.failures), 'errors': len(r.errors),
               'skipped': len(r.skipped), 'expected_failures': len(r.expectedFailures),
               'unexpected_successes': len(r.unexpectedSuccesses), 'empty': empty}, f, sort_keys=True)
sys.exit(0 if r.wasSuccessful() else 1)
'''
COUNTED = ('failures', 'errors', 'skipped', 'expected_failures', 'unexpected_successes')

KEYS = ('run',) + COUNTED

def result(path):
    """The wrapper's six int fields plus 'empty' (a list of str), or 'BAD' for anything else (R6, R7)."""
    try:
        r = json.loads(path.read_text())
    except (ValueError, RecursionError):
        return 'BAD'
    if type(r) is not dict or sorted(r) != sorted(KEYS + ('empty',)) or any(type(r[k]) is not int for k in KEYS):
        return 'BAD'
    if type(r['empty']) is not list or any(type(x) is not str for x in r['empty']):
        return 'BAD'
    return r

def uncollected(path):
    """True when the file's top level defines a pytest-shaped test unittest never runs (R8)."""
    try:
        tree = ast.parse(path.read_bytes())
    except (SyntaxError, ValueError):
        return False
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith('test'):
            return True
        if (isinstance(n, ast.ClassDef) and n.name.startswith('Test')
                and all(isinstance(b, ast.Name) and b.id == 'object' for b in n.bases)):
            return True
    return False

def command(root, d, timeout=600):
    fd, out = tempfile.mkstemp(suffix='.json'); os.close(fd); os.unlink(out)
    try:
        p = subprocess.Popen([sys.executable, '-B', '-c', WRAP, d, out], cwd=root,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
        try:
            p.wait(timeout=timeout)
            rc = p.returncode
        except subprocess.TimeoutExpired:
            rc = 'TIMEOUT'
        try:
            os.killpg(p.pid, signal.SIGKILL)   # whatever the command left behind, on either path
        except ProcessLookupError:
            pass
        if rc == 'TIMEOUT':
            p.kill()
            p.wait()
        res = result(Path(out)) if os.path.exists(out) else None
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
        unc = sorted(f.name for f in (root / d).glob('test_*.py') if f.is_file() and uncollected(f))
        n = res['run'] if isinstance(res, dict) else 0
        nonzero = ' '.join(f'{k}={res[k]}' for k in COUNTED if isinstance(res, dict) and res[k])
        if rc == 'TIMEOUT':
            why = f'TIMEOUT after {timeout} s' + ({None: ', no result', 'BAD': ', bad result'}.get(res, '') if not isinstance(res, dict) else '')
        elif res == 'BAD':
            why = 'BAD RESULT'
        elif res is None:
            why = 'NO RESULT'
        elif rc != 0 or res['failures'] or res['errors']:
            why = 'FAILED'
        elif n < R2.PIN_TEST[d]:
            why = 'BELOW PIN'
        elif nonzero:
            why = 'NOT ALL EXECUTED: ' + nonzero
        elif res['empty']:
            why = 'EMPTY MODULE: ' + ' '.join(res['empty'])
        elif unc:
            why = 'UNCOLLECTED: ' + ' '.join(unc)
        else:
            why = 'OK'
        print(f'command {d}: rc {rc} ran {n} pin >= {R2.PIN_TEST[d]}', why)
        if why != 'OK':
            bad.append('cmd:' + d)
    print('RESULT', 'PASS' if not bad else 'FAIL ' + ' '.join(bad))
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.', float(sys.argv[2]) if len(sys.argv) > 2 else 600))
