#!/usr/bin/env python3
"""Review certificate: the three tools merged on 2026-12-16, and what a verdict
rests on when its population is empty.

SUBJECTS. `tools/self_observation.py` (+ validator, + the #425 demo),
`tools/independence.py` (+ validator) and `tools/parallel_surface.py`
(+ validator). All six merged to `main` on 2026-12-16 as #436, #438 and #439,
all six wired into `.github/workflows/tests.yml`, and no review record in this
repository names any of them.

WHAT THIS ASSERTS, in three parts.

  1. IDENTITY. The exact blob of every subject, computed here, so a later
     reader can tell which bytes were measured. This log is pinned to those
     blobs and is EXPECTED to diverge once any of them is repaired.

  2. THE VALIDATORS ARE LOAD-BEARING. Twelve mutation arms, three or four per
     tool, each at a guard its validator names. Every arm must turn that
     validator red, and red by a `FAIL` row rather than a traceback -- a
     non-zero exit is not a guard firing. Every arm runs in a throwaway copy
     of `tools/`; the repository's own tree is never mutated.

  3. THREE FINDINGS, each with a control proving the measurement is not inert.
     All three are one defect: a population that contributed nothing is
     reported as a clean verdict.

RUNS FROM ANY CHECKOUT. Every path resolves from `__file__`. Nothing outside
the repository is read, no network, and the output carries no clock, no
temporary path and no hostname, so it reproduces byte for byte.

    python3 -I reviews-cross-lane/claude_rev_tools_empty_population_20261216.py
"""
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
TOOLS = ROOT / 'tools'

ENV = dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t',
           GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t',
           GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
           GIT_TERMINAL_PROMPT='0')

SUBJECTS = ('self_observation.py', 'self_observation_validate.py',
            'self_observation_demo_425.py', 'independence.py',
            'independence_validate.py', 'parallel_surface.py',
            'parallel_surface_validate.py')

BAD = []


def check(label, got, want, indent='  '):
    ok = got == want
    if not ok:
        BAD.append('%s: got %r wanted %r' % (label, got, want))
    print('%s%s %-62s %s' % (indent, 'ok  ' if ok else 'FAIL', label, got))
    return ok


def blob(path):
    data = pathlib.Path(path).read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def run(args, cwd=None):
    r = subprocess.run([sys.executable, '-I'] + [str(a) for a in args],
                       cwd=str(cwd) if cwd else str(ROOT), capture_output=True,
                       text=True, env=ENV, timeout=900)
    return r.returncode, r.stdout + r.stderr


def git(cwd, *args, check_rc=True):
    r = subprocess.run(('git',) + args, cwd=str(cwd), capture_output=True,
                       text=True, env=ENV, timeout=300)
    if check_rc and r.returncode != 0:
        raise RuntimeError('git %s: %s' % (' '.join(args), r.stderr[:200]))
    return r.stdout


# --------------------------------------------------------------------------
# 1. identity
# --------------------------------------------------------------------------
def part_identity():
    print('1. IDENTITY of the seven subject files, blob computed here')
    for name in SUBJECTS:
        p = TOOLS / name
        if not p.is_file():
            BAD.append('missing subject %s' % name)
            print('  FAIL %-40s MISSING' % name)
            continue
        print('  ok   %-40s %s' % (name, blob(p)))


# --------------------------------------------------------------------------
# 2. baseline, then twelve mutation arms
# --------------------------------------------------------------------------
VALIDATORS = (('self_observation_validate.py', 'discriminating: True'),
              ('independence_validate.py', 'discriminating: True'),
              ('parallel_surface_validate.py', 'discriminating: True'))

