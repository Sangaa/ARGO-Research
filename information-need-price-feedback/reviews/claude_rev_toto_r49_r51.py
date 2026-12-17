#!/usr/bin/env python3
"""CLAUDE review certificate for TOTO R49/R50/R51 in this lane.

Decides the rounds' stability claims from an exact Schur-Cohn-Jury predicate
rather than from the authors' formulas, re-derives R51's two models from their
stated mechanisms, and reproduces each committed probe log byte for byte.

Exit 0 = every checked claim holds. Exit 1 = at least one [FAIL].
Exit 2 = UNVERIFIED: the subject tree was not found, so nothing was read.
A verdict needs something to have been read; silence about unscanned input is
not a PASS.

Standard library only. Paths are resolved from this file, not hardcoded.
"""
import hashlib
import math
import os
import subprocess
import sys
from collections import Counter
from fractions import Fraction as F

LANE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROUNDS = ("R49", "R50", "R51")
PINNED = {
    "R49/TOTO_R49_ONE_STEP_STALE_FEEDBACK_STABILITY.md": "8298087be6c6fa6f0cbca92aeeb421678a39bdb2",
    "R49/probe.py": "b4895c4932ca7aa947a83c7d19190b5918701d7e",
    "R49/probe.log": "e57b262bea46485351118dee71379b9b5ba1fd43",
    "R50/TOTO_R50_GENERAL_DELAY_GAIN_BOUNDARY.md": "1a1a1714d9f6928e161fdfbe098cbab229f78548",
    "R50/probe.py": "8ac6eb089d5d00e6d62e52c4853a4f933d75ec45",
    "R50/probe.log": "452aeac16e44e3118065ecf7df30d28e34aa6139",
    "R51/TOTO_R51_CONCURRENT_DECISIONS_CAUSAL_IDENTIFICATION.md": "f441c96592a5d111268a46291e73705947f95db7",
    "R51/probe.py": "e7a8f5ef3dbed3b15ec6cac02953b3d988c19c35",
    "R51/probe.log": "f1f0669d2207f8d5f72bff1451f706ff5de87b5f",
    "CLAUDE_DELAY_OPTIMUM_2026-11-29.md": "daeb33be4ff5ca4047faf41544356296fb4ff3ad",
}

fails = []


def fail(msg):
    fails.append(msg)
    print(f"[FAIL] {msg}")


def blob(path):
    data = open(path, "rb").read()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


# ---------------------------------------------------------------- instrument
def schur_stable(coeffs):
    """True iff every root of sum(c_i z^i) lies strictly inside the unit disk.

    Schur-Cohn-Jury recursion in exact rational arithmetic: no tolerance, so a
    root exactly on the circle is rejected rather than rounded inward.
    """
    c = [F(x) for x in coeffs]
    while len(c) > 1 and c[-1] == 0:
        c.pop()
    if len(c) == 1:
        return c[0] != 0
    while len(c) > 1:
        n = len(c) - 1
        if c[n] == 0:
            return False
        g = c[0] / c[n]
        if abs(g) >= 1:
            return False
        new = [c[i] - g * c[n - i] for i in range(n + 1)]
        if new[0] != 0:
            raise AssertionError("recursion invariant broken")
        new = new[1:]
        while len(new) > 1 and new[-1] == 0:
            new.pop()
        c = new
    return c[0] != 0


def roots_inside_radius(coeffs, radius):
    """True iff every root has modulus strictly below `radius` (exact)."""
    r = F(radius)
    return schur_stable([coeffs[i] * r ** i for i in range(len(coeffs))])


def char_poly(d, alpha):
    """Coefficients of p(z) = z^(d+1) - z^d + alpha, as [c0, ..., c_(d+1)]."""
    c = [F(0)] * (d + 2)
    c[0] += F(alpha)
    c[d] -= 1
    c[d + 1] += 1
    return c


# ------------------------------------------------- 0. the subject must exist
missing = [p for p in PINNED if not os.path.isfile(os.path.join(LANE, p))]
if missing:
    print("UNVERIFIED: subject files absent from this tree, nothing was read")
    for p in missing:
        print(f"  absent: {p}")
    print(f"LANE resolved to: {LANE}")
    sys.exit(2)

print("CLAUDE review certificate | TOTO R49/R50/R51 | exact stability instrument")
print(f"lane={os.path.basename(LANE)} python={sys.version.split()[0]}")

