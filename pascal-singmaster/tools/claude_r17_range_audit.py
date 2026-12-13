#!/usr/bin/env python3
"""
CLAUDE: the Owner asked whether my Singmaster probes were searching the wrong
RANGE. Three candidates in tools/singmaster_r17_scan.py, all of them a range:

  1. solve_row() bisects k over [0, (n-3t)//2], assuming _diff is monotone in
     k and that the root cannot lie above that cap.
  2. factors_positive_from() searches m in range(0, 400) and returns None on
     failure -- an arbitrary cap inside a routine whose output feeds a bound
     the record calls PROVED.
  3. the scan runs t = 2..10 only.

Each is checked by brute force over the full range rather than argued about.
Exact integer arithmetic. No network.
"""
import importlib.util, pathlib, sys
from fractions import Fraction as F

# The scan under audit, loaded from THIS directory -- never a copy, so the audit
# cannot drift from the thing it audits.
_SCAN = pathlib.Path(__file__).resolve().parent / "singmaster_r17_scan.py"
_spec = importlib.util.spec_from_file_location("r17_scan", _SCAN)
ref = importlib.util.module_from_spec(_spec)
sys.modules["r17_scan"] = ref
_spec.loader.exec_module(ref)

print("1. Does bisection find every root, or only the ones its cap allows?")
print("=" * 88)
print("   brute force over the FULL k range 0..n, against solve_row's bisection")
miss = extra = 0
checked = 0
for t in range(1, 9):
    for n in range(2 * t + 2, 320):
        brute = [k for k in range(0, n + 1) if ref._diff(n, k, t) == 0]
        got = ref.solve_row(n, t)
        checked += 1
        b_in_cap = [k for k in brute if 0 <= k <= (n - 3 * t) // 2]
        if b_in_cap and got is None:
            miss += 1
            if miss <= 4:
                print(f"   MISSED  t={t} n={n}: brute found k={b_in_cap}, bisection None")
        if got is not None and got not in brute:
            extra += 1
            print(f"   SPURIOUS t={t} n={n}: bisection {got} is not a root")
        out = [k for k in brute if k > (n - 3 * t) // 2]
        if out:
            print(f"   ABOVE CAP t={t} n={n}: roots {out} lie above (n-3t)/2 = {(n-3*t)//2}")
print(f"   {checked} (t, n) pairs brute-forced over the full k range")
print(f"   missed by bisection: {miss}   spurious: {extra}")

print()
print("2. Is _diff actually monotone in k, as bisection requires?")
print("=" * 88)
nonmono = 0
for t in range(1, 9):
    for n in range(2 * t + 2, 200):
        hi = (n - 3 * t) // 2
        if hi < 1:
            continue
        vals = [ref._diff(n, k, t) for k in range(0, hi + 1)]
        if any(vals[i] > vals[i + 1] for i in range(len(vals) - 1)):
            nonmono += 1
            if nonmono <= 3:
                print(f"   NOT MONOTONE t={t} n={n} -- bisection is unsound here")
print(f"   non-monotone (t, n) pairs inside the bisection interval: {nonmono}")

print()
print("3. The hardcoded m < 400. Does it ever fail to find an endpoint?")
print("=" * 88)
fails = []
for t in range(1, 40):
    for w0 in range(0, 400, 7):
        if ref.factors_positive_from(t, w0) is None:
            fails.append((t, w0))
print(f"   (t, w0) pairs where factors_positive_from returns None: {len(fails)}")
if fails:
    for f_ in fails[:6]:
        print(f"      t={f_[0]} w0={f_[1]}")
    big = max(t for t, _ in fails)
    print(f"   largest t that fails: {big}")
print("   -> None is returned silently. Whatever consumes it must be checked:")
print("      a cap that returns None is only safe if the caller refuses to")
print("      proceed, and is a hole if the caller treats it as 'no constraint'.")

print()
print("4. How close does the real answer sit to the cap?")
print("=" * 88)
print(f"   {'t':>3} {'largest m needed':>18} {'cap':>6} {'margin':>8}")
for t in range(1, 30):
    worst = 0
    for w0 in range(0, 400, 7):
        c = F(w0 - 5 * t * t - 1, 24)
        for m in range(0, 400):
            q = F(2 * m + 1, 2)
            if all(q * q + (F(i) - F(t - 1, 2)) * q
                   + (c - (F(i) - F(t - 1, 2)) / 2 - (F(i) - F(t - 1, 2)) ** 2) > 0
                   for i in range(t)):
                worst = max(worst, m)
                break
        else:
            worst = max(worst, 400)
    if t % 4 == 1 or worst >= 350:
        print(f"   {t:>3} {worst:>18} {400:>6} {400 - worst:>8}")

# A caller must be able to tell. Corrupting a comparison in this file used to
# change the printed text and leave the exit status at 0; ARGO demonstrated the
# same shape on a sibling probe by injecting one wrong value.
import sys as _sys
_bad = [n for n, v in (("bisection misses a root", miss),
                       ("bisection invents a root", extra),
                       ("non-monotone inside the interval", nonmono),
                       ("m<400 cap fails", len(fails))) if v]
if _bad:
    print(f"\nRANGE_AUDIT=FAIL -- {', '.join(_bad)}")
_sys.exit(1 if _bad else 0)
