#!/usr/bin/env python3
"""Validate handler_fallthrough.py: does it separate the defect from its look-alikes?

    python3 -I -B handler_fallthrough_validate.py [path/to/handler_fallthrough.py]
        exit 0  every fixture landed in its declared class, and a detector forced
                to a constant verdict was caught
        exit 1  at least one did not
        exit 2  UNVERIFIED -- the detector is absent, will not parse, or produced
                no classification at all

SCOPE. This bounds ONE thing: that the detector's three flag classes separate
eleven fixtures whose correct verdict is known by construction, and that a
detector which answers the same thing for every input fails this file. It does
NOT bound the detector over real code, and it is NOT cover for the two findings
the sweep reported -- those were each read at source, and this file does not
re-derive them.

A gate step that cannot go red is the defect this repository writes tools to
find, so the last arm forces the detector to a constant verdict in BOTH
directions and asserts that this file goes red for each.
"""
import os
import subprocess
import sys
import tempfile

FAILS = []

# (filename, source, expected verdict) -- 'F1' / 'F2' / 'F3' / 'U?' / None.
# None means: the detector must say nothing at all about this file.
FIXTURES = [
    ('f1_unbound.py', '''
import ast
def go(p):
    try:
        tree = ast.parse(open(p).read())
    except SyntaxError:
        print('nope')
    print(len(tree.body))
''', 'F1'),
    ('f1_helper_returns.py', '''
import ast
def note(msg):
    return msg
def go(p):
    try:
        tree = ast.parse(open(p).read())
    except SyntaxError:
        note('bad')
    print(len(tree.body))
''', 'F1'),
    ('f2_stale.py', '''
import ast
def go(p):
    tree = ast.parse('x = 1')
    try:
        tree = ast.parse(open(p).read())
    except SyntaxError:
        print('nope')
    print(len(tree.body))
''', 'F2'),
    ('f3_loop_carried.py', '''
import ast
def go(paths):
    for p in paths:
        try:
            tree = ast.parse(open(p).read())
        except SyntaxError:
            print('nope')
        if tree is not None:
            print(len(tree.body))
''', 'F3'),
    ('f3_for_tail.py', '''
import ast, re
PAT = re.compile('x')
def go(paths):
    hits = []
    for p in paths:
        text = open(p).read()
        try:
            tree = ast.parse(text)
        except SyntaxError as e:
            hits.append((p, str(e)))
            for lit in sorted(set(PAT.findall(text))):
                hits.append((p, lit))
        if tree is not None:
            hits.append((p, len(tree.body)))
    return hits
''', 'F3'),
    ('undecided_opaque_call.py', '''
import ast, logging
def go(paths):
    for p in paths:
        try:
            tree = ast.parse(open(p).read())
        except SyntaxError:
            logging.warning('bad %s', p)
        print(len(tree.body))
''', 'U?'),
    ('safe_continue.py', '''
import ast
def go(paths):
    for p in paths:
        try:
            tree = ast.parse(open(p).read())
        except SyntaxError:
            print('nope')
            continue
        print(len(tree.body))
''', None),
    ('safe_binds_none.py', '''
import ast
def go(paths):
    for p in paths:
        try:
            tree = ast.parse(open(p).read())
        except SyntaxError:
            tree = None
        if tree is not None:
            print(len(tree.body))
''', None),
    ('safe_helper_exits.py', '''
import ast, sys
def unverified(reason):
    print(reason)
    sys.exit(2)
def go(paths):
    for p in paths:
        try:
            tree = ast.parse(open(p).read())
        except SyntaxError:
            unverified('would not parse: %s' % p)
        print(len(tree.body))
''', None),
    ('safe_else_clause.py', '''
import ast
def go(p):
    try:
        tree = ast.parse(open(p).read())
    except SyntaxError:
        print('nope')
    else:
        print(len(tree.body))
''', None),
    ('safe_rebound_target.py', '''
import ast
from itertools import product
def go(p):
    try:
        d = ast.parse(open(p).read())
    except SyntaxError:
        print('absent; NOT AVAILABLE, not passed')
    print()
    for a, b, c, d in product(range(3), repeat=4):
        print(a + b + c + d)
''', None),
]

DEFECTIVE = {n for n, _, v in FIXTURES if v in ('F1', 'F2', 'F3')}
CLEAN = {n for n, _, v in FIXTURES if v is None}


def say(ok, label, detail=''):
    print(('  PASS  ' if ok else '  FAIL  ') + label + (('   [%s]' % detail) if detail else ''))
    if not ok:
        FAILS.append(label)
    return ok


def unverified(reason):
    print('\n  %s' % reason)
    print('HANDLER_FALLTHROUGH_VALIDATE=UNVERIFIED')
    print('SCOPE: no separation was measured. A validator over a detector that '
          'was not run is not a validator.')
    sys.exit(2)


def write_corpus(root):
    for name, src, _ in FIXTURES:
        with open(os.path.join(root, name), 'w', encoding='utf-8') as fh:
            fh.write(src.lstrip('\n'))


def classify(detector, root):
    """{filename: verdict} as the detector reports it, plus its exit code."""
    out = subprocess.run([sys.executable, '-I', '-B', detector, root],
                         capture_output=True, text=True)
    seen = {}
    for line in out.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0] in ('F1', 'F2', 'F3', 'U?'):
            where = parts[1].split(':')[0]
            seen[os.path.basename(where)] = parts[0]
    return seen, out.returncode, out.stdout


