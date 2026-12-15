"""Direct planned-size check for R19 M5 at N=328452; bounded simulation."""
import math
import sys
import numpy as np
from scipy.stats import t as tdist

N = 328452
REPS = 7300  # derived: HORUS planned-N script, only this line changed
ALPHA = 0.05
SEED = [20261202, 777, 2]
d2p = np.array([2.0 - 2.0 * math.cos(2 * math.pi * j / 5) for j in range(5)])
POLY_M5 = d2p**5
rng = np.random.default_rng(np.random.SeedSequence(SEED))


def draw(law, n):
    if law == "polygon":
        return POLY_M5[rng.integers(0, 5, size=n)]
    theta = rng.random(n) * (2 * math.pi)
    return (2.0 - 2.0 * np.cos(theta))**5


def one_test(a, b):
    na, nb = len(a), len(b)
    va, vb = float(np.var(a, ddof=1)), float(np.var(b, ddof=1))
    se2 = va / na + vb / nb
    if se2 <= 0:
        return False
    score = -(float(np.mean(a)) - float(np.mean(b))) / math.sqrt(se2)
    df = se2**2 / ((va / na)**2 / (na - 1) + (vb / nb)**2 / (nb - 1))
    return score > float(tdist.ppf(0.95, df))


def wilson(k, n, z=1.959963984540054):
    p = k / n
    den = 1 + z*z/n
    center = (p + z*z/(2*n)) / den
    half = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return center-half, center+half


def falsifier_fired(intervals):
    return any(lo > ALPHA or hi < ALPHA for lo, hi in intervals)


def main():
    if sys.argv[1:] == ["--self-test-failure-path"]:
        assert falsifier_fired([(0.051, 0.070)])
        assert not falsifier_fired([(0.031108, 0.064681), (0.035245, 0.070480)])
        print("FAILURE_PATH=PASS (a synthetic Wilson interval excluding 0.05 activates the gate)")
        return 0
    if sys.argv[1:]:
        print("usage: script.py [--self-test-failure-path]")
        return 2

    print("R19 M5 planned-N direct null-size check")
    print(f"N={N} reps={REPS} alpha={ALPHA} seed={SEED} test=one-sided Welch")
    intervals = []
    for law in ("polygon", "circle"):
        rejects = sum(one_test(draw(law, N), draw(law, N)) for _ in range(REPS))
        lo, hi = wilson(rejects, REPS)
        intervals.append((lo, hi))
        print(f"{law}: rejects={rejects}/{REPS} size={rejects/REPS:.6f} Wilson95=[{lo:.6f},{hi:.6f}] contains_0.05={lo <= ALPHA <= hi}")
    fired = falsifier_fired(intervals)
    print("FALSIFIER_FIRED=" + str(fired))
    print("EXPERIMENT_STATUS=" + ("FALSIFIED" if fired else "NOT_FALSIFIED_WITHIN_BOUNDED_RUN"))
    print("SCOPE: this bounded direct run observes the planned N; CI inclusion does not establish nominal calibration.")
    return 1 if fired else 0


if __name__ == "__main__":
    raise SystemExit(main())
