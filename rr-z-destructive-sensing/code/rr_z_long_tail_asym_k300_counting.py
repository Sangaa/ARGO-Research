#!/usr/bin/env python3
"""
RR-Z ASYM_T1_BOTH long-tail recovery harness.

Reason:
- K=1500 ASYM run was officially INCONCLUSIVE because the estimator window
  W={750,...,1500} fell into numerical floor.
- This recovery run is explicitly post-K1500 and witness-specific.
- It uses K=300 and W={150,...,300} to keep A_k above numerical floor.

This does not erase the K=1500 result.
"""

from __future__ import annotations

import math
from typing import Tuple

import numpy as np
from scipy import special

R = 1.0
L = 0.2
PRIOR = np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0], dtype=float)
A_POS_EPS = 1e-15
K = 300
WINDOW_START = 150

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


def exploit_posts(posts: np.ndarray) -> np.ndarray:
    return np.max((R + L) * posts - L, axis=1)


def expected_exploit_after_counts(k: int, p_low: np.ndarray, p_initial: np.ndarray | None) -> float:
    n0_parts = []
    n1_parts = []
    n2_parts = []
    for n0 in range(k + 1):
        n1 = np.arange(k - n0 + 1, dtype=float)
        n0_arr = np.full_like(n1, float(n0))
        n2 = float(k) - n0_arr - n1
        n0_parts.append(n0_arr)
        n1_parts.append(n1)
        n2_parts.append(n2)

    n0 = np.concatenate(n0_parts)
    n1 = np.concatenate(n1_parts)
    n2 = np.concatenate(n2_parts)

    log_coeff = special.gammaln(k + 1) - special.gammaln(n0 + 1) - special.gammaln(n1 + 1) - special.gammaln(n2 + 1)
    log_low = np.log(p_low)

    base = np.stack(
        [
            math.log(PRIOR[c]) + log_coeff + n0 * log_low[c, 0] + n1 * log_low[c, 1] + n2 * log_low[c, 2]
            for c in range(3)
        ],
        axis=1,
    )

    total = 0.0
    if p_initial is None:
        log_norm = special.logsumexp(base, axis=1)
        prob = np.exp(log_norm)
        posts = np.exp(base - log_norm[:, None])
        total = float(np.sum(prob * exploit_posts(posts)))
    else:
        log_initial = np.log(p_initial)
        for y in range(3):
            arr = base + log_initial[:, y][None, :]
            log_norm = special.logsumexp(arr, axis=1)
            prob = np.exp(log_norm)
            posts = np.exp(arr - log_norm[:, None])
            total += float(np.sum(prob * exploit_posts(posts)))
    return total


def compute_sequence(max_k: int = K) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    u_l = np.empty(max_k + 2, dtype=float)
    u_c = np.empty(max_k + 1, dtype=float)
    for k in range(max_k + 2):
        u_l[k] = expected_exploit_after_counts(k, P_LOW_ASYM, None)
    for k in range(max_k + 1):
        u_c[k] = expected_exploit_after_counts(k, P_LOW_ASYM, P_CLAMP_ASYM)
    a = u_c - u_l[1:]
    s = np.cumsum(a)
    return u_l, a, s


def estimate_tail(a: np.ndarray, s: np.ndarray) -> dict:
    ks = np.arange(WINDOW_START, K + 1)
    window = a[WINDOW_START : K + 1]
    positive = window > A_POS_EPS
    positive_fraction = float(np.mean(positive))
    if positive_fraction < 0.5:
        return {
            "classification": "INCONCLUSIVE_LONG_TAIL",
            "positive_fraction": positive_fraction,
            "reason": "fewer than 50% positive A_k terms in estimator window",
        }

    fit_k = ks[positive]
    fit_a = window[positive]
    slope, intercept = np.polyfit(fit_k, np.log(fit_a), 1)
    r_hat = float(math.exp(slope))
    s_k = float(s[K])
    a_k = float(a[K])
    s_est = s_k + a_k * r_hat / (1.0 - r_hat)
    delta = 1.0 - r_hat
    r_slow = 1.0 - 0.8 * delta
    r_fast = 1.0 - 1.2 * delta
    s_slow = s_k + a_k * r_slow / (1.0 - r_slow)
    s_fast = s_k + a_k * r_fast / (1.0 - r_fast)

    classification = "PASS_BET" if 2.5 < min(s_fast, s_est, s_slow) and max(s_fast, s_est, s_slow) < 6.0 else "INCONCLUSIVE_LONG_TAIL"
    return {
        "classification": classification,
        "positive_fraction": positive_fraction,
        "r_hat": r_hat,
        "S_K": s_k,
        "A_K": a_k,
        "S_est": float(s_est),
        "S_est_fast": float(s_fast),
        "S_est_slow": float(s_slow),
    }


def main() -> None:
    _u_l, a, s = compute_sequence(K)
    print("RR-Z ASYM_T1_BOTH K=300 recovery run")
    for k in [15, 25, 50, 100, 150, 200, 300]:
        print(f"k={k:04d} A_k={a[k]:.15e} S_k={s[k]:.15f}")
    result = estimate_tail(a, s)
    for key, value in result.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
