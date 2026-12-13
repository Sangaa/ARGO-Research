#!/usr/bin/env python3
"""
THOTH RR-Z long-tail count-state enumeration.

Protocol:
- Single-stage K=1500 run.
- O(k^2) count-state recursion over LOW observation counts.
- Frozen estimator from RESEARCH_RR_Z_LONG_TAIL_ESTIMATOR_AND_CHERNOFF_ADDENDUM.md.
- Positive-window handling from RESEARCH_RR_Z_LONG_TAIL_K_AND_POSITIVE_WINDOW_DECISION.md.

This script uses numba when available. Without numba, it will run with the same logic but may be slow.
"""

from __future__ import annotations

import math
from typing import Dict, Tuple

import numpy as np

try:
    from numba import njit
except Exception:  # pragma: no cover
    def njit(func=None, **_kwargs):
        if func is None:
            return lambda f: f
        return func

R = 1.0
L = 0.2
PRIOR = 1.0 / 3.0
K = 1500
A_POS_EPS = 1e-15


def channel(diagonal: float) -> np.ndarray:
    off = (1.0 - diagonal) / 2.0
    matrix = np.full((3, 3), off, dtype=np.float64)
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
    dtype=np.float64,
)

P_CLAMP_ASYM = np.array(
    [
        [0.86, 0.10, 0.04],
        [0.08, 0.82, 0.10],
        [0.05, 0.14, 0.81],
    ],
    dtype=np.float64,
)

WITNESSES = {
    "SYM": (P_LOW_SYM, P_CLAMP_SYM, 10.0, 50.0, 0.9928),
    "ASYM_T1_BOTH": (P_LOW_ASYM, P_CLAMP_ASYM, 2.5, 6.0, 0.953),
}


@njit
def compute_ul_uc(P_LOW: np.ndarray, P_CLAMP: np.ndarray, max_k: int):
    q = np.zeros((3, max_k + 2, max_k + 2), dtype=np.float64)
    nq = np.zeros((3, max_k + 2, max_k + 2), dtype=np.float64)
    for c in range(3):
        q[c, 0, 0] = 1.0

    u_low = np.zeros(max_k + 2, dtype=np.float64)
    u_clamp_then_low = np.zeros(max_k + 1, dtype=np.float64)

    for k in range(max_k + 2):
        acc_l = 0.0
        for i in range(k + 1):
            max_j = k - i
            for j in range(max_j + 1):
                m0 = PRIOR * q[0, i, j]
                m1 = PRIOR * q[1, i, j]
                m2 = PRIOR * q[2, i, j]
                m = m0
                if m1 > m:
                    m = m1
                if m2 > m:
                    m = m2
                acc_l += m
        u_low[k] = (R + L) * acc_l - L

        if k <= max_k:
            acc_c = 0.0
            for i in range(k + 1):
                max_j = k - i
                for j in range(max_j + 1):
                    for y in range(3):
                        m0 = PRIOR * P_CLAMP[0, y] * q[0, i, j]
                        m1 = PRIOR * P_CLAMP[1, y] * q[1, i, j]
                        m2 = PRIOR * P_CLAMP[2, y] * q[2, i, j]
                        m = m0
                        if m1 > m:
                            m = m1
                        if m2 > m:
                            m = m2
                        acc_c += m
            u_clamp_then_low[k] = (R + L) * acc_c - L

        if k == max_k + 1:
            break

        for c in range(3):
            for i in range(k + 2):
                for j in range(k + 2):
                    nq[c, i, j] = 0.0

        for c in range(3):
            p0 = P_LOW[c, 0]
            p1 = P_LOW[c, 1]
            p2 = P_LOW[c, 2]
            for i in range(k + 1):
                max_j = k - i
                for j in range(max_j + 1):
                    val = q[c, i, j]
                    nq[c, i + 1, j] += val * p0
                    nq[c, i, j + 1] += val * p1
                    nq[c, i, j] += val * p2

        tmp = q
        q = nq
        nq = tmp

    return u_low, u_clamp_then_low


