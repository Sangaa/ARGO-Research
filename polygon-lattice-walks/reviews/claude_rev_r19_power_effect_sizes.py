#!/usr/bin/env python3
"""Independent recomputation of the R19 finite-sample planning constants.

Recomputes Delta, vP, vC and d = |Delta|/sqrt(vP+vC) for both statistics from
the EXACT laws -- polygon uniform on five atoms, circle theta ~ U(0,2pi) by
quadrature -- without drawing a single sample, and compares them with the
constants hard-coded in R19/finite-sample-power/probe.py.

Also checks the two exact integer identities behind the M5 arm, which make its
effect size reproducible in closed form rather than as a decimal.

Fails (exit 1) on any disagreement beyond the stated tolerance.
"""
import math, sys
import numpy as np
from scipy.special import j0
from scipy.integrate import quad
from math import comb

T = 16.9
D_CF_CODE = 0.7508617005
D_M5_CODE = 0.0043385887395
Z = 1.6448536269514722 + 0.8416212335729143
FAILS = []

d2p = np.array([2.0 - 2.0*math.cos(2*math.pi*j/5) for j in range(5)])
POLY = {"CF": j0(T*np.sqrt(d2p)), "M5": d2p**5}

def circ(f):
    m1 = quad(lambda th: f(2.0-2.0*math.cos(th))/(2*math.pi), 0, 2*math.pi, limit=400)[0]
    m2 = quad(lambda th: f(2.0-2.0*math.cos(th))**2/(2*math.pi), 0, 2*math.pi, limit=400)[0]
    return m1, m2 - m1*m1

for stat, fn, coded, direction in (
        ("CF", lambda x: j0(T*np.sqrt(x)), D_CF_CODE, +1),
        ("M5", lambda x: x**5,             D_M5_CODE, -1)):
    a = POLY[stat]
    mP, vP = float(a.mean()), float(a.var())
    mC, vC = circ(fn)
    delta = mP - mC
    d = abs(delta)/math.sqrt(vP+vC)
    N = math.ceil(Z*Z/d/d)
    rel = abs(d - coded)/coded
    sign_ok = (delta > 0) == (direction > 0)
    print(f"{stat}: Delta={delta:+.10f}  vP={vP:.6f}  vC={vC:.6f}")
    print(f"     d_exact={d:.12f}  d_in_code={coded}  rel.diff={rel:.2e}  N={N}")
    print(f"     sign(Delta)={'+' if delta>0 else '-'}  direction_in_code={direction:+d}  "
          f"{'MATCH' if sign_ok else 'MISMATCH'}")
    if rel > 1e-9:
        FAILS.append(f"{stat}: planning d disagrees by {rel:.2e}")
    if not sign_ok:
        FAILS.append(f"{stat}: one-sided direction does not match the exact sign of Delta")

# exact identities for the M5 arm
e_circle = comb(10, 5)                       # E[(2-2cos)^5] = 1024 * C(10,5)/2^10
e_poly = round(float(POLY["M5"].mean()))
print(f"\nexact: E_circle[(2-2cos)^5] = C(10,5) = {e_circle};  E_polygon = {e_poly};  "
      f"Delta = {e_poly - e_circle} exactly")
if abs(float(POLY["M5"].mean()) - e_poly) > 1e-6 or e_poly - e_circle != -2:
    FAILS.append("the exact integer identity for the M5 arm does not hold")

if FAILS:
    print("\nRESULT=FAIL"); [print("  -", f) for f in FAILS]; sys.exit(1)
print("\nRESULT=PASS  planning constants, directions and the exact identity all reproduce")
