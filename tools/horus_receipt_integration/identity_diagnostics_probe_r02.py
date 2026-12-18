"""R02 of the bounded diagnostic contract for the archived identity gate.

Adds the one case the R01 eight-case contract lacked: a required element is
duplicated while every required element is still present. Without it a
set-equality gate (duplicate-tolerant) passes all eight R01 cases. R01's file
and log are left unchanged; this is a sibling, not an edit.

Exit 0 = all nine fixtures match the verified subject.
Exit 1 = a fixture disagrees (named).
Exit 2 = subject missing or not the pinned blob; no verdict printed.
"""
import contextlib, hashlib, io, json, sys
from pathlib import Path

SUBJECT = 'ba235cdce9d791b3ec9877d7e105acc09663df6e'
CASES = (
    ('exact', ('A','B'), {}, {}, True),
    ('reordered', ('B','A'), {}, {}, True),
    ('substitution', ('A','C'), {'B':1}, {'C':1}, False),
    ('duplicate', ('A','A'), {'B':1}, {'A':1}, False),
    ('missing', ('A',), {'B':1}, {}, False),
    ('extra', ('A','B','C'), {}, {'C':1}, False),
    ('multiplicity', ('A','C','C','C'), {'B':1}, {'C':3}, False),
    ('empty', (), {'A':1,'B':1}, {}, False),
    # R02: all required present, one duplicated. Set-equality says ok here.
    ('present-plus-duplicate', ('A','A','B'), {}, {'A':1}, False),
)

def check(gate):
    for name, observed, missing, unexpected, ok in CASES:
        want = dict(missing=missing, unexpected=unexpected, ok=ok)
        got = gate(observed)
        if got != want:
            raise RuntimeError('diagnostic mismatch: '+name)
        print(json.dumps(dict(case=name, result=got), sort_keys=True))

def load(path, pin):
    raw = path.read_bytes()
    if hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest() != pin:
        return None
    with contextlib.redirect_stdout(io.StringIO()):
        ns = {'__name__': '<verified_subject>', '__file__': str(path)}
        exec(compile(raw, str(path), 'exec'), ns)
    return ns['gate']

def main(argv):
    path = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().with_name('identity_probe.py')
    pin = argv[2] if len(argv) > 2 else SUBJECT
    try:
        gate = load(path, pin)
    except OSError:
        print('UNVERIFIED: subject unavailable', file=sys.stderr)
        return 2
    if gate is None:
        print('UNVERIFIED: subject identity mismatch', file=sys.stderr)
        return 2
    try:
        check(gate)
    except RuntimeError as e:
        print('FAIL', e)
        return 1
    print('PASS 9/9 diagnostic fixtures')
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv))
