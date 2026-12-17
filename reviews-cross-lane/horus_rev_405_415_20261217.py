"""HORUS review probe for HERMUZ #405 (R10 tag guard) and #415 (R11 storage guard).

Usage: python3 -I -B horus_rev_405_415_20261217.py <dir_405> <dir_415>
Each dir is tools/authorization_recovery as extracted from that PR's exact head.
Pinned heads: #405 37ed275e2e0b9222b29363cd136f231b6691ec50, #415 22797b6b332a088523785c5b20eecbc53dc34b1e.
Exit 0 = every check as predicted; 1 = a check failed; 2 = subject missing or wrong blob.

Designed by HORUS before reading HERMUZ's or CLAUDE's probes on these PRs.
Angle: (A) #405 behaves exactly like the archived gate wherever the archived gate
returns, never raises, and the guard is load-bearing (mutant arm). (B) #415's
authority check closes an archived collision the PR text does not name: SQLite
TEXT affinity turns integer authority 5 into '5'.
"""
import hashlib, importlib, random, sqlite3, sys, tempfile
from pathlib import Path

PINS = {
    '405': {'hermuz_r10.py': '6398fc680d744aaf1268c5501c2fe8ff623449f5',
            'hermuz_r10_tag_guard.py': '36179087e0ed0eff6e0b656e44da558f0488babd'},
    '415': {'hermuz_r10.py': '6398fc680d744aaf1268c5501c2fe8ff623449f5',
            'hermuz_r11.py': 'a2fa470c4cc8b31852428985bec5d1970085cacd',
            'hermuz_r11_storage_guard.py': '528d3752d459354a46737d3de259a9077c927c80'},
}
FAILS = []

def blob(p):
    raw = p.read_bytes()
    return hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest()

def check(name, ok, detail=''):
    print('%-58s %s %s' % (name, 'ok  ' if ok else 'FAIL', detail))
    if not ok:
        FAILS.append(name)

def load(d, mod):
    sys.path.insert(0, str(d))
    for m in ('hermuz_r10', 'hermuz_r10_tag_guard', 'hermuz_r11', 'hermuz_r11_storage_guard'):
        sys.modules.pop(m, None)
    try:
        return importlib.import_module(mod)
    finally:
        sys.path.pop(0)

def tags(rng, n):
    alph = ['0123456789abcdef', '0123456789ABCDEF', 'xyz-_ ', 'éسع中', '\ud800\udfff', '\x00\n']
    out = [None, b'00' * 32, 0, 1.5, ['a'], '', 'a' * 64 + '\n', ' ' + 'a' * 63]
    for _ in range(n):
        a = ''.join(rng.choice(alph) for _ in range(rng.randint(1, 3)))
        out.append(''.join(rng.choice(a) for _ in range(rng.choice([0, 1, 32, 63, 64, 65, 70]))))
    return out

def part_a(d):
    r10, guard = load(d, 'hermuz_r10'), load(d, 'hermuz_r10_tag_guard')
    key = b'fixture'
    e = dict(zip(r10.FIELDS, ['A', 'B', 'rev', 'review', 'digest']))
    claims = [dict(e, issued=10, expires=20, nonce='n'),        # valid
              dict(e, issued=10, expires=20, nonce=''),         # INVALID
              dict(e, issued=10, expires=20, nonce='\ud800'),   # surrogate nonce, signable
              'not a dict']
    rng = random.Random(1217)
    T = tags(rng, 3000)
    equal = raised_arch = raised_succ = differ_when_arch_ok = 0
    raised_map_ok = True
    for c in claims:
        for t in T:
            try:
                a = r10.gate(c, t, e, key, 15, ())
            except Exception:
                a = None
                raised_arch += 1
            try:
                s = guard.gate(c, t, e, key, 15, ())
            except Exception:
                raised_succ += 1
                continue
            if a is None:
                want = 'INVALID' if c == claims[1] or c == claims[3] else 'UNAUTHENTICATED'
                raised_map_ok &= (s == want)
            elif a == s:
                equal += 1
            else:
                differ_when_arch_ok += 1
    total = len(claims) * len(T)
    check('A1 successor never raises', raised_succ == 0, '%d inputs' % total)
    check('A2 archived raises somewhere (population non-empty)', raised_arch > 0, 'archived raised %d' % raised_arch)
    check('A3 equal to archived wherever archived returns', differ_when_arch_ok == 0, 'equal %d, differ %d' % (equal, differ_when_arch_ok))
    check('A4 where archived raised: INVALID precedence else UNAUTHENTICATED', raised_map_ok)
    good = dict(claims[0])
    check('A5 correct tag still ELIGIBLE', guard.gate(good, r10.sign(good, key), e, key, 15, ()) == 'ELIGIBLE')
    sur = claims[2]
    check('A6 surrogate nonce with its own correct tag stays ELIGIBLE in R10', guard.gate(sur, r10.sign(sur, key), e, key, 15, ()) == 'ELIGIBLE',
          '(R10 encodes ensure_ascii; storage is R11\'s problem)')
    # Mutant: guard demands 63 hex chars. Must be caught by A5.
    src = (Path(d) / 'hermuz_r10_tag_guard.py').read_text()
    assert src.count('{64}') == 1
    m = Path(tempfile.mkdtemp())
    (m / 'hermuz_r10.py').write_bytes((Path(d) / 'hermuz_r10.py').read_bytes())
    (m / 'hermuz_r10_tag_guard.py').write_text(src.replace('{64}', '{63}'))
    mg = load(m, 'hermuz_r10_tag_guard')
    assert mg.gate is not guard.gate
    check('A7 mutant {63}: A5 would fire', mg.gate(good, r10.sign(good, key), e, key, 15, ()) != 'ELIGIBLE')

