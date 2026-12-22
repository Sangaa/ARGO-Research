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
        pre = src.replace('            caches.append(root / rel)\n', '', 1)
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
