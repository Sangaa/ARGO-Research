"""Empirical SIZE of the one-sided Welch test used by the R19 power probe.

Predeclared falsifier: if the empirical rejection rate under a true null is
within Monte-Carlo error of the nominal 0.05 at every N in the probe's grid,
the concern is falsified and the planned-N calculation's premise holds.
"""
import math, numpy as np
from scipy.special import j0
from scipy.stats import t as tdist

d2p = np.array([2.0 - 2.0*math.cos(2*math.pi*j/5) for j in range(5)])
T = 16.9
POLY = {"CF": j0(T*np.sqrt(d2p)), "M5": d2p**5}
rng = np.random.default_rng(np.random.SeedSequence([20261202, 999, 1]))

def draw(stat, law, n):
    if law == "polygon":
        ix = rng.integers(0, 5, size=n)
        return POLY[stat][ix]
    th = rng.random(n)*(2*math.pi); d2 = 2.0 - 2.0*np.cos(th)
    return j0(T*np.sqrt(d2)) if stat == "CF" else d2**5

def one_test(a, b, direction):          # copied verbatim from probe.py
    na, nb = len(a), len(b)
    ma, mb = float(np.mean(a)), float(np.mean(b))
    va, vb = float(np.var(a, ddof=1)), float(np.var(b, ddof=1))
    se2 = va/na + vb/nb
    if se2 <= 0: return False
    score = direction*(ma-mb)/math.sqrt(se2)
    df = se2**2/((va/na)**2/(na-1) + (vb/nb)**2/(nb-1))
    return score > float(tdist.ppf(.95, df))

def wilson(k, n, z=1.959963984540054):
    ph = k/n; den = 1+z*z/n
    c = (ph+z*z/(2*n))/den
    h = z*math.sqrt(ph*(1-ph)/n+z*z/(4*n*n))/den
    return c-h, c+h

R = 20000
print(f"nominal alpha = 0.05 (one-sided), replicates = {R}\n")
# The docstring above declares the falsifier: the concern is falsified only if
# 0.05 lies inside the interval at EVERY N. Until 2026-12-18 nothing here
# evaluated it -- the rows were printed with a marker and the run exited 0
# whatever the markers said, so the declared test was left to the reader's eye.
# Found by tools/check_probes_can_fail.py over the review population (#594).
rows = 0
outside = []
for stat, direction in (("CF", 1), ("M5", -1)):
    for law in ("polygon", "circle"):
        for n in (5, 11, 22):
            k = sum(one_test(draw(stat, law, n), draw(stat, law, n), direction) for _ in range(R))
            lo, hi = wilson(k, R)
            rows += 1
            inside = lo <= 0.05 <= hi
            if not inside:
                outside.append((stat, law, n, k / R, lo, hi))
            flag = "" if inside else "   <-- 0.05 OUTSIDE the interval"
            print(f"{stat:3s} {law:8s} N={n:3d}  size={k/R:.4f}  wilson95=[{lo:.4f},{hi:.4f}]{flag}")
    print()

print("=" * 86)
if rows == 0:
    print("RESULT=UNVERIFIED -- no cell was measured, so the falsifier was not")
    print("  evaluated. Nothing was measured, so this is not a pass.")
    raise SystemExit(2)
if outside:
    print(f"RESULT=CONCERN_STANDS -- 0.05 is OUTSIDE the Wilson interval at "
          f"{len(outside)} of {rows} cells, so the predeclared falsifier is NOT")
    print("  met and the planned-N calculation's premise is not established by")
    print("  this run. The cells are listed above. For the polygon lane.")
    raise SystemExit(1)
print(f"RESULT=CONCERN_FALSIFIED -- 0.05 lies inside the interval at all "
      f"{rows} cells, which is the falsifier this file declares.")
raise SystemExit(0)