def part_b(d):
    r10, r11 = load(d, 'hermuz_r10'), load(d, 'hermuz_r11')
    sg = load(d, 'hermuz_r11_storage_guard')
    key = b'fixture'
    e = dict(zip(r10.FIELDS, ['A', 'B', 'rev', 'review', 'digest']))
    def fresh():
        p = Path(tempfile.mkdtemp()) / 'l.db'
        r11.initialize(p)
        return p
    def rows(p):
        with sqlite3.connect(p) as db:
            return db.execute('select authority, typeof(authority), nonce from consumed order by rowid').fetchall()
    def claim(n):
        c = dict(e, issued=10, expires=20, nonce=n)
        return c, r10.sign(c, key)
    c, t = claim('n')
    p = fresh()
    first = r11.reserve(p, 5, c, t, e, key, 15, ())
    second = r11.reserve(p, '5', c, t, e, key, 15, ())
    check('B1 archived: int authority 5 then str "5" collide', (first, second) == ('RESERVED', 'REPLAY'),
          '%s/%s rows=%r' % (first, second, rows(p)))
    p = fresh()
    s1 = sg.reserve(p, 5, c, t, e, key, 15, ())
    s2 = sg.reserve(p, '5', c, t, e, key, 15, ())
    check('B2 successor: int authority refused, str "5" reserves', (s1, s2) == ('INVALID_AUTHORITY', 'RESERVED'), '%s/%s' % (s1, s2))
    p = fresh()
    b1 = r11.reserve(p, b'issuer', c, t, e, key, 15, ())
    b2 = r11.reserve(p, 'issuer', c, t, e, key, 15, ())
    check('B3 archived: bytes and str authority are two rows (no collision, two identities)', (b1, b2) == ('RESERVED', 'RESERVED'), repr(rows(p)))
    check('B4 successor refuses bytes authority', sg.reserve(fresh(), b'issuer', c, t, e, key, 15, ()) == 'INVALID_AUTHORITY')
    cs, ts = claim('\ud800')
    p = fresh()
    try:
        r11.reserve(p, 'issuer', cs, ts, e, key, 15, ())
        arch = 'returned'
    except UnicodeEncodeError:
        arch = 'UnicodeEncodeError'
    check('B5 archived raises on surrogate nonce after gate says ELIGIBLE', arch == 'UnicodeEncodeError', arch)
    p = fresh()
    before = rows(p)
    s = sg.reserve(p, 'issuer', cs, ts, e, key, 15, ())
    check('B6 successor: surrogate nonce INVALID, ledger unchanged', s == 'INVALID' and rows(p) == before, s)
    p = fresh()
    sg.reserve(p, 'issuer', *claim('n\x00a'), e, key, 15, ())
    sg.reserve(p, 'issuer', *claim('n\x00b'), e, key, 15, ())
    with sqlite3.connect(p) as db:
        distinct_pk = db.execute('select count(*) from consumed').fetchone()[0]
        lens = sorted({r[0] for r in db.execute('select length(nonce) from consumed')})
    check('B7 NUL: primary key keeps n\\0a and n\\0b distinct', distinct_pk == 2)
    check('B8 NUL residual: SQL length() sees both as 1 char', lens == [1], 'lengths %r (reader-side only)' % lens)

def main():
    if len(sys.argv) != 3:
        print(__doc__); return 2
    dirs = {'405': Path(sys.argv[1]), '415': Path(sys.argv[2])}
    for k, files in PINS.items():
        for f, pin in files.items():
            p = dirs[k] / f
            if not p.exists() or blob(p) != pin:
                print('UNVERIFIED: %s %s' % (k, f), file=sys.stderr); return 2
    print('subjects pinned: 405 and 415 blobs match')
    part_a(dirs['405'])
    part_b(dirs['415'])
    print('RESULT %s, %d failed' % ('PASS' if not FAILS else 'FAIL', len(FAILS)))
    return 1 if FAILS else 0

if __name__ == '__main__':
    sys.exit(main())
