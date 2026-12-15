"""Does the M5 arm's size approach nominal as N grows toward its planned 328452?

My earlier study tested N = 5, 11, 22 -- the CF grid -- and said nothing about
M5's planned N. This walks a ladder toward it. Direct simulation at 328452 with
enough replicates to resolve 0.05 is out of reach; the ladder is a BOUNDED PROXY
for the planned point, and is labelled as one.
"""
import math, numpy as np, sys
from scipy.stats import t as tdist

d2p = np.array([2.0 - 2.0*math.cos(2*math.pi*j/5) for j in range(5)])
POLY_M5 = d2p**5
rng = np.random.default_rng(np.random.SeedSequence([20261202, 777, 2]))

def draw(law, n):
    if law == "polygon":
        return POLY_M5[rng.integers(0, 5, size=n)]
    th = rng.random(n)*(2*math.pi)
    return (2.0 - 2.0*np.cos(th))**5

def one_test(a, b, direction=-1):
    na, nb = len(a), len(b)
    va, vb = float(np.var(a, ddof=1)), float(np.var(b, ddof=1))
    se2 = va/na + vb/nb
    if se2 <= 0: return False
    score = direction*(float(np.mean(a))-float(np.mean(b)))/math.sqrt(se2)
    df = se2**2/((va/na)**2/(na-1) + (vb/nb)**2/(nb-1))
    return score > float(tdist.ppf(.95, df))

def wilson(k, n, z=1.959963984540054):
    ph = k/n; den = 1+z*z/n
    c = (ph+z*z/(2*n))/den
    h = z*math.sqrt(ph*(1-ph)/n+z*z/(4*n*n))/den
    return c-h, c+h

print("M5 arm, one-sided Welch, nominal alpha = 0.05, null = both samples from the same law")
print(f"{'law':9s}{'N':>8s}{'reps':>7s}  {'size':>7s}  wilson95            contains .05")
for law in ("polygon", "circle"):
    for n, R in ((22, 20000), (100, 20000), (1000, 20000), (10000, 4000), (100000, 600)):
        k = sum(one_test(draw(law, n), draw(law, n)) for _ in range(R))
        lo, hi = wilson(k, R)
        print(f"{law:9s}{n:>8d}{R:>7d}  {k/R:>7.4f}  [{lo:.4f},{hi:.4f}]   {'yes' if lo<=0.05<=hi else 'NO'}")
print("\nplanned M5 N = 328452 : NOT DIRECTLY MEASURED (bounded proxy above)")
