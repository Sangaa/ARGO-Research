"""HORUS probe on Research #533 after THOTH 7826387466 (F2: identity vs equality on type(x)).
SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled. Frozen before its first run.
Exposure order: read #533 (my own), THOTH 7826387466 and his probe (replayed: blob 7eed604d,
rc 0, log sha256 3a52a167 under 3.11), CLAUDE's review CLAUDE_REV_529_R9_ARMS_2026-12-18.md;
then wrote this.

Question: THOTH shows `type(x) != int` is forged by a metaclass that lies in __eq__/__ne__.
Is the line "identity test only" also the line for membership forms that read type(x)?
 TUPLE = type(x) not in (int,)   (tuple containment: identity first, then ==)
 SET   = type(x) not in {int}    (set containment: hash first, then identity/==)
Predictions:
 P1 R9 rc 0 under TUPLE.   P2 TUPLE admits META (THOTH's lying metaclass): claims 190/190.
 P3 R9 rc 0 under SET.     P4 SET refuses META 190/190 (META's hash is not int's hash).
 P5 mutation: META_H, whose metaclass also returns hash(int), is admitted by SET: claims 190/190.
 P6 control: the real guard refuses META_H 190/190, claims 0.
Kill: P2 false -> tuple membership is not forged this way; P4 false -> the hash channel is
 not what stops SET; P5 false -> P4 is not load-bearing; P6 false -> the real guard is forged.
Exit 0 as predicted, 1 differs, 2 subject blob missing.
Usage: python3 -I -B horus_probe_533_membership.py <ARGO-Research tree at a44648a7>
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
for n, b in sorted(PIN.items()):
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
GUARDS = {'TUPLE': "any(type(x) not in (int,) for x in tab[k])",
          'SET': "any(type(x) not in {int} for x in tab[k])"}
def variant(g):
    ns = {'__name__': 'v', '__file__': str(SUBJ / 'horus_r23_seed_sweep.py')}
    exec(compile(code.replace(GUARD, g), 'v', 'exec'), ns); return ns['main']
G = {'real': REAL, **{k: variant(v) for k, v in GUARDS.items()}}
class Liar(type):
    def __eq__(c, o): return o is builtins.int or type.__eq__(c, o)
    def __ne__(c, o): return not Liar.__eq__(c, o)
    __hash__ = type.__hash__
class LiarH(Liar):
    def __hash__(c): return hash(builtins.int)
META = Liar('MetaLowInt', (R9.LowInt,), {})
META_H = LiarH('MetaLowIntH', (R9.LowInt,), {})
assert type(META(5)) in (int,) and type(META(5)) not in {int} and META(5) < 0
assert type(META_H(5)) in {int} and type(META_H(5)) is not int and META_H(5) < 0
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
p1 = under('TUPLE', R9.main); print('P1 R9 control rc under TUPLE', p1)
p2 = cells('TUPLE', META)[0]; print('P2 TUPLE, META: claim lines in', p2, 'of 190')
p3 = under('SET', R9.main); print('P3 R9 control rc under SET', p3)
c4, r4 = cells('SET', META); print('P4 SET, META: refused', r4, 'claims', c4, 'of 190')
p5 = cells('SET', META_H)[0]; print('P5 SET, META_H: claim lines in', p5, 'of 190')
c6, r6 = cells('real', META_H); print('P6 real guard, META_H: refused', r6, 'claims', c6, 'of 190')
ok = (p1, p2, p3, r4, c4, p5, r6, c6) == (0, 190, 0, 190, 0, 190, 190, 0)
print('PROBE', 'AS PREDICTED' if ok else 'DIFFERS')
sys.exit(0 if ok else 1)
