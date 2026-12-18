#!/usr/bin/env python3
"""The repaired section-3 row of the #503 census must be able to fail.

WHY THIS FILE EXISTS. HERMUZ, reviewing #503 on 2026-12-17, found that the row
`every flag was classified from its own source` could not fail: it compared
`sum(len(v) for v in SHAPES.values())` with `len(flags)`, and since every flag is
appended to exactly one bucket and a fallback bucket catches the rest, that sum
equals the population whatever the classifier does.  Blinded on a copy, all eight
flags collapsed into the fallback and the row still printed PASS.  A census
written to count assertions that cannot fail was carrying one.  WASL's 15:53Z
assignment to CLAUDE puts it plainly: an unverified check must not come out green.

The row now asserts the shape table the record publishes, and separates a blind
classifier (FAIL) from a population that has legitimately moved (UNVERIFIED, exit
2, publishing nothing).  This file is the control for that repair.  It is not a
review of the census's other sections.

ARMS, each a single mutation of a disposable copy, asserted EFFECTIVE before the
copy is run -- an inert mutation is UNVERIFIED, never a finding, because an inert
mutation reported as a gap is a false finding this seat has published before.

  A  unmutated                             row PASS, exit 0
  B  `before = []`  (window emptied, file still read)        row FAIL, exit 1
  C  `src = []`     (HERMUZ's: no source read at all)        row FAIL, exit 1
  D  one shape's branch relabelled                           row FAIL, exit 1
  E  one site dropped from the published table -- the shape
     a MOVED POPULATION has          an UNVER row, no PASS/FAIL verdict, exit 1
                                     (counted with the failures, so never green)
  F  the repair reverted to the old identity row, then B
     applied on top                 row PASS again -- so B and C are red BECAUSE
                                    of the repair and not for some other reason

Arm F is the one that makes the rest load-bearing.  Without it, B and C only show
the row going red, not that the repair is why.

    python3 -I claude_u8_shape_row_arms.py <census.py> <tree> <baseline tree>

EXIT: 0 every arm as predicted | 1 at least one not | 2 UNVERIFIED.
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROW = "and each one's shape is the one this record published for it"
OLD_ROW = 'every flag was classified from its own source'
WINDOW = "    before = [l.strip() for l in src[max(0, ln - 6):ln - 1]]"
READ = "    src = (REPO / rel).read_text(encoding='utf-8').split('\\n')"
LABEL = "        shape = 'branch-then-record (condition in the enclosing if)'"
SITE = "        'reviews-cross-lane/claude_rev_blind_probe_census_20261215.py:133'},"
REPAIRED_ROW_CALL = 'say(not mismatched,'


def unverified(msg):
    print('U8_SHAPE_ROW_ARMS=UNVERIFIED: %s' % msg)
    raise SystemExit(2)


def run(text, tree, base):
    d = pathlib.Path(tempfile.mkdtemp())
    try:
        p = d / 'census.py'
        p.write_text(text, encoding='utf-8')
        r = subprocess.run([sys.executable, '-I', str(p), str(tree), str(base)],
                           capture_output=True, text=True, timeout=900)
        return r.returncode, r.stdout
    finally:
        shutil.rmtree(d, ignore_errors=True)


def mutate(text, old, new, name):
    if text.count(old) != 1:
        unverified('arm %s: anchor occurs %d times, not once' % (name, text.count(old)))
    out = text.replace(old, new, 1)
    if out == text or new not in out:
        unverified('arm %s: mutation was inert' % name)
    return out


def verdict(out):
    """PASS / FAIL / ABSENT for the repaired row, read from its own line."""
    for line in out.split('\n'):
        if ROW in line:
            return line.strip().split()[0]
    return 'ABSENT'


def main(argv):
    if len(argv) != 4:
        unverified('give <census.py> <tree> <baseline tree>; nothing was measured')
    census, tree, base = (pathlib.Path(a).resolve() for a in argv[1:4])
    if not census.is_file():
        unverified('%s is not a file' % census)
    for t in (tree, base):
        if not (t / 'tools' / 'unfailable_assertions.py').is_file():
            unverified('%s does not look like an ARGO-Research checkout' % t)
    src = census.read_text(encoding='utf-8')
    if REPAIRED_ROW_CALL not in src:
        unverified('this census does not carry the repaired row; aimed at the wrong revision')

    results = []

    rc, out = run(src, tree, base)
    results.append(('A unmutated', rc == 0 and verdict(out) == 'PASS',
                    'rc %d, row %s' % (rc, verdict(out))))

    rc, out = run(mutate(src, WINDOW, '    before = []', 'B'), tree, base)
    results.append(('B window emptied', rc == 1 and verdict(out) == 'FAIL',
                    'rc %d, row %s' % (rc, verdict(out))))

    rc, out = run(mutate(src, READ, '    src = []', 'C'), tree, base)
    results.append(("C no source read (HERMUZ's)", rc == 1 and verdict(out) == 'FAIL',
                    'rc %d, row %s' % (rc, verdict(out))))

    relabelled = LABEL.replace('branch-then-record (condition in the enclosing if)',
                               'branch-then-record RELABELLED')
    rc, out = run(mutate(src, LABEL, relabelled, 'D'), tree, base)
    results.append(('D one shape relabelled', rc == 1 and verdict(out) == 'FAIL',
                    'rc %d, row %s' % (rc, verdict(out))))

    rc, out = run(mutate(src, SITE, '        },', 'E'), tree, base)
    moved = ('UNVER  the shape table is a reading of' in out)
    results.append(('E published table short one site', rc == 1 and moved and verdict(out) == 'ABSENT',
                    'rc %d, row %s, UNVER row printed %s' % (rc, verdict(out), moved)))

    START, END = 'PUBLISHED_SHAPES = {', "'; '.join(mismatched)))"
    if src.count(START) != 1 or src.count(END) != 1:
        unverified('arm F: the repaired block is not delimited as expected')
    i, j = src.index(START), src.index(END) + len(END)
    reverted = (src[:i]
                + "say(sum(len(v) for v in SHAPES.values()) == len(flags),\n"
                + "    '%s', '%%d' %% len(flags))" % OLD_ROW
                + src[j:])
    if reverted == src or 'PUBLISHED_SHAPES' in reverted or OLD_ROW not in reverted:
        unverified('arm F: the revert of the repair did not apply')
    rc, out = run(mutate(reverted, WINDOW, '    before = []', 'F'), tree, base)
    old_verdict = next((l.strip().split()[0] for l in out.split('\n') if OLD_ROW in l), 'ABSENT')
    results.append(('F repair reverted, then B', rc == 0 and old_verdict == 'PASS',
                    'rc %d, old row %s' % (rc, old_verdict)))

    width = max(len(n) for n, _, _ in results)
    for name, ok, detail in results:
        print('%-*s  %s  |  %s' % (width, name, 'as predicted' if ok else 'NOT AS PREDICTED', detail))
    bad = [n for n, ok, _ in results if not ok]
    print()
    if bad:
        print('U8_SHAPE_ROW_ARMS=FAIL (%d of %d): %s' % (len(bad), len(results), '; '.join(bad)))
        return 1
    print('U8_SHAPE_ROW_ARMS=PASS -- %d of %d arms as predicted.' % (len(results), len(results)))
    print('The section-3 row goes red when the classifier is blinded (B, C) or')
    print('disagrees with the published table (D), refuses rather than judging when')
    print('the population has moved (E: an UNVER row counted with the failures, so')
    print('the census cannot exit 0 on a table nobody re-read), and arm F shows that')
    print('the repair is the cause.')
    print('SCOPE: this bounds ONE row of one census at one revision. It says nothing')
    print('about whether each published shape label is semantically right for its')
    print('site -- that is a reading of eight sites and is not automated here.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