ARMS = (
    # (label, file, old, new, validator)
    ('a self-observation is no longer downgraded', 'self_observation.py',
     "    elif observed_by.strip() == asserted_by.strip():",
     "    elif False:", 'self_observation_validate.py'),
    ('an observer naming no evidence keeps its declared class',
     'self_observation.py',
     "        actual = min((declared, BOUNDED_PROXY), key=ORDER.index)",
     "        actual = declared", 'self_observation_validate.py'),
    ('permit reads the DECLARED field instead of the class',
     'self_observation.py',
     "    ok = record['evidence_class'] in allowed",
     "    ok = record.get('declared') in allowed", 'self_observation_validate.py'),
    ('the CLI stops refusing a file it cannot read', 'self_observation.py',
     "              % (argv[1], type(exc).__name__))\n        return 2",
     "              % (argv[1], type(exc).__name__))\n        return 0",
     'self_observation_validate.py'),

    ('the observer may be the subject', 'independence.py',
     "    if same_name:", "    if False:", 'independence_validate.py'),
    ('an unanswered dimension becomes a pass', 'independence.py',
     "    elif unknown:\n        ceiling, why = (BOUNDED_PROXY,",
     "    elif unknown:\n        ceiling, why = (MEASURED,",
     'independence_validate.py'),
    ('every risk tier accepts the weakest class', 'independence.py',
     "RISK = {'LOW': SELF_REPORTED, 'MEDIUM': BOUNDED_PROXY, 'CRITICAL': MEASURED}",
     "RISK = {'LOW': UNAVAILABLE, 'MEDIUM': UNAVAILABLE, 'CRITICAL': UNAVAILABLE}",
     'independence_validate.py'),
    ('unproven becomes a verdict about the subject', 'independence.py',
     "        return 'UNKNOWN', 'nothing was observed;",
     "        return 'FAILED', 'nothing was observed;",
     'independence_validate.py'),

    ('a collision is the UNION of the two file sets', 'parallel_surface.py',
     "    shared = sorted(mine & theirs)", "    shared = sorted(mine | theirs)",
     'parallel_surface_validate.py'),
    ('the recency window is ignored', 'parallel_surface.py',
     "    cutoff = time.time() - active_hours * 3600 if active_hours else 0",
     "    cutoff = 0", 'parallel_surface_validate.py'),
    ('--files with no path at all is accepted', 'parallel_surface.py',
     "            print('UNVERIFIED: --files needs at least one path')\n            return 2",
     "            print('nothing to check')\n            return 0",
     'parallel_surface_validate.py'),
    ('a missing origin/main is tolerated', 'parallel_surface.py',
     "        print('UNVERIFIED: %s is not present; fetch first' % base)\n        return 2",
     "        print('UNVERIFIED: %s is not present; fetch first' % base)\n        return 0",
     'parallel_surface_validate.py'),
)


def part_arms():
    print('\n2a. BASELINE at the blobs above: each validator green on its own exit')
    for name, token in VALIDATORS:
        rc, out = run([TOOLS / name])
        check('%-34s exit 0 and "%s"' % (name, token),
              (rc, token in out), (0, True))
    rc, out = run([TOOLS / 'self_observation_demo_425.py'])
    check('%-34s exit 0' % 'self_observation_demo_425.py', rc, 0)

    print('\n2b. MUTATION ARMS: %d guards, each must turn its validator red'
          % len(ARMS))
    print('    (red by a FAIL row, never by a traceback -- a non-zero exit is')
    print('     not a guard firing)')
    work = pathlib.Path(tempfile.mkdtemp())
    try:
        for label, fname, old, new, validator in ARMS:
            copy = work / ('arm_%d' % ARMS.index((label, fname, old, new, validator)))
            shutil.copytree(TOOLS, copy)
            target = copy / fname
            src = target.read_text(encoding='utf-8')
            n = src.count(old)
            if n != 1:
                check('%s [mutation applies exactly once]' % label, n, 1)
                continue
            target.write_text(src.replace(old, new), encoding='utf-8')
            rc, out = run([copy / validator])
            fired = rc != 0 and 'Traceback' not in out and 'FAIL' in out
            how = ('FAIL row' if fired else
                   'traceback' if 'Traceback' in out else
                   'green' if rc == 0 else 'exit %s, no FAIL row' % rc)
            check('%-58s %s' % (label, how), fired, True)
    finally:
        shutil.rmtree(work, ignore_errors=True)



# Mutations the validators do NOT see, which is a different fact from a guard
# that is missing. Each of these CHANGES the empty-population behaviour; the
# question is whether the validator notices. One does and one does not, and
# that is the difference between a decision and an omission.
PROBES = (
    ('self_observation: empty population made UNVERIFIED/2 instead of PASS/0',
     'self_observation.py',
     "    rows = data if isinstance(data, list) else [data]\n",
     "    rows = data if isinstance(data, list) else [data]\n"
     "    if not rows:\n"
     "        print('UNVERIFIED: no record was read. This is not a pass.')\n"
     "        return 2\n",
     'self_observation_validate.py', 'unasserted'),
    ('parallel_surface: no visible branch made UNVERIFIED/2 instead of CLEAR/0',
     'parallel_surface.py',
     "    if not refs:\n"
     "        print('PARALLEL_SURFACE=CLEAR (no branch touched in the last %dh)' % hours)\n"
     "        return 0",
     "    if not refs:\n"
     "        print('UNVERIFIED: no branch was visible')\n"
     "        return 2",
     'parallel_surface_validate.py', 'asserted'),
)


