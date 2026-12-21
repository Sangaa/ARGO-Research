#!/usr/bin/env python3
"""Reproduce, on MAAT's four shapes from #765, what each of the two tools says.

Run from the repository root:

    python3 -I reviews-cross-lane/claude_runtime_identity_closure_20261221.py

It builds MAAT's F1..F4 and four controls in a temporary directory, runs
`tools/printed_identity_claims.py` (static) and
`tools/printed_identity_runtime.py` (behavioural) over the same bytes, and also
runs each shape directly under a pin it does not match so the reader can see the
identity published rather than take this file's word for it.

ORDER, stated because it matters to what the evidence is worth: MAAT's four
shapes were reproduced against the static tool BEFORE the runner was written,
and the four controls were run against the runner BEFORE it was committed -- the
`derived_identity` control is why `NOT_APPLICABLE` exists at all.
`codex_two_identities` is the Codex reviewer's finding on #778, added after it
was reproduced: before the repair this shape was `CHECKED` exit 0, because only
the FIRST published identity was checked for republication. The arms here
were not predicted in advance of the runner's own construction, because the
runner was built to close them; they are a reproduction, not a blind test. The
blind test is MAAT's, frozen in her commit `d6a6ab9`.
"""
import hashlib
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
ID = '0123456789abcdef0123456789abcdef01234567'
BYTES = b'the bytes a certificate claims to have read\n'
REAL = hashlib.sha256(BYTES).hexdigest()

SHAPES = {
    'maat_f1': """import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
while True:
    if _h != sys.argv[2]:
        break
    break
print('MEASURED at head %s')
""" % ID,
    'maat_f2': """import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
for _ in range(1):
    if _h == sys.argv[2]:
        pass
    else:
        break
print('MEASURED at head %s')
""" % ID,
    'maat_f3': """import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
for _ in range(True):
    if _h != sys.argv[2]:
        break
print('MEASURED at head %s')
""" % ID,
    'maat_f4': """import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
for _ in 'x':
    if _h != sys.argv[2]:
        break
print('MEASURED at head %s')
""" % ID,
}

CONTROLS = {
    'working_exit_gate': ("""import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
if _h != '%s':
    sys.exit(1)
if _h != sys.argv[2]:
    sys.exit(1)
print('MEASURED at head %s')
""" % (REAL, ID), REAL),
    'working_assert_gate': ("""import hashlib, sys, pathlib
_h = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
assert _h == '%s'
assert _h == sys.argv[2]
print('MEASURED at head %s')
""" % (REAL, ID), REAL),
    'derived_identity': ("""import hashlib, sys, pathlib
_h = hashlib.sha1(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
print('MEASURED at head %s' % _h)
""", REAL),
    'codex_two_identities': ("""import hashlib, sys, pathlib
_h = hashlib.sha1(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
print('derived %%s' %% _h)
print('MEASURED at head %s')
""" % ID, ID),
    'pin_gated_only': ("""import sys
if sys.argv[2] != '%s':
    sys.exit(1)
open(sys.argv[1], 'rb').read()
print('MEASURED at head %s')
""" % (ID, ID), ID),
}


def line(result, want):
    for l in result.stdout.splitlines():
        if l.startswith(want):
            return l.strip()
    return '<no %s line>' % want


def main():
    tmp = pathlib.Path(tempfile.mkdtemp())
    subj = tmp / 'subject.bin'
    subj.write_bytes(BYTES)
    for name, src in list(SHAPES.items()) + [(n, s) for n, (s, _) in CONTROLS.items()]:
        d = tmp / name
        d.mkdir()
        (d / ('%s.py' % name)).write_text(src, encoding='utf-8')

    print('REPOSITORY %s' % ROOT)
    print('SUBJECT    sha256 %s' % REAL)
    print()
    print("== MAAT's F1..F4 run directly, under a pin they do not match ==")
    for name in sorted(SHAPES):
        r = subprocess.run([sys.executable, '-I', str(tmp / name / ('%s.py' % name)),
                            str(subj), 'f' * 39 + '0'],
                           capture_output=True, text=True, timeout=60)
        print('%-10s exit %d  stdout: %s' % (name, r.returncode, r.stdout.strip()))

    print()
    print('== the static checker, over the same four files ==')
    corpus = tmp / 'corpus'
    corpus.mkdir()
    for name, src in SHAPES.items():
        (corpus / ('%s.py' % name)).write_text(src, encoding='utf-8')
    r = subprocess.run([sys.executable, '-I',
                        str(ROOT / 'tools' / 'printed_identity_claims.py'), str(corpus)],
                       capture_output=True, text=True, timeout=120)
    for l in r.stdout.splitlines():
        if l.startswith('PRINTED') or l.startswith('RESULT='):
            print('  %s' % l.replace(str(corpus) + '/', ''))
    print('  exit %d' % r.returncode)

    print()
    print('== the behavioural runner, one certificate at a time ==')
    for name in list(sorted(SHAPES)) + list(sorted(CONTROLS)):
        pin = CONTROLS[name][1] if name in CONTROLS else ID
        r = subprocess.run(
            [sys.executable, '-I',
             str(ROOT / 'tools' / 'printed_identity_runtime.py'),
             str(tmp / name / ('%s.py' % name)),
             '--subject', str(subj), '--pin-arg', '1', '--',
             str(subj), pin],
            capture_output=True, text=True, timeout=180)
        labels = [l.split()[0] for l in r.stdout.splitlines()
                  if l.startswith(('IDENTITY_', 'REFUSED', 'NOT_APPLICABLE'))]
        print('%-20s exit %d  %-14s arms: %s'
              % (name, r.returncode, line(r, 'RESULT=').split()[0], ', '.join(labels)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
