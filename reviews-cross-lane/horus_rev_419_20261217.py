"""HORUS review probe for HERMUZ #419 (R31 lock bound to canonical store paths).

Usage: python3 -I -B horus_rev_419_20261217.py <tools/continuity_recovery dir at #419 head>
Pinned head 02b9ecec6826; subject blobs checked first. Exit 0/1/2 as usual.

Question asked by HERMUZ: scope and lock identity. Arms:
 C1 symlink alias of the witness, through the NEW entrypoint, the first caller held
    inside index(): the alias caller must block, then return ALREADY_APPLIED; one row.
 C2 the same interleaving through the ARCHIVED identity entrypoint must give two
    APPLIED (so C1 is not passing because the interleaving never happens).
 C3 hard-linked witness and C4 primary==witness refused, ledger untouched.
 C5 out-of-contract: one primary paired with a byte copy of its witness (two
    witnesses, two locks). Both callers pass index() before either appends. Does
    the archived anchor turn the second append into UNKNOWN, not a duplicate?
"""
import hashlib, importlib, json, os, shutil, sqlite3, sys, tempfile, threading, time
from contextlib import closing
from pathlib import Path

PINS = {'hermuz_r30.py': 'a219867049ac259f6d4855408bd2d4714b542a96',
        'hermuz_r31.py': 'fb4cbff68e2deb90890d25204c76790efa0fea76',
        'hermuz_r31_identity.py': 'bf4bc038347c9066bfad1dbc9b6a7a4c5218e50c'}
FAILS = []

def blob(p):
    b = p.read_bytes(); return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def check(name, ok, detail=''):
    print('%-62s %s %s' % (name, 'ok  ' if ok else 'FAIL', detail))
    if not ok: FAILS.append(name)

def rows(p):
    with closing(sqlite3.connect(p)) as d:
        return [json.loads(x[0]) for x in d.execute('SELECT event FROM events ORDER BY n')]

def held_race(ident, entry, a_args, b_args):
    """Caller A pauses inside index() with whatever lock it holds; B starts; then A goes."""
    real = ident.index
    inside, go = threading.Event(), threading.Event()
    def paused(p):
        out = real(p)
        if threading.current_thread().name == 'A':
            inside.set(); go.wait(5)
        return out
    ident.index = paused
    res = {}
    try:
        ta = threading.Thread(name='A', target=lambda: res.__setitem__('A', entry(*a_args)))
        tb = threading.Thread(name='B', target=lambda: res.__setitem__('B', entry(*b_args)))
        ta.start(); inside.wait(5); tb.start()
        time.sleep(0.3)
        b_done_while_a_held = 'B' in res
        go.set(); ta.join(10); tb.join(10)
    finally:
        ident.index = real
    return res, b_done_while_a_held

def main():
    if len(sys.argv) != 2:
        print(__doc__); return 2
    d = Path(sys.argv[1]).resolve()
    guard_path = d / 'hermuz_r31_identity_path_guard.py'
    for f, pin in PINS.items():
        if not (d / f).exists() or blob(d / f) != pin:
            print('UNVERIFIED: %s' % f, file=sys.stderr); return 2
    if not guard_path.exists():
        print('UNVERIFIED: guard missing', file=sys.stderr); return 2
    print('subjects pinned; guard blob', blob(guard_path))
    sys.path.insert(0, str(d))
    ident = importlib.import_module('hermuz_r31_identity')
    guard = importlib.import_module('hermuz_r31_identity_path_guard')

    def fresh():
        t = Path(tempfile.mkdtemp()); p, w = str(t / 'p'), str(t / 'w'); ident.setup(p, w); return t, p, w

    # C1 new entrypoint, alias witness
    t, p, w = fresh(); alias = str(t / 'alias'); os.symlink(w, alias)
    res, early = held_race(ident, guard.request, (p, w, 'r1', 'x'), (p, alias, 'r1', 'x'))
    check('C1 guard: alias caller blocked while first holds the lock', not early)
    check('C1 guard: APPLIED + ALREADY_APPLIED, one row', sorted(res.values()) == ['ALREADY_APPLIED', 'APPLIED'] and len(rows(p)) == 1,
          '%r rows=%d' % (sorted(res.items()), len(rows(p))))
    # C2 archived entrypoint, same interleaving
    t, p, w = fresh(); alias = str(t / 'alias'); os.symlink(w, alias)
    res, early = held_race(ident, ident.request, (p, w, 'r1', 'x'), (p, alias, 'r1', 'x'))
    check('C2 archived: alias caller NOT blocked (control)', early)
    check('C2 archived: two APPLIED, two rows (defect reproduced)', list(res.values()).count('APPLIED') == 2 and len(rows(p)) == 2,
          '%r rows=%d' % (sorted(res.items()), len(rows(p))))
    # C3 hard link, C4 same file
    t, p, w = fresh(); hl = str(t / 'hl'); os.link(w, hl)
    check('C3 hard-linked witness refused, no row', guard.request(p, hl, 'r1', 'x') == 'INVALID_STORE' and rows(p) == [])
    t, p, w = fresh()
    check('C4 primary == witness refused', guard.request(p, p, 'r1', 'x') == 'INVALID_STORE')
    # C5 out-of-contract: copied witness
    t, p, w = fresh(); wc = str(t / 'wcopy'); shutil.copyfile(w, wc)
    real = ident.index; both = threading.Barrier(2, timeout=5)
    def paused(pp):
        out = real(pp); both.wait(); return out
    ident.index = paused
    res = {}
    def call(k, ww):
        try:
            res[k] = guard.request(p, ww, 'r1', 'x')
        except Exception as e:
            res[k] = 'EXCEPTION:' + type(e).__name__
    try:
        th = [threading.Thread(target=call, args=(k, ww)) for k, ww in (('A', w), ('B', wc))]
        [x.start() for x in th]; [x.join(10) for x in th]
    finally:
        ident.index = real
    vals = sorted(res.values())
    with closing(sqlite3.connect(wc)) as a:
        stranded = a.execute('SELECT count(*) FROM intent').fetchone()[0]
    with closing(sqlite3.connect(w)) as a:
        stranded_w = a.execute('SELECT count(*) FROM intent').fetchone()[0]
    check('C5 copied witness: no duplicate row (data safe)', len(rows(p)) == 1, 'rows=%d' % len(rows(p)))
    lost = [v for v in vals if v != 'APPLIED']
    loser_k = [k for k, v in res.items() if v != 'APPLIED']
    li = {'A': stranded_w, 'B': stranded}
    print('C5 FINDING outcomes: %r; stranded intent on loser=%s, on winner=%s' % (vals, [li[k] for k in loser_k], [li[k] for k in res if k not in loser_k]))
    check('C5 the losing caller is either UNKNOWN or an escaped exception', len(lost) == 1 and (lost[0] == 'UNKNOWN' or lost[0].startswith('EXCEPTION:')), repr(lost))
    # Follow-up: retry the SAME request through the losing caller's witness.
    loser_w = {'A': w, 'B': wc}[loser_k[0]] if loser_k else wc
    try:
        after = guard.request(p, loser_w, 'r1', 'x')
    except Exception as e:
        after = 'EXCEPTION:' + type(e).__name__
    print('C5 FINDING retry of r1 through the losing witness: %s; rows=%d' % (after, len(rows(p))))
    check('C5 retry through the loser does not apply r1 twice', len(rows(p)) == 1 and after != 'APPLIED', after)
    print('RESULT %s, %d failed' % ('PASS' if not FAILS else 'FAIL', len(FAILS)))
    return 1 if FAILS else 0

if __name__ == '__main__':
    sys.exit(main())
