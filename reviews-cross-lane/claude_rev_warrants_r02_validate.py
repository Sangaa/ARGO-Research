#!/usr/bin/env python3
"""Validate that check_index_coverage's rule is not vacuous -- and be able to fail.

WHAT THIS CHECKS. Apply the index-coverage rule to two trees and require the
two verdicts the claim rests on: it must FAIL on the historical snapshot where
the gap really existed, and PASS on the tree given. A rule that fires on both,
or on neither, is not discriminating, whatever this file prints.

WHY IT WAS REWRITTEN, measured on 2026-12-18 at live main 127377cf1da3. The
first version computed both verdicts, printed them, and then printed

    "The rule fires on the real historical case and passes on live main,
     so the check is discriminating, not vacuous."

unconditionally, exiting 0 whatever the two verdicts were. At the moment it was
read, its own output said:

    historical snapshot  58a2b05ac2df  dirs=22  unindexed=3  -> FAIL
    live HEAD            127377cf1da3  dirs=37  unindexed=7  -> FAIL

so the sentence it printed was FALSE as printed, and nothing noticed, because
there was no path by which this file could say so. It was one of the nineteen
named by `tools/check_probes_can_fail.py` over the review population
(CLAUDE_GATE_SCOPE_REVIEW_PROBES_2026-12-18.md, finding 2) and the first of
those sixteen unread ones to be read.

The seven directories unindexed at that commit are a separate finding for
whoever owns the three index files; this file reports them and does not fix
them.

The repository root is now resolved from this file's own location. It used to
be the absolute path of one workspace, so the probe could not run anywhere
else -- a review record that only its author's machine can re-take is not
re-takeable.

EXIT: 0 both verdicts as required · 1 either verdict disagrees · 2 nothing
could be measured (the snapshot is absent from this clone), which is not a pass.
"""
import pathlib
import subprocess
import sys

SNAP = '58a2b05ac2dfe9b8f37e42f30e6530e53fa7262f'
INDEXES = ['README.md', 'RESEARCH_STATUS_BOARD.md', 'living-library/README.md']


def repo_root(start: pathlib.Path) -> pathlib.Path | None:
    for d in [start] + list(start.parents):
        if (d / '.git').exists():
            return d
    return None


def main(argv) -> int:
    root = repo_root(pathlib.Path(__file__).resolve().parent)
    if root is None:
        print('UNVERIFIED: no git repository above %s' % __file__)
        print('  Nothing was measured, so this is not a pass.')
        return 2
    rev = argv[1] if len(argv) > 1 else 'HEAD'

    def sh(*a, z=False):
        o = subprocess.run(a, cwd=str(root), capture_output=True, text=True)
        if o.returncode != 0:
            return None
        return [x for x in o.stdout.split('\0' if z else '\n') if x]

    def show(p):
        o = subprocess.run(['git', 'show', p], cwd=str(root),
                           capture_output=True, text=True)
        return o.stdout if o.returncode == 0 else ''

    def coverage(label, ref):
        got = sh('git', 'rev-parse', '--verify', ref + '^{commit}')
        if not got:
            return None, None, None
        commit = got[0]
        idx = '\n'.join(show('%s:%s' % (commit, i)) for i in INDEXES)
        dirs = [d for d in sorted(sh('git', 'ls-tree', '-d', '-z', '--name-only',
                                     commit, z=True) or [])
                if not d.startswith('.')]
        bad = []
        for d in dirs:
            files = sh('git', 'ls-tree', '-r', '-z', '--name-only',
                       '%s:%s' % (commit, d), z=True)
            if files and d not in idx:
                bad.append((d, len(files)))
        print('%-20s %s  dirs=%-3d unindexed=%-2d -> %s'
              % (label, commit[:12], len(dirs), len(bad),
                 'FAIL' if bad else 'PASS'))
        for d, n in bad:
            print('      - %s  (%d files)' % (d, n))
        return commit, dirs, bad

    _, hist_dirs, hist_bad = coverage('historical snapshot', SNAP)
    if hist_dirs is None:
        print()
        print('UNVERIFIED: the historical snapshot %s is not in this clone, so '
              'the half of the claim that needs it was not measured.' % SNAP[:12])
        print('  Nothing was measured there, so this is not a pass.')
        return 2
    _, live_dirs, live_bad = coverage('tree given (%s)' % rev, rev)
    if live_dirs is None:
        print()
        print('UNVERIFIED: %s does not resolve to a commit in this clone.' % rev)
        print('  Nothing was measured there, so this is not a pass.')
        return 2

    print()
    problems = []
    if not hist_bad:
        problems.append('the historical snapshot %s reads PASS, but the gap it '
                        'was chosen for existed there: either the rule stopped '
                        'firing or the snapshot is not the one meant'
                        % SNAP[:12])
    if live_bad:
        problems.append('%s reads FAIL with %d unindexed director%s, so this run '
                        'does NOT show the rule passing on a covered tree -- the '
                        'claim of discrimination is not supported by these two '
                        'verdicts' % (rev, len(live_bad),
                                      'y' if len(live_bad) == 1 else 'ies'))
    if problems:
        print('RESULT=NOT_DISCRIMINATING_HERE -- %d of the 2 required verdicts '
              'did not come out as the claim needs:' % len(problems))
        for p in problems:
            print('  * %s' % p)
        print('  The unindexed directories above are for whoever owns %s;'
              % ', '.join(INDEXES))
        print('  this file reports them and does not fix them.')
        return 1

    print('RESULT=DISCRIMINATING -- the rule fires on the historical snapshot '
          'and passes on %s, which is what the claim needs.' % rev)
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
