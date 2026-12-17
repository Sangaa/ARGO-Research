#!/usr/bin/env python3
"""Who else is already working on the surface you are about to touch?

WHY THIS EXISTS, and the instance that produced it. On 2026-12-16 this seat
rebuilt, in four separate merged requests, work that was sitting in its own
open branch #379 -- already reviewed five times by THOTH and carrying a control
from HERMUZ. The compile check, the "a nonzero exit is not a guard firing"
screen: both were already there. The session was not degraded and the work was
not poor. The seat simply chose a task without first looking at what it had
already recorded, and a written rule saying to look did not stop it.

The signal was in the repository the whole time, and costs one git command: an
open branch changes a file, and main has moved on that same file since the
branch diverged, with no merge between them. That is two workers on one
surface, and neither can see the other.

WHAT THIS IS NOT. It detects a shared SURFACE, not duplicated intent. Two seats
may touch one file for unrelated reasons, and that is a normal day in a repo
this size -- the output is a list to read before starting, never a verdict and
never a block. The opposite error is the one that matters and this cannot make
it: a collision it reports is real, whatever it means.

It is also blind to the duplication that shares no file at all -- the same idea
implemented in two new files under different names. Half of the instance above
was exactly that shape, so this tool would have caught part of its own origin
and not all of it. Said here rather than discovered later.

    python3 -I tools/parallel_surface.py                 # branches active in 72h
    python3 -I tools/parallel_surface.py --hours=0       # every branch ever
    python3 -I tools/parallel_surface.py <branch>        # one branch
    python3 -I tools/parallel_surface.py --files a.py b.py   # before you start
"""
import subprocess
import sys


