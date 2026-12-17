"""HORUS probe: THOTH 7820824084 delta review of #522 (merged e5067d04), re-derived.

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
Exposure: before writing this I read THOTH's review text and his probe source on #522,
the merged control (blob 930fc925) and the sweep's guard line. Nothing else.

Frozen questions:
Q1 THOTH's V (type-check seed 236 fully, elsewhere reject bool only) passes the merged
   R7 control (A-M and X) and is not inert: NaN at 239[0] -> rc 1 with a claim line,
   float(c) at 239[7] -> rc 0 with a claim line. The real guard gives (2, []) on both.
Q2 His arm Y (every cell x {NaN, None, float(c)} -> (2, [])) passes on the real guard and
   fails under V.
Q3 Does adding Y only move the hole again, in the kind dimension? A deny-list guard D1
   that rejects exactly the kinds X and Y place (True, float, None) passes the R7 control
   AND Y, and is not inert on a kind nobody listed: False (a bool) and a duck-typed value.
Q4 A deny-list one kind longer (D2 = D1 + every bool) passes X, Y and a False arm, and is
   still not inert on a duck-typed value the guard's author could not have named.
Q5 Remedy: arm Z puts, in every cell, a value of a class defined inside the control
   (an object that compares below everything). Z passes on the real guard and fails under
   V, D1 and D2. (Revision after Codex on #527: this shows Z fails these three deny-lists,
   not that only an allow-list can pass Z; a deny-list on non-builtins modules passes Z.)
Exit: 0 all as frozen; 1 any answer differs; 2 subject blob not as pinned.
"""
import contextlib, hashlib, io, sys
from pathlib import Path
SUBJ = Path(sys.argv[1]).resolve()
PIN = {'horus_r23_seed_sweep.py': 'e836bb9d092f151f30876befbdc1a7ec5ce7fbbe',
       'horus_r23_seed_sweep_control.py': '930fc925ae6794ff694998cd5d004b050e9d3b69'}
def blob(p):
    d = p.read_bytes(); return hashlib.sha1(b'blob %d\0' % len(d) + d).hexdigest()
for n, b in PIN.items():
    if not (SUBJ / n).is_file() or blob(SUBJ / n) != b:
        print('SUBJECT MISSING OR WRONG BLOB', n); sys.exit(2)
sys.path.insert(0, str(SUBJ))
import horus_r23_seed_sweep as S
import horus_r23_seed_sweep_control as C
REAL = S.main
BASE = S.table()  # deterministic; computed once and served to the control from here
S.table = lambda: {k: list(v) for k, v in BASE.items()}
GUARD = "any(type(x) is not int for x in tab[k])"
code = (SUBJ / 'horus_r23_seed_sweep.py').read_text()
assert code.count(GUARD) == 1

def variant(g):
    ns = {'__name__': 'v', '__file__': str(SUBJ / 'horus_r23_seed_sweep.py')}
    exec(compile(code.replace(GUARD, g), 'v', 'exec'), ns); return ns['main']

MUT = {'V': "(any(type(x) is not int for x in tab[k]) if k == 236 else any(type(x) is bool for x in tab[k]))",
       'D1': "any(x is True or type(x) in (float, type(None)) for x in tab[k])",
       'D2': "any(type(x) in (bool, float, type(None)) for x in tab[k])"}
GUARDS = {'real': REAL}
GUARDS.update((n, variant(g)) for n, g in MUT.items())

class Low:  # a kind nobody lists: compares below every cost, equal only to itself
    def __lt__(self, o): return o is not self
    def __gt__(self, o): return False
    def __le__(self, o): return True
    def __ge__(self, o): return o is self
    def __eq__(self, o): return o is self
    def __ne__(self, o): return o is not self
    def __hash__(self): return 0
    def __sub__(self, o): return 0
    def __rsub__(self, o): return 0

def run(main, tab):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            rc = main(tab)
        except Exception as e:
            return 'crash ' + type(e).__name__, 0
    return rc, sum(1 for l in buf.getvalue().splitlines() if l.startswith('claim'))

def put(s, i, v):
    t = {k: list(c) for k, c in BASE.items()}; t[s][i] = v; return t

def control_rc(main):
    S.main = main
    with contextlib.redirect_stdout(io.StringIO()):
        rc = C.main()
    S.main = REAL
    return rc

KINDS = {'NaN': lambda c: float('nan'), 'None': lambda c: None, 'float(c)': lambda c: float(c),
         'False': lambda c: False, 'Low': lambda c: Low()}
def sweep(main, kinds):
    """cells x kinds that do NOT give (2, no claim line), and how many gave a claim line"""
    bad, claims = 0, 0
    for s in sorted(BASE):
        for i in range(19):
            for k in kinds:
                rc, n = run(main, put(s, i, KINDS[k](BASE[s][i])))
                if (rc, n) != (2, 0):
                    bad += 1; claims += n > 0
    return bad, claims

ans = {}
ctl = {g: control_rc(m) for g, m in GUARDS.items()}
print('R7 control rc by guard', ctl)
v = GUARDS['V']
q1 = (ctl['real'] == 0 and ctl['V'] == 0
      and run(v, put(239, 0, float('nan')))[1] == 1 and run(v, put(239, 0, float('nan')))[0] == 1
      and run(v, put(239, 7, float(BASE[239][7]))) == (0, 1)
      and run(REAL, put(239, 0, float('nan'))) == (2, 0) and run(REAL, put(239, 7, float(BASE[239][7]))) == (2, 0))
print('Q1 V passes R7 control and is not inert:', q1)
Y = ['NaN', 'None', 'float(c)']
res = {g: {'Y': sweep(m, Y), 'False': sweep(m, ['False']), 'Low': sweep(m, ['Low'])} for g, m in GUARDS.items()}
for g in GUARDS:
    print('guard', g, ' '.join('%s bad %d of %d (with claim %d)' % (a, b[0], 190 * (3 if a == 'Y' else 1), b[1])
                               for a, b in res[g].items()))
q2 = res['real']['Y'] == (0, 0) and res['V']['Y'][0] > 0
print('Q2 Y passes on real guard and fails under V:', q2)
q3 = ctl['D1'] == 0 and res['D1']['Y'] == (0, 0) and res['D1']['False'][1] > 0 and res['D1']['Low'][1] > 0
print('Q3 D1 passes R7 control and Y, not inert on False and Low:', q3)
q4 = ctl['D2'] == 0 and res['D2']['Y'] == (0, 0) and res['D2']['False'] == (0, 0) and res['D2']['Low'][1] > 0
print('Q4 D2 passes R7 control, Y and False, not inert on Low:', q4)
q5 = res['real']['Low'] == (0, 0) and all(res[g]['Low'][0] > 0 for g in MUT)
print('Q5 Z (Low in every cell) passes the real guard and fails V, D1, D2:', q5)
ok = q1 and q2 and q3 and q4 and q5
print('PROBE', 'AS FROZEN' if ok else 'DIFFERS')
sys.exit(0 if ok else 1)