def classify_tail(A: np.ndarray, S: np.ndarray, low_bound: float, high_bound: float, max_k: int) -> Dict[str, object]:
    start = math.ceil(max_k / 2)
    window_k = np.arange(start, max_k + 1)
    window_a = A[start : max_k + 1]
    positive = window_a > A_POS_EPS
    positive_fraction = float(np.mean(positive))
    filter_used = bool(not np.all(positive))

    base = {
        "K": max_k,
        "A_K": float(A[max_k]),
        "S_K": float(S[max_k]),
        "positive_fraction": positive_fraction,
        "positive_window_filter_used": filter_used,
    }

    prefix_fails = S[max_k] <= low_bound or S[max_k] >= high_bound
    if positive_fraction < 0.5:
        base["classification"] = "PREFIX_ALREADY_FAILS_BOUNDARY" if prefix_fails else "INCONCLUSIVE_LONG_TAIL"
        base["reason"] = "fewer than 50% positive terms in estimator window"
        return base

    kk = window_k[positive].astype(float)
    yy = np.log(window_a[positive])
    xm = float(np.mean(kk))
    ym = float(np.mean(yy))
    slope = float(np.sum((kk - xm) * (yy - ym)) / np.sum((kk - xm) ** 2))
    r_hat = math.exp(slope)
    base["r_hat"] = r_hat

    if r_hat <= 0 or r_hat >= 0.999:
        base["classification"] = "PREFIX_ALREADY_FAILS_BOUNDARY" if prefix_fails else "INCONCLUSIVE_LONG_TAIL"
        base["reason"] = "r_hat outside decisive range"
        return base

    S_est = float(S[max_k] + A[max_k] * r_hat / (1.0 - r_hat))
    delta = 1.0 - r_hat
    delta_low = 0.8 * delta
    delta_high = 1.2 * delta
    r_slow = min(0.999999, max(1e-15, 1.0 - delta_low))
    r_fast = min(0.999999, max(1e-15, 1.0 - delta_high))
    S_est_slow = float(S[max_k] + A[max_k] * r_slow / (1.0 - r_slow))
    S_est_fast = float(S[max_k] + A[max_k] * r_fast / (1.0 - r_fast))
    interval_low = min(S_est_fast, S_est_slow)
    interval_high = max(S_est_fast, S_est_slow)

    straddles = (interval_low <= low_bound <= interval_high) or (interval_low <= high_bound <= interval_high)
    if straddles:
        classification = "INCONCLUSIVE_LONG_TAIL"
        reason = "sensitivity interval straddles frozen boundary"
    elif S_est <= low_bound or S_est >= high_bound:
        classification = "FAIL_BET"
        reason = "S_est outside frozen boundary"
    else:
        classification = "PASS_BET"
        reason = "S_est inside frozen interval and sensitivity does not straddle boundaries"

    base.update(
        {
            "S_est": S_est,
            "r_slow": r_slow,
            "r_fast": r_fast,
            "S_est_slow": S_est_slow,
            "S_est_fast": S_est_fast,
            "interval_low": interval_low,
            "interval_high": interval_high,
            "classification": classification,
            "reason": reason,
        }
    )
    return base


def run_witness(name: str, P_LOW: np.ndarray, P_CLAMP: np.ndarray, low_bound: float, high_bound: float, chernoff_r: float):
    u_l, u_c = compute_ul_uc(P_LOW, P_CLAMP, K)
    A = u_c[: K + 1] - u_l[1 : K + 2]
    S = np.cumsum(A)
    result = classify_tail(A, S, low_bound, high_bound, K)
    result["chernoff_r"] = chernoff_r
    result["selected_rows"] = {
        int(k): {"A_k": float(A[k]), "S_k": float(S[k])}
        for k in [0, 1, 4, 5, 6, 8, 9, 15, 25, 50, 100, 200, 500, 750, 1000, 1500]
    }
    return result


def main() -> None:
    print(f"RR-Z long-tail count-state run, K={K}")
    print(f"A_POS_EPS={A_POS_EPS}")
    for name, (P_LOW, P_CLAMP, low_bound, high_bound, chernoff_r) in WITNESSES.items():
        result = run_witness(name, P_LOW, P_CLAMP, low_bound, high_bound, chernoff_r)
        print(f"\n== {name} ==")
        for key in [
            "K",
            "A_K",
            "S_K",
            "positive_fraction",
            "positive_window_filter_used",
            "r_hat",
            "S_est",
            "S_est_fast",
            "S_est_slow",
            "interval_low",
            "interval_high",
            "chernoff_r",
            "classification",
            "reason",
        ]:
            if key in result:
                print(f"{key}: {result[key]}")
        print("selected rows:")
        for k, row in result["selected_rows"].items():
            print(f"  k={k:04d} A_k={row['A_k']:.12e} S_k={row['S_k']:.12f}")


if __name__ == "__main__":
    main()
