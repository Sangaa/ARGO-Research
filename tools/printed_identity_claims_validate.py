#!/usr/bin/env python3
"""Make `printed_identity_claims.py` prove it can fail, on known ground truth.

One fixture class here exists because the detector was wrong before it existed:
`provenance_only.py` prints an identity and resolves nothing outside itself, and
the first version of the detector called that a defect. Six of the nine hits it
reported over this repository were of that shape. The fixture is the arm that
keeps the repair honest.

A detector that reports a clean population is worth exactly what its ability to
report a dirty one is worth. This validator builds files whose correct label is
known by construction -- including the three shapes a naive grep-and-print
detector gets wrong (an f-string, a concatenation, a token that only ever sits
in a docstring) -- and fails if any label, or the overall exit status, differs
from what the construction requires.

It also asserts the UNVERIFIED paths, because the whole point of this family of
tools is that silence about unread input is not a pass: no root, a root that
contributed nothing, and a file that will not parse must each be exit 2 and
must NOT be reported as clean.

    python3 -I tools/printed_identity_claims_validate.py

Exit 0 every expectation held, 1 otherwise.
"""
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SUBJECT = HERE / 'printed_identity_claims.py'
ID = 'a1b2c3d4e5f60718293a4b5c6d7e8f90a1b2c3d4'
ID2 = '0123456789abcdef0123456789abcdef01234567'

FIXTURES = {
    # label expected                     source
    'plain_print.py': (
        'PRINTED_UNCHECKED',
        "open('subject.py').read()\n"
        "print('MEASURED at head %s, by reading the tree')\n" % ID),
    'fstring_print.py': (
        'PRINTED_UNCHECKED',
        "import subprocess\n"
        "h = 'x'\nprint(f'MEASURED at head {h} %s')\n" % ID),
    'concat_print.py': (
        'PRINTED_UNCHECKED',
        "import subprocess\n"
        "print('MEASURED at head ' + '%s' + ', by')\n" % ID),
    'format_print.py': (
        'PRINTED_UNCHECKED',
        "import subprocess\n"
        "print('MEASURED at %%s head %s' %% 'x')\n" % ID),
    'stdout_write.py': (
        'PRINTED_UNCHECKED',
        "import sys, subprocess\nsys.stdout.write('head %s\\n')\n" % ID),
    # The class the first version of the detector did not have: an identity
    # printed by a run that resolves nothing outside itself. It cannot be wrong
    # about what the run read, because the run read nothing.
    'provenance_only.py': (
        'PRINTED_PROVENANCE_ONLY',
        "from fractions import Fraction\n"
        "print('derived from blob %s')\n"
        "print(Fraction(1, 3))\n" % ID),
    'provenance_only_argv.py': (
        'PRINTED_PROVENANCE_ONLY',
        "import sys\n"
        "n = int(sys.argv[1]) if len(sys.argv) > 1 else 3\n"
        "print('derived from blob %s', n)\n" % ID),
    'docstring_only.py': (
        'DOCUMENTED_UNCHECKED',
        '"""Taken at %s."""\nprint("no identity here")\n' % ID),
    'comment_only.py': (
        'DOCUMENTED_UNCHECKED',
        "# pinned at %s\nprint('nothing')\n" % ID),
    'printed_with_digest.py': (
        'PRINTED_WITH_DIGEST',
        "import hashlib\n"
        "d = hashlib.sha1(b'x').hexdigest()\n"
        "assert d == '%s'\n"
        "print('head %s verified')\n" % (ID2, ID)),
    'documented_with_digest.py': (
        'DOCUMENTED_WITH_DIGEST',
        "# pinned at %s\nimport hashlib\nprint(hashlib.sha1(b'y').hexdigest())\n" % ID),
    'no_identity.py': (
        'NO_ID',
        "print('a verdict with nothing pinned to it')\n"),
    'short_hex_is_not_an_id.py': (
        'NO_ID',
        "print('abc123 and deadbeef are not 40 hex')\n"),
    'uppercase_is_not_matched.py': (
        'NO_ID',
        "print('%s')\n" % ID.upper()),
}

