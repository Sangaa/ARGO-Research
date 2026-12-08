"""Exact variance of the R19 m=5 Gaussian-deconvolved moment statistic.

The target is n=1, r=1 and comparison of a regular pentagon with a circle.
All population moments and variances are exact Fractions. The reported N is
only a normal-approximation planning proxy, not a finite-sample guarantee.
"""
from fractions import Fraction as F
from math import comb, factorial
import sys


def radial_moments(max_k, roots=None):
    # Laurent coefficients of (2-z-z^-1)^k. Circle expectation keeps only
    # exponent 0; a uniform m-gon keeps exponents divisible by m.
    poly = {0: 1}
    out = []
    for k in range(max_k + 1):
        if roots is None:
            value = F(poly.get(0, 0))
        else:
            # Averaging each monomial over the m roots gives 1 when m|e,
            # and 0 otherwise; the surviving coefficient sum is not divided by m.
            value = F(sum(c for e, c in poly.items() if e % roots == 0))
        out.append(value)
        nxt = {}
        for e, c in poly.items():
            nxt[e] = nxt.get(e, 0) + 2*c
            nxt[e+1] = nxt.get(e+1, 0) - c
            nxt[e-1] = nxt.get(e-1, 0) - c
        poly = nxt
    return out


def noisy_moments(base, sigma2):
    out = []
    for k in range(len(base)):
        out.append(sum((F(2**j * factorial(j) * comb(k, j)**2)
                        * sigma2**j * base[k-j]
                        for j in range(k+1)), F(0)))
    return out


def deconvolved_coefficients(k, sigma2, mutate=False):
    coeff = []
    for j in range(k+1):
        c = F((-2)**j * factorial(j) * comb(k, j)**2) * sigma2**j
        if mutate and j == 1:
            c += sigma2
        coeff.append(c)
    return coeff


def deconvolved_mean(noisy, k, sigma2, mutate=False):
    c = deconvolved_coefficients(k, sigma2, mutate)
    return sum((c[j] * noisy[k-j] for j in range(k+1)), F(0))


def statistic_variance(noisy, target, k, sigma2):
    c = deconvolved_coefficients(k, sigma2)
    second = sum((c[a] * c[b] * noisy[2*k-a-b]
                  for a in range(k+1) for b in range(k+1)), F(0))
    mean = target[k]
    return second - mean*mean


def ceil_fraction(x):
    return (x.numerator + x.denominator - 1) // x.denominator


def main(mutate=False):
    k = 5
    poly = radial_moments(2*k, roots=5)
    circle = radial_moments(2*k)
    gap = poly[k] - circle[k]
    if gap != -2:
        print("RESULT=FAIL; R19 target gap changed:", gap)
        return 1
    print("R19 m=5 exact Gaussian-deconvolution variance")
    print("source main: e6254eac4e08e5c6294d4869bc68bd6a63dfe825")
    print("source R19 blob: 6775c3aa9b422919f439ba4d47ce1fdac68b91e5")
    print("model: n=1, r=1; pentagon vs continuous circle; independent isotropic Gaussian noise on D")
    print("target M5 gap:", gap)
    print("planning criterion: normal 95% half-width <= |gap|/2; no coverage guarantee")
    failures = []
    for sigma2 in (F(0), F(1,10), F(1,2), F(1), F(2), F(5)):
        noisy_p, noisy_c = noisy_moments(poly, sigma2), noisy_moments(circle, sigma2)
        mp = deconvolved_mean(noisy_p, k, sigma2, mutate)
        mc = deconvolved_mean(noisy_c, k, sigma2, mutate)
        vp = statistic_variance(noisy_p, poly, k, sigma2)
        vc = statistic_variance(noisy_c, circle, k, sigma2)
        if mutate and sigma2 > 0:
            if mp != poly[k] or mc != circle[k]:
                failures.append((sigma2, "mutated inverse detected"))
        elif (mp != poly[k] or mc != circle[k] or mp-mc != gap or vp < 0 or vc < 0):
            failures.append((sigma2, "exact identity/variance failure"))
        n95 = ceil_fraction((F(49,25)**2 * (vp+vc)) / (gap*gap/4))
        print(f"sigma2={sigma2}: Var_poly={vp}; Var_circle={vc}; N95_normal_proxy_per_group={n95}")
    if mutate:
        detected = any(item[1] == "mutated inverse detected" for item in failures)
        if detected:
            print("NEGATIVE_CONTROL=PASS (mutated inverse detected)")
            print("first counterexample:", next(item for item in failures if item[1] == "mutated inverse detected"))
            print("RESULT=EXPECTED_MUTANT_FAILURE")
            return 0
        print("NEGATIVE_CONTROL=FAIL (mutated inverse escaped)")
        return 1
    if failures:
        print("RESULT=FAIL")
        print("first counterexample:", failures[0])
        return 1
    print("RESULT=PASS")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if args not in ([], ["--mutate-inverse"]):
        print("usage: r19_noise_variance.py [--mutate-inverse]")
        raise SystemExit(2)
    raise SystemExit(main(mutate=args == ["--mutate-inverse"]))

