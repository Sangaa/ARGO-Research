#!/usr/bin/env python3
"""
RR-Z beta temporal discount vaccine witness.

Witness-local finite-horizon model.
No intrinsic information reward.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Dict, Tuple

import numpy as np

# Frozen witness parameters
PRIOR = np.array([1 / 3, 1 / 3, 1 / 3], dtype=float)
R = 1.0
L = 0.2
LAMBDA_D = 1.0
D_LOW = 0.0
D_CLAMP = 0.50
DIAG_LOW = 0.40
DIAG_CLAMP = 0.80


def channel(diagonal: float) -> np.ndarray:
    off = (1.0 - diagonal) / 2.0
    matrix = np.full((3, 3), off, dtype=float)
    np.fill_diagonal(matrix, diagonal)
    return matrix


P_LOW = channel(DIAG_LOW)
P_CLAMP = channel(DIAG_CLAMP)


def exploit_value(belief: np.ndarray) -> float:
    return float(np.max((R + L) * belief - L))


def posterior_outcomes(belief: np.ndarray, matrix: np.ndarray):
    # matrix[c, y] = P(Y=y | C=c)
    for y in range(3):
        likelihood = matrix[:, y]
        unnormalized = belief * likelihood
        p_y = float(np.sum(unnormalized))
        if p_y == 0.0:
            yield 0.0, belief
        else:
            yield p_y, unnormalized / p_y


def key(belief: np.ndarray) -> Tuple[float, float, float]:
    return tuple(float(x) for x in np.round(belief, 12))


def solve(beta: float):
    @lru_cache(maxsize=None)
    def value(horizon: int, belief_key: Tuple[float, float, float]) -> float:
        if horizon == 0:
            return 0.0
        q_values = q_values_at(horizon, belief_key)
        return max(q_values.values())

    def q_values_at(horizon: int, belief_key: Tuple[float, float, float]) -> Dict[str, float]:
        belief = np.array(belief_key, dtype=float)
        if horizon == 0:
            return {"STOP": 0.0}

        q_act = exploit_value(belief) + beta * value(horizon - 1, key(belief))

        q_low = -LAMBDA_D * D_LOW
        for p_y, next_belief in posterior_outcomes(belief, P_LOW):
            q_low += p_y * (
                exploit_value(next_belief) + beta * value(horizon - 1, key(next_belief))
            )

        q_clamp = -LAMBDA_D * D_CLAMP
        for p_y, next_belief in posterior_outcomes(belief, P_CLAMP):
            q_clamp += p_y * (
                exploit_value(next_belief) + beta * value(horizon - 1, key(next_belief))
            )

        return {
            "ACT": q_act,
            "LOW": q_low,
            "CLAMP": q_clamp,
            "STOP": 0.0,
        }

    return q_values_at


def best_action(q_values: Dict[str, float]) -> str:
    return max(q_values, key=q_values.get)


def margin_clamp(q_values: Dict[str, float]) -> float:
    return q_values["CLAMP"] - max(v for k, v in q_values.items() if k != "CLAMP")


def main() -> None:
    beta_values = [
        1.0,
        0.9,
        0.75,
        0.5,
        0.25,
        0.1,
        0.05,
        0.041666666667,
        0.04,
        0.02,
        0.0,
    ]

    print("RR-Z Beta Discount Vaccine")
    print("Frozen witness: diag_low=0.40, diag_clamp=0.80, D_CLAMP=0.50, R=1.0, L=0.2")
    print()

    for beta in beta_values:
        q_values_at = solve(beta)
        q1 = q_values_at(1, key(PRIOR))
        q2 = q_values_at(2, key(PRIOR))
        print(
            f"beta={beta:.12f} "
            f"H1={best_action(q1):>5s} "
            f"H2={best_action(q2):>5s} "
            f"H2_margin={margin_clamp(q2): .12f} "
            f"Q2_LOW={q2['LOW']:.12f} "
            f"Q2_CLAMP={q2['CLAMP']:.12f}"
        )

    # Analytic simplification at the witness:
    # H=1: LOW = 0.28, CLAMP = 0.26.
    # At H=2:
    # Q_LOW   = 0.28 + beta * 0.28
    # Q_CLAMP = 0.26 + beta * 0.76
    # Solve 0.26 + 0.76 beta = 0.28 + 0.28 beta.
    beta_crit = (0.28 - 0.26) / (0.76 - 0.28)
    print()
    print(f"beta_crit = {beta_crit:.12f}")
    print("Survival: beta > beta_crit -> H1 LOW, H2 CLAMP")
    print("Collapse: beta <= beta_crit -> H1 LOW, H2 LOW/tie boundary")


if __name__ == "__main__":
    main()
