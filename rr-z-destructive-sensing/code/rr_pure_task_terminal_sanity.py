#!/usr/bin/env python3
"""
THOTH RR pure-task terminal sanity run.

Purpose
-------
Test the first hardened reverse-reversal design under:

- pure task payoff, no intrinsic information reward;
- terminal ACT_k decisions;
- observable specimen resource state X;
- finite class set C={c1,c2,c3};
- probe horizon h with V_0 equal to immediate commit/abstain.

This is intentionally a small sanity run, not a parameter-optimized
search. It is designed to catch structural artifacts before larger sweeps.
"""

from __future__ import annotations

from functools import lru_cache
from itertools import product
from typing import Dict, List, Sequence, Tuple

Belief = Tuple[float, float, float]

P0: Belief = (1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0)
ACTIONS = ("LOW", "HIGH", "CLAMP")


def channel(diagonal: float) -> Tuple[Tuple[float, ...], ...]:
    off = (1.0 - diagonal) / 2.0
    rows = []
    for i in range(3):
        row = [off, off, off]
        row[i] = diagonal
        rows.append(tuple(row))
    return tuple(rows)


CHANNELS = {
    "LOW": channel(0.60),
    "HIGH": channel(0.80),
    "CLAMP": channel(0.95),
}


def round_belief(b: Sequence[float]) -> Belief:
    return tuple(round(float(x), 10) for x in b)  # type: ignore[return-value]


def outcomes(b: Belief, action: str) -> List[Tuple[float, Belief]]:
    matrix = CHANNELS[action]
    result: List[Tuple[float, Belief]] = []
    for y in range(3):
        py = sum(b[c] * matrix[c][y] for c in range(3))
        if py > 1e-12:
            post = [b[c] * matrix[c][y] / py for c in range(3)]
            result.append((py, round_belief(post)))
    return result


def next_x(action: str, x: str, model: str) -> str:
    if action == "LOW":
        return x
    if action == "HIGH":
        return {"I": "P", "P": "E", "E": "E"}[x]
    if action == "CLAMP":
        if model == "RR-A":
            return "E"
        if model == "RR-B":
            return "P" if x == "I" else "E"
        if model == "RR-B-STRICT":
            return "E"
    raise ValueError((action, x, model))


def commit_value(b: Belief, x: str, params: Dict[str, object]) -> Tuple[float, str]:
    v = params["v"][x]  # type: ignore[index]
    R = float(params["R"])
    L = float(params["L"])
    values = [float(v) * (b[k] * R - (1.0 - b[k]) * L) for k in range(3)]
    best_i = max(range(3), key=lambda k: values[k])
    if values[best_i] <= 0.0:
        return 0.0, "ABSTAIN"
    return values[best_i], f"ACT_{best_i + 1}"


def solve(params: Dict[str, object], model: str):
    """Return memoized value function V(h,b,x) -> (value, action)."""

    @lru_cache(maxsize=None)
    def V(h: int, b: Belief, x: str) -> Tuple[float, str]:
        best_value, best_action = commit_value(b, x, params)

        if h > 0 and x != "E":
            for action in ACTIONS:
                damage = float(params[f"D_{action.lower()}"])
                candidate = -float(params["lambda_D"]) * damage
                nx = next_x(action, x, model)
                for py, post in outcomes(b, action):
                    candidate += py * V(h - 1, post, nx)[0]

                if candidate > best_value + 1e-10:
                    best_value = candidate
                    best_action = action

        return float(best_value), best_action

    return V


def baseline_params(model: str) -> Dict[str, object]:
    v_e = 1.0 if model == "RR-A" else 0.0
    return {
        "R": 1.0,
        "L": 1.0,
        "lambda_D": 0.35,
        "D_low": 0.0,
        "D_high": 0.20,
        "D_clamp": 0.55,
        "v": {"I": 1.0, "P": 0.55, "E": v_e},
    }


def run_baseline() -> List[str]:
    lines = ["BASELINE"]
    for model in ("RR-A", "RR-B", "RR-B-STRICT"):
        params = baseline_params(model)
        V = solve(params, model)
        policies = []
        for h in (1, 2, 3):
            value, action = V(h, P0, "I")
            policies.append(f"H{h}={action}:{value:.12f}")
        lines.append(f"{model}: " + ", ".join(policies))
    return lines


def run_grid() -> List[str]:
    lams = [0.05 + i * (1.20 / 8) for i in range(9)]
    d_clamps = [0.05 + i * (1.20 / 8) for i in range(9)]
    d_highs = [0.10, 0.25]
    v_partials = [0.20 + i * (0.70 / 4) for i in range(5)]

    lines = ["GRID_SEARCH"]
    for model in ("RR-A", "RR-B", "RR-B-STRICT"):
        count = 0
        low_to_clamp_hits = 0
        examples = []
        for lam, d_clamp, d_high, v_partial in product(
            lams, d_clamps, d_highs, v_partials
        ):
            params = {
                "R": 1.0,
                "L": 1.0,
                "lambda_D": lam,
                "D_low": 0.0,
                "D_high": d_high,
                "D_clamp": d_clamp,
                "v": {
                    "I": 1.0,
                    "P": v_partial,
                    "E": 1.0 if model == "RR-A" else 0.0,
                },
            }
            V = solve(params, model)
            h1_value, h1_action = V(1, P0, "I")
            h2_value, h2_action = V(2, P0, "I")
            count += 1
            if h1_action == "LOW" and h2_action == "CLAMP":
                low_to_clamp_hits += 1
                if len(examples) < 3:
                    examples.append(
                        {
                            "lambda_D": round(lam, 6),
                            "D_clamp": round(d_clamp, 6),
                            "D_high": round(d_high, 6),
                            "v_partial": round(v_partial, 6),
                            "H1": (h1_action, round(h1_value, 12)),
                            "H2": (h2_action, round(h2_value, 12)),
                        }
                    )

        lines.append(
            f"{model}: tested={count}, LOW_H1_TO_CLAMP_H2={low_to_clamp_hits}, examples={examples}"
        )

    return lines


def main() -> None:
    for line in run_baseline() + run_grid():
        print(line)


if __name__ == "__main__":
    main()
