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
    skip = {base, 'origin/HEAD', base.replace('origin/', '')}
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
        for ref in _branches(base, 72):
            try:
                _, mine = changed_files(ref, base)
            except RuntimeError:
                continue
            if path in mine:
                open_refs.append(ref)
        out.append({'path': path, 'recent_on_base': rows, 'open_branches': open_refs})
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
        for row in who_touched(paths, base):
            n = len(row['recent_on_base']) + len(row['open_branches'])
            hot += int(n > 0)
            print('\n%s' % row['path'])
            if not n:
                print('  nobody else has touched it recently  ok')
                continue
            for sha, subject in row['recent_on_base']:
                print('  on main  %s  %s' % (sha, subject[:72]))
            for ref in row['open_branches']:
                print('  open     %s' % ref)
        print('\nPARALLEL_SURFACE=%s (%d of %d path(s) already have someone on them)'
              % ('BUSY' if hot else 'CLEAR', hot, len(paths)))
        return 1 if hot else 0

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
        print('PARALLEL_SURFACE=CLEAR (no branch touched in the last %dh)' % hours)
        return 0
    hits = []
    for ref in refs:
        try:
            row = collisions(ref, base)
        except RuntimeError as exc:
            print('  UNVERIFIED %-52s %s' % (ref, exc))
            continue
        if row['collisions']:
            hits.append(row)
    for row in sorted(hits, key=lambda r: -len(r['collisions'])):
        print('\n%s' % row['ref'])
        print('  diverged at %s, %d commit(s) have landed on main since'
              % (row['merge_base'], row['base_commits_since']))
        for f in row['collisions']:
            print('  also changed on main:  %s' % f)
    print('\nPARALLEL_SURFACE=%s (%d of %d branch(es) active in the last %dh '
          'share a surface with main)'
          % ('BUSY' if hits else 'CLEAR', len(hits), len(refs), hours))
    print('SCOPE: a shared FILE, not duplicated intent. Two seats may touch one')
    print('  file for unrelated reasons; this is a list to read before starting,')
    print('  never a verdict and never a block. It is blind to the same idea')
    print('  written twice in two NEW files, which was half of the instance it')
    print('  was built from.')
    return 1 if hits else 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
