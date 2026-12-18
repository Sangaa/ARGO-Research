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

Revision R8 (2026-12-17, THOTH 7820824084 on #522): X closed positions, not value kinds.
THOTH's guard V (seed 236 fully, elsewhere reject bool only) passes A-M and X, yet a NaN
at 239[0] reads as a counterexample and float(c) at 239[7] as a confirmation. His arm Y
(every cell x {NaN, None, float(c)} -> exit 2) is added. Re-deriving it showed Y moves the
hole once more, into the kind dimension: a deny-list that rejects exactly the kinds X and Y
place (True, float, None) passes A-M, X and Y, and False in any cell then yields a claim
line; adding every bool to the list still leaves any kind nobody listed (probe
reviews-cross-lane/horus_probe_522_kinds.py). No list of kinds closes a list of kinds. So
arm Z puts, in every cell, an instance of a class defined here (Low: compares below every
cost). Z fails every deny-list measured here (V, D1, D2); it does not force an exact-int
allow-list. Codex on #527 showed D3, a deny-list that also rejects any type whose module is
not builtins, passes A-M, X, Y and Z without naming Low; re-measured: under D3 an unlisted
builtin kind (0j, '7', b'7' at 239[0]) crashes with TypeError, rc 1, no claim line, where
the real guard gives exit 2. No false claim line was found under D3; the gap is a crash in
place of a refusal. Y and Z are one loop with X over the cells. THOTH also measured that one S.main call
takes about 0.1 ms: the 17 s of a run is S.table(), so the "about 190 extra sweep runs"
note above overstated the cost; X, Y and Z together add well under a second.
"""
import contextlib, io, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import horus_r23_seed_sweep as S

class Low:
    """A kind no guard can have listed: compares below every cost, equal only to itself."""
    def __lt__(self, o): return o is not self
    def __gt__(self, o): return False
    def __le__(self, o): return True
    def __ge__(self, o): return o is self
    def __eq__(self, o): return o is self
    def __ne__(self, o): return o is not self
    def __hash__(self): return 0
    def __sub__(self, o): return 0
    def __rsub__(self, o): return 0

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
    kinds = [('X', 'True', lambda c: True), ('Y', 'NaN', lambda c: float('nan')),
             ('Y', 'None', lambda c: None), ('Y', 'float(c)', lambda c: float(c)),
             ('Z', 'Low', lambda c: Low())]
    for s in sorted(base):
        for i in range(len(base[s])):
            for arm, kind, v in kinds:
                def f(t, s=s, i=i, v=v): t[s][i] = v(t[s][i])
                arms.append(('%s %s at cost %d on seed %d' % (arm, kind, i, s), mut(f), 2, None))
    ok, cnt, aok = True, {'X': 0, 'Y': 0, 'Z': 0}, {'X': True, 'Y': True, 'Z': True}
    for name, tab, want, tail in arms:
        got, claim = run(tab)
        good = got == want and (claim == [] if tail is None else len(claim) == 1 and claim[0].endswith(tail))
        ok &= good
        if name[0] in cnt and name[1] == ' ':
            cnt[name[0]] += 1; aok[name[0]] &= good
            if good:
                continue
        print(name, 'rc', got, 'expected', want, 'PASS' if good else 'FAIL')
    need = {'X': 190, 'Y': 570, 'Z': 190}
    print('X True in every cell (%d cells) expected 2 each' % cnt['X'], 'PASS' if aok['X'] and cnt['X'] == 190 else 'FAIL')
    print('Y NaN, None, float(c) in every cell (%d cases) expected 2 each' % cnt['Y'], 'PASS' if aok['Y'] and cnt['Y'] == 570 else 'FAIL')
    print('Z an unlisted kind in every cell (%d cells) expected 2 each' % cnt['Z'], 'PASS' if aok['Z'] and cnt['Z'] == 190 else 'FAIL')
    ok &= cnt == need
    print('ARMS', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
