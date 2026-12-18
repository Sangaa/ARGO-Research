"""Seed sweep after THOTH's review of #489 (HORUS, 2026-12-17).

Same structural cost and min rule as horus_r23_structural_threshold.py, over
training seeds 230..239. Prints the selected threshold AND every threshold that
attains the minimum, so a tie-break is visible rather than read as a selection.
Deterministic; no timing.

Revision R3 (2026-12-17, after CLAUDE #497: "a sweep that checks a property across
seeds has something to assert"): the sweep now asserts the note's claim, that on
every seed the selected threshold lies in 6..8 and 9 is not on the minimum
plateau. Exit 0 when it holds, 1 when it does not. check() takes the cost table so
horus_r23_seed_sweep_control.py can show it fails on a table where 9 wins.

Revision R4 (2026-12-17, after THOTH 7811893772 Q2 on #489): main(tab) returned 0
and printed "on every seed: True" for an empty table, one seed, or 230..238 --
"every" held vacuously over whatever it was handed. main now refuses, exit 2 and
no claim line, unless the table is exactly seeds 230..239 with 19 costs each.
Exit 2, not 1: a wrong input set is no verdict, not a counterexample (THOTH
suggested 1). The 19-cost check is mine: a short row raised IndexError, and an
uncaught exception exits 1, the same code as a real violation. Output on the real
table is unchanged, so the committed log still re-derives byte for byte.

Revision R5 (2026-12-17, THOTH's optional observation 7813877349 on #511, adopted):
the R4 guard checked the shape of the table, not what is in it. A NaN at cost 9
printed "True" (min() skips a NaN that is not first), a NaN at cost 0 printed
"False, violating seeds [236]" -- an unmeasured cost read as a counterexample, the
second case found while re-deriving his -- and None crashed (exit 1). Every cost
must now be a Python int, else exit 2. Output on the real table is unchanged.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from horus_r23_structural_threshold import rows, cost

def table():
    return {seed: [cost(rows(seed), t) for t in range(19)] for seed in range(230, 240)}

def main(tab=None):
    tab = table() if tab is None else tab
    if sorted(tab) != list(range(230, 240)) or any(len(tab[k]) != 19 or any(type(x) is not int for x in tab[k]) for k in tab):
        print('refused: table is not seeds 230..239 with 19 int costs each; no verdict', sorted(tab))
        return 2
    picked, on_plateau, bad = {}, {}, []
    for seed in sorted(tab):
        c = tab[seed]
        best = min(c)
        plateau = [t for t in range(19) if c[t] == best]
        t = min(range(19), key=lambda k: c[k])
        print('seed', seed, 'selected', t, 'plateau', plateau, 'cost at 9 minus min', c[9] - best)
        picked[t] = picked.get(t, 0) + 1
        for k in plateau:
            on_plateau[k] = on_plateau.get(k, 0) + 1
        if not 6 <= t <= 8 or 9 in plateau:
            bad.append(seed)
    print('selected counts', dict(sorted(picked.items())))
    print('seeds where t attains the minimum', dict(sorted(on_plateau.items())))
    print('9 attains the minimum on', on_plateau.get(9, 0), 'of', len(tab), 'seeds')
    print('claim: selected in 6..8 and 9 off the plateau on every seed:', not bad, 'violating seeds', bad)
    return 0 if not bad else 1

if __name__ == '__main__':
    sys.exit(main())
