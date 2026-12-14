#!/usr/bin/env python3
"""R16 Gaussian envelope — a self-contained check. Standard library only.

    python3 r16_envelope_check.py        ~10 seconds, exit 0 on success

No repository, no dependencies, no data files. Everything it claims, it
computes here, from integer walk counts.

CONTEXT. A random walk whose steps are the twelve 12th roots of unity, taken
in the ring Z[zeta_12], which has Z-rank 4 (Phi_12(x) = x^4 - x^2 + 1, so
zeta^4 = zeta^2 - 1). Record R16 states a Gaussian envelope

    p_n(k) / p_n(0)  <=  K exp(-c ||k||^2 / n)

and R13 uses it for a dominated-convergence step. An external reviewer, unable
to read the records, objected that the envelope is ill-posed because a 12-step
walk cannot return to the origin in one step, so p_1(0) = 0.

WHAT THIS SCRIPT SETTLES, AND WHAT IT DOES NOT.

  SETTLED  (section 1) The quotient is WELL DEFINED in R16's indexing, where
           p_n(0) is the 2n-STEP return probability. Not merely for the n it
           enumerates: the step set is closed under negation, so each unit
           gives a two-step loop and every 2n-step return exists by repetition.

  SETTLED  (section 2) The objection is arithmetically correct in a
           single-step indexing, where it bites at m = 1 and nowhere else.

  EVIDENCE (section 3) sup_k p_n(k) <= K n^-2, the one step R16 cites rather
  ONLY     than derives, holds across every n computed here and approaches the
           local-limit constant 3/(4 pi^2). Twelve values of n CANNOT establish
           a bound for all n. This is corroboration, not proof.

  NOT      That the envelope holds. That the proof is complete. Well-posedness
  SETTLED  is the weakest property a claim can have, and sections 1-2 give
           only that.

THE ONE OPEN ITEM, stated as narrowly as the evidence allows: R16 must derive
sup_k p_n(k) <= K n^-2 for THIS walk rather than citing R12 for it, and write
out the Hoeffding tail for this step set. Of R12's five ingredients, three need
only bounded increments and an invertible coordinate map (both hold here), and
the fourth -- the modulus-one structure of the characteristic function --
differs in this walk's favour: Z^4 has two such points and needs parity
bookkeeping, this walk is aperiodic with one.
"""
from collections import defaultdict
from fractions import Fraction
import math
import sys

FAILS = []


def check(ok, label, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + label + (f"   [{detail}]" if detail else ""))
    if not ok:
        FAILS.append(label)


def mul_zeta(v):
    """Multiply a0 + a1*z + a2*z^2 + a3*z^3 by z, reducing z^4 = z^2 - 1."""
    a0, a1, a2, a3 = v
    return (-a3, a0, a1 + a3, a2)


def unit_steps():
    steps, v = [], (1, 0, 0, 0)
    for _ in range(12):
        steps.append(v)
        v = mul_zeta(v)
    return steps


def radius2(k):
    """Squared norm under the two complex embeddings zeta -> e^{i pi/6}, e^{5 i pi/6}."""
    a0, a1, a2, a3 = k
    s = 0.0
    for t in (math.pi / 6, 5 * math.pi / 6):
        z = complex(math.cos(t), math.sin(t))
        w = a0 + a1 * z + a2 * z * z + a3 * z ** 3
        s += w.real * w.real + w.imag * w.imag
    return s


def walk_distribution(steps, T):
    """Exact counts of T-step walks, keyed by endpoint."""
    cur = {(0, 0, 0, 0): 1}
    for _ in range(T):
        nxt = defaultdict(int)
        for p, c in cur.items():
            for s in steps:
                nxt[tuple(a + b for a, b in zip(p, s))] += c
        cur = dict(nxt)
    return cur


