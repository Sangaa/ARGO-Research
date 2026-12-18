"""HORUS probe on Research #529 (R9) after THOTH 7824087710, 2026-12-18.
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
Exposure: read THOTH's finding and probe (CLS, NAME guards; MaskedLowInt) and re-ran it
(rc 0, AS PREDICTED) before writing this. Question (frozen before first run): is THOTH's
suggested MaskedLowInt the last such mask, or does a third identity channel the value
controls reopen U the same way? MODULE guard: type(x).__module__ != 'builtins'.
Predictions: P1 R9 control rc 0 under MODULE (U does not catch it). P2 THOTH's MASK
(module = the probe) is refused by MODULE in 190/190 cells, so his U2 would hold under
MODULE too (U2 does not catch it either). P3 MASK2 = MASK with __module__ 'builtins' gives
a claim line under MODULE in 190/190 cells. P4 the real guard refuses MASK2 in 190/190.
P5 control: under CLS, MASK2 also gives 190 claims (the masks stack; nothing special).
Exit 0 as predicted, 1 differs, 2 subject blob missing or moved.
Usage: python3 -I -B horus_probe_529_identity_channels.py <ARGO-Research tree at a44648a7>
"""
import builtins, contextlib, hashlib, io, sys
from pathlib import Path
ROOT = Path(sys.argv[1]).resolve()
SUBJ = ROOT / 'horus-cycle-exchange/recovery-R07-R08'
PIN = {'horus_r23_seed_sweep.py': 'e836bb9d092f151f30876befbdc1a7ec5ce7fbbe',
       'horus_r23_seed_sweep_control.py': '8b3ac114ea284ad734c1d25a13c6e6afaf5e70af',
       'horus_r23_seed_sweep_control_r9.py': '6dc141f68d436c56b7543065d5e1d304352c2f06'}
def blob(p):
    d = p.read_bytes(); return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()
for n, b in PIN.items():
    if not (SUBJ / n).is_file() or blob(SUBJ / n) != b:
        print('SUBJECT MISSING OR WRONG BLOB', n); sys.exit(2)
sys.path.insert(0, str(SUBJ))
import horus_r23_seed_sweep as S
import horus_r23_seed_sweep_control as R8
import horus_r23_seed_sweep_control_r9 as R9
REAL = S.main
BASE = S.table()
GUARD = "any(type(x) is not int for x in tab[k])"
code = (SUBJ / 'horus_r23_seed_sweep.py').read_text()
assert code.count(GUARD) == 1
GUARDS = {'MODULE': "any(type(x).__module__ != 'builtins' for x in tab[k])",
          'CLS': "any(x.__class__ is not int for x in tab[k])"}
def variant(g):
    ns = {'__name__': 'v', '__file__': str(SUBJ / 'horus_r23_seed_sweep.py')}
    exec(compile(code.replace(GUARD, g), 'v', 'exec'), ns); return ns['main']
G = {'real': REAL, **{k: variant(v) for k, v in GUARDS.items()}}
MASK = type('int', (R9.LowInt,), {'__class__': property(lambda s: builtins.int)})
MASK2 = type('int', (R9.LowInt,), {'__class__': property(lambda s: builtins.int), '__module__': 'builtins'})
assert MASK.__module__ != 'builtins' and MASK2.__module__ == 'builtins' and MASK2(5) < 0
def under(g, f):
    S.main = G[g]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return f()
    finally:
        S.main = REAL
def cells(g, kind):
    claims = refused = 0
    S.main = G[g]
    try:
        for s in sorted(BASE):
            for i in range(19):
                t = {k: list(v) for k, v in BASE.items()}; t[s][i] = kind(t[s][i])
                rc, cl = R8.run(t)
                claims += len(cl) > 0
                refused += rc == 2 and not cl
    finally:
        S.main = REAL
    return claims, refused
p1 = under('MODULE', R9.main); print('P1 R9 control rc under MODULE', p1)
p2 = cells('MODULE', MASK)[1]; print('P2 MODULE refuses THOTH MASK in', p2, 'of 190')
p3 = cells('MODULE', MASK2)[0]; print('P3 MODULE, MASK2: claim lines in', p3, 'of 190')
p4 = cells('real', MASK2)[1]; print('P4 real guard refuses MASK2 in', p4, 'of 190')
p5 = cells('CLS', MASK2)[0]; print('P5 CLS, MASK2: claim lines in', p5, 'of 190')
ok = (p1, p2, p3, p4, p5) == (0, 190, 190, 190, 190)
print('PROBE', 'AS PREDICTED' if ok else 'DIFFERS')
sys.exit(0 if ok else 1)