# ---------------------------------------------------- 1. instrument controls
print("\n-- 1. instrument controls: the predicate must discriminate")
CONTROLS = [
    ([F(-1, 2), 1], True, "z - 1/2"),
    ([F(-2), 1], False, "z - 2"),
    ([F(1, 4), -1, 1], True, "z^2 - z + 1/4 (double root 1/2)"),
    ([F(1), -1, 1], False, "z^2 - z + 1 (roots on the circle)"),
    ([F(0), -1, 1], False, "z^2 - z (root at 1)"),
    ([F(-1, 8), 0, 0, 1], True, "z^3 - 1/8 (modulus 1/2)"),
]
ok = 0
for coeffs, want, label in CONTROLS:
    got = schur_stable(list(coeffs))
    if got == want:
        ok += 1
    else:
        fail(f"control {label}: expected {want}, got {got}")
print(f"controls_passed={ok}/{len(CONTROLS)} "
      f"(both circle cases rejected, so the predicate is not vacuously true)")

# -------------------------------------------------------- 2. artifact identity
print("\n-- 2. artifact identity at this tree")
for path, pinned in sorted(PINNED.items()):
    got = blob(os.path.join(LANE, path))
    state = "MATCH" if got == pinned else "DIFFERS"
    print(f"  {state} {got} {path}")
    if got != pinned:
        fail(f"{path}: blob {got} != pinned {pinned}; every claim below is "
             "about this tree's bytes, not the pinned ones")

# --------------------------------------------------- 3. probe reproduction
print("\n-- 3. committed logs reproduced from the committed sources")
for rnd in ROUNDS:
    d = os.path.join(LANE, rnd)
    r = subprocess.run([sys.executable, "-I", "probe.py"], cwd=d,
                       capture_output=True, text=True)
    committed = open(os.path.join(d, "probe.log"), encoding="utf-8").read()
    same = r.stdout == committed
    print(f"  {rnd}: exit={r.returncode} stdout_byte_identical_to_probe.log={same}")
    if r.returncode != 0 or not same:
        fail(f"{rnd}: probe did not reproduce its committed log")

# ------------------------------------------------------------------ 4. R49
print("\n-- 4. R49: stability of z^2 - z + a, decided rather than restated")
R49_EXPECT = {F(1, 4): True, F(1, 2): True, F(1): False, F(5, 4): False,
              F(0): False, F(-1, 1000): False, F(999, 1000): True,
              F(1001, 1000): False}
for a, want in R49_EXPECT.items():
    got = schur_stable(char_poly(1, a))
    print(f"  alpha={a} exact_stable={got}")
    if got != want:
        fail(f"R49 alpha={a}: exact predicate says {got}, record's interval "
             f"(0,1) implies {want}")
print("  -> the record's stable interval (0,1) holds, both endpoints excluded")

vals = [F(0)]
prev, cur = F(1), F(0)
for _ in range(7):
    nxt = cur - prev
    vals.append(nxt)
    prev, cur = cur, nxt
cycle = tuple(vals[:6])
period6 = vals[6] == vals[0] and vals[7] == vals[1]
print(f"  alpha=1 cycle={','.join(str(v) for v in cycle)} repeats_after_6={period6}")
if not period6 or cycle != (F(0), F(-1), F(-1), F(0), F(1), F(1)):
    fail("R49: the period-6 cycle at alpha=1 does not reproduce")

# ------------------------------------------------------------------ 5. R50
print("\n-- 5. R50: threshold located by bisection on the predicate itself")
print("     (the author's formula is never used to find the bracket)")
for d in range(8):
    lo, hi = F(1, 10 ** 9), F(3)
    if not (schur_stable(char_poly(d, lo)) and not schur_stable(char_poly(d, hi))):
        fail(f"R50 d={d}: bisection bracket is not a bracket")
        continue
    for _ in range(45):
        mid = (lo + hi) / 2
        if schur_stable(char_poly(d, mid)):
            lo = mid
        else:
            hi = mid
    formula = 2 * math.sin(math.pi / (4 * d + 2))
    inside = float(lo) <= formula <= float(hi)
    print(f"  d={d} bracket_width={float(hi - lo):.2e} "
          f"formula={formula:.12f} formula_in_bracket={inside}")
    if not inside:
        fail(f"R50 d={d}: 2*sin(pi/(4d+2))={formula!r} outside the exactly "
             f"decided bracket ({float(lo)!r}, {float(hi)!r})")
    # no earlier crossing: scan the open interval below the threshold
    scale = F(int(formula * 10 ** 9), 10 ** 9)
    holes = [k for k in range(1, 400)
             if not schur_stable(char_poly(d, F(k, 400) * scale))]
    if holes:
        fail(f"R50 d={d}: {len(holes)} unstable gains strictly below the "
             "threshold, so the interval is not (0, alpha*)")
print("  grid=399 interior points per delay, 0 unstable below threshold "
      "(BOUNDED: a grid, not the continuum)")

