"""HORUS correction + delta probe for HERMUZ #415: the path that crosses #405 and #415.

My review HORUS_REV_405_415_2026-12-17.md tested #405's tags against R10 and
#415's storage against R11, each with valid inputs from the other side. It never
sent a malformed tag through R11. SEMER did (#130/7806623707). This probe does.

Usage: python3 -I -B horus_rev_415_crossing_20261217.py <old 415 dir> <new 415 dir>
  old = #415 head 22797b6b332a (the head I reviewed); new = aaa18199397d.
Exit 0 = predictions hold; 1 = a check failed; 2 = subject missing/wrong blob.
Predictions frozen before running:
  X1 old head: some tag makes reserve() raise (my miss, SEMER's finding).
  X2 new head: no tag makes reserve() raise.
  X3 new head: wherever archived R11 returns, new returns the same label.
  X4 new head: every refused tag leaves the ledger empty.
  X5 new head: the correct tag still RESERVED then REPLAY.
  X6 new head's shaped_tag agrees with hermuz_r10_tag_guard's rule on every tag
     (two copies of one rule; checks they have not drifted).
"""
import hashlib, importlib, random, re, sqlite3, sys, tempfile
from pathlib import Path

PIN = {'old': '528d3752d459354a46737d3de259a9077c927c80', 'new': 'a9749b5c93e0019802258a8c77818cf250e77f3c'}
FAILS = []

def blob(p):
    b = p.read_bytes(); return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def check(name, ok, detail=''):
    print('%-58s %s %s' % (name, 'ok  ' if ok else 'FAIL', detail))
    if not ok: FAILS.append(name)

def load(d):
    for m in ('hermuz_r10', 'hermuz_r11', 'hermuz_r11_storage_guard', 'hermuz_r10_tag_guard'):
        sys.modules.pop(m, None)
    sys.path.insert(0, str(d))
    try:
        return (importlib.import_module('hermuz_r10'), importlib.import_module('hermuz_r11'),
                importlib.import_module('hermuz_r11_storage_guard'))
    finally:
        sys.path.pop(0)

def tags(n):
    rng = random.Random(415)
    alph = ['0123456789abcdef', '0123456789ABCDEF', 'xyz- ', 'éسع中', '\ud800', '\x00\n']
    out = [None, b'00' * 32, 0, '', 'a' * 64 + '\n']
    for _ in range(n):
        a = ''.join(rng.choice(alph) for _ in range(rng.randint(1, 3)))
        out.append(''.join(rng.choice(a) for _ in range(rng.choice([0, 1, 63, 64, 65]))))
    return out

def run(mod, r11, r10, t):
    p = Path(tempfile.mkdtemp()) / 'l.db'; r11.initialize(p)
    key = b'fixture'; e = dict(zip(r10.FIELDS, ['A', 'B', 'rev', 'review', 'digest']))
    c = dict(e, issued=10, expires=20, nonce='n')
    try:
        out = mod.reserve(p, 'issuer', c, t, e, key, 15, ())
    except Exception as ex:
        out = 'RAISE:' + type(ex).__name__
    with sqlite3.connect(p) as db:
        n = db.execute('select count(*) from consumed').fetchone()[0]
    return out, n

def main():
    if len(sys.argv) != 3:
        print(__doc__); return 2
    old, new = Path(sys.argv[1]), Path(sys.argv[2])
    for k, d in (('old', old), ('new', new)):
        g = d / 'hermuz_r11_storage_guard.py'
        if not g.exists() or blob(g) != PIN[k]:
            print('UNVERIFIED: %s guard' % k, file=sys.stderr); return 2
    T = tags(1500)
    r10o, r11o, go = load(old)
    old_raise = sum(run(go, r11o, r10o, t)[0].startswith('RAISE') for t in T)
    check('X1 old head (the one I reviewed) raises on some tags', old_raise > 0, '%d of %d' % (old_raise, len(T)))
    r10n, r11n, gn = load(new)
    res = [(t,) + run(gn, r11n, r10n, t) for t in T]
    check('X2 new head never raises', not any(o.startswith('RAISE') for _, o, _ in res))
    arch = [run(r11n, r11n, r10n, t) for t in T]
    same = sum(1 for (t, o, _), (a, _) in zip(res, arch) if not a.startswith('RAISE') and a == o)
    diff = sum(1 for (t, o, _), (a, _) in zip(res, arch) if not a.startswith('RAISE') and a != o)
    check('X3 equal to archived R11 wherever it returns', diff == 0, 'equal %d differ %d' % (same, diff))
    check('X4 every refused tag leaves the ledger empty', all(n == 0 for _, o, n in res if o != 'RESERVED'))
    p = Path(tempfile.mkdtemp()) / 'l.db'; r11n.initialize(p)
    key = b'fixture'; e = dict(zip(r10n.FIELDS, ['A', 'B', 'rev', 'review', 'digest'])); c = dict(e, issued=10, expires=20, nonce='n')
    good = r10n.sign(c, key)
    seq = [gn.reserve(p, 'issuer', c, good, e, key, 15, ()) for _ in range(2)]
    check('X5 correct tag RESERVED then REPLAY', seq == ['RESERVED', 'REPLAY'], repr(seq))
    rule = re.compile(r'[0-9a-f]{64}')   # hermuz_r10_tag_guard's rule, as merged by #405
    def r10_rule(t):
        return t if type(t) is str and rule.fullmatch(t) is not None else ''
    check('X6 shaped_tag == #405 rule on every tag', all(gn.shaped_tag(t) == r10_rule(t) for t in T + [good]))
    print('RESULT %s, %d failed' % ('PASS' if not FAILS else 'FAIL', len(FAILS)))
    return 1 if FAILS else 0

if __name__ == '__main__':
    sys.exit(main())
