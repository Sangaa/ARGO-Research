#!/usr/bin/env python3
"""Prove `parallel_surface.py` still discriminates, on a repository built here.

Nothing in this repository is read as a subject. Each case builds a throwaway
git repo with a known shape, so a case means exactly one thing and the tool
cannot pass by accident of the real history.

    python3 -I tools/parallel_surface_validate.py
"""
import os
import pathlib
import subprocess
import sys
import tempfile

TOOL = pathlib.Path(__file__).resolve().parent / 'parallel_surface.py'

ENV = dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t',
           GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t',
           GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)


def git(cwd, *args, check=True):
    r = subprocess.run(('git',) + args, cwd=cwd, capture_output=True, text=True,
                       env=ENV, timeout=300)
    if check and r.returncode != 0:
        raise RuntimeError('git %s: %s' % (' '.join(args), r.stderr[:300]))
    return r.stdout


def build(shape):
    """A tiny origin/main plus one branch, in the shape asked for."""
    root = pathlib.Path(tempfile.mkdtemp())
    up, work = root / 'up', root / 'work'
    git(root.parent, 'init', '-q', '--bare', '-b', 'main', str(up))
    git(root.parent, 'clone', '-q', str(up), str(work))
    (work / 'a.py').write_text('a0\n')
    (work / 'b.py').write_text('b0\n')
    git(work, 'add', '-A')
    git(work, 'commit', '-q', '-m', 'base')
    git(work, 'push', '-q', 'origin', 'main')

    git(work, 'checkout', '-q', '-b', 'feature')
    (work / shape['branch_file']).write_text('branch change\n')
    git(work, 'add', '-A')
    git(work, 'commit', '-q', '-m', 'branch work')
    git(work, 'push', '-q', 'origin', 'feature')

    git(work, 'checkout', '-q', 'main')
    if shape.get('main_file'):
        (work / shape['main_file']).write_text('main change\n')
        git(work, 'add', '-A')
        git(work, 'commit', '-q', '-m', 'main work')
        git(work, 'push', '-q', 'origin', 'main')
    git(work, 'fetch', '-q', 'origin')
    return work


def run(cwd, *args):
    r = subprocess.run([sys.executable, '-I', str(TOOL), *args], cwd=cwd,
                       capture_output=True, text=True, env=ENV, timeout=600)
    return r.returncode, r.stdout + r.stderr


def main() -> int:
    bad = []

    def check(label, got, want):
        ok = got == want
        print('  %s %-56s %s' % ('ok  ' if ok else 'FAIL', label, got))
        if not ok:
            bad.append('%s: got %r wanted %r' % (label, got, want))

    print('branch scan -- both the exit code and the verdict, never just nonzero')
    w = build({'branch_file': 'a.py', 'main_file': 'a.py'})
    rc, out = run(w, '--hours=0')
    check('the same file on both sides: exit', rc, 1)
    check('  ... says BUSY', 'PARALLEL_SURFACE=BUSY' in out, True)
    check('  ... and names the file', 'a.py' in out, True)

    w = build({'branch_file': 'a.py', 'main_file': 'b.py'})
    rc, out = run(w, '--hours=0')
    check('different files: exit', rc, 0)
    check('  ... says CLEAR', 'PARALLEL_SURFACE=CLEAR' in out, True)

    w = build({'branch_file': 'a.py', 'main_file': None})
    rc, out = run(w, '--hours=0')
    check('main has not moved at all: exit', rc, 0)

    print('\nthe recency window must actually exclude old work')
    w = build({'branch_file': 'a.py', 'main_file': 'a.py'})
    # The fixture's branch tip is seconds old, so a 72h window includes it and
    # a window that ends before it must not. Without this the --hours flag
    # could be ignored entirely and every case above would still pass.
    rc_wide, _ = run(w, '--hours=72')
    check('a fresh branch is inside a 72h window', rc_wide, 1)
    # And the half that actually tests the window: a branch committed long ago
    # must fall OUTSIDE it. Without this case the cutoff could be deleted
    # entirely and every other row here would still pass -- found by mutation-
    # testing this validator, the third such blind spot in my own controls
    # today.
    old_env = dict(ENV, GIT_COMMITTER_DATE='2026-01-01T00:00:00+0000',
                   GIT_AUTHOR_DATE='2026-01-01T00:00:00+0000')
    subprocess.run(['git', 'checkout', '-q', 'feature'], cwd=w, env=ENV, timeout=120)
    (w / 'a.py').write_text('stale branch work\n')
    subprocess.run(['git', 'commit', '-qam', 'stale'], cwd=w, env=old_env, timeout=120)
    subprocess.run(['git', 'push', '-qf', 'origin', 'feature'], cwd=w, env=ENV,
                   timeout=120)
    subprocess.run(['git', 'checkout', '-q', 'main'], cwd=w, env=ENV, timeout=120)
    subprocess.run(['git', 'fetch', '-q', 'origin'], cwd=w, env=ENV, timeout=120)
    rc_stale, out_stale = run(w, '--hours=72')
    check('a branch last touched months ago is OUTSIDE it', rc_stale, 0)
    rc_all, _ = run(w, '--hours=0')
    check('  ... and --hours=0 still sees it', rc_all, 1)
    git(w, 'push', '-q', 'origin', '--delete', 'feature')
    git(w, 'fetch', '-q', 'origin', '--prune')
    rc_none, out_none = run(w, '--hours=72')
    check('with no branches left at all', rc_none, 0)
    check('  ... and it says so', 'CLEAR' in out_none, True)

    print('\nthe before-you-start mode')
    w = build({'branch_file': 'a.py', 'main_file': 'a.py'})
    rc, out = run(w, '--files', 'a.py')
    check('a path someone is already on: exit', rc, 1)
    check('  ... names the open branch', 'origin/feature' in out, True)
    check('  ... names the commit on main', 'main work' in out, True)
    rc, out = run(w, '--files', 'untouched.py')
    check('a path nobody has touched: exit', rc, 0)
    check('  ... says CLEAR', 'PARALLEL_SURFACE=CLEAR' in out, True)

    print('\nwhat it must refuse rather than guess')
    rc, out = run(w, '--files')
    check('--files with no path at all: exit', rc, 2)
    check('  ... and says UNVERIFIED', 'UNVERIFIED' in out, True)
    rc, out = run(w, '--hours=soon')
    check('--hours with a non-number: exit', rc, 2)
    empty = pathlib.Path(tempfile.mkdtemp())
    git(empty.parent, 'init', '-q', '-b', 'main', str(empty))
    rc, out = run(empty, '--hours=0')
    check('a repository with no origin/main: exit', rc, 2)
    check('  ... and says UNVERIFIED', 'UNVERIFIED' in out, True)

    total = 20
    print('\ndiscriminating: %s  (%d/%d)' % (not bad, total - len(bad), total))
    print('SCOPE: that the tool separates a shared file from an unshared one on')
    print('  these fixtures, honours its recency window, and refuses bad input.')
    print('  NOT that a shared file means duplicated work -- it does not -- and')
    print('  not that an unshared result means no duplication, since the same')
    print('  idea in two NEW files shares no path at all.')
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
