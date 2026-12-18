#!/usr/bin/env python3
"""A log that differs because the program is unstable is not a log that differs.

WHY THIS EXISTS, and the instance that produced it. `check_logs_reproduce.py`
states its own limit in its own docstring: *"It cannot say WHY a log diverged -- a
version line, a tie, a clock, a path, or a real regression all arrive here as
DIFFERS, and telling them apart is the reviewer's job, not a parser's."* That is
true of every cause on that list but one, and the exception is the common one.

On 2026-12-17, reviewing HORUS's recovery batch R09-R25, ten of seventeen
committed results files did not re-derive. Read as DIFFERS they look like ten
stale records awaiting repair. Run a second time and the picture inverts: the
same ten differ from EACH OTHER, seconds apart, on one machine. Those files
cannot re-derive ANYWHERE, including on the machine that wrote them, so no
environment match and no repair of the record recovers them -- and five of them
carry integer WIN COUNTS, which read as results rather than as stopwatch
readings. A reviewer handed DIFFERS would have gone looking for the right
machine. The second run is one subprocess and it answers the question.

WHAT IT ASKS. For each script with a sibling committed stdout, run it TWICE and
split the divergence three ways, by position over numeric tokens:

  STABLE            identical in both fresh runs AND in the committed file.
  MACHINE-BOUND     identical in both fresh runs, different from the committed
                    file. It re-derives -- somewhere, just not here. A stale
                    record, a different library, a different clock resolution:
                    this does NOT say which, and neither does anything else here.
  NONDETERMINISTIC  different between the two fresh runs. This field cannot
                    re-derive anywhere. The finding.

WHAT IT IS NOT, said before it is discovered. Two runs LOWER-BOUND
nondeterminism: a field that happens not to move in two samples is reported
MACHINE-BOUND, and that label is therefore never evidence of determinism. The
error is one-directional -- an unstable field can be called machine-bound, a
stable one can never be called unstable -- and the direction is deliberate,
because the opposite would manufacture findings. It also classifies NUMBERS; a
divergence in words only (a version string, a path, a hostname) leaves the token
layout intact and is reported as a byte divergence with zero moving numbers,
which is a real signal and not a class this tool can name.

It EXECUTES repository code, twice, in a COPY of the script's directory -- copied
because sibling imports and relative reads must still resolve, and so that a
script with side effects perturbs the copy rather than the tree. The subject runs
under `-B` and deliberately NOT under `-I`: isolated mode does not prepend the
script's directory to `sys.path`, and on this tool's first run that turned 15 of
the 17 pairs in the batch above into "exits 1/1" -- a checker reporting its own
runner flag as the subject's defect. The checker itself still runs under `-I`.

A verdict needs something to have been run. Nothing scanned, a pair whose script
will not run, exits non-zero, prints nothing, needs an argument this cannot
supply, or whose two runs do not even share a token layout with the committed
file, is UNVERIFIED with exit 2 -- never a pass, and never a finding either. A
disciplined refusal is NOT a defect: a script that prints `usage:` and exits 2
because it was handed no root is the best-behaved kind in this repository, and
counting it as broken is a defect this tool refuses to repeat.

    python3 -I tools/check_rerun_stability.py [--timeout N] [--log-ext EXT] PATH...

EXIT: 0 every pair re-derives byte for byte | 1 at least one does not, with its
class named | 2 UNVERIFIED. Precedence UNVERIFIED > FLAGGED > PASS, because a 2
means this run is not a complete measurement and a 1 would imply it was.
"""
import argparse
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

SKIP_DIRS = {'__pycache__', '.git', '.github', 'node_modules'}
TOKEN = re.compile(rb'[0-9]+(?:\.[0-9]+)?(?:[eE][-+]?[0-9]+)?')
STABLE, MACHINE, NONDET = 'STABLE', 'MACHINE-BOUND', 'NONDETERMINISTIC'
PASS, FLAGGED, UNVERIFIED = 'PASS', 'FLAGGED', 'UNVERIFIED'
DEFAULT_EXTS = ('.log', '_results.txt')


def pairs_under(root, exts):
    """A `.py` with a committed stdout beside it: same stem plus one of `exts`."""
    root = pathlib.Path(root)
    cands = ([root] if root.is_file() and root.suffix == '.py'
             else sorted(p for p in root.rglob('*.py')
                         if not SKIP_DIRS & set(p.parts)))
    found = []
    for p in cands:
        for ext in exts:
            sib = (p.with_suffix('') if ext.startswith('_')
                   else p.with_suffix(''))
            sib = sib.parent / (sib.name + ext)
            if sib.is_file():
                found.append((p, sib))
                break
    return found


def run_twice(script, timeout):
    """Two runs in one fresh copy each, so neither can see the other's leavings."""
    outs = []
    for _ in range(2):
        tmp = tempfile.mkdtemp()
        try:
            work = pathlib.Path(tmp) / script.parent.name
            shutil.copytree(script.parent, work)
            # `-B` but NOT `-I`. Isolated mode does not prepend the script's
            # directory to sys.path, so a script that imports a sibling dies at
            # the import. Measured on this tool's FIRST run: against HORUS's
            # recovery batch, `-I` turned 15 of 17 pairs into "exits 1/1" --
            # a checker reporting its own runner flag as the subject's defect.
            proc = subprocess.run([sys.executable, '-B', script.name],
                                  cwd=str(work), capture_output=True,
                                  timeout=timeout)
            outs.append((proc.returncode, proc.stdout, proc.stderr))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    return outs


