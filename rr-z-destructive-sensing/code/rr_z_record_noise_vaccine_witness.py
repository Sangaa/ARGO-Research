#!/usr/bin/env python3
"""
THOTH RR-Z record-noise vaccine witness.

Operational garbling g_Z is applied at exploitation readout:
  usable(b,g) = prior + (1-g)*(b-prior)

The stored record remains b; only its use for ACT/exploitation is garbled.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Dict, Tuple

N = 3
PRIOR = (1.0 / N, 1.0 / N, 1.0 / N)


def channel(diag: float) -> Tuple[Tuple[float, ...], ...]:
    off = (1.0 - diag) / (N - 1)
    return tuple(tuple(diag if y == c else off for c in range(N)) for y in range(N))


def posterior_outcomes(b: Tuple[float, ...], obs_channel: Tuple[Tuple[float, ...], ...]):
    for y in range(N):
        p_y = sum(b[c] * obs_channel[y][c] for c in range(N))
        if p_y <= 1e-15:
            continue
        post = tuple((b[c] * obs_channel[y][c]) / p_y for c in range(N))
        yield p_y, post


def garble_belief(b: Tuple[float, ...], g_z: float) -> Tuple[float, ...]:
    return tuple(PRIOR[i] + (1.0 - g_z) * (b[i] - PRIOR[i]) for i in range(N))


def exploit_value(b: Tuple[float, ...], R: float, L: float) -> float:
    return max(b[k] * R - (1.0 - b[k]) * L for k in range(N))


def solve(
    *,
    g_z: float,
    R: float = 1.0,
    L: float = 0.2,
    D_clamp: float = 0.50,
    lam: float = 1.0,
    diag_low: float = 0.40,
    diag_clamp: float = 0.80,
    hmax: int = 4,
):
    low = channel(diag_low)
    clamp = channel(diag_clamp)
    rank = {"LOW": 3, "CLAMP": 2, "ACT": 1, "STOP": 0}

    def ev(b: Tuple[float, ...]) -> float:
        return exploit_value(garble_belief(b, g_z), R, L)

    @lru_cache(maxsize=None)
    def V(h: int, b: Tuple[float, ...]) -> float:
        if h == 0:
            return 0.0
        return max(q_values(h, b).values())

    def q_values(h: int, b: Tuple[float, ...]) -> Dict[str, float]:
        if h == 0:
            return {"END": 0.0}
        return {
            "ACT": ev(b) + V(h - 1, b),
            "STOP": 0.0,
            "LOW": sum(p * (ev(post) + V(h - 1, post)) for p, post in posterior_outcomes(b, low)),
            "CLAMP": -lam * D_clamp
            + sum(p * (ev(post) + V(h - 1, post)) for p, post in posterior_outcomes(b, clamp)),
        }

    actions = {}
    qs = {}
    for h in range(1, hmax + 1):
        q = q_values(h, PRIOR)
        actions[h] = max(q, key=lambda a: (q[a], rank.get(a, 0)))
        qs[h] = q
    return actions, qs


def h2_margin(g_z: float) -> float:
    _, qs = solve(g_z=g_z)
    q2 = qs[2]
    return q2["CLAMP"] - max(v for k, v in q2.items() if k != "CLAMP")


def bisect_gcrit() -> float:
    lo, hi = 0.0, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2.0
        if h2_margin(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def main() -> None:
    print("RR-Z record-noise vaccine witness")
    for g in [0.0, 0.1, 0.2, 0.3, 0.4, 0.45, 0.47, 0.48, 0.5, 0.75, 1.0]:
        actions, qs = solve(g_z=g)
        print(g, actions, {k: round(v, 6) for k, v in qs[2].items()}, "m2", round(h2_margin(g), 6))
    crit = bisect_gcrit()
    print("g_Z_crit ~=", round(crit, 12))
    print("below", solve(g_z=crit - 1e-9)[0], h2_margin(crit - 1e-9))
    print("above", solve(g_z=crit + 1e-9)[0], h2_margin(crit + 1e-9))


if __name__ == "__main__":
    main()
