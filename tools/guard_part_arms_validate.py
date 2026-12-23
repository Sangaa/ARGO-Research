#!/usr/bin/env python3
"""Arms for guard_part_arms.py. Each arm pins one behaviour and says what it
predicts; the summary line is the verdict. Exit 0 only if every arm is as
predicted, so this file can fail.

A9 is the arm that matters most: it removes guard_part_arms.py's OWN baseline
check and requires A7 to stop being refused. A coverage tool whose own guards are
uncovered has no standing to report anybody else's.
"""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().parent / 'guard_part_arms.py'

SUBJECT = '''def ok(a, b):
    if a > 0 and b > 0:
        return True
    return False
'''
SUBJECT_NO_GUARD = '''def ok(a):
    if a > 0:
        return True
    return False
'''
SUBJECT_BROKEN = 'def ok(a, b:\n    return a\n'

VAL_BOTH = '''import sys
sys.path.insert(0, %r)
from subject import ok
bad = [c for c, want in (((1, 1), True), ((1, -1), False), ((-1, 1), False)) if ok(*c) is not want]
print('FAILED' if bad else 'OK', bad)
sys.exit(1 if bad else 0)
'''
VAL_ONE = '''import sys
sys.path.insert(0, %r)
from subject import ok
bad = [c for c, want in (((1, 1), True), ((1, -1), False)) if ok(*c) is not want]
print('FAILED' if bad else 'OK', bad)
sys.exit(1 if bad else 0)
'''
VAL_RED = '''import sys
print('this validator is red before anything is mutated')
sys.exit(1)
'''

# Same checks as VAL_ONE, with the source mtime pinned before the import.
# CPython validates a cached .pyc against the source's (mtime, size). Two mutants
# of one guard are often the SAME SIZE, so whether the stale .pyc is reused used
# to depend on which mtime SECOND each write landed in, and A10 below -- which
# requires the stale import to happen -- went red roughly once in five runs on
# main with nobody having touched the tool. HERMUZ measured that on Research #606
# (2026-12-22) and it cost #812 and #816 a red `tests` neither had caused.
# Pinning one fixed mtime makes the stale-import condition deterministic, so A10
# measures the purge and not the clock.
VAL_ONE_PIN = '''import sys, os
D = %r
os.utime(os.path.join(D, 'subject.py'), (1000000000, 1000000000))
sys.path.insert(0, D)
from subject import ok
bad = [c for c, want in (((1, 1), True), ((1, -1), False)) if ok(*c) is not want]
print('FAILED' if bad else 'OK', bad)
sys.exit(1 if bad else 0)
'''


SUBJECT_PRECEDENCE = '''def ok(a, b, c, d):
    return (a or b) and c and d
'''
# The validator below never exercises `c`: every case it checks is decided
# without it. MAAT's F1 -- the honest mutant `(a or b) and d` stays GREEN, so `c`
# must be reported UNCOVERED. The first version rejoined without parentheses,
# produced `a or b and d`, and read the validator's red at the changed PRECEDENCE
# as coverage of `c`.
VAL_PRECEDENCE = '''import sys
sys.path.insert(0, %r)
from subject import ok
cases = (((1, 0, 1, 1), True), ((0, 0, 1, 1), False), ((1, 0, 1, 0), False), ((0, 1, 1, 1), True))
bad = [c for c, want in cases if bool(ok(*c)) is not want]
print('FAILED' if bad else 'OK', bad)
sys.exit(1 if bad else 0)
'''
SUBJECT_DUPLICATE = '''def one(a, b):
    return a and b
def two(a, b):
    return a and b
def three(x, y):
    return x and y
'''
VAL_DUPLICATE = '''import sys
sys.path.insert(0, %r)
from subject import three
bad = [] if (three(1, 1) and not three(1, 0)) else ['three']
print('FAILED' if bad else 'OK', bad)
sys.exit(1 if bad else 0)
'''
# A part that genuinely cannot be measured. After the F2 repair the splice is by
# position, so almost nothing is unrewritable -- but a mutant can still make the
# SUITE HANG, which is the common real case (a removed bound, a lost break). This
# validator is fast at baseline and sleeps when the guard no longer mentions `c`,
# so dropping `c` times out and is SKIPPED while the other parts are measured.
SUBJECT_PINNED = '''def allow(user, token):
    return user is not None and token == "ok" and len(user) < 9
'''