FAILURES = []


def run(args, cwd=None):
    return subprocess.run([sys.executable, '-I', str(SUBJECT), *args],
                          capture_output=True, text=True, timeout=120, cwd=cwd)


def expect(condition, message):
    if not condition:
        FAILURES.append(message)
    print('%-5s %s' % ('ok' if condition else 'FAIL', message))


def main():
    if not SUBJECT.exists():
        print('UNVERIFIED: subject %s is absent, so nothing was validated.' % SUBJECT)
        return 2

    tmp = pathlib.Path(tempfile.mkdtemp())
    corpus = tmp / 'corpus'
    corpus.mkdir()
    for name, (_, src) in FIXTURES.items():
        (corpus / name).write_text(src, encoding='utf-8')

    print('== labels over %d constructed files ==' % len(FIXTURES))
    r = run([str(corpus)])
    for name, (want, _) in sorted(FIXTURES.items()):
        line = [l for l in r.stdout.splitlines() if l.endswith(name)
                or ('/%s ' % name) in l or l.rstrip().endswith(name)]
        hit = [l for l in r.stdout.splitlines() if name in l]
        got = hit[0].split()[0] if hit else '<no line>'
        expect(got == want, '%-28s expected %-24s got %s' % (name, want, got))

    expect(r.returncode == 1,
           'a corpus containing a printed unchecked identity exits 1 (got %d)'
           % r.returncode)
    expect('RESULT=DEFECT' in r.stdout, 'that corpus reports RESULT=DEFECT')

    print()
    print('== a corpus with no printed unchecked identity is clean ==')
    clean = tmp / 'clean'
    clean.mkdir()
    for name in ('no_identity.py', 'docstring_only.py', 'printed_with_digest.py',
                 'provenance_only.py'):
        (clean / name).write_text(FIXTURES[name][1], encoding='utf-8')
    r2 = run([str(clean)])
    expect(r2.returncode == 0, 'a clean corpus exits 0 (got %d)' % r2.returncode)
    expect('RESULT=CLEAN' in r2.stdout, 'a clean corpus reports RESULT=CLEAN')

    print()
    print('== nothing read is never a pass ==')
    r3 = run([])
    expect(r3.returncode == 2, 'no root at all exits 2 (got %d)' % r3.returncode)

    empty = tmp / 'empty'
    empty.mkdir()
    r4 = run([str(empty)])
    expect(r4.returncode == 2,
           'a root contributing no .py file exits 2 (got %d)' % r4.returncode)
    expect('contributed no .py file' in r4.stdout,
           'and says which root contributed nothing')
    expect('RESULT=CLEAN' not in r4.stdout,
           'an empty root is NOT reported clean')

    r5 = run([str(tmp / 'absent-root')])
    expect(r5.returncode == 2,
           'a root that does not exist exits 2 (got %d)' % r5.returncode)

    broken = tmp / 'broken'
    broken.mkdir()
    (broken / 'ok.py').write_text(FIXTURES['no_identity.py'][1], encoding='utf-8')
    (broken / 'unparseable.py').write_text('def (:\n', encoding='utf-8')
    r6 = run([str(broken)])
    expect(r6.returncode == 2,
           'a file that will not parse exits 2 (got %d)' % r6.returncode)
    expect('will not parse' in r6.stdout, 'and names the file that will not parse')
    expect('RESULT=CLEAN' not in r6.stdout,
           'a population with an unparsed member is NOT reported clean')

    print()
    print('== a file named twice is one file ==')
    one = tmp / 'one'
    one.mkdir()
    (one / 'no_identity.py').write_text(FIXTURES['no_identity.py'][1],
                                        encoding='utf-8')
    r7 = run([str(one), str(one / 'no_identity.py')])
    expect('SCANNED 1 file(s)' in r7.stdout,
           'the same path given twice is scanned once')

    print()
    print('RESULT=%s' % ('VALIDATED' if not FAILURES else 'VALIDATOR_FAILED'))
    for f in FAILURES:
        print('  FAILED: %s' % f)
    return 1 if FAILURES else 0


if __name__ == '__main__':
    sys.exit(main())
