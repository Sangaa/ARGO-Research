"""HORUS probe: does the R8 control (arms X, Y, Z) fail under every partial guard so far?

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
Exposure: written after horus_probe_522_kinds.py and the R8 control edit; same reading.
Frozen: the R8 control exits 0 on the real guard and 1 under each of S236, S236_239,
P_0_7_9, isinstance (earlier rounds), V (THOTH 7820824084), D1 and D2 (mine). Mutation
of the control itself: with arm Z deleted, D2 passes (exit 0), so Z is load-bearing.
Exit: 0 all as frozen; 1 any answer differs; 2 subject blob not as pinned.
"""
import contextlib, hashlib, io, sys
from pathlib import Path
SUBJ = Path(sys.argv[1]).resolve()
PIN = {'horus_r23_seed_sweep.py': 'e836bb9d092f151f30876befbdc1a7ec5ce7fbbe',
       'horus_r23_seed_sweep_control.py': '8b3ac114ea284ad734c1d25a13c6e6afaf5e70af'}
def blob(p):
    d = p.read_bytes(); return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()
for n, b in PIN.items():
    if not (SUBJ / n).is_file() or blob(SUBJ / n) != b:
        print('SUBJECT MISSING OR WRONG BLOB', n); sys.exit(2)
sys.path.insert(0, str(SUBJ))
import horus_r23_seed_sweep as S
REAL = S.main
BASE = S.table()
S.table = lambda: {k: list(v) for k, v in BASE.items()}
GUARD = "any(type(x) is not int for x in tab[k])"
code = (SUBJ / 'horus_r23_seed_sweep.py').read_text()
assert code.count(GUARD) == 1
def variant(g):
    ns = {'__name__': 'v', '__file__': str(SUBJ / 'horus_r23_seed_sweep.py')}
    exec(compile(code.replace(GUARD, g), 'v', 'exec'), ns); return ns['main']
T = "type(x) is not int"
MUT = {'S236': "(k == 236 and any(%s for x in tab[k]))" % T,
       'S236_239': "(k in (236, 239) and any(%s for x in tab[k]))" % T,
       'P_0_7_9': "any(%s for x in (tab[k][0], tab[k][7], tab[k][9]))" % T,
       'isinstance': "any(not isinstance(x, int) for x in tab[k])",
       'V': "(any(%s for x in tab[k]) if k == 236 else any(type(x) is bool for x in tab[k]))" % T,
       'D1': "any(x is True or type(x) in (float, type(None)) for x in tab[k])",
       'D2': "any(type(x) in (bool, float, type(None)) for x in tab[k])"}
ccode = (SUBJ / 'horus_r23_seed_sweep_control.py').read_text()
ZARM = "             ('Z', 'Low', lambda c: Low())]"
assert ccode.count(ZARM) == 1
def control(src, main):
    ns = {'__name__': 'c', '__file__': str(SUBJ / 'horus_r23_seed_sweep_control.py')}
    exec(compile(src, 'c', 'exec'), ns)
    S.main = main
    with contextlib.redirect_stdout(io.StringIO()):
        rc = ns['main']()
    S.main = REAL
    return rc
got = {'real': control(ccode, REAL)}
for n, g in MUT.items():
    got[n] = control(ccode, variant(g))
noz = ccode.replace(ZARM, "             ]").replace("'Z': 190}", "'Z': 0}")
got['D2 with Z deleted'] = control(noz, variant(MUT['D2']))
got['real with Z deleted'] = control(noz, REAL)
for k, v in got.items():
    print('R8 control under', k, 'rc', v)
want = dict({'real': 0, 'D2 with Z deleted': 0, 'real with Z deleted': 0}, **{n: 1 for n in MUT})
ok = got == want
print('PROBE', 'AS FROZEN' if ok else 'DIFFERS')
sys.exit(0 if ok else 1)
