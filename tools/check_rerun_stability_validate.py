#!/usr/bin/env python3
"""Controls for check_rerun_stability.py, each on a fixture built for it.

A gate step that cannot fail is the defect these tools exist to find, so the
checker gets one too. Nine arms, built in a temporary tree and removed after;
nothing in the repository is read or modified.

  A1 no path at all                      -> UNVERIFIED, exit 2
  A2 a path that does not exist          -> UNVERIFIED, exit 2, naming it
  A3 scripts but no committed stdout     -> UNVERIFIED, exit 2. A clean verdict
     over nothing found is the defect this refuses.
  A4 deterministic, log matches          -> PASS, exit 0. The NO-FALSE-POSITIVE
     arm: without it, a checker that flagged everything would pass A5-A8.
  A5 deterministic, one digit changed    -> FLAGGED, exit 1, MACHINE-BOUND
  A6 nondeterministic                    -> FLAGGED, exit 1, NONDETERMINISTIC
  A7 refuses without an argument         -> UNVERIFIED, exit 2, and the reason
     must say a disciplined refusal is not a defect. The census of 2026-12-16
     found three of this lane's best-behaved certificates counted as broken by a
     driver that could not supply them a root; repeating that is a defect.
  A8 differs in WORDS only, no number    -> FLAGGED, exit 1, and the reason must
     say the divergence is in the words. Token classes cannot name this one.
  A9 imports a SIBLING module            -> PASS, exit 0. This is the arm that
     keeps the `-B`-not-`-I` decision load-bearing: restore `-I` on the subject
     and A9 goes red, because isolated mode does not prepend the script's
     directory to sys.path. That regression is what this tool's own first run
     against a real batch produced -- 15 of 17 pairs reported as "exits 1/1" --
     and prose would not have stopped the next one.

USAGE
    python3 -I tools/check_rerun_stability_validate.py

EXIT: 0 every arm behaved as required | 1 at least one did not.
"""
import pathlib
import subprocess
import sys
import tempfile

CHECKER = pathlib.Path(__file__).resolve().parent / 'check_rerun_stability.py'

DETERMINISTIC = "print('cases 12 total 34')\n"
DET_LOG = 'cases 12 total 34\n'
NONDETERMINISTIC = ("import time\n"
                    "t=time.perf_counter_ns()\n"
                    "for _ in range(20000): pass\n"
                    "print('cases 12 elapsed_ns', time.perf_counter_ns()-t)\n")
REFUSES = ("import sys\n"
           "if len(sys.argv)!=2:\n"
           "    print('usage: fixture <ROOT>'); sys.exit(2)\n"
           "print('cases 12')\n")
WORDS = "import sys\nprint('cases 12 python', sys.version_info[0])\n"


def run(*args):
    p = subprocess.run([sys.executable, '-I', str(CHECKER)] + list(args),
                       capture_output=True, text=True, timeout=1200)
    return p.returncode, p.stdout + p.stderr


def fixture(root, name, source, log_text, log_ext='.log'):
    d = root / name
    d.mkdir()
    (d / 'probe.py').write_text(source, encoding='utf-8')
    if log_text is not None:
        (d / ('probe' + log_ext)).write_text(log_text, encoding='utf-8')
    return d


def check(label, condition, detail):
    print('%-4s %-46s %s' % (label, detail, 'as required' if condition
                             else 'NOT AS REQUIRED'))
    return 0 if condition else 1


def main():
    if not CHECKER.is_file():
        print('UNVERIFIED: check_rerun_stability.py is not beside this control')
        return 2
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)

        rc, out = run()
        bad += check('A1', rc == 2 and 'UNVERIFIED' in out,
                     'no path -> exit %d' % rc)

        rc, out = run(str(root / 'absent'))
        bad += check('A2', rc == 2 and 'absent' in out,
                     'missing path -> exit %d, named' % rc)

        d = fixture(root, 'a3', DETERMINISTIC, None)
        rc, out = run(str(d))
        bad += check('A3', rc == 2 and 'nothing found' in out,
                     'no committed stdout -> exit %d' % rc)

        d = fixture(root, 'a4', DETERMINISTIC, DET_LOG)
        rc, out = run(str(d))
        bad += check('A4', rc == 0 and 'PASS' in out,
                     'deterministic + matching log -> exit %d' % rc)

        d = fixture(root, 'a5', DETERMINISTIC, DET_LOG.replace('34', '35'))
        rc, out = run(str(d))
        bad += check('A5', rc == 1 and 'machine-bound 1' in out
                     and 'nondeterministic 0' in out,
                     'one digit changed -> exit %d, MACHINE-BOUND' % rc)

        d = fixture(root, 'a6', NONDETERMINISTIC, 'cases 12 elapsed_ns 1\n')
        rc, out = run(str(d))
        bad += check('A6', rc == 1 and 'cannot re-derive anywhere' in out,
                     'nondeterministic -> exit %d, named' % rc)

        d = fixture(root, 'a7', REFUSES, 'cases 12\n')
        rc, out = run(str(d))
        bad += check('A7', rc == 2 and 'disciplined refusal is not a defect' in out,
                     'refuses without an argument -> exit %d' % rc)

        d = fixture(root, 'a8', WORDS, 'cases 12 python 3\n'.replace('python',
                                                                     'runtime'))
        rc, out = run(str(d))
        bad += check('A8', rc == 1 and 'divergence is in the words' in out,
                     'words differ, no number -> exit %d' % rc)

        d = root / 'a9'
        d.mkdir()
        (d / 'helper_mod.py').write_text("VALUE = 12\n", encoding='utf-8')
        (d / 'probe.py').write_text(
            "from helper_mod import VALUE\nprint('cases', VALUE)\n",
            encoding='utf-8')
        (d / 'probe.log').write_text('cases 12\n', encoding='utf-8')
        rc, out = run(str(d / 'probe.py'))
        bad += check('A9', rc == 0 and 'PASS' in out,
                     'sibling import -> exit %d' % rc)

    print()
    if bad:
        print('RERUN_STABILITY_VALIDATE=FLAGGED: %d of 9 arm(s) did not behave '
              'as required, so the checker is not shown to discriminate' % bad)
        return 1
    print('RERUN_STABILITY_VALIDATE=PASS: 9 of 9 arms behaved as required')
    print('SCOPE: these pin the checker\'s refusals, its three classes and its '
          'one no-false-positive arm. They do not bound how many samples are '
          'needed before MACHINE-BOUND may be read as deterministic -- nothing '
          'can, at two runs.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
