#!/usr/bin/env python3
"""Recompute descriptive arithmetic for secondary-source transcriptions only."""

def circular_lag1(values):
    mean = sum(values) / len(values)
    centered = [value - mean for value in values]
    numerator = sum(
        centered[i] * centered[(i + 1) % len(values)]
        for i in range(len(values))
    )
    denominator = sum(value * value for value in centered)
    return numerator / denominator

a = [4, 4, 4, 3, 4, 4, 5, 6, 6, 6, 7, 7, 6, 5, 5, 5]
b = [9, 1, 8, 1, 9, 1, 9, 1]
rho_a = circular_lag1(a)
rho_b = circular_lag1(b)

print(f"a: n={len(a)} sum={sum(a)} rho1={rho_a:.15f}")
print(f"b: n={len(b)} sum={sum(b)} rho1={rho_b:.16f}")

# Guard only the arithmetic against accidental edits; these checks do not
# validate the source transcriptions or identify the manuscript drawings.
assert sum(a) == 81
assert sum(b) == 39
assert abs(rho_a - 0.808955223880597) < 1e-12
assert abs(rho_b - (-0.9937952430196484)) < 1e-12