# A validator that checks the subject's BYTES and nothing else. HERMUZ's Q1
# fixture (cycle 1053Z): on it every part read "covered" because the digest
# changes on any rewrite, so a red arm said nothing about the part removed.
VAL_PINNED = '''import hashlib, os, sys
D = %r
raw = open(os.path.join(D, 'subject.py'), 'rb').read()
PIN = "@@PIN@@"
sys.exit(0 if hashlib.sha256(raw).hexdigest() == PIN else 1)
'''

SUBJECT_HANG = '''def ok(a, b, c):
    return a and b and c
'''
VAL_HANG = '''import sys, os, time
D = %r
sys.path.insert(0, D)
line = [l for l in open(os.path.join(D, 'subject.py')).read().splitlines() if 'return' in l][0]
if 'c' not in line:
    time.sleep(30)
from subject import ok
bad = [k for k, want in (((1, 1, 1), True), ((0, 1, 1), False), ((1, 0, 1), False))
       if bool(ok(*k)) is not want]
print('FAILED' if bad else 'OK', bad)
sys.exit(1 if bad else 0)
'''
SUBJECT_SLOW = '''def ok(a, b):
    return a and b
'''
VAL_SLOW = '''import time, sys
time.sleep(30)
sys.exit(0)
'''


def write_case(d, subject_src, validator_src):
    (d / 'subject.py').write_text(subject_src)
    (d / 'validate.py').write_text(validator_src % str(d) if '%r' in validator_src else validator_src)
    return d / 'subject.py', d / 'validate.py'


def run_tool(tool, subject, validator, extra=()):
    cmd = [sys.executable, '-I', str(tool)]
    if subject is not None:
        cmd.append(str(subject))
    cmd += list(extra)
    if validator is not None:
        cmd += ['--validator', sys.executable, '-I', str(validator)]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    return p.returncode, p.stdout + p.stderr