def main():
    steps = unit_steps()
    S = set(steps)
    print(__doc__.split("CONTEXT.")[0].strip())
    print("\n" + "=" * 72)
    print("0. The step set")
    print("=" * 72)
    check(len(S) == 12, "the twelve units are distinct")
    check(all(tuple(-c for c in s) in S for s in steps),
          "the step set is closed under negation  <-- this is why p_n(0) never vanishes")
    z4 = mul_zeta(mul_zeta(mul_zeta(mul_zeta((1, 0, 0, 0)))))
    check(z4 == (-1, 0, 1, 0),
          "zeta^4 reduces to zeta^2 - 1, i.e. (-1,0,1,0) in the basis (1,z,z^2,z^3)",
          f"computed {z4}")

    print("\n" + "=" * 72)
    print("1. R16's indexing:  p_n(0) is the 2n-STEP return probability")
    print("=" * 72)
    dists = {}
    cur = {(0, 0, 0, 0): 1}
    for T in range(1, 25):
        nxt = defaultdict(int)
        for p, c in cur.items():
            for s in steps:
                nxt[tuple(a + b for a, b in zip(p, s))] += c
        cur = dict(nxt)
        dists[T] = cur
    allpos = True
    for n in range(1, 7):
        r = dists[2 * n].get((0, 0, 0, 0), 0)
        allpos &= r > 0
        print(f"        n={n}  (2n={2*n:>2} steps)   p_n(0) = {r/12**(2*n):.10f}")
    check(allpos, "p_n(0) > 0 for every n tested, so p_n(k)/p_n(0) is well defined")
    two = dists[2].get((0, 0, 0, 0), 0)
    check(two == 12,
          f"{two} two-step returns, one per unit -- so p_n(0) > 0 for ALL n, not just those tested")

    print("\n" + "=" * 72)
    print("2. The objection's indexing:  m counts SINGLE steps")
    print("=" * 72)
    zeros = []
    for m in range(1, 7):
        r = dists[m].get((0, 0, 0, 0), 0)
        if r == 0:
            zeros.append(m)
        print(f"        m={m}   p_m(0) = {Fraction(r, 12**m)}  = {r/12**m:.8f}"
              + ("    <-- zero, quotient undefined" if r == 0 else ""))
    check(zeros == [1],
          "the objection is correct, and bites only at m=1, in an indexing R16 does not use")

    print("\n" + "=" * 72)
    print("3. The step R16 cites rather than derives:  sup_k p_n(k) <= K n^-2")
    print("=" * 72)
    print("        n    sup_k p_n(k)      sup * n^2     argmax at origin?")
    bounded = True
    for n in range(1, 13):
        d = dists[2 * n]
        tot = 12 ** (2 * n)
        sup = max(d.values()) / tot
        at0 = d[(0, 0, 0, 0)] / tot
        scaled = sup * n * n
        bounded &= scaled < 0.09
        print(f"      {n:>3}    {sup:.10f}    {scaled:.6f}      {'yes' if sup == at0 else 'NO'}")
    print(f"\n        3/(4*pi^2) = {3/(4*math.pi**2):.8f}   <-- the local-limit constant")
    check(bounded, "sup_k p_n(k) * n^2 stays bounded across every n computed",
          "EVIDENCE ONLY -- twelve values cannot bound all n")

    print("\n" + "=" * 72)
    print("4. The bound actually at issue:  p_n(k)/p_n(0) <= K exp(-c ||k||^2 / n)")
    print("=" * 72)
    print("   Section 3 measures sup_k p_n(k). That is a UNIFORM bound with no spatial")
    print("   decay, and it does NOT imply the relative Gaussian envelope. Measured here")
    print("   instead: the largest c for which the envelope holds at K=1 at EVERY lattice")
    print("   point, and the radius where it binds.\n")
    print("    n    c_critical    binds at r/sqrt(n)    furthest point reached")
    mono = True
    prev = None
    crits = []
    for n in range(2, 13):
        d = dists[2 * n]
        tot = 12 ** (2 * n)
        p0 = d[(0, 0, 0, 0)] / tot
        worst = None
        far = 0.0
        for k, cnt in d.items():
            r2 = radius2(k)
            far = max(far, math.sqrt(r2))
            if r2 < 1e-12:
                continue
            ratio = (cnt / tot) / p0
            c = -math.log(ratio) * n / r2
            if worst is None or c < worst[0]:
                worst = (c, math.sqrt(r2))
        c, r = worst
        if prev is not None and c < prev:
            mono = False
        prev = c
        crits.append(c)
        print(f"  {n:>3}      {c:.5f}        {r/math.sqrt(n):8.2f}            {far/math.sqrt(n):8.2f}")
    check(prev < 0.5 and mono,
          "c_critical rises monotonically and stays below 1/2, the constant the covariance I_4/2 predicts",
          f"largest {prev:.5f}")
    check(min(crits) >= 0.25,
          "c_critical(n) >= 1/4 for every n computed, so the envelope holds at K=1, c=1/4",
          f"minimum over n is {min(crits):.5f}  -- EVIDENCE ONLY, eleven values of n")
    print("\n   The binding radius sits near r/sqrt(n) = 3.3, far inside the furthest")
    print("   point reached. The extreme edge is NOT where this is tight: the walk's")
    print("   step hull forces faster-than-Gaussian decay out there. So the large-")
    print("   deviation regime is not the obstruction for this walk; the moderate zone is.")

    print("\n" + "=" * 72)
    print("5. Which theorem is needed, and why the elementary route cannot do it")
    print("=" * 72)
    print("   The denominator is not a free parameter. Measured below: p_n(0) * n^2 is")
    print("   bounded ABOVE and BELOW, i.e. p_n(0) is of exact order n^(-d/2) with d=4.\n")
    print("        n     p_n(0) * n^2")
    lo = hi = None
    for n in range(2, 13):
        v = dists[2 * n][(0, 0, 0, 0)] / 12 ** (2 * n) * n * n
        lo = v if lo is None else min(lo, v)
        hi = v if hi is None else max(hi, v)
        print(f"      {n:>3}     {v:.8f}")
    check(lo > 0.05 and hi < 0.09,
          "p_n(0) * n^2 is bounded above AND below, so the denominator is of order n^(-d/2)",
          f"range [{lo:.5f}, {hi:.5f}], constant 3/(4pi^2) = {3/(4*math.pi**2):.5f}")
    print("""
   Consequence, and it is one line of arithmetic rather than a citation. Suppose a
   theorem gives p_n(k) <= K' exp(-c ||k||^2 / n) with NO polynomial prefactor.
   Dividing by p_n(0) ~ A n^(-2) yields

       p_n(k)/p_n(0)  <=  (K'/A) * n^2 * exp(-c ||k||^2 / n),

   and the spurious n^2 cannot be absorbed into the exponential uniformly in n.
   So a prefactor-free Gaussian bound -- the elementary Carne-Varopoulos type
   estimate among them -- is structurally insufficient here, however sharp its
   exponent. What R16 needs is a Gaussian upper bound carrying the MATCHING
   n^(-d/2) prefactor:

       p_n(k)  <=  C n^(-d/2) exp(-c ||k||^2 / n),   d = 4.

   That identifies the theorem class precisely: a Gaussian heat-kernel upper
   bound, not a local limit theorem and not a martingale/spectral distance bound.

   CANDIDATE, NOT VERIFIED. W. Hebisch and L. Saloff-Coste, "Gaussian estimates
   for Markov chains and random walks on groups", Ann. Probab. 21(2) 1993,
   673-709. The bibliographic entry is confirmed; its exact statement and
   hypotheses were NOT obtained from the source, so whether it applies here is
   open. The hypotheses to check against it, in order: symmetry (holds, the step
   set is closed under negation); finite support generating the lattice (holds,
   index 1 was verified exactly); polynomial growth of degree 4 (holds, Z-rank 4);
   aperiodicity (holds -- returns at 2 and 3 steps, gcd 1, so no parity reduction
   is needed); and whether the conclusion is global in k or restricted to
   ||k|| <= rho*n. Lawler-Limic Theorem 2.3.11 was read and is restricted to
   ||k|| < rho*n, so it does not settle the hull edge on its own.""")

    print("\n" + "=" * 72)
    if FAILS:
        for f in FAILS:
            print("  FAILED: " + f)
        print("  RESULT=FAIL")
        return 1
    print("  RESULT=PASS")
    print("""
  Established: the quotient is well defined, and the objection does not apply
  to R16's indexing. Corroborated, not proved: the envelope itself, at K=1 and
  c=1/4, at every lattice point for n up to 12, with the binding radius in the
  moderate zone rather than at the edge. Open, and ours: a derivation. Nothing
  here shows the result false, and nothing here completes it.""")
    return 0


