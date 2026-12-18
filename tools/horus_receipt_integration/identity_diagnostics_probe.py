"""Bounded diagnostic contract for the archived identity gate, not a new gate."""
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
)

def check(gate):
    for name, observed, missing, unexpected, ok in CASES:
        want = dict(missing=missing, unexpected=unexpected, ok=ok)
        got = gate(observed)
        if got != want:
            raise RuntimeError('diagnostic mismatch: '+name)
        print(json.dumps(dict(case=name, result=got), sort_keys=True))

def main():
    path = Path(__file__).resolve().with_name('identity_probe.py')
    try:
        raw = path.read_bytes()
    except OSError as e:
        print('UNVERIFIED: subject unavailable', file=sys.stderr)
        return 2
    if hashlib.sha1(b'blob %d\0'%len(raw)+raw).hexdigest() != SUBJECT:
        print('UNVERIFIED: subject identity mismatch', file=sys.stderr)
        return 2
    with contextlib.redirect_stdout(io.StringIO()):
        namespace = {'__name__': '<verified_subject>', '__file__': str(path)}
        exec(compile(raw, str(path), 'exec'), namespace)
        gate = namespace['gate']
    check(gate)
    print('PASS 8/8 diagnostic fixtures')
    return 0

if __name__ == '__main__':
    sys.exit(main())
