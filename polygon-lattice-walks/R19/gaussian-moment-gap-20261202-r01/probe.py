"""Exact check of 2-D Gaussian convolution and R19's first moment gap.

Noise Z has independent N(0, sigma2) coordinates and is added to D itself.
All arithmetic is rational; no floating point, Monte Carlo, or external package.
"""
from fractions import Fraction as F
from itertools import product
from math import comb, factorial
import sys


def compositions(total, parts):
    if parts == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for tail in compositions(total - first, parts - 1):
            yield (first,) + tail


def circle_moments(n, max_k):
    parts = 2 * n
    out = []
    for k in range(max_k + 1):
        value = 0
        for a in compositions(k, parts):
            multinomial = factorial(k)
            for x in a:
                multinomial //= factorial(x)
            value += multinomial * multinomial
        out.append(F(value))
    return out


def observe(moments, sigma2, mutate=False):
    out = []
    for k in range(len(moments)):
        total = F(0)
        for j in range(k + 1):
            coefficient = F(2**j * factorial(j) * comb(k, j)**2)
            if mutate and j == 1:
                coefficient += 1  # deliberate wrong first-order heat coefficient
            total += coefficient * sigma2**j * moments[k-j]
        out.append(total)
    return out


def recover(noisy, sigma2):
    out = []
    for k in range(len(noisy)):
        total = F(0)
        for j in range(k + 1):
            coefficient = F((-2)**j * factorial(j) * comb(k, j)**2)
            total += coefficient * sigma2**j * noisy[k-j]
        out.append(total)
    return out


def run(mutate=False):
    failures = []
    model_cases = 0
    gap_checks = 0
    inverse_checks = 0
    for n, m, r2, sigma2 in product(range(1, 5), range(3, 11), (F(1), F(9, 4)), (F(0), F(1, 10), F(1, 2), F(1), F(10))):
        model_cases += 1
        circle = circle_moments(n, m)
        polygon = [circle[k] * r2**k for k in range(m + 1)]
        reference = [circle[k] * r2**k for k in range(m + 1)]
        gap = F(-2*n if m % 2 else 2*n*(2*n-1)) * r2**m
        polygon[m] += gap
        noisy_p = observe(polygon, sigma2, mutate)
        noisy_c = observe(reference, sigma2, mutate)
        for k in range(m):
            gap_checks += 1
            if noisy_p[k] != noisy_c[k]:
                failures.append((n, m, r2, sigma2, k, "premature gap"))
        gap_checks += 1
        if noisy_p[m] - noisy_c[m] != gap:
            failures.append((n, m, r2, sigma2, m, "first gap changed"))
        for source, noisy, label in ((polygon, noisy_p, "polygon"), (reference, noisy_c, "circle")):
            restored = recover(noisy, sigma2)
            for k, (expected, actual) in enumerate(zip(source, restored)):
                inverse_checks += 1
                if actual != expected:
                    failures.append((n, m, r2, sigma2, k, label + " inverse mismatch"))
    print("R19 additive Gaussian moment-gap check (exact Fractions)")
    print("source main: e6254eac4e08e5c6294d4869bc68bd6a63dfe825")
    print("source R19 blob: 6775c3aa9b422919f439ba4d47ce1fdac68b91e5")
    print("noise model: add Z directly to D; Z coordinates iid N(0,sigma2)")
    print("n=1..4; m=3..10; r^2 in {1,9/4}; sigma2 in {0,1/10,1/2,1,10}")
    print(f"model cases: {model_cases}; exact gap checks: {gap_checks}; inverse checks: {inverse_checks}")
    print("theory: observed M_k = sum_j 2^j j! C(k,j)^2 sigma2^j M_(k-j)")
    print("theory: inverse uses (-2 sigma2)^j j! C(k,j)^2")
    if failures:
        print("RESULT=FAIL")
        print("first counterexample:", failures[0])
        print("total failed assertions:", len(failures))
        return 1
    print("first differing observed moment remains exactly at m with the same gap")
    print("all deconvolved moments recover exactly")
    print("RESULT=PASS")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if args not in ([], ["--mutate-coefficient"]):
        print("usage: gaussian_moment_gap.py [--mutate-coefficient]")
        raise SystemExit(2)
    raise SystemExit(run(mutate=args == ["--mutate-coefficient"]))