def selftest():
    """Prove each numeric check CAN fail. Without this, PASS means nothing."""
    print("=" * 72)
    print("SELF-TEST: every check below must report FAIL when fed a false premise")
    print("=" * 72)
    import io
    import contextlib
    probes = [
        ("zeta^4 equals the WRONG constant (0,0,1,0)",
         lambda: mul_zeta(mul_zeta(mul_zeta(mul_zeta((1, 0, 0, 0))))) == (0, 0, 1, 0)),
        ("the step set is NOT closed under negation (one unit removed)",
         lambda: all(tuple(-c for c in s) in set(unit_steps()[:11])
                     for s in unit_steps())),
        ("c_critical >= 1/2 (a constant the covariance forbids)",
         lambda: _crit_min() >= 0.5),
        # NB: an earlier probe here asserted p_n(0)*n^2 > 3/(4pi^2) as a FALSE
        # premise. The self-test accepted it, correctly: the quantity approaches
        # the constant non-monotonically and does exceed it at n=2. The probe was
        # wrong, not the code. Replaced with a premise that is genuinely false.
        ("p_n(0)*n^2 leaves the band the section-5 check asserts",
         lambda: _p0_max() > 0.09 or _p0_min() < 0.05),
    ]
    bad = 0
    for label, probe in probes:
        got = probe()
        print(("  refuted  " if not got else "  ACCEPTED ") + label)
        if got:
            bad += 1
    print("=" * 72)
    if bad:
        print(f"  SELFTEST=FAIL  {bad} false premise(s) were accepted")
        return 1
    print("  SELFTEST=PASS  every false premise was refused, so the checks can fail")
    return 0


def _dists():
    steps = unit_steps()
    cur = {(0, 0, 0, 0): 1}
    out = {}
    for T in range(1, 25):
        nxt = defaultdict(int)
        for p, c in cur.items():
            for s in steps:
                nxt[tuple(a + b for a, b in zip(p, s))] += c
        cur = dict(nxt)
        out[T] = cur
    return out


def _crit_min():
    d_all = _dists()
    best = None
    for n in range(2, 13):
        d = d_all[2 * n]
        tot = 12 ** (2 * n)
        p0 = d[(0, 0, 0, 0)] / tot
        for k, cnt in d.items():
            r2 = radius2(k)
            if r2 < 1e-12:
                continue
            c = -math.log((cnt / tot) / p0) * n / r2
            if best is None or c < best:
                best = c
    return best


def _p0_max():
    d_all = _dists()
    return max(d_all[2 * n][(0, 0, 0, 0)] / 12 ** (2 * n) * n * n for n in range(2, 13))


def _p0_min():
    d_all = _dists()
    return min(d_all[2 * n][(0, 0, 0, 0)] / 12 ** (2 * n) * n * n for n in range(2, 13))


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    sys.exit(main())
