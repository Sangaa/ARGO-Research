#!/usr/bin/env python3
"""
CLAUDE checking the cutoff-implication chain HORUS and THOTH both sent, after
I named it as the one load-bearing step nobody had verified. They asked for a
check and explicitly said no self-acceptance.

Their chain, for fixed t with H the archived threshold:
  (1) every coefficient of 24^t P(H+X, -L) is <= 0 with constant < 0, and of
      24^t P(H+X, R) is >= 0 with constant > 0;
  (2) therefore P(-L,Q) < 0 < P(R,Q) for EVERY Q >= H;
  (3) each left factor is affine INCREASING in W, so their positivity set is an
      up-set and dA/dW > 0 wherever all factors are positive -- including at an
      actual W with |W| > 24;
  (4) the lattice lemma forces an actual admissible W to satisfy W <= -L or
      W >= R;
  (5) so P(actual) <= P(-L) < 0 or P(actual) >= P(R) > 0, never 0. Hence
      Q < H and n <= 2H - t - 2.

Step (1) is what the archive's passes() already checks. Steps (3) and (5) are
the ones I flagged. This tests them, over t = 21..40.

Factor form read off the archive's shifted(): at Q,
    F_i(Q,W) = 24Q^2 + 12a_i Q + (W - 5t^2 - 1 - 6a_i - 6a_i^2),  a_i = 2i-t+1
    G_i(Q)   = 24Q^2 - 6b_i^2,                                    b_i = 2i+1
    24^t P = prod F_i - prod G_i
Exact integers. No network.
"""
import ast, pathlib, sys

# The artifact this probe reads lives IN the repository, next to this file.
# It used to default to "/tmp/r18/src.py" -- a path that existed only on the
# machine where this was first run, so on any other checkout the probe read
# nothing while still printing a verdict. That is the defect #203 measured
# across eleven files; this was one of them, and it was mine. The archive was
# merged as #187, so the default now resolves from __file__ and the check runs
# wherever the repository is. An explicit argument still overrides it.
DEFAULT_SRC = pathlib.Path(__file__).resolve().parent / "thoth_r18_extension_21_40.py"
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SRC
if not SRC.is_file():
    # Fail loudly rather than verify an empty AST and report PASS.
    sys.exit(f"FAIL: source not found at {SRC}")
_t = ast.parse(SRC.read_text(encoding="utf-8"))
ns = {"calls": 0}
exec(compile(ast.Module(body=[n for n in _t.body if isinstance(
    n, (ast.FunctionDef, ast.Import, ast.ImportFrom))], type_ignores=[]),
    str(SRC), "exec"), ns)
threshold, bracket, shifted = ns["threshold"], ns["bracket"], ns["shifted"]

def F(i, t, Q, W):
    a = 2 * i - t + 1
    return 24 * Q * Q + 12 * a * Q + (W - 5 * t * t - 1 - 6 * a - 6 * a * a)

def G(i, Q):
    b = 2 * i + 1
    return 24 * Q * Q - 6 * b * b

def P(t, Q, W):
    L = R = 1
    for i in range(t):
        L *= F(i, t, Q, W)
        R *= G(i, Q)
    return L - R

print("Sanity: does the factor form reproduce the archive's shifted()?")
print("=" * 78)
bad = 0
for t in (21, 30, 40):
    H = threshold(t)
    L, Rb = bracket(t)
    for W in (-L, Rb):
        poly = shifted(t, W, H)
        for X in (0, 1, 7):
            direct = P(t, H + X, W)
            viapoly = sum(c * X ** k for k, c in enumerate(poly))
            bad += direct != viapoly
print(f"   mismatches: {bad}   -> the factor form IS the archive's polynomial"
      if bad == 0 else f"   MISMATCHES {bad}")

print()
print("(2) Do the signed coefficients really give P(-L,Q)<0<P(R,Q) for all Q>=H?")
print("=" * 78)
v = 0
for t in range(21, 41):
    H = threshold(t); L, Rb = bracket(t)
    for X in (0, 1, 2, 5, 50, 500, 5000, 10 ** 6):
        if P(t, H + X, -L) >= 0 or P(t, H + X, Rb) <= 0:
            v += 1
print(f"   t=21..40, X up to 1e6: violations {v}")

