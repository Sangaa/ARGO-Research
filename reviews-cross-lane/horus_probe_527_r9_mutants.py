"""HORUS probe: arms W and U of the R9 seed-sweep control can fail, 2026-12-18.

SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
Exposure order: THOTH's delta review of #527 (7822559416, his probe and log), the merged
sweep (e836bb9d) and R8 control (8b3ac114), Codex 4969457170; then this probe was written,
then R9 was run against it. Frozen before the first run:
Q1 D3 (Codex) and ISNB ('not isinstance(x, int) or type(x) is bool') both pass the R8
   control: rc 0 each. That is the hole each arm is for.
Q2 Under ISNB, LowInt(c) in each of the 190 cells gives a claim line every time (a false
   verdict line, not a crash): rc 1 in 160 cells, rc 0 in 30.
Q3 R9 control: real guard rc 0; D3 rc 1; NOSTR (THOTH: lets str through) rc 1; ISNB rc 1.
Q4 Each arm is load-bearing: R9 without W passes D3 (rc 0); R9 without U passes ISNB (rc 0).
Q5 THOTH's process-boundary finding, re-run: the sweep as a script under D3 with '7' at
   239[0] exits 1 with no claim line; the real guard exits 2 on the same table.
Exit 0 all as frozen; 1 any differs; 2 a pinned subject blob missing or moved.
Usage: python3 -I -B reviews-cross-lane/horus_probe_527_r9_mutants.py <repo root>
"""
import contextlib, hashlib, io, os, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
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
S.table = lambda: {k: list(v) for k, v in BASE.items()}
GUARD = "any(type(x) is not int for x in tab[k])"
code = (SUBJ / 'horus_r23_seed_sweep.py').read_text()
assert code.count(GUARD) == 1
GUARDS = {'D3': "any(type(x) in (bool, float, type(None)) or type(x).__module__ != 'builtins' for x in tab[k])",
          'NOSTR': "any(type(x) is not int and type(x) is not str for x in tab[k])",
          'ISNB': "any(not isinstance(x, int) or type(x) is bool for x in tab[k])"}
def variant(g):
    ns = {'__name__': 'v', '__file__': str(SUBJ / 'horus_r23_seed_sweep.py')}
    exec(compile(code.replace(GUARD, g), 'v', 'exec'), ns); return ns['main']
G = {'real': REAL, **{k: variant(v) for k, v in GUARDS.items()}}
def quiet(f, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a, **k)
def under(g, f, *a, **k):
    S.main = G[g]
    try:
        return quiet(f, *a, **k)
    finally:
        S.main = REAL

q1 = {g: under(g, R8.main) for g in ('D3', 'ISNB')}
print('Q1 R8 control rc by guard', q1)
claims, split = 0, {}
for s in sorted(BASE):
    for i in range(19):
        t = {k: list(v) for k, v in BASE.items()}; t[s][i] = R9.LowInt(t[s][i])
        S.main = G['ISNB']
        rc, cl = R8.run(t)
        S.main = REAL
        claims += len(cl) == 1
        split[rc] = split.get(rc, 0) + 1
print('Q2 ISNB, LowInt in each cell: claim lines in', claims, 'of 190 cells; rc counts', dict(sorted(split.items())))
q3 = {g: under(g, R9.main) for g in ('real', 'D3', 'NOSTR', 'ISNB')}
print('Q3 R9 control rc by guard', q3)
q4 = {'no W, D3': under('D3', R9.main, arms=('R8', 'U')), 'no U, ISNB': under('ISNB', R9.main, arms=('R8', 'W'))}
print('Q4 R9 with one arm removed', q4)
def script(guard, cell):
    src = code if guard is None else code.replace(GUARD, guard)
    hook = "_T = table\ndef table():\n    t = _T()\n    t[239][0] = %r\n    return t\nif __name__ == '__main__':" % cell
    src = src.replace("if __name__ == '__main__':", hook)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / 'sweep_variant.py'; p.write_text(src)
        r = subprocess.run([sys.executable, '-B', str(p)], capture_output=True, text=True,
                           env=dict(os.environ, PYTHONPATH=str(SUBJ)), cwd=d)
    return r.returncode, sum(1 for l in r.stdout.splitlines() if l.startswith('claim'))
q5 = {'D3': script(GUARDS['D3'], '7'), 'real': script(None, '7')}
print("Q5 sweep as a script, '7' at 239[0]: (rc, claim lines) by guard", q5)
ok = (q1 == {'D3': 0, 'ISNB': 0} and claims == 190 and split == {0: 30, 1: 160}
      and q3 == {'real': 0, 'D3': 1, 'NOSTR': 1, 'ISNB': 1}
      and q4 == {'no W, D3': 0, 'no U, ISNB': 0} and q5 == {'D3': (1, 0), 'real': (2, 0)})
print('PROBE', 'AS FROZEN' if ok else 'DIFFERS')
sys.exit(0 if ok else 1)