def part_probes():
    print('\n2c. COVERAGE PROBES: the same empty population, repaired instead of')
    print('    broken. A validator that stays green does not assert the current')
    print('    behaviour either way; one that goes red was holding it on purpose.')
    work = pathlib.Path(tempfile.mkdtemp())
    try:
        for i, (label, fname, old, new, validator, expect) in enumerate(PROBES):
            copy = work / ('probe_%d' % i)
            shutil.copytree(TOOLS, copy)
            target = copy / fname
            src = target.read_text(encoding='utf-8')
            if src.count(old) != 1:
                check('%s [applies exactly once]' % label, src.count(old), 1)
                continue
            target.write_text(src.replace(old, new), encoding='utf-8')
            rc, out = run([copy / validator])
            got = 'asserted' if rc != 0 else 'unasserted'
            check('%-70s' % label, got, expect)
            # And the mutation must not be inert: prove the tool's own answer moved.
            if fname == 'self_observation.py':
                d = work / ('p%d_fix' % i)
                d.mkdir()
                (d / 'empty.json').write_text('[]', encoding='utf-8')
                rc2, _ = run([copy / fname, d / 'empty.json', 'runtime'])
                check('  ... and the mutation is not inert: the tool now exits', rc2, 2)
            else:
                root, up, full = build_remote()
                try:
                    git(full, 'push', '-q', 'origin', '--delete', 'feature')
                    git(full, 'fetch', '-q', 'origin', '--prune')
                    git(full, 'remote', 'set-head', 'origin', '-d')
                    rc2, _ = run([copy / fname, '--hours=0'], cwd=full)
                    check('  ... and the mutation is not inert: the tool now exits', rc2, 2)
                finally:
                    shutil.rmtree(root, ignore_errors=True)
    finally:
        shutil.rmtree(work, ignore_errors=True)


# --------------------------------------------------------------------------
# 3. the findings
# --------------------------------------------------------------------------
OVERCLAIM = [{'outcome': 'NOT_APPLIED_FINAL', 'evidence_id': 'runtime:pay',
              'authoritative': True}]


def finding_1():
    print('\n3. FINDING 1 -- self_observation.py returns PASS over a population')
    print('   that contributed nothing.')
    d = pathlib.Path(tempfile.mkdtemp())
    try:
        (d / 'empty.json').write_text('[]', encoding='utf-8')
        (d / 'nonmap.json').write_text('[1, 2, 3]', encoding='utf-8')
        (d / 'over.json').write_text(json.dumps(OVERCLAIM), encoding='utf-8')
        (d / 'broken.json').write_text('{not json', encoding='utf-8')
        (d / 'emptydir').mkdir()

        tool = TOOLS / 'self_observation.py'
        rc, out = run([tool, d / 'empty.json', 'runtime'])
        check('an empty record list: exit', rc, 0)
        check('  ... and the verdict it prints', 'SELF_OBSERVATION=PASS' in out, True)
        rc, out = run([tool, d / 'nonmap.json', 'runtime'])
        check('every row refused as unreadable: exit', rc, 0)
        check('  ... 3 rows reported UNVERIFIED', out.count('UNVERIFIED'), 3)
        check('  ... and the verdict is still', 'SELF_OBSERVATION=PASS' in out, True)

        print('   controls -- that the PASS above is the tool, not the harness:')
        rc, out = run([tool, d / 'over.json', 'runtime'])
        check('one overclaiming row: exit', rc, 1)
        check('  ... says FAIL', 'SELF_OBSERVATION=FAIL' in out, True)
        rc, out = run([tool, d / 'broken.json', 'runtime'])
        check('a file that will not parse: exit', rc, 2)
        check('  ... so the UNVERIFIED/2 path exists and is used', 'UNVERIFIED' in out, True)

        print('   the same question put to its two older siblings:')
        for name in ('unfailable_assertions.py', 'loop_bound_tautology.py'):
            rc, out = run([TOOLS / name, d / 'emptydir'])
            check('%-34s on an empty root: exit' % name, rc, 2)
            check('  ... and says UNVERIFIED', 'UNVERIFIED' in out, True)
    finally:
        shutil.rmtree(d, ignore_errors=True)


def build_remote():
    """A bare remote, a full clone, one branch and main both touching a.py."""
    root = pathlib.Path(tempfile.mkdtemp())
    up, work = root / 'up', root / 'full'
    git(root, 'init', '-q', '--bare', '-b', 'main', str(up))
    git(root, 'clone', '-q', str(up), str(work))
    (work / 'a.py').write_text('a0\n', encoding='utf-8')
    (work / 'b.py').write_text('b0\n', encoding='utf-8')
    git(work, 'add', '-A')
    git(work, 'commit', '-q', '-m', 'base')
    git(work, 'push', '-q', 'origin', 'main')
    git(work, 'checkout', '-q', '-b', 'feature')
    (work / 'a.py').write_text('branch change\n', encoding='utf-8')
    git(work, 'commit', '-qam', 'branch work')
    git(work, 'push', '-q', 'origin', 'feature')
    git(work, 'checkout', '-q', 'main')
    (work / 'a.py').write_text('main change\n', encoding='utf-8')
    git(work, 'commit', '-qam', 'main work')
    git(work, 'push', '-q', 'origin', 'main')
    git(work, 'fetch', '-q', 'origin')
    git(work, 'remote', 'set-head', 'origin', 'main')
    return root, up, work


