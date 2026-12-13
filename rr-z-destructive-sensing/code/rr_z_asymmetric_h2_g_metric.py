#!/usr/bin/env python3
"""
RR-Z asymmetric H2 G-metric harness.

Purpose:
- Do not test the exact H=2 Bellman identity.
- Test whether the simple one-shot fixed-Delta H2 approximation survives symmetry break.

Metric:
    G_a = E[V1_full(post_a)] - E[one_shot(post_a)]

Control:
    Original symmetric witness should produce G_LOW ~= 0 and G_CLAMP ~= 0.
"""

from __future__ import annotations

from typing import Dict, Tuple

import numpy as np

R = 1.0
L = 0.2
D_LOW = 0.0
D_CLAMP = 0.50
EPS_G = 1e-6
EPS_BETA = 1e-6


def channel(diagonal: float) -> np.ndarray:
    off = (1.0 - diagonal) / 2.0
    matrix = np.full((3, 3), off, dtype=float)
    np.fill_diagonal(matrix, diagonal)
    return matrix


P_LOW_SYM = channel(0.40)
P_CLAMP_SYM = channel(0.80)

LOW_ASYM = np.array(
    [
        [0.46, 0.34, 0.20],
        [0.18, 0.50, 0.32],
        [0.26, 0.16, 0.58],
    ],
    dtype=float,
)

CLAMP_ASYM = np.array(
    [
        [0.86, 0.10, 0.04],
        [0.08, 0.82, 0.10],
        [0.05, 0.14, 0.81],
    ],
    dtype=float,
)

CASES = [
    ("control_symmetric_uniform", np.array([1 / 3, 1 / 3, 1 / 3], dtype=float), P_LOW_SYM, P_CLAMP_SYM),
    ("asym_uniform", np.array([1 / 3, 1 / 3, 1 / 3], dtype=float), LOW_ASYM, CLAMP_ASYM),
    ("asym_non_uniform", np.array([0.50, 0.30, 0.20], dtype=float), LOW_ASYM, CLAMP_ASYM),
    ("asym_sharp_skew", np.array([0.70, 0.20, 0.10], dtype=float), LOW_ASYM, CLAMP_ASYM),
]


def exploit_value(belief: np.ndarray) -> float:
    return float(np.max((R + L) * belief - L))


def posterior_outcomes(belief: np.ndarray, matrix: np.ndarray):
    # matrix[c, y] = P(observation y | class c)
    for y in range(3):
        unnormalized = belief * matrix[:, y]
        p_y = float(np.sum(unnormalized))
        if p_y == 0.0:
            yield 0.0, belief
        else:
            yield p_y, unnormalized / p_y


def one_step_q_values(belief: np.ndarray, p_low: np.ndarray, p_clamp: np.ndarray) -> Dict[str, float]:
    q_act = exploit_value(belief)
    q_low = -D_LOW + sum(p * exploit_value(next_belief) for p, next_belief in posterior_outcomes(belief, p_low))
    q_clamp = -D_CLAMP + sum(
        p * exploit_value(next_belief) for p, next_belief in posterior_outcomes(belief, p_clamp)
    )
    return {"ACT": q_act, "LOW": q_low, "CLAMP": q_clamp, "STOP": 0.0}


def v1_full(belief: np.ndarray, p_low: np.ndarray, p_clamp: np.ndarray) -> Tuple[float, str, Dict[str, float]]:
    q_values = one_step_q_values(belief, p_low, p_clamp)
    action = max(q_values, key=q_values.get)
    return q_values[action], action, q_values


def expected_one_shot_after(belief: np.ndarray, first_matrix: np.ndarray) -> float:
    return sum(p * exploit_value(next_belief) for p, next_belief in posterior_outcomes(belief, first_matrix))


def expected_v1_after(belief: np.ndarray, first_matrix: np.ndarray, p_low: np.ndarray, p_clamp: np.ndarray) -> float:
    total = 0.0
    for p, next_belief in posterior_outcomes(belief, first_matrix):
        value, _, _ = v1_full(next_belief, p_low, p_clamp)
        total += p * value
    return total


def case_metrics(name: str, prior: np.ndarray, p_low: np.ndarray, p_clamp: np.ndarray) -> Dict[str, float | str]:
    one_low = expected_one_shot_after(prior, p_low)
    one_clamp = expected_one_shot_after(prior, p_clamp)

    ev1_low = expected_v1_after(prior, p_low, p_low, p_clamp)
    ev1_clamp = expected_v1_after(prior, p_clamp, p_low, p_clamp)

    imm_low = one_low - D_LOW
    imm_clamp = one_clamp - D_CLAMP

    g_low = ev1_low - one_low
    g_clamp = ev1_clamp - one_clamp

    den_simple = one_clamp - one_low
    den_exact = ev1_clamp - ev1_low

    beta_simple = (imm_low - imm_clamp) / den_simple if abs(den_simple) > 1e-12 else float("nan")
    beta_exact = (imm_low - imm_clamp) / den_exact if abs(den_exact) > 1e-12 else float("nan")

    return {
        "name": name,
        "one_low": one_low,
        "one_clamp": one_clamp,
        "ev1_low": ev1_low,
        "ev1_clamp": ev1_clamp,
        "G_LOW": g_low,
        "G_CLAMP": g_clamp,
        "beta_simple": beta_simple,
        "beta_exact": beta_exact,
        "beta_shift": beta_exact - beta_simple,
        "control_or_simple_law_pass": max(abs(g_low), abs(g_clamp)) <= EPS_G,
        "material_beta_shift": abs(beta_exact - beta_simple) > EPS_BETA,
    }


def main() -> None:
    print("RR-Z Asymmetric H2 G-Metric Harness")
    print(f"EPS_G={EPS_G:.1e} EPS_BETA={EPS_BETA:.1e}")
    print()
    print(
        "case                         one_LOW      one_CLAMP    E[V1|LOW]   E[V1|CLAMP] "
        "G_LOW       G_CLAMP     beta_simple beta_exact  beta_shift pass"
    )
    for case in CASES:
        row = case_metrics(*case)
        print(
            f"{row['name']:<28s} "
            f"{row['one_low']: .12f} "
            f"{row['one_clamp']: .12f} "
            f"{row['ev1_low']: .12f} "
            f"{row['ev1_clamp']: .12f} "
            f"{row['G_LOW']: .12f} "
            f"{row['G_CLAMP']: .12f} "
            f"{row['beta_simple']: .12f} "
            f"{row['beta_exact']: .12f} "
            f"{row['beta_shift']: .12f} "
            f"{row['control_or_simple_law_pass']}"
        )


if __name__ == "__main__":
    main()
