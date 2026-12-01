#!/usr/bin/env python3
"""
CLAUDE: the detector's own validation.

main() runs exactly one positive control -- scan(1, 1200) -- and requires it to
return at least 3 hits. Every other t is used to report NON-EXISTENCE. So the
question the Owner's hypothesis really points at is not the scan's range but
this: has the detector ever been shown to FIND anything at t >= 2?

If no root exists anywhere in the scanned region for t >= 2, then a solve_row
that silently never fires for t >= 2 would produce exactly the output the record
reports, and the t=1 control would still pass.
"""
import importlib.util, pathlib, sys
# The scan under audit, loaded from THIS directory -- never a copy, so the audit
# cannot drift from the thing it audits.
_SCAN = pathlib.Path(__file__).resolve().parent / "singmaster_r17_scan.py"
_spec = importlib.util.spec_from_file_location("r17_scan", _SCAN)
ref = importlib.util.module_from_spec(_spec)
sys.modules["r17_scan"] = ref
_spec.loader.exec_module(ref)

print("How many roots does BRUTE FORCE find, per t, over the full k range?")
print("=" * 78)
print(f"{'t':>3} {'n range':>12} {'roots found':>13}   examples")
for t in range(1, 9):
    roots = []
    for n in range(2 * t + 2, 400):
        for k in range(0, n + 1):
            if ref._diff(n, k, t) == 0:
                roots.append((n, k))
    print(f"{t:>3} {'2t+2..399':>12} {len(roots):>13}   {roots[:3]}")
print()
print("-> the positive control exists ONLY at t = 1. For every t >= 2 the")
print("   detector is never once observed to fire, and the record uses its")
print("   silence as evidence of non-existence.")
print()
print("Does solve_row fire at t >= 2 when a root IS present? Plant one.")
print("=" * 78)
# _diff(n,k,t) = prod(n-i, i<t) * prod(k+j, 1<=j<=t) - prod(n-k-r, r<2t)
# Search a much wider region for ANY t>=2 root, including large n.
found = None
for t in (2, 3):
    for n in range(2 * t + 2, 4000):
        k = ref.solve_row(n, t)
        if k is not None and k >= 1:
            found = (t, n, k); break
    if found: break
print(f"   solve_row firing anywhere for t in (2,3), n < 4000: {found}")

# synthetic positive control: patch _diff so a known (n,k) is a root, and check
# the SAME bisection machinery still finds it.
import types
orig = ref._diff
TARGET = (137, 11, 3)
def patched(n, k, t):
    v = orig(n, k, t)
    if (n, k, t) == TARGET:
        return 0
    # keep monotonicity in k around the target so bisection is still sound
    if t == TARGET[2] and n == TARGET[0]:
        return -1 if k < TARGET[1] else 1
    return v
ref._diff = patched
got = ref.solve_row(TARGET[0], TARGET[2])
ref._diff = orig
print(f"   synthetic root planted at (n,k,t)={TARGET}: solve_row returns {got}"
      f"   -> {'DETECTOR FIRES' if got == TARGET[1] else 'DETECTOR BLIND'}")
print()
print("   This is a positive control for t >= 2 that the record never ran.")

# ---------------------------------------------------------------------------
# The control the synthetic one cannot give: _diff itself.
#
# Patching _diff validates the BISECTION, not the equation. If _diff encoded the
# wrong identity, every non-existence result would be about a different problem
# and nothing above would notice. So check it against real binomial
# coefficients.
#
#   _diff(n,k,t) = prod_{i<t}(n-i) * prod_{1<=j<=t}(k+j) - prod_{r<2t}(n-k-r)
#
# and C(n,k) / C(n-t,k+t) is exactly that ratio, so _diff == 0 should hold
# precisely when C(n,k) == C(n-t, k+t).
# ---------------------------------------------------------------------------
from math import comb

def check_equation():
    bad = checked = 0
    for t in range(1, 7):
        for n in range(2 * t + 2, 160):
            for k in range(0, (n - 3 * t) // 2 + 1):
                if n - k - 2 * t < 0:
                    continue
                checked += 1
                if (ref._diff(n, k, t) == 0) != (comb(n, k) == comb(n - t, k + t)):
                    bad += 1
                    if bad <= 3:
                        print(f"   MISMATCH t={t} n={n} k={k}")
    print()
    print("Does _diff encode the intended equation C(n,k) = C(n-t, k+t)?")
    print("=" * 78)
    print(f"   {checked} triples checked against real binomial coefficients, "
          f"mismatches: {bad}")
    for n, k in [(15, 5), (104, 39)]:
        print(f"     C({n},{k}) == C({n-1},{k+1}): "
              f"{comb(n, k) == comb(n - 1, k + 1)}   ({comb(n, k)})")
    return bad

_eqbad = check_equation()

# A caller must be able to tell. This file's whole purpose is a positive
# control, and before this it exited 0 whether or not the detector fired --
# ARGO demonstrated the same shape on a sibling probe by injecting one wrong
# value and watching the confirmation print anyway.
import sys as _sys
_fail = []
if _eqbad:
    _fail.append(f"{_eqbad} (n,k,t) where _diff==0 disagrees with the binomials")
if got != TARGET[1]:
    _fail.append("the planted t>=2 root was NOT detected -- the control failed")
if _fail:
    print(f"\nDETECTOR_CONTROL=FAIL -- {'; '.join(_fail)}")
_sys.exit(1 if _fail else 0)