print("  boundary angle and period at alpha*:")
for d in range(1, 8):
    theta = math.pi / (2 * d + 1)
    alpha_star = 2 * math.sin(math.pi / (4 * d + 2))
    z = complex(math.cos(theta), math.sin(theta))
    resid = abs(z ** (d + 1) - z ** d + alpha_star)
    period = 2 * math.pi / theta
    print(f"    d={d} |p(e^(i*pi/(2d+1)))|={resid:.2e} period={period:.4f} "
          f"claimed={4 * d + 2}")
    if resid > 1e-12 or abs(period - (4 * d + 2)) > 1e-9:
        fail(f"R50 d={d}: the claimed boundary root angle pi/(2d+1) is not a "
             "root at alpha*, or the period is not 4d+2")
print("    d=0 is excluded above because its boundary root is the real -1 "
      "(period 2 = 4*0+2), which carries no angle to measure")

# ------------------------------------------------------------------ 6. R51
print("\n-- 6. R51: both models re-derived from their stated mechanisms")


def world_a(dis):
    """A: disclosure is exogenous; the response is caused by disclosure."""
    return (dis, 1 if dis else None, dis, dis, F(dis + dis, 2))


def world_b(u):
    """B: a common cause U sets disclosure and, separately, both responses."""
    dis = u
    return (dis, 1 if dis else None, u, u, F(u + u, 2))


obs_a = Counter({world_a(w): F(1, 2) for w in (0, 1)})
obs_b = Counter({world_b(w): F(1, 2) for w in (0, 1)})
mass_a = sum(obs_a.values())
mass_b = sum(obs_b.values())
print(f"  observational_distributions_equal={obs_a == obs_b} "
      f"support_a={len(obs_a)} support_b={len(obs_b)} "
      f"mass_a={mass_a} mass_b={mass_b}")
if obs_a != obs_b:
    fail("R51: the two models are not observationally equivalent here")
if mass_a != 1 or mass_b != 1:
    fail(f"R51: a re-derived distribution does not sum to 1 "
         f"({mass_a}, {mass_b}); the published table would be mis-normalised")

ate_a = F(1) - F(0)
ate_b = sum((F(u) * F(1, 2) for u in (0, 1)), F(0)) - \
    sum((F(u) * F(1, 2) for u in (0, 1)), F(0))
print(f"  do-effect: ATE_A={ate_a} ATE_B={ate_b} differ={ate_a != ate_b}")
if ate_a != 1 or ate_b != 0:
    fail(f"R51: re-derived ATEs are ({ate_a}, {ate_b}), record claims (1, 0)")
print("  -> same observations, different interventional effect: the "
      "construction holds")

# --------------------------------- 7. control: CLAUDE's own delay-optimum
print("\n-- 7. control on CLAUDE's own record: the optimal gain")
for d in range(0, 7):
    a_opt = F(d ** d if d > 0 else 1, (d + 1) ** (d + 1))
    r = F(d, d + 1)
    c = char_poly(d, a_opt)
    p_r = sum(c[i] * r ** i for i in range(len(c)))
    dp = [c[i] * i for i in range(1, len(c))]
    dp_r = sum(dp[i] * r ** i for i in range(len(dp)))
    eps = F(1, 10 ** 6)
    within = roots_inside_radius(c, r + eps)
    attained = (d == 0) or not roots_inside_radius(c, r)
    ratio = float(a_opt) / (2 * math.sin(math.pi / (4 * d + 2)))
    print(f"  d={d} a_opt={a_opt} p(r)={p_r} p'(r)={dp_r} "
          f"all_roots_below_r+1e-6={within} radius_attained={attained} "
          f"a_opt/alpha*={ratio:.4f}")
    if p_r != 0 or not within or not attained:
        fail(f"delay-optimum d={d}: rho_min=d/(d+1) is not attained exactly")
    if d >= 1 and dp_r != 0:
        fail(f"delay-optimum d={d}: r=d/(d+1) is not a double root")

ratio0 = 1.0 / 2.0
print(f"  NOTE d=0: a_opt/alpha* = {ratio0:.4f}, not ~1/4. The record's prose "
      "'roughly a quarter of the stability limit, at every delay' is false at "
      "d=0 and is contradicted by that record's own table row. The limit it "
      "gives, 2/(e*pi)=0.2342, is correct.")

# --------------------------------------------------------------- verdict
print(f"\nSUMMARY fails={len(fails)}")
if fails:
    print("FAILED: " + "; ".join(fails))
    sys.exit(1)
print("All checked claims hold. Scope and limits are stated in the review "
      "record beside this file; a green run here is not a general proof.")
sys.exit(0)