def arms(tool):
    out = []

    def arm(name, predicate, rc, text):
        ok = predicate(rc, text)
        out.append((name, ok, rc, text))
        print('%-62s %s' % (name, 'as predicted' if ok else 'NOT AS PREDICTED'))
        if not ok:
            print('    exit %s | %s' % (rc, ' | '.join(text.strip().splitlines()[-3:])))
        sys.stdout.flush()

    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        s, v = write_case(d, SUBJECT, VAL_BOTH)
        arm('A1 validator covering both parts -> EVERY_PART_COVERED, 0',
            lambda rc, o: rc == 0 and 'EVERY_PART_COVERED' in o and 'over 2 part(s)' in o,
            *run_tool(tool, s, v))

    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        s, v = write_case(d, SUBJECT, VAL_ONE)
        arm('A2 validator covering one part -> UNCOVERED_PARTS, 1, part named',
            lambda rc, o: rc == 1 and 'UNCOVERED_PARTS' in o and '1 uncovered' in o
            and 'UNCOVERED' in o and 'a > 0' in o,
            *run_tool(tool, s, v))

    arm('A3 no subject -> 2 UNVERIFIED',
        lambda rc, o: rc == 2 and 'UNVERIFIED' in o and 'nobody named' in o,
        *run_tool(tool, None, None))

    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        s, _ = write_case(d, SUBJECT, VAL_BOTH)
        arm('A4 no --validator -> 2 UNVERIFIED',
            lambda rc, o: rc == 2 and 'UNVERIFIED' in o and 'can go red' in o,
            *run_tool(tool, s, None))

    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        (d / 'subject.py').write_text(SUBJECT_BROKEN)
        (d / 'validate.py').write_text(VAL_BOTH % str(d))
        arm('A5 subject does not parse -> 2 UNVERIFIED, named',
            lambda rc, o: rc == 2 and 'UNVERIFIED' in o and 'does not parse' in o,
            *run_tool(tool, d / 'subject.py', d / 'validate.py'))

    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        s, v = write_case(d, SUBJECT_NO_GUARD, VAL_BOTH)
        arm('A6 no and/or guard -> 2, never PASS over zero parts',
            lambda rc, o: rc == 2 and 'UNVERIFIED' in o and 'zero parts' in o,
            *run_tool(tool, s, v))

    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        s, v = write_case(d, SUBJECT, VAL_RED)
        arm('A7 validator red at baseline -> 2, not a coverage verdict',
            lambda rc, o: rc == 2 and 'UNVERIFIED' in o and 'already failing' in o,
            *run_tool(tool, s, v))

    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        s, v = write_case(d, SUBJECT, VAL_BOTH)
        subprocess.run(['git', 'init', '-q', str(d)], capture_output=True)
        subprocess.run(['git', '-C', str(d), 'add', '-A'], capture_output=True)
        subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t',
                        'commit', '-qm', 'base'], capture_output=True)
        s.write_text(SUBJECT + '# locally modified\n')
        arm('A8 subject already modified in its checkout -> 2, refuses to rewrite',
            lambda rc, o: rc == 2 and 'UNVERIFIED' in o and 'already modified' in o,
            *run_tool(tool, s, v, extra=['--cwd', str(d)]))

    # A9: the tool's own baseline guard, removed. A7 must stop being refused.
    src = tool.read_text()
    anchor = '    if base_rc != 0:'
    if src.count(anchor) != 1:
        arm('A9 mutant without the baseline check reopens A7 (load-bearing)',
            lambda rc, o: False, 0, 'anchor %r not unique in the tool' % anchor)
    else:
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            mutant = d / 'guard_part_arms_mutant.py'
            mutant.write_text(src.replace(anchor, '    if False:', 1))
            assert hashlib.sha256(mutant.read_bytes()).hexdigest() != \
                hashlib.sha256(tool.read_bytes()).hexdigest(), 'A9 mutation inert'
            s, v = write_case(d, SUBJECT, VAL_RED)
            arm('A9 mutant without the baseline check reopens A7 (load-bearing)',
                lambda rc, o: rc != 2 or 'already failing' not in o,
                *run_tool(mutant, s, v))

    # A10: the bytecode purge, removed. A2 must start MISREPORTING a covered part
    # as uncovered -- the false finding the purge exists to prevent.
    src = tool.read_text()
    anchor = '        purge_bytecode()\n'
    if src.count(anchor) != 1:
        arm('A10 mutant without the bytecode purge misreports A2 (load-bearing)',
            lambda rc, o: False, 0, 'anchor %r not unique in the tool' % anchor)
    else:
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            mutant = d / 'guard_part_arms_mutant_nopurge.py'
            mutant.write_text(src.replace(anchor, '', 1))
            assert hashlib.sha256(mutant.read_bytes()).hexdigest() != \
                hashlib.sha256(tool.read_bytes()).hexdigest(), 'A10 mutation inert'
            s2, v2 = write_case(d, SUBJECT, VAL_ONE_PIN)
            arm('A10 mutant without the bytecode purge misreports A2 (load-bearing)',
                lambda rc, o: rc == 1 and '; 2 uncovered,' in o,
                *run_tool(mutant, s2, v2))

        # A10b is A10's control, and it is what keeps A10 honest: the SAME pinned
        # fixture against the real tool, where the purge must hold the stale
        # import off and exactly one part reads uncovered. Without it, a fixture
        # that stopped reaching the tool at all would still satisfy A10.
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            s2, v2 = write_case(d, SUBJECT, VAL_ONE_PIN)
            arm('A10b same pinned fixture, real tool -> purge holds, 1 uncovered',
                lambda rc, o: rc == 1 and '; 1 uncovered,' in o and 'a > 0' in o,
                *run_tool(tool, s2, v2))

        # A10c is HORUS's P4 of #817 (comment 7969031116), kept by name. The same
        # pinned fixture and the real tool, with the validator given a CACHE
        # PREFIX -- the only shape that reaches past the sibling `__pycache__`
        # the purge used to clear alone. Reproduced on the parent commit before
        # his finding was accepted: exit 1 and `2 uncovered` where 1 is right,
        # a false verdict against a sound author. `-I` is what makes it bite:
        # this tool sets PYTHONDONTWRITEBYTECODE=1 and an isolated validator
        # discards it, so the cache is written after all, and written where the
        # purge was not looking. Not run through `run_tool`, which fixes the
        # validator's own argv.
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            s2, v2 = write_case(d, SUBJECT, VAL_ONE_PIN)
            pc = d / 'pycache_prefix'
            pc.mkdir()
            cmd = [sys.executable, '-I', str(tool), str(s2), '--validator',
                   sys.executable, '-I', '-X', 'pycache_prefix=%s' % pc, str(v2)]
            pr = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
            arm('A10c HORUS #817 P4: a validator with a cache prefix, 1 uncovered',
                lambda rc, o: rc == 1 and '; 1 uncovered,' in o and 'a > 0' in o,
                pr.returncode, pr.stdout + pr.stderr)

        # And the prefix half of the purge has to be what does it: the same arm
        # against a mutant whose purge clears the sibling cache only, which is
        # the tool as it stood on the parent commit. The mutation is located by
        # the list the purge iterates, so a mutant that still cleared both would
        # not satisfy this arm by accident, and the digest is compared so an
        # inert edit cannot pass for a weakening -- an inert mutation reported as
        # a gap is an error this house has published before.
        pre = src.replace(
            '            caches.append((root / rel).resolve())\n', '', 1)
        if pre == src:
            arm('A10d mutant whose purge ignores the cache prefix reopens A10c',
                lambda rc, o: False, 0,
                'anchor for the prefix half of the purge not found')
        else:
            with tempfile.TemporaryDirectory() as t:
                d = Path(t)
                mutant = d / 'guard_part_arms_mutant_noprefix.py'
                mutant.write_text(pre)
                assert hashlib.sha256(mutant.read_bytes()).hexdigest() != \
                    hashlib.sha256(tool.read_bytes()).hexdigest(), 'A10d inert'
                s2, v2 = write_case(d, SUBJECT, VAL_ONE_PIN)
                pc = d / 'pycache_prefix'
                pc.mkdir()
                cmd = [sys.executable, '-I', str(mutant), str(s2), '--validator',
                       sys.executable, '-I', '-X', 'pycache_prefix=%s' % pc,
                       str(v2)]
                pr = subprocess.run(cmd, capture_output=True, text=True,
                                    timeout=900)
                arm('A10d mutant whose purge ignores the cache prefix reopens A10c',
                    lambda rc, o: rc == 1 and '; 2 uncovered,' in o,
                    pr.returncode, pr.stdout + pr.stderr)

    # A10e/A10f: the Codex reviewer's finding on #824, kept by name. With
    # `-X pycache_prefix=/` the mirrored cache directory resolves to the SOURCE
    # DIRECTORY itself, and the glob `<stem>.*` -- every file sharing the stem --
    # matched and DELETED `subject.py`. Reproduced on the parent commit before
    # the finding was accepted: the file was gone, the baseline could not import
    # it, and the tool answered UNVERIFIED over a source file it had destroyed.
    #
    # THE THREE PROTECTIONS ARE DELIBERATELY REDUNDANT, and this arm says so
    # rather than pretending each is load-bearing: a mirror that is not a
    # parallel tree is dropped, the glob names bytecode suffixes only, and the
    # subject's own path is skipped. Any ONE of them stops this deletion, so a
    # single-part mutant leaves the subject alive and would read as a gap that
    # is not there -- the case HERMUZ's card
    # surviving-mutant-may-mark-a-redundant-guard-not-a-weak-test-20261218 names.
    # Redundancy is the right shape for an irreversible action, so the pair is
    # killed together instead: A10f restores the PARENT COMMIT's purge body
    # verbatim and requires the subject to die. The two blocks are compared
    # against the live tool, so neither can drift without this arm failing.
    PURGE_NOW = "        src = subject.resolve()\n        caches = [src.parent / '__pycache__']\n        prefix = cache_prefix()\n        if prefix:\n            root = Path(prefix)\n            if not root.is_absolute():\n                root = Path(args.cwd or '.').resolve() / root\n            # <prefix>/<the source directory with its anchor stripped>/\n            rel = Path(*src.parent.parts[1:]) if src.parent.parts[1:] \\\n                else Path()\n            # A prefix of `/` makes the mirror the SOURCE DIRECTORY itself, and\n            # the Codex reviewer measured BOTH halves of that, one PR apart.\n            #\n            # On #824, before the suffix list below existed, the glob was\n            # `<stem>.*` and it matched `subject.py` and DELETED it: the baseline\n            # then failed to import it and the tool answered UNVERIFIED over a\n            # source file it had destroyed. The first repair DROPPED a mirror\n            # that resolves to the source's own directory, on the reasoning that\n            # a cache location which is not a parallel tree is not a cache\n            # location.\n            #\n            # On #825 he measured what THAT cost, and it was reproduced before it\n            # was accepted: with the prefix at `/` CPython really does write the\n            # bytecode beside the source, so dropping the location excluded the\n            # only place the cache exists. The same pinned fixture gave\n            # `1 uncovered` under an ordinary prefix and `2 uncovered` under `/`\n            # -- a COVERED part read uncovered, which is the stale import\n            # HORUS's #817 fix exists to close, back again by another door.\n            #\n            # So the location is kept, and the deletion is made safe by naming\n            # what it removes rather than by guessing which directories are\n            # disposable: bytecode suffixes only, and never the subject itself.\n            # Those two are below and they are what makes this line sound.\n            caches.append((root / rel).resolve())\n        # Only bytecode, and never the subject. The glob used to be `<stem>.*`,\n        # which is every file sharing the subject's stem -- the source itself,\n        # a `.json` fixture beside it, a `.md` note. Deleting a file this tool\n        # was asked to MEASURE is worse than any wrong verdict it could print,\n        # and it is the reason this loop names what it removes instead of\n        # trusting the directory it is pointed at.\n        for cache in caches:\n            if not cache.is_dir():\n                continue\n            for f in list(cache.glob(subject.stem + '.pyc')) + \\\n                    list(cache.glob(subject.stem + '.*.pyc')) + \\\n                    list(cache.glob(subject.stem + '.pyo')) + \\\n                    list(cache.glob(subject.stem + '.*.pyo')):\n                if f.resolve() == src:\n                    continue\n                try:\n                    f.unlink()\n                except OSError:\n                    pass\n"
    PURGE_PARENT = "        src = subject.resolve()\n        caches = [src.parent / '__pycache__']\n        prefix = cache_prefix()\n        if prefix:\n            root = Path(prefix)\n            if not root.is_absolute():\n                root = Path(args.cwd or '.').resolve() / root\n            # <prefix>/<the source directory with its anchor stripped>/\n            rel = Path(*src.parent.parts[1:]) if src.parent.parts[1:] \\\n                else Path()\n            caches.append(root / rel)\n        for cache in caches:\n            if cache.is_dir():\n                for f in cache.glob(subject.stem + '.*'):\n                    try:\n                        f.unlink()\n                    except OSError:\n                        pass\n"
    for name, make_mutant, must_survive in (
            ('A10e real tool: a cache prefix of / leaves the subject on disk',
             False, True),
            ("A10f the parent commit's purge body deletes the subject (load-bearing)",
             True, False)):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            s2, v2 = write_case(d, SUBJECT, VAL_ONE_PIN)
            run_on = tool
            if make_mutant:
                body = tool.read_text()
                if body.count(PURGE_NOW) != 1 or PURGE_PARENT in body:
                    arm(name, lambda rc, o: False, 0,
                        "the purge body is not the one this arm was written "
                        "against; re-derive both blocks before trusting A10e")
                    continue
                run_on = d / 'guard_part_arms_mutant_parent_purge.py'
                run_on.write_text(body.replace(PURGE_NOW, PURGE_PARENT, 1))
                assert hashlib.sha256(run_on.read_bytes()).hexdigest() != \
                    hashlib.sha256(tool.read_bytes()).hexdigest(), 'A10f inert'
            pr = subprocess.run(
                [sys.executable, '-I', str(run_on), str(s2), '--validator',
                 sys.executable, '-I', '-X', 'pycache_prefix=/', str(v2)],
                capture_output=True, text=True, timeout=900)
            alive = s2.exists()
            # Under a prefix of `/` the bytecode really is written beside the
            # source, so the VERDICT matters here as much as the file surviving:
            # the Codex reviewer measured on #825 that dropping this location to
            # protect the file brought the stale import back, `2 uncovered` where
            # 1 is right. The real tool must answer correctly AND leave the
            # subject on disk; the mutant must delete it.
            want_one = not make_mutant
            one = '; 1 uncovered,' in pr.stdout
            arm(name,
                lambda rc, o, a=alive, w=must_survive, c=want_one, k=one:
                    a is w and ((k and rc == 1) if c else True),
                pr.returncode,
                'subject.py exists=%s (required %s)%s | %s'
                % (alive, must_survive,
                   (', 1 uncovered=%s' % one) if want_one else '',
                    ' | '.join(pr.stdout.strip().splitlines()[-1:])))

    # A10g: the same mutant as A10d -- the mirrored location never appended --
    # measured under a prefix of `/` rather than an ordinary one, because that is
    # where the Codex reviewer's #825 row lives and A10d's prefix does not reach
    # it. Without the location the cache written beside the source is never
    # cleared and a covered part reads uncovered again.
    if pre != src:
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            mutant = d / 'guard_part_arms_mutant_nomirror_root.py'
            mutant.write_text(pre)
            s2, v2 = write_case(d, SUBJECT, VAL_ONE_PIN)
            pr = subprocess.run(
                [sys.executable, '-I', str(mutant), str(s2), '--validator',
                 sys.executable, '-I', '-X', 'pycache_prefix=/', str(v2)],
                capture_output=True, text=True, timeout=900)
            arm('A10g the same mutant under a prefix of / reopens the stale import',
                lambda rc, o: rc == 1 and '; 2 uncovered,' in o,
                pr.returncode, pr.stdout + pr.stderr)

    # A11: MAAT F1. Precedence must be preserved, so an untested part reads
    # UNCOVERED instead of covered.
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        s3, v3 = write_case(d, SUBJECT_PRECEDENCE, VAL_PRECEDENCE)
        arm('A11 MAAT F1: precedence kept, untested `c` reported UNCOVERED',
            lambda rc, o: rc == 1 and 'subject.py:2 c' in o
            and any(l.startswith('UNCOVERED') and l.rstrip().endswith(' c')
                    for l in o.splitlines())
            and '1 uncovered' in o and '0 skipped' in o,
            *run_tool(tool, s3, v3))

    # A12: MAAT F2. A guard whose source text occurs twice is MEASURED, by
    # position, not skipped.
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        s4, v4 = write_case(d, SUBJECT_DUPLICATE, VAL_DUPLICATE)
        arm('A12 MAAT F2: duplicate guard text measured, not skipped',
            lambda rc, o: 'over 6 part(s)' in o and '0 skipped' in o
            and 'EVERY_PART_COVERED' not in o,
            *run_tool(tool, s4, v4))

    # A13: MAAT F2, second half. If anything IS skipped, the run may not pass.
    # Forced by giving the tool a subject it cannot splice: a guard built by the
    # fixture to contain `await`, which does not parse standalone in eval mode.
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        s5, v5 = write_case(d, SUBJECT_HANG, VAL_HANG)
        arm('A13 MAAT F2: a skipped part never reads as a pass',
            lambda rc, o: rc == 2 and 'RESULT=UNVERIFIED' in o and '1 skipped' in o
            and 'EVERY_PART_COVERED' not in o and 'could not be measured' in o,
            *run_tool(tool, s5, v5, extra=['--timeout', '3']))

    # A14: a validator that never finishes did not answer (MAAT flagged this as
    # untested; it used to leave a traceback).
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        s6, v6 = write_case(d, SUBJECT_SLOW, VAL_SLOW)
        arm('A14 validator timeout -> 2 UNVERIFIED, not a traceback',
            lambda rc, o: rc == 2 and 'UNVERIFIED' in o and 'did not finish' in o
            and 'Traceback' not in o,
            *run_tool(tool, s6, v6, extra=['--timeout', '2']))

    # A15: --only-line restricts the run (HORUS's ask on #588).
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        s7, v7 = write_case(d, SUBJECT_DUPLICATE, VAL_DUPLICATE)
        arm('A15 --only-line restricts to one guard',
            lambda rc, o: 'of 1 guard(s)' in o and 'over 2 part(s)' in o,
            *run_tool(tool, s7, v7, extra=['--only-line', '6']))

    # A16: the F1 repair, removed. A11 must go back to the false pass.
    src = tool.read_text()
    anchor16 = "        if ast.unparse(got) != ast.unparse(intended):\n            return None\n"
    if src.count(anchor16) != 1:
        arm('A16 mutant without the F1 structural check reopens A11 (load-bearing)',
            lambda rc, o: False, 0, 'anchor not unique in the tool')
    else:
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            mutant = d / 'gpa_mutant_f1.py'
            mutant.write_text(src.replace(anchor16, '', 1).replace(
                "    text = op.join('(%s)' % seg for seg in segs)",
                "    text = op.join(segs)", 1))
            s8, v8 = write_case(d, SUBJECT_PRECEDENCE, VAL_PRECEDENCE)
            arm('A16 mutant without the F1 repair reopens A11 (load-bearing)',
                lambda rc, o: rc == 0 and 'EVERY_PART_COVERED' in o
                and 'UNCOVERED' not in o,
                *run_tool(mutant, s8, v8))

    # A17: the F2 verdict rule, removed. A skipped part passes again.
    anchor17 = """    elif skipped:
        verdict, rc_out = 'UNVERIFIED', 2
"""
    if src.count(anchor17) != 1:
        arm('A17 mutant without the F2 verdict rule lets a skipped part pass (load-bearing)',
            lambda rc, o: False, 0, 'anchor not unique in the tool')
    else:
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            mutant = d / 'gpa_mutant_f2.py'
            mutant.write_text(src.replace(anchor17, '', 1))
            s9, v9 = write_case(d, SUBJECT_HANG, VAL_HANG)
            arm('A17 mutant without the F2 verdict rule lets a skipped part pass (load-bearing)',
                lambda rc, o: 'EVERY_PART_COVERED' in o and '1 skipped' in o,
                *run_tool(mutant, s9, v9, extra=['--timeout', '3']))

    # A18: HERMUZ's Q1 (cycle 1053Z). A validator that pins the subject's bytes
    # used to give EVERY_PART_COVERED exit 0 over parts no test exercises -- a
    # false pass in the dangerous direction. The neutral-rewrite gate he proposed
    # must turn that into UNVERIFIED, and must say why.
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        s10, v10 = write_case(d, SUBJECT_PINNED, VAL_PINNED)
        pin = hashlib.sha256(s10.read_bytes()).hexdigest()
        v10.write_text(v10.read_text().replace('@@PIN@@', pin))
        arm('A18 a byte-pinning validator is UNVERIFIED, not EVERY_PART_COVERED',
            lambda rc, o: rc == 2 and 'UNVERIFIED' in o
            and 'meaning-preserving rewrite' in o
            and 'EVERY_PART_COVERED' not in o,
            *run_tool(tool, s10, v10))

    return out


def main():
    results = arms(TOOL)
    good = sum(1 for _, ok, _, _ in results if ok)
    print('ARMS %s %d/%d' % ('PASS' if good == len(results) else 'FAIL', good, len(results)))
    if not results:
        print('RESULT=UNVERIFIED: no arm ran.')
        return 2
    return 0 if good == len(results) else 1


if __name__ == '__main__':
    sys.exit(main())
