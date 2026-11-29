#!/usr/bin/env python3
"""
THOTH RR-Z decay vaccine witness script.

Purpose:
  Test external-record confidence decay around the certified RR-Z witness.

No intrinsic information reward is used.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Dict, Tuple

N = 3
PRIOR = (1.0 / N, 1.0 / N, 1.0 / N)


def channel(diag: float) -> Tuple[Tuple[float, ...], ...]:
    off = (1.0 - diag) / (N - 1)
    return tuple(
        tuple(diag if y == c else off for c in range(N))
        for y in range(N)
    )


def posterior_outcomes(b: Tuple[float, ...], obs_channel: Tuple[Tuple[float, ...], ...]):
    for y in range(N):
        p_y = sum(b[c] * obs_channel[y][c] for c in range(N))
        if p_y <= 1e-15:
            continue
        post = tuple((b[c] * obs_channel[y][c]) / p_y for c in range(N))
        yield p_y, post


def exploit_value(b: Tuple[float, ...], R: float, L: float) -> float:
    return max(b[k] * R - (1.0 - b[k]) * L for k in range(N))


def decay_b(b: Tuple[float, ...], gamma: float) -> Tuple[float, ...]:
    return tuple(PRIOR[i] + gamma * (b[i] - PRIOR[i]) for i in range(N))


def solve(
    *,
    gamma: float,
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

    @lru_cache(maxsize=None)
    def V(h: int, b: Tuple[float, ...]) -> float:
        if h == 0:
            return 0.0
        return max(q_values(h, b).values())

    def q_values(h: int, b: Tuple[float, ...]) -> Dict[str, float]:
        if h == 0:
            return {"END": 0.0}

        q: Dict[str, float] = {}
        q["ACT"] = exploit_value(b, R, L) + V(h - 1, decay_b(b, gamma))
        q["STOP"] = 0.0
        q["LOW"] = sum(
            p * (exploit_value(post, R, L) + V(h - 1, decay_b(post, gamma)))
            for p, post in posterior_outcomes(b, low)
        )
        q["CLAMP"] = -lam * D_clamp + sum(
            p * (exploit_value(post, R, L) + V(h - 1, decay_b(post, gamma)))
            for p, post in posterior_outcomes(b, clamp)
        )
        return q

    actions = {}
    qs = {}
    for h in range(1, hmax + 1):
        q = q_values(h, PRIOR)
        actions[h] = max(q, key=lambda a: (q[a], rank.get(a, 0)))
        qs[h] = q
    return actions, qs


def h2_margin(gamma: float) -> float:
    _, qs = solve(gamma=gamma)
    q = qs[2]
    return q["CLAMP"] - max(v for k, v in q.items() if k != "CLAMP")


def main() -> None:
    print("RR-Z DECAY VACCINE — WITNESS")
    print("gamma, H1_action, H2_action, H2_CLAMP_minus_next_best")
    for gamma in [1.0, 0.95, 0.90, 0.85, 0.80, 0.75, 0.70, 0.65, 0.60, 0.55, 0.50, 0.40, 0.30, 0.20, 0.18, 0.15, 0.10, 0.0]:
        actions, _ = solve(gamma=gamma)
        print(f"{gamma:.6f}, {actions[1]}, {actions[2]}, {h2_margin(gamma):.6f}")

    lo = 0.0
    hi = 1.0
    for _ in range(80):
        mid = (lo + hi) / 2.0
        if h2_margin(mid) > 0:
            hi = mid
        else:
            lo = mid

    gamma_crit = hi
    print("gamma_crit_approx", f"{gamma_crit:.12f}")
    actions_low, qs_low = solve(gamma=gamma_crit - 1e-9)
    actions_high, qs_high = solve(gamma=gamma_crit + 1e-9)
    print("below", actions_low, h2_margin(gamma_crit - 1e-9))
    print("above", actions_high, h2_margin(gamma_crit + 1e-9))


if __name__ == "__main__":
    main()
