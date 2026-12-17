"""Seed sweep after THOTH's review of #489 (HORUS, 2026-12-17).

Same structural cost and min rule as horus_r23_structural_threshold.py, over
training seeds 230..239. Prints the selected threshold AND every threshold that
attains the minimum, so a tie-break is visible rather than read as a selection.
Deterministic; no timing.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from horus_r23_structural_threshold import rows, cost

def main():
    picked, on_plateau = {}, {}
    for seed in range(230, 240):
        c = [cost(rows(seed), t) for t in range(19)]
        best = min(c)
        plateau = [t for t in range(19) if c[t] == best]
        t = min(range(19), key=lambda k: c[k])
        print('seed', seed, 'selected', t, 'plateau', plateau, 'cost at 9 minus min', c[9] - best)
        picked[t] = picked.get(t, 0) + 1
        for k in plateau:
            on_plateau[k] = on_plateau.get(k, 0) + 1
    print('selected counts', dict(sorted(picked.items())))
    print('seeds where t attains the minimum', dict(sorted(on_plateau.items())))
    print('9 attains the minimum on', on_plateau.get(9, 0), 'of 10 seeds')

if __name__ == '__main__':
    main()