def _git(*args):
    r = subprocess.run(('git',) + args, capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError('git %s failed: %s' % (' '.join(args), r.stderr.strip()[:200]))
    return r.stdout


def _visible_refs():
    """The remote-tracking branches this clone holds, the HEAD alias excluded."""
    out = _git('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin/')
    return [n.strip() for n in out.splitlines()
            if n.strip() and n.strip() != 'origin']


def _can_see_branches():
    """Is this clone ABLE to hold branches other than the one it checked out?

    A remote with one branch and a clone that was only ever given one branch
    look identical from inside: both yield nothing to compare. The count of
    refs cannot separate them -- it is the same number -- so the clone's own
    fetch configuration is asked instead.

    `git clone --depth 1` and `--single-branch` narrow `remote.origin.fetch`
    from a wildcard to one branch, so the clone CANNOT learn of another. With
    a wildcard refspec and a fetch behind it, one ref means the remote has one
    branch, and saying CLEAR is then honest rather than a guess.

    Returns (able, why). Written after this tool's own validator refused an
    earlier version of this check that read the ref count alone and called a
    genuinely single-branch remote unverifiable.
    """
    try:
        spec = _git('config', '--get-all', 'remote.origin.fetch')
    except RuntimeError:
        return False, 'no fetch refspec is configured for origin'
    if not any('*' in line for line in spec.splitlines()):
        return False, ('origin\'s fetch refspec names one branch rather than a '
                       'wildcard, so this clone cannot see the others '
                       '(--single-branch or --depth 1)')
    try:
        shallow = _git('rev-parse', '--is-shallow-repository').strip() == 'true'
    except RuntimeError:
        shallow = False
    if shallow:
        return False, 'this clone is shallow'
    return True, 'origin is fetched with a wildcard refspec'


def _branches(base, active_hours=72):
    """Open branches whose tip is recent enough to be someone's live work.

    The first run of this tool reported 203 collisions out of 450 branches, most
    of them abandoned weeks ago. A tool that answers with a wall is a tool
    nobody reads, and an unread warning is the same as no warning -- which is
    the defect this was built for. `active_hours` is the whole difference
    between a signal and a list; set it to 0 to see every branch.
    """
    out = _git('for-each-ref', '--sort=-committerdate',
               '--format=%(refname:short)\t%(committerdate:unix)',
               'refs/remotes/origin/')
    import time
    cutoff = time.time() - active_hours * 3600 if active_hours else 0
    # `%(refname:short)` renders refs/remotes/origin/HEAD as plain 'origin',
    # so the 'origin/HEAD' entry below never matched and the alias was scanned
    # as if it were a branch -- which is why a single-branch clone reported
    # "0 of 1 branch(es)" when it could see no branch at all. Both spellings
    # are skipped now; the long one is kept in case a remote is named so that
    # the short form differs.
    skip = {base, 'origin', 'origin/HEAD', base.replace('origin/', '')}
    refs = []
    for line in out.splitlines():
        if '\t' not in line:
            continue
        name, when = line.split('\t', 1)
        name = name.strip()
        if not name or name in skip or name == 'origin/' + base:
            continue
        try:
            if int(when) < cutoff:
                continue
        except ValueError:
            continue
        refs.append(name)
    return refs


def changed_files(ref, base):
    """Files `ref` changes relative to where it diverged from `base`."""
    merge_base = _git('merge-base', base, ref).strip()
    out = _git('diff', '--name-only', merge_base, ref)
    return merge_base, {f for f in out.splitlines() if f.strip()}


def moved_since(base, merge_base):
    """Files `base` has changed since that divergence point."""
    out = _git('diff', '--name-only', merge_base, base)
    return {f for f in out.splitlines() if f.strip()}


def collisions(ref, base='origin/main'):
    """Files this branch touches that base has also changed since they split."""
    merge_base, mine = changed_files(ref, base)
    theirs = moved_since(base, merge_base)
    shared = sorted(mine & theirs)
    behind = len([l for l in _git('rev-list', '%s..%s' % (ref, base)).splitlines() if l])
    return {'ref': ref, 'merge_base': merge_base[:12], 'files_touched': len(mine),
            'base_commits_since': behind, 'collisions': shared}


def who_touched(paths, base='origin/main', since='48 hours ago'):
    """For files you are ABOUT to touch: who moved them recently, and where."""
    out = []
    for path in paths:
        log = _git('log', '--since=' + since, '--format=%h\t%s', base, '--', path)
        rows = [l.split('\t', 1) for l in log.splitlines() if '\t' in l]
        open_refs = []
        unreadable = []
        for ref in _branches(base, 72):
            try:
                _, mine = changed_files(ref, base)
            except RuntimeError:
                # Carried out rather than swallowed: a branch nobody could read
                # is not a branch that does not touch this path.
                unreadable.append(ref)
                continue
            if path in mine:
                open_refs.append(ref)
        out.append({'path': path, 'recent_on_base': rows,
                    'open_branches': open_refs, 'unreadable': unreadable})
    return out


def main(argv) -> int:
    base = 'origin/main'
    try:
        _git('rev-parse', '--verify', base)
    except RuntimeError:
        print('UNVERIFIED: %s is not present; fetch first' % base)
        return 2

    if len(argv) > 1 and argv[1] == '--files':
        paths = argv[2:]
        if not paths:
            print('UNVERIFIED: --files needs at least one path')
            return 2
        hot = 0
        blind = 0
        for row in who_touched(paths, base):
            n = len(row['recent_on_base']) + len(row['open_branches'])
            hot += int(n > 0)
            blind += int(bool(row['unreadable']))
            print('\n%s' % row['path'])
            if not n:
                if row['unreadable']:
                    print('  nobody else on main, but %d branch(es) could not be '
                          'read: %s  UNVERIFIED'
                          % (len(row['unreadable']),
                             ', '.join(row['unreadable'][:5])))
                else:
                    print('  nobody else has touched it recently  ok')
                continue
            for sha, subject in row['recent_on_base']:
                print('  on main  %s  %s' % (sha, subject[:72]))
            for ref in row['open_branches']:
                print('  open     %s' % ref)
            if row['unreadable']:
                print('  (%d branch(es) could not be read)'
                      % len(row['unreadable']))
        verdict = 'BUSY' if hot else ('UNVERIFIED' if blind else 'CLEAR')
        print('\nPARALLEL_SURFACE=%s (%d of %d path(s) already have someone on '
              'them%s)' % (verdict, hot, len(paths),
                           '; %d path(s) had an unreadable branch' % blind
                           if blind else ''))
        if hot:
            return 1
        return 2 if blind else 0

    hours = 72
    args = [a for a in argv[1:] if not a.startswith('--hours=')]
    for a in argv[1:]:
        if a.startswith('--hours='):
            try:
                hours = int(a.split('=', 1)[1])
            except ValueError:
                print('UNVERIFIED: --hours needs a whole number of hours')
                return 2
    refs = [args[0]] if args else _branches(base, hours)
    if not refs:
        # Nothing to compare. Say WHY: a remote with no other branch and a
        # clone that was never given them are different facts, and only one of
        # them supports CLEAR. `git clone --depth 1` defaults to one branch.
        visible = _visible_refs()
        able, why = _can_see_branches()
        if not able:
            print('PARALLEL_SURFACE=UNVERIFIED (nothing to compare, and %s, so '
                  'an absence of branches here is not an absence of branches; '
                  'fetch them first. %d ref(s) visible)'
                  % (why, len(visible)))
            return 2
        print('PARALLEL_SURFACE=CLEAR (no branch touched in the last %dh; '
              '%d branch(es) visible, %s)' % (hours, len(visible), why))
        return 0
    hits = []
    unreadable = []
    for ref in refs:
        try:
            row = collisions(ref, base)
        except RuntimeError as exc:
            print('  UNVERIFIED %-52s %s' % (ref, exc))
            unreadable.append(ref)
            continue
        if row['collisions']:
            hits.append(row)
    examined = len(refs) - len(unreadable)
    for row in sorted(hits, key=lambda r: -len(r['collisions'])):
        print('\n%s' % row['ref'])
        print('  diverged at %s, %d commit(s) have landed on main since'
              % (row['merge_base'], row['base_commits_since']))
        for f in row['collisions']:
            print('  also changed on main:  %s' % f)
    # A collision found is real whoever else could not be read, so BUSY still
    # stands. CLEAR does not: it would be a verdict over a population that
    # gave this tool nothing, which is the defect it exists to refuse.
    if not examined:
        print('\nPARALLEL_SURFACE=UNVERIFIED (none of the %d branch(es) could '
              'be read, so nothing was compared)' % len(refs))
        return 2
    verdict = 'BUSY' if hits else ('UNVERIFIED' if unreadable else 'CLEAR')
    print('\nPARALLEL_SURFACE=%s (%d of %d examined branch(es) active in the '
          'last %dh share a surface with main%s)'
          % (verdict, len(hits), examined, hours,
             '; %d could not be read: %s' % (len(unreadable),
                                             ', '.join(unreadable[:5]))
             if unreadable else ''))
    print('SCOPE: a shared FILE, not duplicated intent. Two seats may touch one')
    print('  file for unrelated reasons; this is a list to read before starting,')
    print('  never a verdict and never a block. It is blind to the same idea')
    print('  written twice in two NEW files, which was half of the instance it')
    print('  was built from.')
    if hits:
        return 1
    return 2 if unreadable else 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
