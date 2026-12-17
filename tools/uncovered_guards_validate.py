#!/usr/bin/env python3
"""Prove `uncovered_guards.py` still discriminates, on pairs built here.

Nothing in this repository is read as a subject. Each case writes a throwaway
tool and a throwaway validator with a known coverage shape, so a result means
exactly one thing.

    python3 -I tools/uncovered_guards_validate.py
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

TOOL = pathlib.Path(__file__).resolve().parent / 'uncovered_guards.py'

# A tool with two guards. `big` is read by the fixture validator; `defensive`
# is not, so weakening it must change nothing the validator sees.
SUBJECT = '''"""A fixture tool with one covered guard and one uncovered guard."""
import sys


def judge(n):
    if n > 100:
        return 'BIG'
    if n < 0:
        return 'NEGATIVE'
    return 'ORDINARY'


def main(argv):
    print(judge(int(argv[1])))
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
'''

# Exercises only the BIG branch, so `n < 0` is never reached.
#
# It imports by MODULE NAME with the directory on sys.path, not by file
# location. That is the shape the real validators use, and it is the shape that
# consults Python's bytecode cache -- which is how the same guard came back
# COVERED alone and UNCOVERED as the eleventh probe of twelve, before the cache
# clear and `-B` were added. A fixture that imports by file location cannot
# exhibit that, so it cannot cover the guards that fix it.
VALIDATOR_PARTIAL = '''import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import subject as m

bad = []
if m.judge(500) != 'BIG':
    bad.append('big')
if m.judge(7) != 'ORDINARY':
    bad.append('ordinary')
print('bad=%s' % bad)
raise SystemExit(1 if bad else 0)
'''

# Exercises both branches.
VALIDATOR_FULL = VALIDATOR_PARTIAL.replace(
    "if m.judge(7) != 'ORDINARY':\n    bad.append('ordinary')",
    "if m.judge(7) != 'ORDINARY':\n    bad.append('ordinary')\n"
    "if m.judge(-3) != 'NEGATIVE':\n    bad.append('negative')")

# A validator that is red before anything is mutated: coverage cannot be
# measured against it, and saying so is the only honest answer.
VALIDATOR_RED = VALIDATOR_PARTIAL.replace("bad = []", "bad = ['already broken']")

# A tool whose guards are inside its own self-check. Those are skipped, so a
# run over this pair must probe NOTHING and must not read as clean.
SUBJECT_SELFCHECK = '''"""A fixture whose only guards live in its self-check."""
import sys


def _self_check():
    bad = []
    got = 1 + 1
    if got != 2:
        bad.append('arithmetic')
    print('bad=%s' % bad)
    return 1 if bad else 0


if __name__ == '__main__':
    raise SystemExit(_self_check())
'''


def build(subject_text, validator_text, stem='subject'):
    d = pathlib.Path(tempfile.mkdtemp())
    (d / (stem + '.py')).write_text(subject_text, encoding='utf-8')
    (d / (stem + '_validate.py')).write_text(validator_text, encoding='utf-8')
    return d


def run(*args):
    r = subprocess.run([sys.executable, '-I', str(TOOL), *[str(a) for a in args]],
                       capture_output=True, text=True, timeout=1800)
    return r.returncode, r.stdout + r.stderr


def main() -> int:
    bad = []

    def check(label, got, want):
        ok = got == want
        print('  %s %-56s %s' % ('ok  ' if ok else 'FAIL', label, got))
        if not ok:
            bad.append('%s: got %r wanted %r' % (label, got, want))

    print('a pair with one covered guard and one uncovered')
    d = build(SUBJECT, VALIDATOR_PARTIAL)
    rc, out = run(d / 'subject.py')
    check('exit', rc, 1)
    check('  says FOUND', 'UNCOVERED_GUARDS=FOUND' in out, True)
    check('  names the unreached guard', 'n < 0' in out, True)
    check('  does NOT name the reached one as uncovered',
          'UNCOVERED line' in out and out.count('UNCOVERED line') == 1, True)
    shutil.rmtree(d, ignore_errors=True)

    print('\na pair whose validator reaches both guards')
    d = build(SUBJECT, VALIDATOR_FULL)
    rc, out = run(d / 'subject.py')
    check('exit', rc, 0)
    check('  says NONE', 'UNCOVERED_GUARDS=NONE' in out, True)
    shutil.rmtree(d, ignore_errors=True)

    # The property the whole design rests on. A validator that was already red
    # makes every mutation look covered, which would report perfect coverage
    # over a broken fixture -- the exact shape this tool exists to find.
    print('\na validator that is red BEFORE any mutation')
    d = build(SUBJECT, VALIDATOR_RED)
    rc, out = run(d / 'subject.py')
    check('exit', rc, 2)
    check('  says UNVERIFIED rather than NONE', 'UNVERIFIED' in out, True)
    check('  and never claims coverage', 'UNCOVERED_GUARDS=NONE' not in out, True)
    shutil.rmtree(d, ignore_errors=True)

    print('\na tool whose only guards are in its own self-check')
    d = build(SUBJECT_SELFCHECK, VALIDATOR_FULL.replace(
        "if m.judge(500) != 'BIG':\n    bad.append('big')", "pass").replace(
        "if m.judge(7) != 'ORDINARY':\n    bad.append('ordinary')", "").replace(
        "if m.judge(-3) != 'NEGATIVE':\n    bad.append('negative')", ""))
    rc, out = run(d / 'subject.py')
    check('nothing probed -> exit 2, not 0', rc, 2)
    check('  says NOTHING WAS PROBED', 'NOTHING WAS PROBED' in out, True)
    check('  and does not say NONE', 'UNCOVERED_GUARDS=NONE' not in out, True)
    shutil.rmtree(d, ignore_errors=True)

    print('\nwhat it must refuse rather than guess')
    rc, out = run()
    check('no argument', rc, 2)
    check('  UNVERIFIED', 'UNVERIFIED' in out, True)
    d = pathlib.Path(tempfile.mkdtemp())
    (d / 'lonely.py').write_text('x = 1\n', encoding='utf-8')
    rc, out = run(d / 'lonely.py')
    check('a tool with no validator beside it', rc, 2)
    rc, out = run(d / 'nope.py')
    check('a path that does not exist', rc, 2)
    rc, out = run(d)
    check('a directory holding no pair', rc, 2)
    shutil.rmtree(d, ignore_errors=True)

    # Order independence. The defect that held this tool back for an afternoon
    # was bytecode caching: the same guard read COVERED alone and UNCOVERED as
    # the eleventh of twelve probes. A measurement whose answer depends on what
    # was measured before it is not a measurement.
    print('\nthe same answer alone and inside a sweep')
    d = build(SUBJECT, VALIDATOR_PARTIAL)
    rc_alone, out_alone = run(d / 'subject.py')
    rc_sweep, out_sweep = run(d)
    check('exit codes agree', rc_alone == rc_sweep, True)
    check('  and both name the same guard',
          ('n < 0' in out_alone) == ('n < 0' in out_sweep), True)
    shutil.rmtree(d, ignore_errors=True)

    total = 18
    print('\ndiscriminating: %s  (%d/%d)' % (not bad, total - len(bad), total))
    print('UNCOVERED BY THESE FIXTURES, stated rather than left to be found:')
    print('  the bytecode clear, the -B on the validator run, and the import')
    print('  check survive removal with every arm above still green. They are')
    print('  the repair for an order-dependence that cost an afternoon -- the')
    print('  same guard read COVERED alone and UNCOVERED as the eleventh probe')
    print('  of twelve. These fixtures are too small to build that state: a toy')
    print('  tool has three guards, not twelve, and each run is a fresh process.')
    print('  The only pair that exhibits it is tools/independence.py in this')
    print('  repository, which this validator deliberately does not read as a')
    print('  subject. So this tool reports of itself what it reports of others.')
    print('SCOPE: that the tool tells a reached guard from an unreached one on')
    print('  these fixtures, refuses an already-red validator and an empty')
    print('  probe set rather than calling either clean, and answers the same')
    print('  alone as in a sweep. NOT that an UNCOVERED guard is a defect --')
    print('  a guard can be defence in depth, which the tool says itself.')
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
