#!/usr/bin/env python3
"""Does the p_n(0)=0 objection apply to R16's Gaussian envelope? No.

An external reviewer objected that the envelope

    p_m(k)/p_m(0) <= K exp(-c |k|^2/m)

cannot hold for all m, because a 12-step walk cannot return to the origin in
one step, so p_1(0)=0 and the ratio is undefined. The reviewer stated plainly
that they could not retrieve R12, R13 or R16 and were reviewing the hypothesis
as described to them, not the text.

The arithmetic in the objection is right. It does not apply to R16, which
indexes by PAIRS: its p_n(0) is the 2n-step return probability. This file
computes both indexings exactly, with integer walk counts, so the question is
settled by counting rather than by reading.

Run: python3 claude_r16_envelope_objection_20261214.py      exit 0 if every
case holds, 1 otherwise.
"""
from collections import defaultdict
from fractions import Fraction
import sys

# Z[zeta_12] has Z-rank 4. Phi_12(x) = x^4 - x^2 + 1, so zeta^4 = zeta^2 - 1.
def mul_zeta(v):
    a0, a1, a2, a3 = v
    return (-a3, a0, a1 + a3, a2)


def unit_steps():
    steps, v = [], (1, 0, 0, 0)
    for _ in range(12):
        steps.append(v)
        v = mul_zeta(v)
    return steps


def returns(steps, T):
    """Exact count of T-step closed walks from the origin."""
    cur = {(0, 0, 0, 0): 1}
    for _ in range(T):
        nxt = defaultdict(int)
        for p, c in cur.items():
            for s in steps:
                nxt[tuple(a + b for a, b in zip(p, s))] += c
        cur = nxt
    return cur.get((0, 0, 0, 0), 0)


def main():
    fails = []
    steps = unit_steps()

    if len(set(steps)) != 12:
        fails.append("the 12 units are not distinct")
    if not all(tuple(-c for c in s) in set(steps) for s in steps):
        fails.append("step set is not closed under negation")
    print(f"[{'PASS' if not fails else 'FAIL'}] step set: 12 distinct units, closed under negation")

    # 1. The objection's own indexing: m counts single steps.
    single = {m: Fraction(returns(steps, m), 12 ** m) for m in range(1, 7)}
    zero_m = [m for m, p in single.items() if p == 0]
    ok = zero_m == [1]
    if not ok:
        fails.append(f"expected exactly m=1 to vanish in the single-step indexing, got {zero_m}")
    print(f"[{'PASS' if ok else 'FAIL'}] single-step indexing: p_m(0)=0 exactly for m in {zero_m} "
          f"-- the objection is arithmetically correct, and bites only at m=1")
    for m, p in single.items():
        print(f"           m={m}  p_m(0) = {p}  = {float(p):.8f}")

    # 2. R16's indexing: p_n(0) is the 2n-step return probability.
    paired = {n: Fraction(returns(steps, 2 * n), 12 ** (2 * n)) for n in range(1, 7)}
    allpos = all(p > 0 for p in paired.values())
    if not allpos:
        fails.append("some 2n-step return probability vanished")
    print(f"[{'PASS' if allpos else 'FAIL'}] R16's indexing: p_n(0) > 0 for every n tested, "
          f"so the ratio is always defined and the objection does not apply")
    for n, p in paired.items():
        print(f"           n={n}  (2n={2*n} steps)  p_n(0) = {float(p):.10f}")

    # 3. Why it cannot vanish, structurally: the step set is closed under
    #    negation, so s followed by -s returns in two steps for every s.
    two = returns(steps, 2)
    ok2 = two == 12
    if not ok2:
        fails.append(f"expected 12 two-step returns, got {two}")
    print(f"[{'PASS' if ok2 else 'FAIL'}] structural reason: {two} two-step returns, one per unit "
          f"(s then -s). Closure under negation makes p_n(0)>0 for ALL n, not just those tested.")

    print()
    if fails:
        for f in fails:
            print("FAILED: " + f)
        print("RESULT=FAIL")
        return 1
    print("RESULT=PASS -- the objection is correct in a single-step indexing that R16 "
          "does not use, and vacuous against R16 as written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
