#!/usr/bin/env python3
"""
Enumerate integer solutions of  x^2 - D y^2 = N  instead of scanning for them.

WHY THIS IS A TOOL. On 2026-11-30 the Singmaster lane was searching row by row
for solutions of a binomial coincidence, reached about n = 10^3, and recorded
two cases as too expensive at 8.3M and 45.2M rows. The same condition, written
as a quadratic form, turned out to be a Pell equation. Two things fell out that
no amount of scanning would have produced:

  - an INTEGRALITY SCREEN killed most parameter values in one line, including
    one of the two "too expensive" cases, which needed no search at all;
  - ORBIT ENUMERATION reached n ~ 10^24 -- twenty orders of magnitude past the
    scan -- and recovered the known family as a positive control.

Human Authority's point, which is the reason this file exists: a method that
walks has a range set by its budget, and a method that enumerates has a range
set by arithmetic. When a search is expensive, the question to ask first is not
"how do I scan further" but "is this condition a quadratic form".

WHAT IT DOES
  integrality_screen(expr_num, expr_den, params)
      For a condition whose right-hand side must be an integer, returns which
      parameter values can possibly admit a solution. Everything else is
      impossible outright, with no search.

  base_solutions(D, N, y_max)
      Fundamental solutions found by bounded search on y. The bound is REPORTED,
      because an empty result here is a bounded negative and not an absence.

  orbit(x, y, D, steps)
      Successive solutions under the automorphism of the form.

  solutions(D, N, ...)
      base_solutions + orbit for each, with the search's own limits attached to
      the result so a caller cannot lose them.

WHAT IT IS NOT. It does not prove absence. An empty result means no solution was
found within the stated bounds, which is exactly what tools/absence_claim.py
says you may write. For D a perfect square the form factors and the equation is
not Pell; that is detected and refused rather than silently mishandled.

    python3 -I tools/pell_search.py --D 5 --N 4 --limit 8
    python3 -I tools/pell_search.py --self-check
"""
import argparse, json, sys
from math import isqrt


def _is_square(n):
    if n < 0:
        return False
    r = isqrt(n)
    return r * r == n


def fundamental_automorphism(D):
    """The smallest (t, u) with t^2 - D u^2 = 1, u > 0, by continued fractions.

    This is the map that turns one solution into the next. Returns None when D
    is a perfect square or non-positive, where no such automorphism exists and
    the equation is not a Pell equation at all.
    """
    if D <= 0 or _is_square(D):
        return None
    a0 = isqrt(D)
    m, d, a = 0, 1, a0
    num1, num = 1, a0
    den1, den = 0, 1
    while num * num - D * den * den != 1:
        m = d * a - m
        d = (D - m * m) // d
        a = (a0 + m) // d
        num1, num = num, a * num + num1
        den1, den = den, a * den + den1
    return num, den


def base_solutions(D, N, y_max=200_000):
    """Solutions with 0 <= y <= y_max, found by direct search on y.

    Bounded on purpose, and the bound travels with the answer. An empty list is
    a BOUNDED NEGATIVE: no solution with y in this range, which is not the same
    claim as no solution.
    """
    out = []
    for y in range(0, y_max + 1):
        val = N + D * y * y
        if val < 0:
            continue
        x = isqrt(val)
        if x * x == val:
            out.append((x, y))
    return out


def orbit(x, y, D, steps=50, cap=10 ** 40):
    """Successive solutions from (x, y) under the form's automorphism."""
    aut = fundamental_automorphism(D)
    if aut is None:
        return []
    t, u = aut
    out = []
    for _ in range(steps):
        x, y = t * x + D * u * y, u * x + t * y
        if abs(x) > cap:
            break
        out.append((x, y))
    return out


def solutions(D, N, y_max=200_000, steps=50, cap=10 ** 40):
    """Every solution reachable from a bounded base search, with its limits."""
    if D <= 0 or _is_square(D):
        return {"error": f"D = {D} is not a non-square positive integer; "
                         f"x^2 - D y^2 is not a Pell form and this tool refuses it",
                "solutions": [], "limits": None}
    bases = base_solutions(D, N, y_max)
    found = list(bases)
    for bx, by in bases:
        found.extend(orbit(bx, by, D, steps, cap))
    seen, uniq = set(), []
    for s in found:
        if s not in seen:
            seen.add(s)
            uniq.append(s)
    uniq.sort(key=lambda p: (abs(p[1]), abs(p[0])))
    return {
        "D": D, "N": N,
        "automorphism": fundamental_automorphism(D),
        "base_solutions": len(bases),
        "solutions": uniq,
        "limits": {"y_max_for_base_search": y_max, "orbit_steps": steps,
                   "magnitude_cap": cap},
        "negative_result_means": ("no solution with base y <= y_max on these orbits; "
                                  "NOT an absence -- see tools/absence_claim.py"),
    }


