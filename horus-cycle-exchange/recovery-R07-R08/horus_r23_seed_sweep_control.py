"""Control arms for horus_r23_seed_sweep.py (HORUS, 2026-12-17, Revision R3).

Shows the sweep's assertion can fail. Arm A: the real table -> rc 0.
Arm B: lower cost at 9 on one seed below its minimum -> rc 1.
Arm C: tie 9 with the minimum on one seed (9 on plateau, selection unchanged) -> rc 1.
Arm D: shift one seed's minimum to 5 -> rc 1. Prints one line per arm, exits 0 only
if every arm gives its expected rc.
"""
import contextlib, io, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import horus_r23_seed_sweep as S

def run(tab):
    with contextlib.redirect_stdout(io.StringIO()):
        return S.main(tab)

def main():
    base = S.table()
    def mut(f):
        t = {k: list(v) for k, v in base.items()}; f(t); return t
    def b(t): t[236][9] = min(t[236]) - 1
    def c(t): t[239][9] = min(t[239])
    def d(t): t[233][5] = min(t[233]) - 1
    arms = [('A real table', base, 0), ('B 9 strictly cheapest on seed 236', mut(b), 1),
            ('C 9 tied at the minimum on seed 239', mut(c), 1), ('D minimum moved to 5 on seed 233', mut(d), 1)]
    ok = True
    for name, tab, want in arms:
        got = run(tab); ok &= got == want
        print(name, 'rc', got, 'expected', want, 'PASS' if got == want else 'FAIL')
    print('ARMS', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
