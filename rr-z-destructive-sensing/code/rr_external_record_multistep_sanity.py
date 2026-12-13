#!/usr/bin/env python3
"""
THOTH RR external-record multi-step sanity model.

Purpose:
  Test whether LOW at H=1 can become CLAMP at H=2 when
  the model explicitly contains repeated external exploitation.

No intrinsic information reward is used.
"""

from __future__ import annotations

import itertools
from functools import lru_cache
from typing import Dict, Tuple

N = 3
PRIOR = (1.0 / N, 1.0 / N, 1.0 / N)


def channel(diag: float) -> Tuple[Tuple[float, ...], ...]:
    off = (1.0 - diag) / (N - 1)
    rows = []
    for y in range(N):
        row = []
        for c in range(N):
            row.append(diag if y == c else off)
        rows.append(tuple(row))
    return tuple(rows)


def posterior_outcomes(b: Tuple[float, ...], obs_channel: Tuple[Tuple[float, ...], ...]):
    for y in range(N):
        p_y = sum(b[c] * obs_channel[y][c] for c in range(N))
        if p_y <= 1e-15:
            continue
        post = tuple((b[c] * obs_channel[y][c]) / p_y for c in range(N))
        yield p_y, post


def exploit_value(b: Tuple[float, ...], R: float, L: float) -> float:
    return max(b[k] * R - (1.0 - b[k]) * L for k in range(N))


def solve(
    *,
    R: float,
    L: float,
    D_clamp: float,
    lam: float = 1.0,
    diag_low: float = 0.40,
    diag_clamp: float = 0.80,
    hmax: int = 4,
):
    low = channel(diag_low)
    clamp = channel(diag_clamp)
    rank = {"LOW": 3, "CLAMP": 2, "ACT": 1, "STOP": 0}

    @lru_cache(maxsize=None)
    def V(h: int, b: Tuple[float, ...]) -> float:
        if h == 0:
            return 0.0
        q = q_values(h, b)
        return max(q.values())

    def q_values(h: int, b: Tuple[float, ...]) -> Dict[str, float]:
        if h == 0:
            return {"END": 0.0}

        q: Dict[str, float] = {}
        q["ACT"] = exploit_value(b, R, L) + V(h - 1, b)
        q["STOP"] = 0.0
        q["LOW"] = sum(
            p * (exploit_value(post, R, L) + V(h - 1, post))
            for p, post in posterior_outcomes(b, low)
        )
        q["CLAMP"] = -lam * D_clamp + sum(
            p * (exploit_value(post, R, L) + V(h - 1, post))
            for p, post in posterior_outcomes(b, clamp)
        )
        return q

    actions = {}
    qs = {}
    for h in range(1, hmax + 1):
        q = q_values(h, PRIOR)
        act = max(q, key=lambda a: (q[a], rank.get(a, 0)))
        actions[h] = act
        qs[h] = q
    return actions, qs


def main() -> None:
    print("BASELINE")
    actions, qs = solve(R=1.0, L=0.2, D_clamp=0.50, lam=1.0, diag_low=0.40, diag_clamp=0.80)
    print("actions:", actions)
    for h in sorted(qs):
        print("H=", h, {k: round(v, 6) for k, v in qs[h].items()})

    total = 0
    witnesses = 0
    first_examples = []
    for diag_low, diag_clamp, R, L, D in itertools.product(
        [0.35, 0.40, 0.45, 0.50, 0.55, 0.60],
        [0.70, 0.75, 0.80, 0.85, 0.90, 0.95],
        [0.5, 1.0, 2.0, 3.0],
        [0.1, 0.2, 0.5, 1.0, 2.0],
        [0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0, 1.5, 2.0],
    ):
        if diag_clamp <= diag_low:
            continue
        total += 1
        actions, qs = solve(
            R=R,
            L=L,
            D_clamp=D,
            lam=1.0,
            diag_low=diag_low,
            diag_clamp=diag_clamp,
        )
        if actions[1] == "LOW" and actions[2] == "CLAMP":
            witnesses += 1
            if len(first_examples) < 5:
                first_examples.append((diag_low, diag_clamp, R, L, D, actions))

    print("GRID")
    print("tested:", total)
    print("LOW_H1_TO_CLAMP_H2:", witnesses)
    print("examples:", first_examples)


if __name__ == "__main__":
    main()