def finding_2():
    print('\n4. FINDING 2 -- parallel_surface.py cannot tell "nobody is working')
    print('   here" from "I could not see who is".')
    root, up, full = build_remote()
    tool = TOOLS / 'parallel_surface.py'
    try:
        git(root, 'clone', '-q', '--single-branch', '--branch', 'main',
            str(up), str(root / 'single'))
        single = root / 'single'
        check('both clones are at the same origin/main commit',
              git(full, 'rev-parse', 'origin/main') == git(single, 'rev-parse', 'origin/main'),
              True)

        rc, out = run([tool, '--hours=0'], cwd=full)
        check('the full clone: exit', rc, 1)
        check('  ... says BUSY', 'PARALLEL_SURFACE=BUSY' in out, True)
        check('  ... and names the shared file', 'also changed on main:  a.py' in out, True)

        rc, out = run([tool, '--hours=0'], cwd=single)
        check('the single-branch clone of the SAME remote: exit', rc, 0)
        check('  ... says CLEAR', 'PARALLEL_SURFACE=CLEAR' in out, True)
        check('  ... with no UNVERIFIED line anywhere', 'UNVERIFIED' in out, False)

        print('   control -- the code did not change, the visibility did:')
        git(single, 'fetch', '-q', 'origin', 'feature:refs/remotes/origin/feature')
        rc, out = run([tool, '--hours=0'], cwd=single)
        check('the same clone once the branch is fetched: exit', rc, 1)
        check('  ... now says BUSY', 'PARALLEL_SURFACE=BUSY' in out, True)

        print('   and a ref it cannot measure at all is counted into a CLEAR:')
        git(full, 'checkout', '-q', '--orphan', 'lonely')
        subprocess.run(('git', 'rm', '-q', '-rf', '.'), cwd=str(full), env=ENV,
                       capture_output=True, timeout=300)
        (full / 'z.py').write_text('z\n', encoding='utf-8')
        git(full, 'add', '-A')
        git(full, 'commit', '-q', '-m', 'unrelated history')
        git(full, 'push', '-q', 'origin', 'lonely')
        git(full, 'push', '-q', 'origin', '--delete', 'feature')
        git(full, 'checkout', '-q', 'main')
        git(full, 'fetch', '-q', 'origin', '--prune')
        rc, out = run([tool, '--hours=0'], cwd=full)
        check('one ref, unmeasurable: it is reported UNVERIFIED',
              'UNVERIFIED origin/lonely' in out, True)
        check('  ... and the verdict over it is', 'PARALLEL_SURFACE=CLEAR' in out, True)
        check('  ... exit', rc, 0)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def finding_3():
    print("\n5. FINDING 3 -- the skip of 'origin/HEAD' never matches, because")
    print("   git renders that ref's short name as 'origin'.")
    root, up, full = build_remote()
    try:
        sys.path.insert(0, str(TOOLS))
        import parallel_surface as ps
        here = os.getcwd()
        os.chdir(str(full))
        try:
            names = git(full, 'for-each-ref', '--format=%(refname:short)',
                        'refs/remotes/origin/HEAD').split()
            check("the ref exists and is short-named", names, ['origin'])
            refs = ps._branches('origin/main', 0)
            check("'origin' is scanned as if it were a branch", 'origin' in refs, True)
            check("'origin/HEAD' -- the name the skip set holds -- never appears",
                  'origin/HEAD' in refs, False)
            check("the skip itself works for origin/main", 'origin/main' in refs, False)
            rc, out = run([TOOLS / 'parallel_surface.py', '--hours=0'], cwd=full)
            check('so the denominator counts it: 2 refs become', 
                  'of 2 branch(es)' in out, True)
        finally:
            os.chdir(here)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def main() -> int:
    part_identity()
    part_arms()
    part_probes()
    finding_1()
    finding_2()
    finding_3()
    print('\nREVIEW_CERTIFICATE=%s (%d failed check(s))'
          % ('PASS' if not BAD else 'FAIL', len(BAD)))
    for b in BAD:
        print('  - %s' % b)
    print('\nSCOPE. Measured: the seven blobs, that each validator is green at')
    print('  those blobs, that twelve named guards each turn their validator')
    print('  red by a FAIL row, which two coverage probes locate, and the')
    print('  three findings with their controls. NOT measured: that the')
    print('  validators cover EVERY guard -- twelve were tried and twelve')
    print('  fired, which bounds nothing about a thirteenth; that any claim a')
    print('  record makes is TRUE, which is outside all three tools by their')
    print('  own scope notes; and nothing about any tool in this repository')
    print('  other than the seven named.')
    return 0 if not BAD else 1


if __name__ == '__main__':
    raise SystemExit(main())
