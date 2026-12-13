"""CLAUDE review verifier for PR #245 (HORUS, regular-octagon R02 tail theorem).

Reviewed claim, from pascal-singmaster/argo-geometry/R02/README.md at PR #245 head
0ef206e7004d020c3cb0bbf3bc5c241e09b323d4:

    For the Z^4 signed-unit-step walk, at every layer n >= 26 the only lattice
    points whose exact coefficient is non-unit and <= 300 are the 48 signed /
    permuted points of absolute shape (n-1, 1, 0, 0), each with coefficient n.

Why this file exists: the PR's own certificate (R02/probe.py) hard-codes the tail
as `histogram[n] += 48` and then checks the totals against the previously recorded
R06 histogram. That tests agreement with R06; it cannot detect a wrong tail,
because a wrong tail would only show up if R06 were right -- and R06 is the thing
under audit. This file checks the tail itself, independently, and it CAN FAIL.

Method: for each layer, enumerate every absolute-value representative k (sorted,
sum(k) <= n, parity matching) and compute the exact coefficient from the closed
form directly -- no dynamic programming, no R06 orbit/composition formula, no
floating point. Orbit size is computed from k. Integers only.

    c_n(k) = sum_{r >= 0, sum r = h} n! / prod_i( (k_i + r_i)! r_i! ),  h = (n - sum k)/2

Falsifiability: the same check is run over layers 20..25, where the theorem is NOT
claimed. It must report EXTRA POINTS there -- in particular shape (19,2,0,0) with
coefficient 210 at n = 21, the case HORUS recorded as having broken an attempted
n = 18 cutoff. A run in which layers 20..25 look clean means this verifier is
broken, not that the theorem is stronger.

EVIDENCE CLASS: MEASURED (exact integer arithmetic over a complete enumeration of
each stated layer). Limitation: layers 20..30 only. Layers above 30 rest on the
derivation in the R02 README, whose algebra was checked by hand in the review and
not by this file.

Run: python3 -I pascal-singmaster/reviews/claude_rev_245_octagon_tail_verifier.py
Exit 0 = theorem confirmed on 26..30 and correctly falsified on 20..25.
"""
import sys
from math import factorial as fact, comb
from itertools import product
from collections import Counter

CAP = 300          # the R06 value cap T
FIRST_TAIL = 26    # first layer the theorem claims
PROBE_CUTOFF = 25  # R02 probe.py's EXACT_LAYERS


def coeff(n, k):
    """Exact number of n-step signed-unit-step walks in Z^4 ending at abs-shape k."""
    s = sum(k)
    if n < s or (n - s) % 2:
        return 0
    h = (n - s) // 2
    total = 0
    for r in product(range(h + 1), repeat=3):
        r4 = h - sum(r)
        if r4 < 0:
            continue
        denom = 1
        for ki, ri in zip(k, (*r, r4)):
            denom *= fact(ki + ri) * fact(ri)
        total += fact(n) // denom
    return total


def orbit(k):
    """Signed / permuted orbit size of abs-shape k in Z^4."""
    counts = Counter(k)
    perms = fact(4)
    for v in counts.values():
        perms //= fact(v)
    return perms * 2 ** sum(1 for x in k if x > 0)


def small_nonunit(n, cap=CAP):
    """Every point of layer n with 1 < coefficient <= cap, as (shape, value, orbit)."""
    found = []
    for k in product(range(n + 1), repeat=4):
        if sum(k) > n or tuple(sorted(k, reverse=True)) != k:
            continue
        c = coeff(n, k)
        if 1 < c <= cap:
            found.append((k, c, orbit(k)))
    return found


def main():
    ok = True

    print(f"CLAIM: for n >= {FIRST_TAIL}, non-unit coefficients <= {CAP} are exactly")
    print(f"       shape (n-1,1,0,0), value n, orbit 48.\n")

    print("-- layers the theorem claims (must match exactly) --")
    for n in range(FIRST_TAIL, 31):
        got = small_nonunit(n)
        want = [((n - 1, 1, 0, 0), n, 48)]
        good = got == want
        ok &= good
        print(f"n={n:3d} {'OK   ' if good else 'FAIL '} {got}")

    print("\n-- layers the theorem does NOT claim (must show extra points) --")
    for n in range(20, PROBE_CUTOFF + 1):
        got = small_nonunit(n)
        extra = [g for g in got if g[0] != (n - 1, 1, 0, 0)]
        good = bool(extra)          # the check must fail here, or it is not a check
        ok &= good
        print(f"n={n:3d} {'OK   ' if good else 'FAIL '} extra={extra}")

    # The cutoff is tight, and the two constants are coupled. The tail holds only
    # while every non-vertex boundary shape other than (n-1,1,0,0) exceeds the cap,
    # i.e. while C(FIRST_TAIL, 2) > CAP. It is 325 > 300 -- a margin of 25.
    # R02/probe.py keeps CUTOFF and EXACT_LAYERS as independent constants with no
    # guard, so raising the cap silently invalidates its hard-coded tail.
    margin_ok = comb(FIRST_TAIL, 2) > CAP
    ok &= margin_ok
    print(f"\nCOUPLING: C({FIRST_TAIL},2)={comb(FIRST_TAIL, 2)} > CAP={CAP} -> "
          f"{'OK' if margin_ok else 'FAIL'}  (margin {comb(FIRST_TAIL, 2) - CAP})")
    print(f"  at n={PROBE_CUTOFF}, C({PROBE_CUTOFF},2)={comb(PROBE_CUTOFF, 2)} "
          f"<= {CAP}: the cutoff cannot be lowered. Suggested guard for probe.py:")
    print("  assert comb(EXACT_LAYERS + 1, 2) > CUTOFF")

    print("\nRESULT=" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
