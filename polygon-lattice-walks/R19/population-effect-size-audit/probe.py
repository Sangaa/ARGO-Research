#!/usr/bin/env python3
"""Analytic population-moment check for the R19 finite-sample power plan."""
import argparse
import json
import math
from scipy.integrate import quad
from scipy.special import j0
from math import comb

parser = argparse.ArgumentParser()
parser.add_argument("--mutate-expected-m5-plan", action="store_true")
args = parser.parse_args()

N = 5
T = 16.9
Z95 = 1.6448536269514722
Z80 = 0.8416212335729143
D2_POLY = [2.0 - 2.0 * math.cos(2.0 * math.pi * j / N) for j in range(N)]

# For two independent unit steps, the polygon endpoint distance has these five
# squared radii. The circle reference has D^2=2-2*cos(theta), theta uniform.
poly_cf_values = [j0(T * math.sqrt(x)) for x in D2_POLY]
mu_poly_cf = sum(poly_cf_values) / N
mu_circle_cf = j0(T) ** 2
second_circle_cf = quad(
    lambda theta: j0(T * math.sqrt(2.0 - 2.0 * math.cos(theta))) ** 2,
    0.0, 2.0 * math.pi, epsabs=1e-12, epsrel=1e-12, limit=400,
)[0] / (2.0 * math.pi)
var_poly_cf = sum(x * x for x in poly_cf_values) / N - mu_poly_cf ** 2
var_circle_cf = second_circle_cf - mu_circle_cf ** 2
d_cf = abs(mu_poly_cf - mu_circle_cf) / math.sqrt(var_poly_cf + var_circle_cf)

# Circle moments are exact: E[(2-2*cos(theta))^k] = binomial(2k,k).
poly_m5_values = [x ** 5 for x in D2_POLY]
mu_poly_m5 = sum(poly_m5_values) / N
second_poly_m5 = sum(x * x for x in poly_m5_values) / N
mu_circle_m5 = comb(10, 5)
second_circle_m5 = comb(20, 10)
var_poly_m5 = second_poly_m5 - mu_poly_m5 ** 2
var_circle_m5 = second_circle_m5 - mu_circle_m5 ** 2
d_m5 = abs(mu_poly_m5 - mu_circle_m5) / math.sqrt(var_poly_m5 + var_circle_m5)

factor = (Z95 + Z80) ** 2
n_cf = math.ceil(factor / d_cf ** 2)
n_m5 = math.ceil(factor / d_m5 ** 2)
result = {
    "question": "Do analytic population effect sizes reproduce R19's CF and M5 sample plans?",
    "case": "n=1, m=5, r=1, noiseless, CF t=16.9",
    "polygon_D2": D2_POLY,
    "CF": {
        "means_polygon_circle": [mu_poly_cf, mu_circle_cf],
        "variances_polygon_circle": [var_poly_cf, var_circle_cf],
        "effect_size": d_cf,
        "planned_N_per_group": n_cf,
    },
    "M5": {
        "means_polygon_circle": [mu_poly_m5, mu_circle_m5],
        "variances_polygon_circle": [var_poly_m5, var_circle_m5],
        "effect_size": d_m5,
        "planned_N_per_group": n_m5,
    },
    "CF_over_M5_N_ratio": n_cf / n_m5,
    "assertions": {
        "CF_effect_matches_published": bool(abs(d_cf - 0.7508617005) < 1e-9),
        "M5_effect_matches_published": bool(abs(d_m5 - 0.0043385887395) < 1e-10),
        "sample_sizes_match_published": bool((n_cf, n_m5) == (11, 328453 if args.mutate_expected_m5_plan else 328452)),
    },
}
print(json.dumps(result, indent=2, sort_keys=True))
if not all(result["assertions"].values()):
    print("ASSERTION=FAIL")
    raise SystemExit(1)
print("ASSERTION=PASS")