def main(argv):
    detector = argv[1] if len(argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(argv[0])), 'handler_fallthrough.py')
    if not os.path.isfile(detector):
        unverified('detector absent at %s' % detector)
    with open(detector, encoding='utf-8') as fh:
        detector_src = fh.read()
    try:
        compile(detector_src, detector, 'exec')
    except SyntaxError as exc:
        unverified('detector will not parse: %s at line %s' % (exc.msg, exc.lineno))

    print('== 1. every fixture lands in the class it was built for ==')
    with tempfile.TemporaryDirectory() as root:
        write_corpus(root)
        seen, rc, stdout = classify(detector, root)
        if not seen:
            unverified('the detector classified nothing over %d fixtures; stdout was:\n%s'
                       % (len(FIXTURES), stdout))
        for name, _, expected in FIXTURES:
            got = seen.get(name)
            say(got == expected, 'fixture %s' % name,
                'expected %s, got %s' % (expected or 'silence', got or 'silence'))
        say(rc == 1, 'a corpus containing real instances exits 1', 'exit %d' % rc)

    print('\n== 2. the separation is non-trivial in both directions ==')
    flagged = {n for n, v in seen.items() if v in ('F1', 'F2', 'F3')}
    quiet = {n for n, _, v in FIXTURES if v is None} - set(seen)
    say(flagged == DEFECTIVE, 'every defective fixture flagged, and only those',
        '%d of %d' % (len(flagged & DEFECTIVE), len(DEFECTIVE)))
    say(quiet == CLEAN, 'every look-alike left silent',
        '%d of %d' % (len(quiet), len(CLEAN)))
    say(bool(flagged) and bool(quiet),
        'both sides of the partition are non-empty, so it discriminates')

    print('\n== 3. refusals: a verdict needs something to have been read ==')
    with tempfile.TemporaryDirectory() as empty:
        r = subprocess.run([sys.executable, '-I', '-B', detector, empty],
                           capture_output=True, text=True)
        say(r.returncode == 2 and 'UNVERIFIED' in r.stdout,
            'a root with no Python file is UNVERIFIED, not CLEAN', 'exit %d' % r.returncode)
    r = subprocess.run([sys.executable, '-I', '-B', detector],
                       capture_output=True, text=True)
    say(r.returncode == 2 and 'UNVERIFIED' in r.stdout,
        'no argument at all is UNVERIFIED, not a crash', 'exit %d' % r.returncode)
    r = subprocess.run([sys.executable, '-I', '-B', detector,
                        os.path.join(tempfile.gettempdir(), 'no-such-root-%d' % os.getpid())],
                       capture_output=True, text=True)
    say(r.returncode == 2 and 'does not exist' in r.stdout,
        'a named root that does not exist is UNVERIFIED and is named',
        'exit %d' % r.returncode)
    with tempfile.TemporaryDirectory() as bad:
        with open(os.path.join(bad, 'ok.py'), 'w', encoding='utf-8') as fh:
            fh.write('x = 1\n')
        with open(os.path.join(bad, 'broken.py'), 'w', encoding='utf-8') as fh:
            fh.write('def (:\n')
        r = subprocess.run([sys.executable, '-I', '-B', detector, bad],
                           capture_output=True, text=True)
        say(r.returncode == 2 and 'would not parse' in r.stdout,
            'a file that will not parse is UNVERIFIED, never CLEAN -- the rule '
            'this detector exists to enforce, applied to itself',
            'exit %d' % r.returncode)

    print('\n== 4. must fail: a detector forced to a constant verdict is caught ==')
    constants = [
        ('flags everything', "    return out, undecided",
         "    return [(1, 'F1', 'constant')], []"),
        ('flags nothing', "    return out, undecided", "    return [], []"),
    ]
    caught = 0
    for label, old, new in constants:
        if old not in detector_src:
            say(False, 'mutation site for "%s" is present in the detector' % label,
                'anchor not found: the mutation would have been inert')
            continue
        with tempfile.TemporaryDirectory() as mroot:
            mutant = os.path.join(mroot, 'mutant_detector.py')
            with open(mutant, 'w', encoding='utf-8') as fh:
                fh.write(detector_src.replace(old, new, 1))
            corpus = os.path.join(mroot, 'corpus')
            os.mkdir(corpus)
            write_corpus(corpus)
            mseen, _, _ = classify(mutant, corpus)
            mflagged = {n for n, v in mseen.items() if v in ('F1', 'F2', 'F3')}
            would_pass = (mflagged == DEFECTIVE)
            if say(not would_pass,
                   'a detector that %s fails arm 1 of this file' % label,
                   '%d flagged, %d expected' % (len(mflagged), len(DEFECTIVE))):
                caught += 1

    print('\nHANDLER_FALLTHROUGH_VALIDATE=' + ('FAIL' if FAILS else 'PASS'))
    print('  fixtures %d; defective %d; look-alikes %d; constant-verdict mutants caught %d of %d'
          % (len(FIXTURES), len(DEFECTIVE), len(CLEAN), caught, len(constants)))
    if FAILS:
        for f in FAILS:
            print('  FAILED: %s' % f)
        return 1
    print('SCOPE: this bounds the separation of eleven constructed fixtures and '
          'the detector\'s four refusal paths. It does not vouch for any count '
          'taken over real code; each such flag must still be read at source.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