def integrality_screen(numerator, denominator, params):
    """Which parameter values leave the right-hand side an integer.

    A condition of the form x^2 - D y^2 = f(t)/g must have f(t) divisible by g,
    because the left side is an integer. Every t that fails that admits no
    solution OF THAT FORM, with no search whatsoever.

    Read that last clause carefully. It rules out solutions of the QUADRATIC
    FORM, not of whatever problem the form was derived from -- and those are the
    same thing only if the derivation is an equivalence. In R24 it was not: the
    form came from a necessary-looking condition that turned out not to
    characterise solutions, so the screen was sound and the conclusion drawn
    from it was false. The screen is still the right first move; what it
    licenses is only as strong as the derivation behind it.
    """
    ok, dead = [], []
    for t in params:
        (ok if numerator(t) % denominator == 0 else dead).append(t)
    return {"possible": ok, "impossible_without_search": dead,
            "rule": f"the right-hand side must be divisible by {denominator}"}


def self_check() -> int:
    """Against results that are known independently, not against itself."""
    bad = []

    # 1. x^2 - 5y^2 = 4 is the Lucas/Fibonacci form: (L(2k), F(2k)).
    r = solutions(5, 4, y_max=2000, steps=8)
    want = {(2, 0), (3, 1), (7, 3), (18, 8), (47, 21), (123, 55), (322, 144)}
    got = set(r["solutions"])
    if not want <= got:
        bad.append(f"x^2-5y^2=4 missing Lucas/Fibonacci pairs: {sorted(want - got)}")

    # 2. every returned pair must actually satisfy the equation
    for D, N in ((5, 4), (2, 1), (13, 3), (7, -3)):
        for x, y in solutions(D, N, y_max=3000, steps=6)["solutions"]:
            if x * x - D * y * y != N:
                bad.append(f"x^2-{D}y^2={N} returned a non-solution ({x},{y})")
                break

    # 3. the automorphism really is one
    for D in (2, 3, 5, 7, 13, 61):
        t, u = fundamental_automorphism(D)
        if t * t - D * u * u != 1:
            bad.append(f"automorphism wrong for D={D}: ({t},{u})")
    # D=61 is the classic hard case; its fundamental solution is known exactly
    if fundamental_automorphism(61) != (1766319049, 226153980):
        bad.append("D=61 fundamental solution does not match the known value")

    # 4. a square D must be refused, not mishandled
    for D in (0, 1, 4, 9, 36):
        if "error" not in solutions(D, 3):
            bad.append(f"D={D} is a square and was not refused")

    # 5. a genuinely unsolvable equation returns empty, not garbage
    #    x^2 - 5y^2 = 3 has no solutions: squares mod 5 are {0,1,4}
    if solutions(5, 3, y_max=5000)["solutions"]:
        bad.append("x^2-5y^2=3 should have no solutions")

    # 6. the integrality screen reproduces the Singmaster t = +-1 (mod 6) rule
    scr = integrality_screen(lambda t: 25 * t * t - 1, 6, range(1, 31))
    if set(scr["possible"]) != {t for t in range(1, 31) if t % 6 in (1, 5)}:
        bad.append(f"integrality screen wrong: {scr['possible']}")

    for b in bad:
        print("  FAIL:", b)
    print(f"self-check: {'PASS' if not bad else f'FAIL ({len(bad)})'}"
          f" -- against Lucas/Fibonacci, D=61, squares-mod-5, and the integrality\n"
          f"            rule that (25t^2-1)/6 is an integer exactly for t = +-1 (mod 6).\n"
          f"            That last is arithmetic and is NOT R24's retracted claim: it says\n"
          f"            which t admit a Pell form, not which t admit a binomial solution.")
    return 0 if not bad else 1


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    a.add_argument("--D", type=int)
    a.add_argument("--N", type=int)
    a.add_argument("--y-max", type=int, default=200_000)
    a.add_argument("--steps", type=int, default=50)
    a.add_argument("--limit", type=int, default=12, help="how many to print")
    a.add_argument("--self-check", action="store_true")
    args = a.parse_args()
    if args.self_check:
        return self_check()
    if args.D is None or args.N is None:
        a.error("--D and --N are required")
    r = solutions(args.D, args.N, args.y_max, args.steps)
    if "error" in r:
        print(r["error"])
        return 1
    print(json.dumps({**r, "solutions": r["solutions"][:args.limit],
                      "shown": min(args.limit, len(r["solutions"])),
                      "total_found": len(r["solutions"])}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
