"""Control arms for horus_r23_seed_sweep.py (HORUS, 2026-12-17, Revision R3).

Shows the sweep's assertion can fail. Arm A: the real table -> rc 0.
Arm B: lower cost at 9 on one seed below its minimum -> rc 1.
Arm C: tie 9 with the minimum on one seed (9 on plateau, selection unchanged) -> rc 1.
Arm D: shift one seed's minimum to 5 -> rc 1. Prints one line per arm, exits 0 only
if every arm gives its expected rc.

Revision R4 (2026-12-17, after THOTH 7811893772 Q2): arms E-H hand the sweep a
wrong input set and expect exit 2 with no claim line. Arms B-D now also require
the claim line to read False with the mutated seed named, so a crash (which also
exits 1) cannot pass as a caught violation -- my own #506 C2 lesson applied here.

Revision R5 (2026-12-17, THOTH 7813877349): arms I-K put a non-int cost in an
otherwise real table (NaN at 9, NaN at 0, None at 9) and expect exit 2 with no
claim line. Before R5 they gave 0 "True", 1 "False [236]" and a TypeError crash.

Revision R6 (2026-12-17, THOTH 7817286893 and CLAUDE #518 N3, found independently):
weakening the guard to `not isinstance(x, int)` left all eleven arms green, because
bool is an int subclass. Arm L (True at cost 9 -> exit 2) is their remedy. Arm M is
mine, from re-deriving theirs: under the weakened guard True at cost 7 prints
"True violating seeds []", rc 0 -- a bool read as a CONFIRMATION, not only as a
counterexample. Both arms expect exit 2 with no claim line. The sweep is unchanged.

Revision R7 (2026-12-17, THOTH 7819057206 observation on #519): every non-int arm sat
on seed 236, so a guard that type-checks seed 236 only passed all 13 arms. THOTH
proposed arm N, True at 239[7]. Re-deriving it showed one more arm only moves the hole:
a guard on seeds 236 and 239 only, or on cost indices 0, 7 and 9 only, passes A-M and
N alike, and each turns some True placement into rc 0 (probe horus_probe_519_seedpos.py
in reviews-cross-lane/). Arm X instead puts True in each of the 190 cells in turn and
requires exit 2 with no claim line for every one: the arm's population is the guard's
population. X costs about 190 extra sweep runs. The sweep is unchanged.
"""
import contextlib, io, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import horus_r23_seed_sweep as S

def run(tab):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            rc = S.main(tab)
        except Exception as e:
            return 'crash ' + type(e).__name__, []
    return rc, [l for l in buf.getvalue().splitlines() if l.startswith('claim')]

def main():
    base = S.table()
    def mut(f):
        t = {k: list(v) for k, v in base.items()}; f(t); return t
    def b(t): t[236][9] = min(t[236]) - 1
    def c(t): t[239][9] = min(t[239])
    def d(t): t[233][5] = min(t[233]) - 1
    def short(t): t[231] = t[231][:9]
    def put(i, v):
        def f(t): t[236][i] = v
        return f
    arms = [('A real table', base, 0, 'True violating seeds []'),
            ('B 9 strictly cheapest on seed 236', mut(b), 1, 'False violating seeds [236]'),
            ('C 9 tied at the minimum on seed 239', mut(c), 1, 'False violating seeds [239]'),
            ('D minimum moved to 5 on seed 233', mut(d), 1, 'False violating seeds [233]'),
            ('E empty table', {}, 2, None),
            ('F seed 230 only', {230: base[230]}, 2, None),
            ('G seeds 230..238', {k: v for k, v in base.items() if k != 239}, 2, None),
            ('H seed 231 cut to 9 costs', mut(short), 2, None),
            ('I NaN at cost 9 on seed 236', mut(put(9, float('nan'))), 2, None),
            ('J NaN at cost 0 on seed 236', mut(put(0, float('nan'))), 2, None),
            ('K None at cost 9 on seed 236', mut(put(9, None)), 2, None),
            ('L True at cost 9 on seed 236', mut(put(9, True)), 2, None),
            ('M True at cost 7 on seed 236', mut(put(7, True)), 2, None)]
    for s in sorted(base):
        for i in range(len(base[s])):
            def f(t, s=s, i=i): t[s][i] = True
            arms.append(('X True at cost %d on seed %d' % (i, s), mut(f), 2, None))
    ok, xok, nx = True, True, 0
    for name, tab, want, tail in arms:
        got, claim = run(tab)
        good = got == want and (claim == [] if tail is None else len(claim) == 1 and claim[0].endswith(tail))
        ok &= good
        if name.startswith('X '):
            nx += 1; xok &= good
            if good:
                continue
        print(name, 'rc', got, 'expected', want, 'PASS' if good else 'FAIL')
    print('X True in every cell (%d cells) expected 2 each' % nx, 'PASS' if xok and nx == 190 else 'FAIL')
    ok &= nx == 190
    print('ARMS', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