def classify(committed, first, second):
    """Token classes, or None when the three do not share a layout."""
    a, b, c = (TOKEN.findall(x) for x in (committed, first, second))
    if not (len(a) == len(b) == len(c)):
        return None
    counts = {STABLE: 0, MACHINE: 0, NONDET: 0}
    for x, y, z in zip(a, b, c):
        counts[NONDET if y != z else MACHINE if y != x else STABLE] += 1
    return counts


def examine(script, log, timeout):
    committed = log.read_bytes()
    try:
        runs = run_twice(script, timeout)
    except subprocess.TimeoutExpired:
        return UNVERIFIED, 'did not finish inside %ds' % timeout, None
    except OSError as exc:
        return UNVERIFIED, 'could not be run: %s' % exc, None
    (rc1, out1, err1), (rc2, out2, _) = runs
    if rc1 == 2 and b'usage:' in out1.lower() + err1.lower():
        return (UNVERIFIED, 'refuses without an argument this cannot supply; '
                            'a disciplined refusal is not a defect', None)
    if rc1 or rc2:
        return UNVERIFIED, 'exits %d/%d, so its stdout is not a result' % (rc1, rc2), None
    if not out1:
        return UNVERIFIED, 'prints nothing, so there is no stdout to compare', None
    if out1 == committed and out2 == committed:
        return PASS, 'byte-equal to the committed stdout on both runs', \
               classify(committed, out1, out2)
    counts = classify(committed, out1, out2)
    if counts is None:
        return (UNVERIFIED, 'its output does not share a numeric layout with the '
                            'committed file, so the field classes are not '
                            'separable here', None)
    if counts[NONDET]:
        return (FLAGGED, '%d number(s) differ between two runs here, so this log '
                         'cannot re-derive anywhere' % counts[NONDET], counts)
    if counts[MACHINE]:
        return (FLAGGED, '%d number(s) differ from the committed file but not '
                         'between runs: it re-derives, elsewhere' % counts[MACHINE],
                counts)
    return (FLAGGED, 'bytes differ with no number moving, so the divergence is in '
                     'the words -- a version, a path or a name', counts)


def main(argv=None):
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument('paths', nargs='*')
    ap.add_argument('--timeout', type=int, default=300)
    ap.add_argument('--log-ext', action='append', default=None)
    args = ap.parse_args(argv)
    exts = tuple(args.log_ext) if args.log_ext else DEFAULT_EXTS
    if not args.paths:
        print('UNVERIFIED: no path was given, so nothing was run; a verdict over '
              'an empty population is not a verdict')
        return 2

    pairs = []
    for path in args.paths:
        if not pathlib.Path(path).exists():
            print('UNVERIFIED: %s does not exist, so part of the population this '
                  'was asked about was never read' % path)
            return 2
        pairs.extend(pairs_under(path, exts))
    pairs = sorted(set(pairs))
    if not pairs:
        print('UNVERIFIED: no script with a committed stdout beside it was found '
              'under the path(s) given, over extensions %s; a clean verdict over '
              'nothing found is the defect this refuses' % ', '.join(exts))
        return 2

    tally = {PASS: 0, FLAGGED: 0, UNVERIFIED: 0}
    nondet = []
    for script, log in pairs:
        verdict, why, counts = examine(script, log, args.timeout)
        tally[verdict] += 1
        if verdict == FLAGGED and counts and counts[NONDET]:
            nondet.append(script)
        extra = ''
        if counts:
            extra = '  [stable %d, machine-bound %d, nondeterministic %d]' % (
                counts[STABLE], counts[MACHINE], counts[NONDET])
        print('%-11s %s -- %s%s' % (verdict, script, why, extra))

    print()
    print('PAIRS=%d  pass=%d  flagged=%d  unverified=%d'
          % (len(pairs), tally[PASS], tally[FLAGGED], tally[UNVERIFIED]))
    if (nondet) and False:
        print('cannot re-derive anywhere (%d):' % len(nondet))
        for s in nondet:
            print('   %s' % s)
    if tally[UNVERIFIED]:
        print('RERUN_STABILITY=UNVERIFIED')
        print('SCOPE: %d pair(s) were not measured, so this run is not a complete '
              'measurement of the population it was asked about.'
              % tally[UNVERIFIED])
        return 2
    if tally[FLAGGED]:
        print('RERUN_STABILITY=FLAGGED')
        print('SCOPE: two runs LOWER-BOUND nondeterminism. MACHINE-BOUND is never '
              'evidence that a field is deterministic, only that it did not move '
              'in two samples. The error runs one way: an unstable field can be '
              'called machine-bound, a stable one is never called unstable.')
        return 1
    print('RERUN_STABILITY=PASS over the %d pair(s) run' % len(pairs))
    print('SCOPE: this bounds re-derivation of the pairs it RAN, twice each, and '
          'nothing else. It does not read the record that cites a log, so a '
          'declared divergence and an undeclared one are the same to it.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