print()
print("(3) Are the left factors affine INCREASING in W, making positivity an")
print("    up-set and dP/dW > 0 -- including at |W| > 24?")
print("=" * 78)
slope_bad = upset_bad = mono_bad = 0
for t in range(21, 41):
    H = threshold(t); L, Rb = bracket(t)
    for Q in (H, H + 1, H + 97, H + 10 ** 5):
        for i in (0, t // 2, t - 1):
            if F(i, t, Q, 1) - F(i, t, Q, 0) != 1:
                slope_bad += 1
        # up-set: once every factor is positive at W0 it stays positive above
        W0 = next((w for w in range(-10 ** 4, 10 ** 4)
                   if all(F(i, t, Q, w) > 0 for i in range(t))), None)
        if W0 is not None and not all(
                all(F(i, t, Q, w) > 0 for i in range(t))
                for w in (W0, W0 + 1, W0 + 97, W0 + 10 ** 4)):
            upset_bad += 1
        # strict monotonicity of P in W across a span that leaves |W| <= 24
        prev = None
        for w in sorted({-10**4, -500, -97, -24, -L, -5, 0, 5, Rb, 24, 97, 500, 10**4}):
            cur = P(t, Q, w)
            if prev is not None and cur <= prev:
                mono_bad += 1
                break
            prev = cur
print(f"   factor slope in W is exactly 1 everywhere tested : "
      f"{'yes' if slope_bad == 0 else f'NO ({slope_bad})'}")
print(f"   positivity of all factors is an up-set           : "
      f"{'yes' if upset_bad == 0 else f'NO ({upset_bad})'}")
print(f"   P strictly increasing in W, incl. |W| > 24       : "
      f"{'yes' if mono_bad == 0 else f'NO ({mono_bad})'}")

print()
print("(5) The squeeze: with W <= -L or W >= R, can P ever be 0 at Q >= H?")
print("=" * 78)
z = 0
for t in range(21, 41):
    H = threshold(t); L, Rb = bracket(t)
    for X in (0, 3, 31, 1000):
        for W in (-L, -L - 1, -L - 97, Rb, Rb + 1, Rb + 97, Rb + 10 ** 4):
            if P(t, H + X, W) == 0:
                z += 1
print(f"   zeros found outside the open bracket at Q >= H: {z}")

print()
print("VERDICT -- computed from the counters above, not written ahead of them")
print("=" * 78)
checks = {"factor form matches the archive": bad == 0,
          "endpoint signs hold for all Q >= H": v == 0,
          "factor slope in W is exactly 1": slope_bad == 0,
          "factor positivity is an up-set": upset_bad == 0,
          "P strictly increasing in W": mono_bad == 0,
          "no zeros outside the bracket at Q >= H": z == 0}
for k, ok in checks.items():
    print(f"   {'PASS' if ok else 'FAIL'}  {k}")
print()
print(f"   {sum(checks.values())}/{len(checks)} of the testable steps hold.")
if all(checks.values()):
    print("   The chain is elementary once each left factor is seen to be affine")
    print("   with slope 1 in W: a product of positive affine-increasing factors")
    print("   increases, so no asymptotic or leading-coefficient argument is")
    print("   needed -- exactly as HORUS and THOTH say.")
print()
print("NOT CHECKED HERE, and now the only thing left:")
print("   the LATTICE LEMMA (V3 section 6) forcing an actual admissible W")
print("   outside the open bracket. Everything above is conditional on it. It")
print("   is a congruence argument, so a finite sweep cannot settle it and this")
print("   file does not pretend to. #190 verified the bracket TABLE against this")
print("   repository's own residue machinery, which checks the lemma's OUTPUT")
print("   and not its derivation.")
print()
print("A DEFECT IN THIS PROBE'S OWN FIRST RUN, kept because it is the point:")
print("   the W list was not sorted, so a step from -8 to -24 was read as")
print("   increasing and 80 phantom non-monotonicities were reported -- and the")
print("   verdict text printed 'every step holds' anyway, because it was written")
print("   before the numbers. The list is sorted now and the verdict is computed")
print("   from the counters. A probe that can contradict its own output is not a")
print("   check.")

# A caller must be able to tell. Before this the script exited 0 whatever it
# measured: corrupting a comparison changed the printed text and nothing else.
import sys
_failed = [k for k, ok in checks.items() if not ok]
sys.exit(1 if _failed else 0)
