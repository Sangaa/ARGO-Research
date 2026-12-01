#!/usr/bin/env python3
"""
RR-Z H>=3 / Dmax bounded harness.

Scope:
- SYM witness and ASYM_T1_BOTH witness.
- beta = 1.
- Bellman first-action CLAMP thresholds for H=1..6.
- Fixed-policy speed-advantage sequence A_k and partial sums S_beta.
- Nominal and near-threshold policy diagnostics for delayed and repeated CLAMP.

This script is a bounded research harness, not a global theorem prover.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Dict, Iterable, List, Tuple

import numpy as np

R = 1.0
L = 0.2
BETA = 1.0
PRIOR = np.array([1 / 3, 1 / 3, 1 / 3], dtype=float)


def channel(diagonal: float) -> np.ndarray:
    off = (1.0 - diagonal) / 2.0
    matrix = np.full((3, 3), off, dtype=float)
    np.fill_diagonal(matrix, diagonal)
    return matrix


P_LOW_SYM = channel(0.40)
P_CLAMP_SYM = channel(0.80)

P_LOW_ASYM = np.array(
    [
        [0.46, 0.34, 0.20],
        [0.18, 0.50, 0.32],
        [0.26, 0.16, 0.58],
    ],
    dtype=float,
)

P_CLAMP_ASYM = np.array(
    [
        [0.86, 0.10, 0.04],
        [0.08, 0.82, 0.10],
        [0.05, 0.14, 0.81],
    ],
    dtype=float,
)

WITNESSES = {
    "SYM": (P_LOW_SYM, P_CLAMP_SYM),
    "ASYM_T1_BOTH": (P_LOW_ASYM, P_CLAMP_ASYM),
}


def exploit_value(belief: np.ndarray) -> float:
    return float(np.max((R + L) * belief - L))


def key(belief: np.ndarray) -> Tuple[float, float, float]:
    return tuple(float(x) for x in np.round(belief, 12))


def posterior_outcomes(belief: np.ndarray, matrix: np.ndarray):
    for y in range(3):
        likelihood = matrix[:, y]
        unnormalized = belief * likelihood
        p_y = float(np.sum(unnormalized))
        if p_y == 0.0:
            yield y, 0.0, belief
        else:
            yield y, p_y, unnormalized / p_y


def solve(P_LOW: np.ndarray, P_CLAMP: np.ndarray, D_LOW: float, D_CLAMP: float, beta: float = 1.0):
    @lru_cache(maxsize=None)
    def value(horizon: int, belief_key: Tuple[float, float, float]) -> float:
        if horizon <= 0:
            return 0.0
        return max(q_values(horizon, belief_key).values())

    @lru_cache(maxsize=None)
    def q_values(horizon: int, belief_key: Tuple[float, float, float]) -> Dict[str, float]:
        belief = np.array(belief_key, dtype=float)
        if horizon <= 0:
            return {"STOP": 0.0}

        q_act = exploit_value(belief) + beta * value(horizon - 1, key(belief))

        q_low = -D_LOW
        for _y, p_y, next_belief in posterior_outcomes(belief, P_LOW):
            q_low += p_y * (exploit_value(next_belief) + beta * value(horizon - 1, key(next_belief)))

        q_clamp = -D_CLAMP
        for _y, p_y, next_belief in posterior_outcomes(belief, P_CLAMP):
            q_clamp += p_y * (exploit_value(next_belief) + beta * value(horizon - 1, key(next_belief)))

        return {"ACT": q_act, "LOW": q_low, "CLAMP": q_clamp, "STOP": 0.0}

    def best_actions(horizon: int, belief: np.ndarray):
        qs = q_values(horizon, key(belief))
        best = max(qs.values())
        actions = [name for name, value_ in qs.items() if abs(value_ - best) <= 1e-9]
        return actions, qs

    return q_values, best_actions


def first_action_threshold(P_LOW: np.ndarray, P_CLAMP: np.ndarray, horizon: int, D_LOW: float) -> float:
    def margin(D_CLAMP: float) -> float:
        q_values, _best_actions = solve(P_LOW, P_CLAMP, D_LOW, D_CLAMP, BETA)
        qs = q_values(horizon, key(PRIOR))
        return qs["CLAMP"] - max(value_ for action, value_ in qs.items() if action != "CLAMP")

    lo = 0.0
    hi = 10.0
    if margin(lo) < -1e-9:
        return float("nan")
    while margin(hi) > 0.0:
        hi *= 2.0
    for _ in range(35):
        mid = (lo + hi) / 2.0
        if margin(mid) >= 0.0:
            lo = mid
        else:
            hi = mid
    return lo


def expected_exploit_after_initial_then_low(P_INITIAL: np.ndarray | None, P_LOW: np.ndarray, k_low: int) -> float:
    states: List[Tuple[float, np.ndarray]] = [(1.0, PRIOR)]
    matrices: List[np.ndarray] = []
    if P_INITIAL is not None:
        matrices.append(P_INITIAL)
    matrices.extend([P_LOW] * k_low)

    for matrix in matrices:
        merged: Dict[Tuple[float, float, float], float] = {}
        for p_state, belief in states:
            for _y, p_y, next_belief in posterior_outcomes(belief, matrix):
                merged[key(next_belief)] = merged.get(key(next_belief), 0.0) + p_state * p_y
        states = [(probability, np.array(belief_key, dtype=float)) for belief_key, probability in merged.items()]

    return sum(p_state * exploit_value(belief) for p_state, belief in states)


def speed_advantage_sequence(P_LOW: np.ndarray, P_CLAMP: np.ndarray, max_k: int = 15):
    rows = []
    running = 0.0
    for k in range(max_k + 1):
        u_c = expected_exploit_after_initial_then_low(P_CLAMP, P_LOW, k)
        u_l = expected_exploit_after_initial_then_low(None, P_LOW, k + 1)
        a_k = u_c - u_l
        running += a_k
        rows.append((k, u_c, u_l, a_k, running))
    return rows


def reachable_after_prefix(P_LOW: np.ndarray, P_CLAMP: np.ndarray, prefix: Iterable[str]):
    states: List[Tuple[float, np.ndarray]] = [(1.0, PRIOR)]
    for action in prefix:
        matrix = P_LOW if action == "LOW" else P_CLAMP
        new_states: List[Tuple[float, np.ndarray]] = []
        for p_state, belief in states:
            for _y, p_y, next_belief in posterior_outcomes(belief, matrix):
                new_states.append((p_state * p_y, next_belief))
        states = new_states
    return states


def repeated_clamp_after_initial(P_LOW: np.ndarray, P_CLAMP: np.ndarray, horizon: int, D_LOW: float, D_CLAMP: float) -> int:
    _q_values, best_actions = solve(P_LOW, P_CLAMP, D_LOW, D_CLAMP, BETA)
    count = 0
    for p_state, belief in reachable_after_prefix(P_LOW, P_CLAMP, ["CLAMP"]):
        stack = [(horizon - 1, belief, p_state)]
        while stack:
            h, current_belief, p_node = stack.pop()
            if h <= 0:
                continue
            actions, _qs = best_actions(h, current_belief)
            if "CLAMP" in actions:
                count += 1
                continue
            action = actions[0]
            if action == "LOW":
                for _y, p_y, next_belief in posterior_outcomes(current_belief, P_LOW):
                    stack.append((h - 1, next_belief, p_node * p_y))
            elif action == "ACT":
                stack.append((h - 1, current_belief, p_node))
    return count


def delayed_clamp_after_low_prefix(P_LOW: np.ndarray, P_CLAMP: np.ndarray, horizon: int, D_LOW: float, D_CLAMP: float, max_lows: int = 4):
    _q_values, best_actions = solve(P_LOW, P_CLAMP, D_LOW, D_CLAMP, BETA)
    out = []
    for n_low in range(1, min(max_lows, horizon - 1) + 1):
        found = False
        for _p_state, belief in reachable_after_prefix(P_LOW, P_CLAMP, ["LOW"] * n_low):
            actions, _qs = best_actions(horizon - n_low, belief)
            if "CLAMP" in actions:
                found = True
                break
        out.append((n_low, found))
    return out


def main() -> None:
    print("RR-Z H>=3 / Dmax bounded harness")
    print("beta=1, horizons=1..6 for full Bellman thresholds, A_k through k=15")

    for witness_name, (P_LOW, P_CLAMP) in WITNESSES.items():
        print(f"\n== {witness_name} ==")
        for D_LOW in (0.0, 0.05):
            thresholds = [first_action_threshold(P_LOW, P_CLAMP, h, D_LOW) for h in range(1, 7)]
            print(f"D_LOW={D_LOW:.2f} thresholds H1..H6: " + ", ".join(f"{x:.6f}" for x in thresholds))

        rows = speed_advantage_sequence(P_LOW, P_CLAMP, 15)
        print("A_k/S_beta selected rows:")
        for k, u_c, u_l, a_k, running in rows:
            if k in (0, 1, 4, 5, 6, 8, 9, 15):
                print(f"  k={k:02d} U_C={u_c:.12f} U_L={u_l:.12f} A_k={a_k:.12f} S={running:.12f}")

        for D_LOW in (0.0, 0.05):
            threshold_h6 = first_action_threshold(P_LOW, P_CLAMP, 6, D_LOW)
            for label, D_CLAMP in (("nominal_D_0_5", 0.5), ("near_H6_threshold", threshold_h6 - 1e-5)):
                repeated = repeated_clamp_after_initial(P_LOW, P_CLAMP, 6, D_LOW, D_CLAMP)
                delayed = delayed_clamp_after_low_prefix(P_LOW, P_CLAMP, 6, D_LOW, D_CLAMP, 4)
                print(
                    f"policy {label} D_LOW={D_LOW:.2f} D_CLAMP={D_CLAMP:.6f}: "
                    f"repeated_CLAMP_after_initial_count={repeated}; delayed={delayed}"
                )


if __name__ == "__main__":
    main()
