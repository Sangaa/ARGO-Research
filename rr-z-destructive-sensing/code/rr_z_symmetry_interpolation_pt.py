#!/usr/bin/env python3
"""
RR-Z symmetry interpolation P(t) harness.

Purpose:
- Test whether the symmetric witness is isolated or locally stable.
- Use small-t slope diagnostics G(t)/t rather than an absolute EPS_G gate.
- Run BOTH and LOW_ONLY interpolation arms.

Witness-local finite-horizon model.
No intrinsic information reward.
"""

from __future__ import annotations

from typing import Dict, Iterable, Tuple

import numpy as np

R = 1.0
L = 0.2
D_LOW = 0.0
D_CLAMP = 0.50
EPS_ACTION = 1e-6
EPS_ZERO = 1e-12
EPS_G = 1e-6

PRIOR = np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0], dtype=float)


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

GRID = [0.0, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 0.05, 0.10, 0.25, 0.50, 0.75, 1.0]
SMALL_T = {1e-6, 1e-5, 1e-4, 1e-3}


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


def expected_one_shot(belief: np.ndarray, matrix: np.ndarray) -> float:
    return float(sum(p_y * exploit_value(next_belief) for p_y, next_belief in posterior_outcomes(belief, matrix)))


def v1_full(belief: np.ndarray, p_low: np.ndarray, p_clamp: np.ndarray) -> float:
    q_act = exploit_value(belief)
    q_low = -D_LOW + expected_one_shot(belief, p_low)
    q_clamp = -D_CLAMP + expected_one_shot(belief, p_clamp)
    return max(q_act, q_low, q_clamp, 0.0)


def expected_v1_after_first(belief: np.ndarray, first_matrix: np.ndarray, p_low: np.ndarray, p_clamp: np.ndarray) -> float:
    return float(
        sum(
            p_y * v1_full(next_belief, p_low, p_clamp)
            for p_y, next_belief in posterior_outcomes(belief, first_matrix)
        )
    )


def best_action_and_margin(q_values: Dict[str, float]) -> Tuple[str, float]:
    sorted_items = sorted(q_values.items(), key=lambda item: item[1], reverse=True)
    return sorted_items[0][0], sorted_items[0][1] - sorted_items[1][1]


def classify_small_t(rows: Iterable[Dict[str, object]]) -> str:
    small_rows = [r for r in rows if r["t"] in SMALL_T]
    positive_slopes = [float(r["s_LOW"]) for r in small_rows if float(r["G_LOW"]) > EPS_ZERO]
    if len(positive_slopes) == len(small_rows):
        ratio = max(positive_slopes) / min(positive_slopes)
        if ratio <= 10.0:
            return "ISOLATED_DIRECTION"
    if all(abs(float(r["G_LOW"])) <= EPS_ZERO and abs(float(r["G_CLAMP"])) <= EPS_ZERO for r in small_rows):
        return "STABLE_NEIGHBORHOOD_ON_TESTED_GRID"
    return "AMBIGUOUS"


def metrics(arm: str, t: float) -> Dict[str, object]:
    p_low = (1.0 - t) * P_LOW_SYM + t * P_LOW_ASYM
    if arm == "BOTH":
        p_clamp = (1.0 - t) * P_CLAMP_SYM + t * P_CLAMP_ASYM
    elif arm == "LOW_ONLY":
        p_clamp = P_CLAMP_SYM
    else:
        raise ValueError(f"unknown arm: {arm}")

    one_low = expected_one_shot(PRIOR, p_low)
    one_clamp = expected_one_shot(PRIOR, p_clamp)
    ev1_low = expected_v1_after_first(PRIOR, p_low, p_low, p_clamp)
    ev1_clamp = expected_v1_after_first(PRIOR, p_clamp, p_low, p_clamp)
    g_low = ev1_low - one_low
    g_clamp = ev1_clamp - one_clamp

    q_act = exploit_value(PRIOR)
    q_low = -D_LOW + one_low
    q_clamp = -D_CLAMP + one_clamp
    q_values = {"ACT": q_act, "LOW": q_low, "CLAMP": q_clamp, "STOP": 0.0}
    h1_best, h1_margin = best_action_and_margin(q_values)

    numerator = q_low - q_clamp
    denom_simple = one_clamp - one_low
    denom_exact = ev1_clamp - ev1_low
    beta_simple = numerator / denom_simple if abs(denom_simple) > 1e-15 else float("inf")
    beta_exact = numerator / denom_exact if abs(denom_exact) > 1e-15 else float("inf")
    beta_shift = beta_exact - beta_simple

    pattern_valid = h1_best == "LOW" and h1_margin > EPS_ACTION and 0.0 < beta_exact <= 1.0

    return {
        "arm": arm,
        "t": t,
        "G_LOW": g_low,
        "G_CLAMP": g_clamp,
        "s_LOW": g_low / t if t > 0 else float("nan"),
        "s_CLAMP": g_clamp / t if t > 0 else float("nan"),
        "H1_best": h1_best,
        "H1_margin": h1_margin,
        "beta_simple": beta_simple,
        "beta_exact": beta_exact,
        "beta_shift": beta_shift,
        "pattern_valid": pattern_valid,
    }


def fmt(x: object) -> str:
    if isinstance(x, float):
        if np.isnan(x):
            return "nan"
        if abs(x) < 1e-15:
            return "0.000000000000e+00"
        if abs(x) < 1e-4 or abs(x) >= 1000:
            return f"{x:.12e}"
        return f"{x:.12f}"
    return str(x)


def main() -> None:
    columns = [
        "arm",
        "t",
        "G_LOW",
        "G_CLAMP",
        "s_LOW",
        "s_CLAMP",
        "H1_best",
        "H1_margin",
        "beta_simple",
        "beta_exact",
        "beta_shift",
        "pattern_valid",
    ]

    all_rows = []
    for arm in ["BOTH", "LOW_ONLY"]:
        rows = [metrics(arm, t) for t in GRID]
        all_rows.extend(rows)
        print(f"ARM={arm} classification={classify_small_t(rows)}")
        print()

    print(" ".join(f"{c:>16s}" for c in columns))
    for row in all_rows:
        print(" ".join(f"{fmt(row[c]):>16s}" for c in columns))


if __name__ == "__main__":
    main()
