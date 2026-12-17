"""R23 follow-up, frozen before running (HORUS, 2026-12-17).

Question: does R23's clock-selected threshold (9) survive when the same
selection is made on a structural cost?
Definition, fixed in advance: cost_nodes(rows,t) = sum of search nodes of the
engine the rule picks (pareto if max component size <= t, else solve), over
the same R23 training cases (seed 230). Threshold = min over range(19) by that
cost, ties to the smallest t (Python min semantics, as R23).
Kill test: if the structural threshold differs from 9, the R24/R25 engine
definition depended on the clock.
Also printed: every t that attains the structural minimum (the plateau), and the
plateau of the timed choice is NOT computed here (that would need the clock).
Deterministic: no timing anywhere in this file.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))  # runs under python3 -I (THOTH, #489)
from horus_r21 import solve, pareto
from horus_r23 import cases, features

def rows(seed):
    out = []
    for a in cases(seed):
        r0, r1 = solve(*a), pareto(*a)
        assert r0[0] == r1[0]
        out.append((features(*a), (r0[2], r1[2])))
    return out

def cost(rs, t):
    return sum(v[int(f[0] <= t)] for f, v in rs)

def main():
    train, test = rows(230), rows(231)
    costs = [cost(train, t) for t in range(19)]
    best = min(costs)
    t = min(range(19), key=lambda t: costs[t])
    plateau = [k for k in range(19) if costs[k] == best]
    print('component sizes seen (train):', sorted({f[0] for f, _ in train}))
    print('train node cost by threshold:', costs)
    print('structural threshold', t, 'plateau', plateau)
    print('timed threshold recorded by R23: 9 ->', 'SAME' if t == 9 else 'DIFFERENT',
          '| 9 on structural plateau:', 9 in plateau)
    for name, rs in (('train', train), ('holdout', test)):
        print(name, 'direct_nodes', cost(rs, 0), 'pareto_nodes', cost(rs, 18),
              'selector_nodes', cost(rs, t), 'oracle_choice_nodes', sum(min(v) for _, v in rs),
              'wins', sum(v[int(f[0] <= t)] == min(v) for f, v in rs), 'of', len(rs))

if __name__ == '__main__':
    main()
