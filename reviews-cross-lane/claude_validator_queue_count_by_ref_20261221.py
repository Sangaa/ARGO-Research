#!/usr/bin/env python3
"""The validator-queue count as a command, for any pinned ref.

Usage:  python3 claude_validator_queue_count_by_ref_20261221.py <ref> [<ref> ...]

Asked for by the Codex reviewer on #753 (comment 4996646151): the counts in
`CLAUDE_CORRECTION_CENSUS_DATE_2026-12-21.md` were labelled MEASURED with only a
prose description of the method, and `git ls-tree` alone enumerates rather than
counts. This is the executable form, run from inside a clone of ARGO-Research.
It reads the tree of each ref it is given -- never the working directory -- so
two heads can be compared in one invocation, and it prints each ref's commit date
beside its numbers, because a date on a number is part of the number.

Definition, unchanged from the census it re-measures: top-level `tools/*.py`
only; a file whose name ends `_validate.py` is a validator; its subject is the
same name without that suffix; every other `tools/*.py` is a subject. This
measures whether a file whose only job is to prove a tool can fail sits BESIDE
it. It is not a count of unchecked tools.
"""
import subprocess
import sys


def git(*args):
    return subprocess.run(['git', *args], capture_output=True, text=True,
                          check=True).stdout


def main(argv):
    if len(argv) < 2:
        print('UNVERIFIED: no ref named, so nothing was counted.')
        return 2
    rc = 0
    for ref in argv[1:]:
        try:
            sha = git('rev-parse', ref + '^{commit}').strip()
            when = git('show', '-s', '--format=%cI', sha).strip()
            names = [l for l in git('ls-tree', '--name-only', sha, 'tools/').splitlines()
                     if l.endswith('.py')]
        except subprocess.CalledProcessError as e:
            print('UNVERIFIED %s: %s' % (ref, e.stderr.strip().splitlines()[-1:]))
            rc = 2
            continue
        if not names:
            print('UNVERIFIED %s: tools/ contributed no .py file, so nothing was counted.'
                  % ref)
            rc = 2
            continue
        validators = {n[len('tools/'):-len('_validate.py')]
                      for n in names if n.endswith('_validate.py')}
        subjects = {n[len('tools/'):-len('.py')]
                    for n in names if not n.endswith('_validate.py')}
        missing = sorted(subjects - validators)
        print('%s  %s  %s' % (sha[:12], when, ref))
        print('  tools/*.py total      %3d' % len(names))
        print('  subjects              %3d' % len(subjects))
        print('  validators            %3d' % len(validators))
        print('  no *_validate.py      %3d' % len(missing))
        print('  %s' % ' '.join(missing))
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv))
