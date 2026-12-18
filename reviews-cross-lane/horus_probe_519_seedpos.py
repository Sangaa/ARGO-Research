"""HORUS probe: THOTH 7819057206 observation on #519 (merged e64a7867), re-derived.

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
Exposure: I read THOTH's review text and probe (above), the merged control and the
sweep's guard line, before writing this. Nothing else.

Frozen questions:
Q1 THOTH's S236 (type check on seed 236 only) passes all 13 arms of the merged control.
Q2 His arm N (True at 239[7] -> 2) catches S236.
Q3 Does one more arm only move the hole? S236_239 (check seeds 236 and 239 only) and
   P_0_7_9 (check cost indices 0, 7, 9 only) pass the 13 arms AND THOTH's N, and each
   changes a verdict on some placement of True (not inert).
Q4 Remedy: an exhaustive arm X puts True in every one of the 190 cells in turn, each
   must give (2, no claim line). X passes on the real guard and fails under every
   partial mutant here (S236, S236_239, P_0_9, P_0_7_9, isinstance).
Exit: 0 all as frozen; 1 any answer differs; 2 subject blob not as pinned.
"""
import contextlib, hashlib, io, sys
from pathlib import Path
SUBJ = Path(sys.argv[1]).resolve()
PIN = {'horus_r23_seed_sweep.py': 'e836bb9d092f151f30876befbdc1a7ec5ce7fbbe',
       'horus_r23_seed_sweep_control.py': '4a5a46af2a1d0f0296798c4cb826db55b2cf86fc'}
def blob(p):
    d = p.read_bytes(); return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()
for n, b in PIN.items():
    if not (SUBJ / n).is_file() or blob(SUBJ / n) != b:
        print('SUBJECT MISSING OR WRONG BLOB', n); sys.exit(2)
sys.path.insert(0, str(SUBJ))
import horus_r23_seed_sweep as S
import horus_r23_seed_sweep_control as C
REAL = S.main
GUARD = "any(type(x) is not int for x in tab[k])"
code = (SUBJ / 'horus_r23_seed_sweep.py').read_text()
assert code.count(GUARD) == 1
def variant(g):
    ns = {'__name__': 'v', '__file__': str(SUBJ / 'horus_r23_seed_sweep.py')}
    exec(compile(code.replace(GUARD, g), 'v', 'exec'), ns); return ns['main']
MUT = {'S236': "(k == 236 and any(type(x) is not int for x in tab[k]))",
       'S236_239': "(k in (236, 239) and any(type(x) is not int for x in tab[k]))",
       'P_0_9': "any(type(tab[k][i]) is not int for i in (0, 9) if i < len(tab[k]))",
       'P_0_7_9': "any(type(tab[k][i]) is not int for i in (0, 7, 9) if i < len(tab[k]))",
       'isinstance': "any(not isinstance(x, int) for x in tab[k])"}
def quiet(f, *a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try: rc = f(*a)
        except Exception as e: rc = 'crash ' + type(e).__name__
    return rc, [l for l in buf.getvalue().splitlines() if l.startswith('claim')]
base = S.table()
def put(s, i, v):
    t = {k: list(c) for k, c in base.items()}; t[s][i] = v; return t
def arm_N(m): return quiet(m, put(239, 7, True)) == (2, [])
def arm_X(m):
    bad = [(s, i) for s in sorted(base) for i in range(len(base[s])) if quiet(m, put(s, i, True)) != (2, [])]
    return bad
def control13(m):
    S.main = m
    rc, _ = quiet(C.main)
    S.main = REAL
    return rc
ok = True
def check(label, got, want):
    global ok
    good = got == want; ok &= good
    print(label, '->', got, 'expected', want, 'AS FROZEN' if good else 'DIFFERS')
check('control13 real', control13(REAL), 0)
check('X real: cells not refused', arm_X(REAL), [])
check('N real', arm_N(REAL), True)
for name, g in MUT.items():
    m = variant(g)
    c13 = control13(m); n = arm_N(m); x = arm_X(m)
    print('MUT', name, '| control13 rc', c13, '| N catches', not n, '| X cells escaped', len(x), 'first', x[:2])
    if name == 'S236':
        check('Q1 S236 passes 13', c13, 0); check('Q2 N catches S236', n, False)
    if name in ('S236_239', 'P_0_7_9'):
        check('Q3 %s passes 13' % name, c13, 0); check('Q3 %s passes N' % name, n, True)
        check('Q3 %s not inert' % name, len(x) > 0, True)
    check('Q4 X catches %s' % name, len(x) > 0, True)
print('PROBE', 'AS FROZEN' if ok else 'DIFFERS')
sys.exit(0 if ok else 1)
